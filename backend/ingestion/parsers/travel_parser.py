import json
import logging
from datetime import datetime
from decimal import Decimal
from ingestion.models import EmissionRecord, DataSource

logger = logging.getLogger(__name__)

class TravelAPIParser:
    """
    Parses JSON payloads from corporate travel APIs (e.g., Navan, Concur).
    Expects pre-calculated distances. Normalizes miles to kilometers.
    """
    
    UNIT_CONVERSIONS = {
        'KM': ('km', Decimal('1.0')),
        'MILES': ('km', Decimal('1.60934')), # Miles to Kilometers
    }

    def __init__(self, tenant, source, json_data):
        self.tenant = tenant
        self.source = source
        self.json_data = json_data # Expecting a parsed JSON dictionary
        self.records_created = 0
        self.errors = []

    def parse(self):
        trips = self.json_data.get('trips', [])
        
        if not trips:
            self.errors.append("No trips found in the API payload.")
            return {"status": "failed", "errors": self.errors}

        for index, trip in enumerate(trips):
            try:
                self._process_trip(trip)
            except Exception as e:
                error_msg = f"Trip ID {trip.get('trip_id', f'Unknown at index {index}')} failed: {str(e)}"
                logger.error(error_msg)
                self.errors.append(error_msg)
                
        return {
            "status": "success" if not self.errors else "partial_success",
            "records_created": self.records_created,
            "errors": self.errors
        }

    def _process_trip(self, trip):
        # 1. Extract Fields
        trip_id = trip.get('trip_id')
        origin = trip.get('origin')
        destination = trip.get('destination')
        travel_class = trip.get('travel_class', 'Economy')
        distance_raw = trip.get('distance')
        unit_raw = trip.get('distance_unit', '').strip().upper()
        date_raw = trip.get('flight_date')

        if not all([trip_id, origin, destination, distance_raw, unit_raw, date_raw]):
            # If we only got airport codes and no distance, we explicitly reject it 
            # as per our documented TRADEOFFS.md
            raise ValueError("Missing critical fields. Note: Distance must be provided by the API.")

        # 2. Parse Date
        try:
            flight_date = datetime.strptime(date_raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Invalid date format. Expected YYYY-MM-DD.")

        # 3. Normalize Units
        distance = Decimal(str(distance_raw))
        if unit_raw not in self.UNIT_CONVERSIONS:
            raise ValueError(f"Unknown distance unit: {unit_raw}")
            
        standard_unit, conversion_factor = self.UNIT_CONVERSIONS[unit_raw]
        normalized_distance = distance * conversion_factor

        # 4. Create the standard record
        EmissionRecord.objects.create(
            tenant=self.tenant,
            source=self.source,
            scope='3', # Business travel is Scope 3 (Category 6)
            activity_type=f"Flight ({travel_class}) - {origin} to {destination}",
            consumption_value=normalized_distance,
            consumption_unit=standard_unit,
            date_of_activity=flight_date,
            status='PENDING',
            notes=f"Trip ID: {trip_id}. Original distance: {distance_raw} {unit_raw.lower()}."
        )
        self.records_created += 1