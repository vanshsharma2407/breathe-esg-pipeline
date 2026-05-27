from rest_framework import serializers
from .models import EmissionRecord, DataSource

class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = ['id', 'source_type', 'uploaded_at']

class EmissionRecordSerializer(serializers.ModelSerializer):
    source_details = DataSourceSerializer(source='source', read_only=True)
    
    class Meta:
        model = EmissionRecord
        fields = [
            'id', 'scope', 'activity_type', 'consumption_value', 
            'consumption_unit', 'date_of_activity', 'status', 
            'notes', 'source_details'
        ]