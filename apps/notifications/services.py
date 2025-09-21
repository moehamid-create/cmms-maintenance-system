"""
Services for Notification operations.
"""
from django.db import transaction
from django.utils import timezone
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from typing import List, Dict, Any, Optional
import logging
import json

from .models import (
    Notification, NotificationTemplate, NotificationTemplateContent,
    NotificationChannel, UserNotificationPreference, NotificationDelivery
)

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for managing notifications."""
    
    @staticmethod
    def create_notification(
        user,
        notification_type: str,
        title: str,
        message: str,
        severity: str = 'info',
        data: Dict[str, Any] = None,
        template=None,
        channels: List[str] = None
    ) -> Notification:
        """Create a new notification."""
        if data is None:
            data = {}
        
        notification = Notification.objects.create(
            user=user,
            template=template,
            notification_type=notification_type,
            severity=severity,
            title=title,
            message=message,
            data=data
        )
        
        # Add channels if specified
        if channels:
            channel_objects = NotificationChannel.objects.filter(
                channel_type__in=channels,
                is_active=True
            )
            notification.channels.set(channel_objects)
        
        return notification
    
    @staticmethod
    def send_notification(notification: Notification) -> bool:
        """Send a notification through all configured channels."""
        try:
            # Get user preferences
            try:
                preferences = notification.user.notification_preferences
            except UserNotificationPreference.DoesNotExist:
                preferences = UserNotificationPreference.objects.create(
                    user=notification.user
                )
            
            # Check if notification type is enabled
            if not preferences.is_notification_type_enabled(notification.notification_type):
                logger.info(f"Notification type {notification.notification_type} disabled for user {notification.user.email}")
                return False
            
            # Check quiet hours
            if NotificationService._is_quiet_hours(preferences):
                logger.info(f"Quiet hours active for user {notification.user.email}")
                return False
            
            # Get enabled channels
            enabled_channels = preferences.get_notification_channels(notification.notification_type)
            
            # Send through each channel
            success_count = 0
            for channel_type in enabled_channels:
                try:
                    if NotificationService._send_via_channel(notification, channel_type, preferences.language):
                        success_count += 1
                except Exception as e:
                    logger.error(f"Failed to send notification via {channel_type}: {str(e)}")
            
            # Update notification status
            if success_count > 0:
                notification.mark_sent()
                return True
            else:
                notification.mark_failed("All channels failed")
                return False
                
        except Exception as e:
            logger.error(f"Error sending notification: {str(e)}")
            notification.mark_failed(str(e))
            return False
    
    @staticmethod
    def _is_quiet_hours(preferences: UserNotificationPreference) -> bool:
        """Check if current time is within quiet hours."""
        if not preferences.quiet_hours_start or not preferences.quiet_hours_end:
            return False
        
        now = timezone.now().time()
        start = preferences.quiet_hours_start
        end = preferences.quiet_hours_end
        
        if start <= end:
            return start <= now <= end
        else:  # Quiet hours span midnight
            return now >= start or now <= end
    
    @staticmethod
    def _send_via_channel(notification: Notification, channel_type: str, language: str = 'en') -> bool:
        """Send notification via specific channel."""
        if channel_type == 'email':
            return NotificationService._send_email(notification, language)
        elif channel_type == 'sms':
            return NotificationService._send_sms(notification, language)
        elif channel_type == 'push':
            return NotificationService._send_push(notification, language)
        else:
            logger.warning(f"Unsupported channel type: {channel_type}")
            return False
    
    @staticmethod
    def _send_email(notification: Notification, language: str = 'en') -> bool:
        """Send email notification."""
        try:
            # Get template content if available
            subject = notification.title
            body_text = notification.message
            body_html = None
            
            if notification.template:
                try:
                    template_content = notification.template.contents.get(language=language)
                    subject = NotificationService._render_template(
                        template_content.subject, notification.data
                    )
                    body_text = NotificationService._render_template(
                        template_content.body_text, notification.data
                    )
                    if template_content.body_html:
                        body_html = NotificationService._render_template(
                            template_content.body_html, notification.data
                        )
                except NotificationTemplateContent.DoesNotExist:
                    pass
            
            # Create email
            if body_html:
                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=body_text,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[notification.user.email]
                )
                msg.attach_alternative(body_html, "text/html")
                msg.send()
            else:
                send_mail(
                    subject=subject,
                    message=body_text,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[notification.user.email],
                    fail_silently=False
                )
            
            # Create delivery record
            channel = NotificationChannel.objects.get(channel_type='email')
            delivery = NotificationDelivery.objects.create(
                notification=notification,
                channel=channel,
                status='sent'
            )
            delivery.mark_sent()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    @staticmethod
    def _send_sms(notification: Notification, language: str = 'en') -> bool:
        """Send SMS notification."""
        try:
            # Get SMS text
            sms_text = notification.message
            if notification.template:
                try:
                    template_content = notification.template.contents.get(language=language)
                    if template_content.sms_text:
                        sms_text = NotificationService._render_template(
                            template_content.sms_text, notification.data
                        )
                except NotificationTemplateContent.DoesNotExist:
                    pass
            
            # Truncate to 160 characters
            sms_text = sms_text[:160]
            
            # TODO: Implement actual SMS sending (Twilio, etc.)
            logger.info(f"SMS to {notification.user.email}: {sms_text}")
            
            # Create delivery record
            channel = NotificationChannel.objects.get(channel_type='sms')
            delivery = NotificationDelivery.objects.create(
                notification=notification,
                channel=channel,
                status='sent'
            )
            delivery.mark_sent()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SMS: {str(e)}")
            return False
    
    @staticmethod
    def _send_push(notification: Notification, language: str = 'en') -> bool:
        """Send push notification."""
        try:
            # TODO: Implement actual push notification (FCM, etc.)
            logger.info(f"Push notification to {notification.user.email}: {notification.title}")
            
            # Create delivery record
            channel = NotificationChannel.objects.get(channel_type='push')
            delivery = NotificationDelivery.objects.create(
                notification=notification,
                channel=channel,
                status='sent'
            )
            delivery.mark_sent()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send push notification: {str(e)}")
            return False
    
    @staticmethod
    def _render_template(template_string: str, data: Dict[str, Any]) -> str:
        """Render template string with data."""
        try:
            from django.template import Template, Context
            template = Template(template_string)
            context = Context(data)
            return template.render(context)
        except Exception as e:
            logger.error(f"Template rendering error: {str(e)}")
            return template_string


class NotificationTemplateService:
    """Service for managing notification templates."""
    
    @staticmethod
    def create_template(
        name: str,
        notification_type: str,
        severity: str = 'info',
        organization=None,
        is_active: bool = True
    ) -> NotificationTemplate:
        """Create a new notification template."""
        template = NotificationTemplate.objects.create(
            name=name,
            notification_type=notification_type,
            severity=severity,
            organization=organization,
            is_active=is_active
        )
        
        return template
    
    @staticmethod
    def add_content(
        template: NotificationTemplate,
        language: str,
        subject: str,
        body_text: str,
        body_html: str = '',
        sms_text: str = '',
        variables: List[str] = None
    ) -> NotificationTemplateContent:
        """Add content to a notification template."""
        if variables is None:
            variables = []
        
        content = NotificationTemplateContent.objects.create(
            template=template,
            language=language,
            subject=subject,
            body_text=body_text,
            body_html=body_html,
            sms_text=sms_text,
            variables=variables
        )
        
        return content
    
    @staticmethod
    def get_template_content(template: NotificationTemplate, language: str = 'en') -> Optional[NotificationTemplateContent]:
        """Get template content for specific language."""
        try:
            return template.contents.get(language=language)
        except NotificationTemplateContent.DoesNotExist:
            return None


class NotificationDigestService:
    """Service for notification digests."""
    
    @staticmethod
    def create_digest_notification(user, frequency: str = 'daily') -> bool:
        """Create digest notification for user."""
        try:
            # Get user preferences
            try:
                preferences = user.notification_preferences
            except UserNotificationPreference.DoesNotExist:
                return False
            
            if not preferences.digest_enabled:
                return False
            
            # Get notifications for digest period
            start_date = NotificationDigestService._get_digest_start_date(frequency)
            notifications = Notification.objects.filter(
                user=user,
                created_at__gte=start_date,
                status__in=['sent', 'delivered']
            ).exclude(notification_type='digest')
            
            if not notifications.exists():
                return False
            
            # Create digest notification
            digest_data = {
                'notifications': list(notifications.values('title', 'message', 'created_at', 'severity')),
                'count': notifications.count(),
                'frequency': frequency
            }
            
            NotificationService.create_notification(
                user=user,
                notification_type='digest',
                title=f"Daily Digest - {notifications.count()} notifications",
                message=f"You have {notifications.count()} new notifications",
                severity='info',
                data=digest_data
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error creating digest notification: {str(e)}")
            return False
    
    @staticmethod
    def _get_digest_start_date(frequency: str) -> timezone.datetime:
        """Get start date for digest period."""
        now = timezone.now()
        
        if frequency == 'daily':
            return now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif frequency == 'weekly':
            days_since_monday = now.weekday()
            return (now - timezone.timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
        elif frequency == 'monthly':
            return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            return now.replace(hour=0, minute=0, second=0, microsecond=0)


class NotificationCleanupService:
    """Service for cleaning up old notifications."""
    
    @staticmethod
    def cleanup_old_notifications(days_to_keep: int = 90) -> int:
        """Clean up old notifications."""
        try:
            cutoff_date = timezone.now() - timezone.timedelta(days=days_to_keep)
            
            # Delete old notifications
            old_notifications = Notification.objects.filter(
                created_at__lt=cutoff_date,
                status__in=['delivered', 'failed', 'cancelled']
            )
            
            count = old_notifications.count()
            old_notifications.delete()
            
            logger.info(f"Cleaned up {count} old notifications")
            return count
            
        except Exception as e:
            logger.error(f"Error cleaning up notifications: {str(e)}")
            return 0