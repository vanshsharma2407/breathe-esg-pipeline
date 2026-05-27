from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from ingestion.models import EmissionRecord

@csrf_exempt
def get_records(request):
    """Sends the data to your React dashboard"""
    if request.method == 'GET':
        # React asks for PENDING records by default
        status = request.GET.get('status', 'PENDING')
        records = EmissionRecord.objects.filter(status=status)
        
        # Package the data safely so JSON doesn't crash
        data = []
        for r in records:
            row = {}
            for field in r._meta.fields:
                row[field.name] = str(getattr(r, field.name))
            data.append(row)
            
        return JsonResponse(data, safe=False)

@csrf_exempt
def update_record(request, record_id):
    """Makes your Approve/Reject buttons work!"""
    if request.method == 'PATCH':
        try:
            body = json.loads(request.body)
            record = EmissionRecord.objects.get(id=record_id)
            record.status = body.get('status', record.status)
            record.save()
            return JsonResponse({"message": "Successfully updated!"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

urlpatterns = [
    path('admin/', admin.site.urls),
    # The two bridges React is looking for:
    path('api/records/', get_records),
    path('api/records/<str:record_id>/review/', update_record),
]