from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PMTemplateViewSet, PMScheduleViewSet

app_name = 'maintenance'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'templates', PMTemplateViewSet, basename='pmtemplate')
router.register(r'schedules', PMScheduleViewSet, basename='pmschedule')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]