"""
URL patterns for notifications app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    NotificationChannelViewSet, NotificationTemplateViewSet,
    NotificationViewSet, UserNotificationPreferenceViewSet,
    NotificationDeliveryViewSet
)

app_name = 'notifications'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'channels', NotificationChannelViewSet, basename='notificationchannel')
router.register(r'templates', NotificationTemplateViewSet, basename='notificationtemplate')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'preferences', UserNotificationPreferenceViewSet, basename='usernotificationpreference')
router.register(r'deliveries', NotificationDeliveryViewSet, basename='notificationdelivery')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]