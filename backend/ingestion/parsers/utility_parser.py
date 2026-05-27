import csv
import logging
from datetime import datetime
from decimal import Decimal
from ingestion.models import EmissionRecord, DataSource

logger = logging.getLogger(__name__)

class UtilityCSVParser:
    """
    Parses CSV exports from utility provider portals.
    Handles cross-month billing periods and normalizes MWh to kWh.
    """
    
    UNIT_CONVERSIONS = {
        'KWH': ('kWh', Decimal('1.0')),
        'MWH': ('kWh', Decimal('1000.0')), # Megawatt-hours to Kilowatt-hours
    }

    def __init__(self, tenant, source, file_stream):
        self.tenant = tenant
        self.source = source
        self.file_stream = file_stream
        self.records_created = 0
        self.errors = []

    def parse(self):
        decoded_file = self.file_stream.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded_file)
        
        for row_num, row in enumerate(reader, start=2):
            try:
                self._process_row(row)
            except Exception as e:
                error_msg = f"Row {row_num} failed: {str(e)}"
                logger.error(error_msg)
                self.errors.append(error_msg)
                
        return {
            "status": "success" if not self.errors else "partial_success",
            "records_created": self.records_created,
            "errors": self.errors
        }

    def _process_row(self, row):
        # 1. Extract Fields
        meter_id = row.get('Meter_ID', '').strip()
        start_date_raw = row.get('Start_Date', '').strip()
        end_date_raw = row.get('End_Date', '').strip()
        usage_raw = row.get('Usage', '0').strip()
        unit_raw = row.get('Unit', '').strip().upper()

        if not all([meter_id, start_date_raw, end_date_raw, usage_raw, unit_raw]):
            raise ValueError("Missing critical fields (Meter_ID, Start_Date, End_Date, Usage, Unit)")

        # 2. Parse Dates and Calculate Billing Days
        try:
            start_date = datetime.strptime(start_date_raw, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"Invalid date format. Expected YYYY-MM-DD.")
            
        billing_days = (end_date - start_date).days
        if billing_days <= 0:
            raise ValueError("End date must be after start date.")

        # 3. Normalize Units
        usage = Decimal(usage_raw)
        if unit_raw not in self.UNIT_CONVERSIONS:
            raise ValueError(f"Unknown unit: {unit_raw}")
            
        standard_unit, conversion_factor = self.UNIT_CONVERSIONS[unit_raw]
        normalized_usage = usage * conversion_factor

        # 4. Create the standard record
        # Note for interview: We store the end_date as the activity date, 
        # and record the exact billing days in the notes for analyst visibility.
        EmissionRecord.objects.create(
            tenant=self.tenant,
            source=self.source,
            scope='2', # Purchased Electricity is Scope 2
            activity_type=f"Grid Electricity - Meter {meter_id}",
            consumption_value=normalized_usage,
            consumption_unit=standard_unit,
            date_of_activity=end_date, 
            status='PENDING',
            notes=f"Billing cycle: {start_date} to {end_date} ({billing_days} days)."
        )
        self.records_created += 1