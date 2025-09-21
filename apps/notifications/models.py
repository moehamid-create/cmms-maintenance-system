"""
Notification models for CMMS system.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

User = get_user_model()


class NotificationChannel(models.Model):
    """Available notification channels."""
    
    CHANNEL_TYPES = [
        ('email', _('Email')),
        ('sms', _('SMS')),
        ('push', _('Push Notification')),
        ('webhook', _('Webhook')),
        ('slack', _('Slack')),
        ('teams', _('Microsoft Teams')),
    ]
    
    name = models.CharField(max_length=100, verbose_name=_("Channel Name"))
    channel_type = models.CharField(
        max_length=20,
        choices=CHANNEL_TYPES,
        verbose_name=_("Channel Type")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    configuration = models.JSONField(
        default=dict,
        verbose_name=_("Configuration"),
        help_text=_("Channel-specific configuration settings")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification Channel")
        verbose_name_plural = _("Notification Channels")
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_channel_type_display()})"


class NotificationTemplate(models.Model):
    """Templates for different types of notifications."""
    
    NOTIFICATION_TYPES = [
        ('work_order_created', _('Work Order Created')),
        ('work_order_assigned', _('Work Order Assigned')),
        ('work_order_status_changed', _('Work Order Status Changed')),
        ('work_order_completed', _('Work Order Completed')),
        ('work_order_overdue', _('Work Order Overdue')),
        ('pm_due', _('Preventive Maintenance Due')),
        ('pm_overdue', _('Preventive Maintenance Overdue')),
        ('pm_completed', _('Preventive Maintenance Completed')),
        ('asset_critical', _('Asset Critical Alert')),
        ('low_stock', _('Low Stock Alert')),
        ('vendor_cert_expiring', _('Vendor Certificate Expiring')),
        ('scheduled_report', _('Scheduled Report Ready')),
        ('system_alert', _('System Alert')),
        ('user_invitation', _('User Invitation')),
        ('password_reset', _('Password Reset')),
    ]
    
    SEVERITY_LEVELS = [
        ('info', _('Info')),
        ('warning', _('Warning')),
        ('error', _('Error')),
        ('critical', _('Critical')),
    ]
    
    name = models.CharField(max_length=200, verbose_name=_("Template Name"))
    notification_type = models.CharField(
        max_length=50,
        choices=NOTIFICATION_TYPES,
        unique=True,
        verbose_name=_("Notification Type")
    )
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_LEVELS,
        default='info',
        verbose_name=_("Severity")
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='notification_templates',
        null=True,
        blank=True,
        verbose_name=_("Organization")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification Template")
        verbose_name_plural = _("Notification Templates")
        ordering = ['notification_type']

    def __str__(self):
        return f"{self.name} ({self.get_notification_type_display()})"


class NotificationTemplateContent(models.Model):
    """Content for notification templates in different languages."""
    
    LANGUAGES = [
        ('en', _('English')),
        ('ar', _('Arabic')),
    ]
    
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.CASCADE,
        related_name='contents',
        verbose_name=_("Template")
    )
    language = models.CharField(
        max_length=5,
        choices=LANGUAGES,
        verbose_name=_("Language")
    )
    subject = models.CharField(
        max_length=500,
        verbose_name=_("Subject"),
        help_text=_("Email subject or notification title")
    )
    body_text = models.TextField(
        verbose_name=_("Body Text"),
        help_text=_("Plain text version of the notification")
    )
    body_html = models.TextField(
        blank=True,
        verbose_name=_("Body HTML"),
        help_text=_("HTML version of the notification")
    )
    sms_text = models.CharField(
        max_length=160,
        blank=True,
        verbose_name=_("SMS Text"),
        help_text=_("SMS version (max 160 characters)")
    )
    variables = models.JSONField(
        default=list,
        verbose_name=_("Variables"),
        help_text=_("List of available variables for this template")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification Template Content")
        verbose_name_plural = _("Notification Template Contents")
        unique_together = ['template', 'language']
        ordering = ['template', 'language']

    def __str__(self):
        return f"{self.template.name} - {self.get_language_display()}"


class Notification(models.Model):
    """Individual notifications sent to users."""
    
    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('sent', _('Sent')),
        ('delivered', _('Delivered')),
        ('failed', _('Failed')),
        ('cancelled', _('Cancelled')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_("User")
    )
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name=_("Template")
    )
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationTemplate.NOTIFICATION_TYPES,
        verbose_name=_("Notification Type")
    )
    severity = models.CharField(
        max_length=20,
        choices=NotificationTemplate.SEVERITY_LEVELS,
        default='info',
        verbose_name=_("Severity")
    )
    title = models.CharField(max_length=500, verbose_name=_("Title"))
    message = models.TextField(verbose_name=_("Message"))
    data = models.JSONField(
        default=dict,
        verbose_name=_("Data"),
        help_text=_("Additional data for the notification")
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_("Status")
    )
    channels = models.ManyToManyField(
        NotificationChannel,
        blank=True,
        verbose_name=_("Channels")
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Sent At"))
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Delivered At"))
    failure_reason = models.TextField(blank=True, verbose_name=_("Failure Reason"))
    retry_count = models.PositiveIntegerField(default=0, verbose_name=_("Retry Count"))
    max_retries = models.PositiveIntegerField(default=3, verbose_name=_("Max Retries"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['notification_type', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.title}"

    def mark_sent(self):
        """Mark notification as sent."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save()

    def mark_delivered(self):
        """Mark notification as delivered."""
        self.status = 'delivered'
        self.delivered_at = timezone.now()
        self.save()

    def mark_failed(self, reason=""):
        """Mark notification as failed."""
        self.status = 'failed'
        self.failure_reason = reason
        self.save()

    def can_retry(self):
        """Check if notification can be retried."""
        return self.status == 'failed' and self.retry_count < self.max_retries

    def increment_retry(self):
        """Increment retry count."""
        self.retry_count += 1
        self.status = 'pending'
        self.save()


class UserNotificationPreference(models.Model):
    """User preferences for notifications."""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='notification_preferences',
        verbose_name=_("User")
    )
    email_enabled = models.BooleanField(default=True, verbose_name=_("Email Enabled"))
    sms_enabled = models.BooleanField(default=False, verbose_name=_("SMS Enabled"))
    push_enabled = models.BooleanField(default=True, verbose_name=_("Push Enabled"))
    digest_enabled = models.BooleanField(default=False, verbose_name=_("Digest Enabled"))
    digest_frequency = models.CharField(
        max_length=20,
        choices=[
            ('daily', _('Daily')),
            ('weekly', _('Weekly')),
            ('monthly', _('Monthly')),
        ],
        default='daily',
        verbose_name=_("Digest Frequency")
    )
    quiet_hours_start = models.TimeField(
        null=True,
        blank=True,
        verbose_name=_("Quiet Hours Start")
    )
    quiet_hours_end = models.TimeField(
        null=True,
        blank=True,
        verbose_name=_("Quiet Hours End")
    )
    language = models.CharField(
        max_length=5,
        choices=[
            ('en', _('English')),
            ('ar', _('Arabic')),
        ],
        default='en',
        verbose_name=_("Language")
    )
    notification_types = models.JSONField(
        default=dict,
        verbose_name=_("Notification Types"),
        help_text=_("Enabled notification types and their settings")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("User Notification Preference")
        verbose_name_plural = _("User Notification Preferences")

    def __str__(self):
        return f"{self.user.email} - Notification Preferences"

    def is_notification_type_enabled(self, notification_type):
        """Check if a notification type is enabled for this user."""
        return self.notification_types.get(notification_type, {}).get('enabled', True)

    def get_notification_channels(self, notification_type):
        """Get enabled channels for a notification type."""
        type_settings = self.notification_types.get(notification_type, {})
        channels = []
        
        if type_settings.get('email', True) and self.email_enabled:
            channels.append('email')
        if type_settings.get('sms', False) and self.sms_enabled:
            channels.append('sms')
        if type_settings.get('push', True) and self.push_enabled:
            channels.append('push')
        
        return channels


class NotificationDelivery(models.Model):
    """Delivery records for notifications through different channels."""
    
    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('sent', _('Sent')),
        ('delivered', _('Delivered')),
        ('failed', _('Failed')),
        ('bounced', _('Bounced')),
    ]
    
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='deliveries',
        verbose_name=_("Notification")
    )
    channel = models.ForeignKey(
        NotificationChannel,
        on_delete=models.CASCADE,
        verbose_name=_("Channel")
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_("Status")
    )
    external_id = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("External ID"),
        help_text=_("ID from external service (e.g., email provider)")
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Sent At"))
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Delivered At"))
    failure_reason = models.TextField(blank=True, verbose_name=_("Failure Reason"))
    response_data = models.JSONField(
        default=dict,
        verbose_name=_("Response Data"),
        help_text=_("Response from external service")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification Delivery")
        verbose_name_plural = _("Notification Deliveries")
        unique_together = ['notification', 'channel']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification.title} - {self.channel.name}"

    def mark_sent(self, external_id=None):
        """Mark delivery as sent."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        if external_id:
            self.external_id = external_id
        self.save()

    def mark_delivered(self):
        """Mark delivery as delivered."""
        self.status = 'delivered'
        self.delivered_at = timezone.now()
        self.save()

    def mark_failed(self, reason=""):
        """Mark delivery as failed."""
        self.status = 'failed'
        self.failure_reason = reason
        self.save()