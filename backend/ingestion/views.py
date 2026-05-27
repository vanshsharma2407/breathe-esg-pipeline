from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import EmissionRecord
from .serializers import EmissionRecordSerializer

class EmissionRecordListView(generics.ListAPIView):
    """
    API Endpoint for the React dashboard.
    Allows filtering by status so analysts can easily see what needs review.
    """
    serializer_class = EmissionRecordSerializer

    def get_queryset(self):
        queryset = EmissionRecord.objects.all().order_by('-date_of_activity')
        
        # Allow React to filter records by 'PENDING', 'APPROVED', etc.
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter.upper())
            
        return queryset

class EmissionRecordReviewView(APIView):
    """
    API Endpoint for analysts to approve or reject a specific record.
    """
    def patch(self, request, pk):
        try:
            record = EmissionRecord.objects.get(pk=pk)
        except EmissionRecord.DoesNotExist:
            return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status not in ['APPROVED', 'REJECTED']:
            return Response({"error": "Invalid status provided."}, status=status.HTTP_400_BAD_REQUEST)

        # In a real app, we would log the request.user as the reviewed_by here
        record.status = new_status
        record.save()
        
        return Response({"message": f"Record {pk} marked as {new_status}"}, status=status.HTTP_200_OK)