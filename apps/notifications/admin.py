"""
Admin configuration for notifications app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import (
    NotificationChannel, NotificationTemplate, NotificationTemplateContent,
    Notification, UserNotificationPreference, NotificationDelivery
)


@admin.register(NotificationChannel)
class NotificationChannelAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationChannel model."""
    list_display = [
        'name', 'channel_type', 'is_active', 'created_at'
    ]
    list_filter = [
        'channel_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'channel_type']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'channel_type', 'is_active')
        }),
        (_('Configuration'), {
            'fields': ('configuration',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class NotificationTemplateContentInline(admin.TabularInline):
    """Inline admin for NotificationTemplateContent."""
    model = NotificationTemplateContent
    extra = 1
    fields = ['language', 'subject', 'body_text', 'sms_text']


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationTemplate model."""
    list_display = [
        'name', 'notification_type', 'severity', 'organization', 'is_active', 'created_at'
    ]
    list_filter = [
        'notification_type', 'severity', 'organization', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'notification_type']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [NotificationTemplateContentInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'notification_type', 'severity', 'organization', 'is_active')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationTemplateContent)
class NotificationTemplateContentAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationTemplateContent model."""
    list_display = [
        'template', 'language', 'subject', 'created_at'
    ]
    list_filter = [
        'template', 'language', 'created_at'
    ]
    search_fields = ['template__name', 'subject', 'body_text']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('template', 'language')
        }),
        (_('Content'), {
            'fields': ('subject', 'body_text', 'body_html', 'sms_text')
        }),
        (_('Variables'), {
            'fields': ('variables',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin configuration for Notification model."""
    list_display = [
        'title', 'user', 'notification_type', 'severity', 'status', 'created_at'
    ]
    list_filter = [
        'notification_type', 'severity', 'status', 'created_at'
    ]
    search_fields = ['title', 'message', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'sent_at', 'delivered_at']
    raw_id_fields = ['user', 'template']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('user', 'template', 'notification_type', 'severity')
        }),
        (_('Content'), {
            'fields': ('title', 'message', 'data')
        }),
        (_('Delivery'), {
            'fields': ('status', 'channels', 'sent_at', 'delivered_at', 'failure_reason')
        }),
        (_('Retry Settings'), {
            'fields': ('retry_count', 'max_retries')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('user', 'template')


@admin.register(UserNotificationPreference)
class UserNotificationPreferenceAdmin(admin.ModelAdmin):
    """Admin configuration for UserNotificationPreference model."""
    list_display = [
        'user', 'email_enabled', 'sms_enabled', 'push_enabled', 'digest_enabled', 'language'
    ]
    list_filter = [
        'email_enabled', 'sms_enabled', 'push_enabled', 'digest_enabled', 'language', 'created_at'
    ]
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['user']
    
    fieldsets = (
        (_('User'), {
            'fields': ('user',)
        }),
        (_('Channel Preferences'), {
            'fields': ('email_enabled', 'sms_enabled', 'push_enabled')
        }),
        (_('Digest Settings'), {
            'fields': ('digest_enabled', 'digest_frequency')
        }),
        (_('Quiet Hours'), {
            'fields': ('quiet_hours_start', 'quiet_hours_end')
        }),
        (_('Language'), {
            'fields': ('language',)
        }),
        (_('Notification Types'), {
            'fields': ('notification_types',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationDelivery)
class NotificationDeliveryAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationDelivery model."""
    list_display = [
        'notification', 'channel', 'status', 'sent_at', 'delivered_at', 'created_at'
    ]
    list_filter = [
        'status', 'channel', 'created_at'
    ]
    search_fields = ['notification__title', 'channel__name', 'external_id']
    readonly_fields = ['created_at', 'updated_at', 'sent_at', 'delivered_at']
    raw_id_fields = ['notification', 'channel']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('notification', 'channel', 'status')
        }),
        (_('Delivery Details'), {
            'fields': ('external_id', 'sent_at', 'delivered_at', 'failure_reason')
        }),
        (_('Response Data'), {
            'fields': ('response_data',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('notification', 'channel')