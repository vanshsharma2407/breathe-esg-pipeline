from django.urls import path
from .views import EmissionRecordListView, EmissionRecordReviewView

urlpatterns = [
    path('api/records/', EmissionRecordListView.as_view(), name='record-list'),
    path('api/records/<uuid:pk>/review/', EmissionRecordReviewView.as_view(), name='record-review'),
]