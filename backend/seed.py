import os
import django
from decimal import Decimal
from datetime import date

# 1. Turn Django on
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core_api.settings')
django.setup()

# 2. BYPASS MANAGE.PY AND FORCE THE TABLES TO BUILD
from django.core.management import call_command
print("Forcing database to build...")
try:
    call_command('makemigrations', 'ingestion')
    call_command('migrate')
    print("Database tables built successfully!")
except Exception as e:
    print("CRITICAL ERROR building tables:", e)

# 3. Import the models (Now that the tables exist!)
from ingestion.models import Tenant, DataSource, EmissionRecord

print("Clearing old data...")
Tenant.objects.all().delete()

print("Creating Tenant...")
tenant = Tenant.objects.create(name="Acme Corp")

print("Creating Data Sources...")
sap_source = DataSource.objects.create(tenant=tenant, source_type='SAP')
travel_source = DataSource.objects.create(tenant=tenant, source_type='TRAVEL_API')

print("Generating Emission Records...")

# Original Record: Scope 1
EmissionRecord.objects.create(
    tenant=tenant,
    source=sap_source,
    scope='1',
    activity_type='Stationary Combustion - Diesel (Generator)',
    consumption_value=Decimal('500.00'),
    consumption_unit='Liters',
    date_of_activity=date(2026, 4, 15),
    status='PENDING',
    notes='Imported from SAP Material Ledger.'
)

# New Record: Scope 2
EmissionRecord.objects.create(
    tenant=tenant,
    source=sap_source,
    scope='2',
    activity_type='Purchased Electricity - Grid',
    consumption_value=Decimal('12500.00'),
    consumption_unit='kWh',
    date_of_activity=date(2026, 4, 25),
    status='PENDING',
    notes='Monthly utility bill from regional provider.'
)

# New Record: Scope 3
EmissionRecord.objects.create(
    tenant=tenant,
    source=travel_source,
    scope='3',
    activity_type='Business Travel - Commercial Flight',
    consumption_value=Decimal('3400.00'),
    consumption_unit='km',
    date_of_activity=date(2026, 4, 26),
    status='PENDING',
    notes='Employee flight from NYC to London.'
)

print("✅ Success! Database built and data injected. Go check React!")