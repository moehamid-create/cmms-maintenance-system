"""
Serializers for notifications app.
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import (
    NotificationChannel, NotificationTemplate, NotificationTemplateContent,
    Notification, UserNotificationPreference, NotificationDelivery
)


class NotificationChannelSerializer(serializers.ModelSerializer):
    """Serializer for NotificationChannel model."""
    channel_type_display = serializers.CharField(source='get_channel_type_display', read_only=True)
    
    class Meta:
        model = NotificationChannel
        fields = [
            'id', 'name', 'channel_type', 'channel_type_display', 'is_active',
            'configuration', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationTemplateContentSerializer(serializers.ModelSerializer):
    """Serializer for NotificationTemplateContent model."""
    language_display = serializers.CharField(source='get_language_display', read_only=True)
    
    class Meta:
        model = NotificationTemplateContent
        fields = [
            'id', 'template', 'language', 'language_display', 'subject',
            'body_text', 'body_html', 'sms_text', 'variables', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationTemplateSerializer(serializers.ModelSerializer):
    """Serializer for NotificationTemplate model."""
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    contents = NotificationTemplateContentSerializer(many=True, read_only=True)
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'notification_type', 'notification_type_display',
            'severity', 'severity_display', 'organization', 'organization_name',
            'is_active', 'contents', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationTemplateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for NotificationTemplate lists."""
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    content_count = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'notification_type', 'notification_type_display',
            'severity', 'organization', 'organization_name', 'is_active',
            'content_count', 'created_at'
        ]

    def get_content_count(self, obj):
        return obj.contents.count()


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    channels = NotificationChannelSerializer(many=True, read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_email', 'template', 'template_name',
            'notification_type', 'notification_type_display', 'severity',
            'severity_display', 'title', 'message', 'data', 'status',
            'status_display', 'channels', 'sent_at', 'delivered_at',
            'failure_reason', 'retry_count', 'max_retries', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'sent_at', 'delivered_at', 'failure_reason', 'retry_count',
            'created_at', 'updated_at'
        ]


class NotificationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for Notification lists."""
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_email', 'notification_type', 'notification_type_display',
            'severity', 'severity_display', 'title', 'status', 'status_display',
            'sent_at', 'delivered_at', 'created_at'
        ]


class NotificationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating notifications."""
    class Meta:
        model = Notification
        fields = [
            'user', 'template', 'notification_type', 'severity', 'title',
            'message', 'data', 'channels', 'max_retries'
        ]

    def create(self, validated_data):
        """Create notification with proper status handling."""
        channels = validated_data.pop('channels', [])
        notification = Notification.objects.create(**validated_data)
        notification.channels.set(channels)
        return notification


class UserNotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for UserNotificationPreference model."""
    user_email = serializers.CharField(source='user.email', read_only=True)
    digest_frequency_display = serializers.CharField(source='get_digest_frequency_display', read_only=True)
    language_display = serializers.CharField(source='get_language_display', read_only=True)
    
    class Meta:
        model = UserNotificationPreference
        fields = [
            'id', 'user', 'user_email', 'email_enabled', 'sms_enabled',
            'push_enabled', 'digest_enabled', 'digest_frequency',
            'digest_frequency_display', 'quiet_hours_start', 'quiet_hours_end',
            'language', 'language_display', 'notification_types',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationDeliverySerializer(serializers.ModelSerializer):
    """Serializer for NotificationDelivery model."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    channel_name = serializers.CharField(source='channel.name', read_only=True)
    channel_type = serializers.CharField(source='channel.channel_type', read_only=True)
    notification_title = serializers.CharField(source='notification.title', read_only=True)
    
    class Meta:
        model = NotificationDelivery
        fields = [
            'id', 'notification', 'notification_title', 'channel', 'channel_name',
            'channel_type', 'status', 'status_display', 'external_id',
            'sent_at', 'delivered_at', 'failure_reason', 'response_data',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'sent_at', 'delivered_at', 'failure_reason', 'response_data',
            'created_at', 'updated_at'
        ]


class NotificationStatsSerializer(serializers.Serializer):
    """Serializer for notification statistics."""
    total_notifications = serializers.IntegerField()
    pending_notifications = serializers.IntegerField()
    sent_notifications = serializers.IntegerField()
    delivered_notifications = serializers.IntegerField()
    failed_notifications = serializers.IntegerField()
    by_type = serializers.DictField()
    by_severity = serializers.DictField()
    by_channel = serializers.DictField()
    delivery_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    average_delivery_time = serializers.DecimalField(max_digits=8, decimal_places=2)