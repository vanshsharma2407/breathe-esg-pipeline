from django.db import models
from django.contrib.auth.models import User
import uuid

class Tenant(models.Model):
    """
    Handles Multi-Tenancy. Every piece of data must belong to a specific client company.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class DataSource(models.Model):
    """
    Tracks the origin of the data (SAP, Concur, Utility Portal) for the audit trail.
    """
    SOURCE_TYPES = [
        ('SAP', 'SAP Export'),
        ('UTILITY', 'Utility Bill CSV'),
        ('TRAVEL', 'Corporate Travel API'),
    ]
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    source_type = models.CharField(max_length=50, choices=SOURCE_TYPES)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    raw_file_reference = models.CharField(max_length=255, blank=True, help_text="Link to original S3 file")

class EmissionRecord(models.Model):
    """
    The normalized row. All messy data is converted into this clean format.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved (Locked)'),
        ('REJECTED', 'Rejected'),
    ]
    
    SCOPE_CHOICES = [
        ('1', 'Scope 1 (Direct)'),
        ('2', 'Scope 2 (Indirect - Utilities)'),
        ('3', 'Scope 3 (Value Chain - Travel)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    source = models.ForeignKey(DataSource, on_delete=models.CASCADE)
    
    # Categorization
    scope = models.CharField(max_length=1, choices=SCOPE_CHOICES)
    activity_type = models.CharField(max_length=100, help_text="e.g., Electricity Grid, Flight, Diesel Fuel")
    
    # Normalized Data
    consumption_value = models.DecimalField(max_digits=14, decimal_places=4)
    consumption_unit = models.CharField(max_length=20, help_text="Always normalized to standard units (e.g., kWh, liters, km)")
    
    # Audit Trail
    date_of_activity = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    reviewed_by = models.ForeignKey(User, related_name='reviewed_records', on_delete=models.SET_NULL, null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Analyst notes regarding suspicious data")