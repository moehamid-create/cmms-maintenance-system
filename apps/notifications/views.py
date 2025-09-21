"""
Views for notifications app.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, Count, Avg
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.accounts.permissions import IsAdminOrReadOnly, IsOrganizationMember
from .models import (
    NotificationChannel, NotificationTemplate, NotificationTemplateContent,
    Notification, UserNotificationPreference, NotificationDelivery
)
from .serializers import (
    NotificationChannelSerializer, NotificationTemplateSerializer,
    NotificationTemplateListSerializer, NotificationTemplateContentSerializer,
    NotificationSerializer, NotificationListSerializer, NotificationCreateSerializer,
    UserNotificationPreferenceSerializer, NotificationDeliverySerializer,
    NotificationStatsSerializer
)


@extend_schema_view(
    list=extend_schema(
        summary=_("List notification channels"),
        description=_("Get a list of all notification channels"),
        tags=["Notifications"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve notification channel"),
        description=_("Get details of a specific notification channel"),
        tags=["Notifications"]
    ),
    create=extend_schema(
        summary=_("Create notification channel"),
        description=_("Create a new notification channel"),
        tags=["Notifications"]
    ),
    update=extend_schema(
        summary=_("Update notification channel"),
        description=_("Update notification channel information"),
        tags=["Notifications"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update notification channel"),
        description=_("Partially update notification channel information"),
        tags=["Notifications"]
    ),
    destroy=extend_schema(
        summary=_("Delete notification channel"),
        description=_("Delete a notification channel"),
        tags=["Notifications"]
    ),
)
class NotificationChannelViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification channels.
    
    Provides CRUD operations for notification channels.
    """
    queryset = NotificationChannel.objects.all()
    serializer_class = NotificationChannelSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['channel_type', 'is_active']
    search_fields = ['name', 'channel_type']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']


@extend_schema_view(
    list=extend_schema(
        summary=_("List notification templates"),
        description=_("Get a list of all notification templates"),
        tags=["Notifications"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve notification template"),
        description=_("Get details of a specific notification template"),
        tags=["Notifications"]
    ),
    create=extend_schema(
        summary=_("Create notification template"),
        description=_("Create a new notification template"),
        tags=["Notifications"]
    ),
    update=extend_schema(
        summary=_("Update notification template"),
        description=_("Update notification template information"),
        tags=["Notifications"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update notification template"),
        description=_("Partially update notification template information"),
        tags=["Notifications"]
    ),
    destroy=extend_schema(
        summary=_("Delete notification template"),
        description=_("Delete a notification template"),
        tags=["Notifications"]
    ),
)
class NotificationTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification templates.
    
    Provides CRUD operations for notification templates.
    """
    queryset = NotificationTemplate.objects.all().select_related('organization')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['notification_type', 'severity', 'organization', 'is_active']
    search_fields = ['name', 'notification_type']
    ordering_fields = ['name', 'created_at']
    ordering = ['notification_type']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return NotificationTemplateListSerializer
        return NotificationTemplateSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see templates from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Add content to template"),
        description=_("Add content in a specific language to a notification template"),
        request=NotificationTemplateContentSerializer,
        responses={201: NotificationTemplateContentSerializer},
        tags=["Notifications"]
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrReadOnly])
    def add_content(self, request, pk=None):
        """Add content to a notification template."""
        template = self.get_object()
        serializer = NotificationTemplateContentSerializer(data=request.data)
        
        if serializer.is_valid():
            content = serializer.save(template=template)
            return Response(NotificationTemplateContentSerializer(content).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    list=extend_schema(
        summary=_("List notifications"),
        description=_("Get a list of all notifications"),
        tags=["Notifications"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve notification"),
        description=_("Get details of a specific notification"),
        tags=["Notifications"]
    ),
    create=extend_schema(
        summary=_("Create notification"),
        description=_("Create a new notification"),
        tags=["Notifications"]
    ),
    update=extend_schema(
        summary=_("Update notification"),
        description=_("Update notification information"),
        tags=["Notifications"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update notification"),
        description=_("Partially update notification information"),
        tags=["Notifications"]
    ),
    destroy=extend_schema(
        summary=_("Delete notification"),
        description=_("Delete a notification"),
        tags=["Notifications"]
    ),
)
class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notifications.
    
    Provides CRUD operations for notifications.
    """
    queryset = Notification.objects.all().select_related('user', 'template')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['notification_type', 'severity', 'status', 'user']
    search_fields = ['title', 'message', 'user__email']
    ordering_fields = ['created_at', 'sent_at', 'delivered_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return NotificationListSerializer
        elif self.action == 'create':
            return NotificationCreateSerializer
        return NotificationSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see their own notifications
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        
        return queryset

    @extend_schema(
        summary=_("Get user notifications"),
        description=_("Get notifications for the current user"),
        tags=["Notifications"]
    )
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_notifications(self, request):
        """Get notifications for the current user."""
        notifications = self.get_queryset().filter(user=request.user)
        serializer = NotificationListSerializer(notifications, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Mark notification as read"),
        description=_("Mark a notification as read"),
        tags=["Notifications"]
    )
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def mark_read(self, request, pk=None):
        """Mark notification as read."""
        notification = self.get_object()
        
        # Check if user can access this notification
        if not request.user.is_staff and notification.user != request.user:
            return Response(
                {'error': _('You can only mark your own notifications as read')},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update notification data to mark as read
        notification.data['read'] = True
        notification.save()
        
        return Response({'message': _('Notification marked as read')})

    @extend_schema(
        summary=_("Get notification statistics"),
        description=_("Get notification statistics and analytics"),
        tags=["Notifications"]
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAdminOrReadOnly])
    def statistics(self, request):
        """Get notification statistics."""
        queryset = self.get_queryset()
        
        # Basic counts
        total_notifications = queryset.count()
        pending_notifications = queryset.filter(status='pending').count()
        sent_notifications = queryset.filter(status='sent').count()
        delivered_notifications = queryset.filter(status='delivered').count()
        failed_notifications = queryset.filter(status='failed').count()
        
        # By type
        by_type = dict(queryset.values('notification_type').annotate(count=Count('id')).values_list('notification_type', 'count'))
        
        # By severity
        by_severity = dict(queryset.values('severity').annotate(count=Count('id')).values_list('severity', 'count'))
        
        # By channel
        by_channel = {}
        for delivery in NotificationDelivery.objects.filter(notification__in=queryset):
            channel_name = delivery.channel.name
            by_channel[channel_name] = by_channel.get(channel_name, 0) + 1
        
        # Delivery rate
        total_sent = sent_notifications + delivered_notifications
        delivery_rate = (delivered_notifications / total_sent * 100) if total_sent > 0 else 0
        
        # Average delivery time
        delivered_deliveries = NotificationDelivery.objects.filter(
            notification__in=queryset,
            status='delivered',
            sent_at__isnull=False,
            delivered_at__isnull=False
        )
        
        if delivered_deliveries.exists():
            avg_delivery_time = delivered_deliveries.aggregate(
                avg_time=Avg('delivered_at' - 'sent_at')
            )['avg_time']
            avg_delivery_time_hours = avg_delivery_time.total_seconds() / 3600 if avg_delivery_time else 0
        else:
            avg_delivery_time_hours = 0
        
        stats = {
            'total_notifications': total_notifications,
            'pending_notifications': pending_notifications,
            'sent_notifications': sent_notifications,
            'delivered_notifications': delivered_notifications,
            'failed_notifications': failed_notifications,
            'by_type': by_type,
            'by_severity': by_severity,
            'by_channel': by_channel,
            'delivery_rate': round(delivery_rate, 2),
            'average_delivery_time': round(avg_delivery_time_hours, 2)
        }
        
        serializer = NotificationStatsSerializer(stats)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary=_("List user notification preferences"),
        description=_("Get a list of all user notification preferences"),
        tags=["Notifications"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve user notification preferences"),
        description=_("Get details of a specific user's notification preferences"),
        tags=["Notifications"]
    ),
    create=extend_schema(
        summary=_("Create user notification preferences"),
        description=_("Create notification preferences for a user"),
        tags=["Notifications"]
    ),
    update=extend_schema(
        summary=_("Update user notification preferences"),
        description=_("Update user notification preferences"),
        tags=["Notifications"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update user notification preferences"),
        description=_("Partially update user notification preferences"),
        tags=["Notifications"]
    ),
    destroy=extend_schema(
        summary=_("Delete user notification preferences"),
        description=_("Delete user notification preferences"),
        tags=["Notifications"]
    ),
)
class UserNotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user notification preferences.
    
    Provides CRUD operations for user notification preferences.
    """
    queryset = UserNotificationPreference.objects.all().select_related('user')
    serializer_class = UserNotificationPreferenceSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['email_enabled', 'sms_enabled', 'push_enabled', 'digest_enabled', 'language']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see their own preferences
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        
        return queryset

    @extend_schema(
        summary=_("Get my notification preferences"),
        description=_("Get notification preferences for the current user"),
        tags=["Notifications"]
    )
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_preferences(self, request):
        """Get notification preferences for the current user."""
        try:
            preferences = UserNotificationPreference.objects.get(user=request.user)
            serializer = UserNotificationPreferenceSerializer(preferences)
            return Response(serializer.data)
        except UserNotificationPreference.DoesNotExist:
            return Response(
                {'error': _('Notification preferences not found')},
                status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary=_("Update my notification preferences"),
        description=_("Update notification preferences for the current user"),
        tags=["Notifications"]
    )
    @action(detail=False, methods=['put', 'patch'], permission_classes=[permissions.IsAuthenticated])
    def update_my_preferences(self, request):
        """Update notification preferences for the current user."""
        try:
            preferences = UserNotificationPreference.objects.get(user=request.user)
            serializer = UserNotificationPreferenceSerializer(
                preferences,
                data=request.data,
                partial=request.method == 'PATCH'
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except UserNotificationPreference.DoesNotExist:
            return Response(
                {'error': _('Notification preferences not found')},
                status=status.HTTP_404_NOT_FOUND
            )


@extend_schema_view(
    list=extend_schema(
        summary=_("List notification deliveries"),
        description=_("Get a list of all notification deliveries"),
        tags=["Notifications"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve notification delivery"),
        description=_("Get details of a specific notification delivery"),
        tags=["Notifications"]
    ),
    create=extend_schema(
        summary=_("Create notification delivery"),
        description=_("Create a new notification delivery"),
        tags=["Notifications"]
    ),
    update=extend_schema(
        summary=_("Update notification delivery"),
        description=_("Update notification delivery information"),
        tags=["Notifications"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update notification delivery"),
        description=_("Partially update notification delivery information"),
        tags=["Notifications"]
    ),
    destroy=extend_schema(
        summary=_("Delete notification delivery"),
        description=_("Delete a notification delivery"),
        tags=["Notifications"]
    ),
)
class NotificationDeliveryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification deliveries.
    
    Provides CRUD operations for notification deliveries.
    """
    queryset = NotificationDelivery.objects.all().select_related('notification', 'channel')
    serializer_class = NotificationDeliverySerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'channel', 'notification']
    search_fields = ['notification__title', 'channel__name', 'external_id']
    ordering_fields = ['created_at', 'sent_at', 'delivered_at']
    ordering = ['-created_at']