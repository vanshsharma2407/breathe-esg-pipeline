import csv
import logging
from datetime import datetime
from decimal import Decimal
from ingestion.models import EmissionRecord, DataSource

logger = logging.getLogger(__name__)

class SAPFlatFileParser:
    """
    Parses flat file CSV exports from SAP GUI for fuel procurement.
    Handles German header abbreviations, unit normalization, and YYYYMMDD dates.
    """
    
    # Dictionary to normalize SAP units to our standard metric units
    UNIT_CONVERSIONS = {
        'GAL': ('liters', Decimal('3.78541')),  # US Gallons to Liters
        'L': ('liters', Decimal('1.0')),        # Liters to Liters
        'M3': ('cubic_meters', Decimal('1.0')), # Cubic Meters
    }

    def __init__(self, tenant, source, file_stream):
        self.tenant = tenant
        self.source = source
        self.file_stream = file_stream
        self.records_created = 0
        self.errors = []

    def parse(self):
        # Decode the byte stream to a string
        decoded_file = self.file_stream.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded_file)
        
        for row_num, row in enumerate(reader, start=2): # Start at 2 to account for header
            try:
                self._process_row(row)
            except Exception as e:
                # We do not fail the whole file if one row is bad. We log it.
                error_msg = f"Row {row_num} failed: {str(e)}"
                logger.error(error_msg)
                self.errors.append(error_msg)
                
        return {
            "status": "success" if not self.errors else "partial_success",
            "records_created": self.records_created,
            "errors": self.errors
        }

    def _process_row(self, row):
        # 1. Extract raw SAP fields
        material_desc = row.get('MAKTX', '').strip()
        posting_date_raw = row.get('BUDAT', '').strip()
        quantity_raw = row.get('MENGE', '0').strip()
        unit_raw = row.get('MEINS', '').strip().upper()

        if not all([material_desc, posting_date_raw, quantity_raw, unit_raw]):
            raise ValueError("Missing critical SAP fields (MAKTX, BUDAT, MENGE, or MEINS)")

        # 2. Normalize the Date (SAP often outputs YYYYMMDD without dashes)
        try:
            posting_date = datetime.strptime(posting_date_raw, "%Y%m%d").date()
        except ValueError:
            raise ValueError(f"Invalid date format: {posting_date_raw}. Expected YYYYMMDD.")

        # 3. Normalize Units & Quantities
        quantity = Decimal(quantity_raw)
        if unit_raw not in self.UNIT_CONVERSIONS:
            raise ValueError(f"Unknown unit of measure: {unit_raw}")
        
        standard_unit, conversion_factor = self.UNIT_CONVERSIONS[unit_raw]
        normalized_quantity = quantity * conversion_factor

        # 4. Create the standardized Emission Record
        EmissionRecord.objects.create(
            tenant=self.tenant,
            source=self.source,
            scope='1', # Fuel combustion is Scope 1
            activity_type=material_desc,
            consumption_value=normalized_quantity,
            consumption_unit=standard_unit,
            date_of_activity=posting_date,
            status='PENDING' # Always pending for analyst review
        )
        self.records_created += 1