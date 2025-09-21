"""
Celery tasks for Notification operations.
"""
from celery import shared_task
from django.utils import timezone
from django.db import transaction
from datetime import timedelta
import logging

from .models import Notification, UserNotificationPreference
from .services import (
    NotificationService, NotificationDigestService, NotificationCleanupService
)

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_task(self, notification_id):
    """
    Send a notification asynchronously.
    
    This task processes individual notifications through their configured channels.
    """
    try:
        notification = Notification.objects.get(id=notification_id)
        
        success = NotificationService.send_notification(notification)
        
        if success:
            logger.info(f"Successfully sent notification {notification_id}")
            return {"status": "success", "notification_id": str(notification_id)}
        else:
            logger.warning(f"Failed to send notification {notification_id}")
            return {"status": "failed", "notification_id": str(notification_id)}
            
    except Notification.DoesNotExist:
        logger.error(f"Notification {notification_id} not found")
        return {"status": "error", "message": "Notification not found"}
    except Exception as e:
        logger.error(f"Error sending notification {notification_id}: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def send_bulk_notifications_task(self, notification_ids):
    """
    Send multiple notifications asynchronously.
    
    This task processes multiple notifications in batch.
    """
    try:
        notifications = Notification.objects.filter(id__in=notification_ids)
        
        results = []
        for notification in notifications:
            try:
                success = NotificationService.send_notification(notification)
                results.append({
                    "notification_id": str(notification.id),
                    "status": "success" if success else "failed"
                })
            except Exception as e:
                logger.error(f"Error sending notification {notification.id}: {str(e)}")
                results.append({
                    "notification_id": str(notification.id),
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "status": "completed",
            "results": results,
            "total": len(notification_ids),
            "successful": len([r for r in results if r["status"] == "success"])
        }
        
    except Exception as e:
        logger.error(f"Error in bulk notification task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def retry_failed_notifications_task(self):
    """
    Retry failed notifications.
    
    This task runs every 15 minutes to retry failed notifications.
    """
    try:
        logger.info("Starting retry of failed notifications")
        
        # Get failed notifications that can be retried
        from django.db import models
        failed_notifications = Notification.objects.filter(
            status='failed'
        ).exclude(retry_count__gte=models.F('max_retries'))
        
        retry_count = 0
        for notification in failed_notifications:
            try:
                notification.increment_retry()
                send_notification_task.delay(str(notification.id))
                retry_count += 1
            except Exception as e:
                logger.error(f"Error retrying notification {notification.id}: {str(e)}")
        
        result = {
            "status": "completed",
            "retried_count": retry_count,
            "total_failed": failed_notifications.count()
        }
        
        logger.info(f"Retry task completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in retry failed notifications task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def send_digest_notifications_task(self, frequency='daily'):
    """
    Send digest notifications to users.
    
    This task runs daily to send digest notifications to users who have them enabled.
    """
    try:
        logger.info(f"Starting digest notifications task for frequency: {frequency}")
        
        # Get users with digest enabled
        users_with_digest = UserNotificationPreference.objects.filter(
            digest_enabled=True,
            digest_frequency=frequency
        ).select_related('user')
        
        sent_count = 0
        for preferences in users_with_digest:
            try:
                if NotificationDigestService.create_digest_notification(
                    preferences.user, frequency
                ):
                    sent_count += 1
            except Exception as e:
                logger.error(f"Error creating digest for user {preferences.user.email}: {str(e)}")
        
        result = {
            "status": "completed",
            "frequency": frequency,
            "users_processed": users_with_digest.count(),
            "digests_sent": sent_count
        }
        
        logger.info(f"Digest task completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in digest notifications task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def cleanup_old_notifications_task(self, days_to_keep=90):
    """
    Clean up old notifications.
    
    This task runs weekly to clean up old notification data.
    """
    try:
        logger.info(f"Starting cleanup of notifications older than {days_to_keep} days")
        
        deleted_count = NotificationCleanupService.cleanup_old_notifications(days_to_keep)
        
        result = {
            "status": "completed",
            "deleted_count": deleted_count,
            "days_to_keep": days_to_keep
        }
        
        logger.info(f"Cleanup task completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in cleanup notifications task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))