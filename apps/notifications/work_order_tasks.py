"""
Work order specific notification tasks.
"""
from celery import shared_task
from django.utils import timezone
import logging

from .models import Notification
from .services import NotificationService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_work_order_notifications_task(self, work_order_id, notification_type):
    """
    Send work order related notifications.
    
    This task sends notifications for work order events.
    """
    try:
        from apps.workorders.models import WorkOrder
        
        work_order = WorkOrder.objects.get(id=work_order_id)
        
        # Get users to notify based on work order
        users_to_notify = []
        
        # Add assigned technician
        if work_order.assigned_to:
            users_to_notify.append(work_order.assigned_to)
        
        # Add requester
        if work_order.created_by:
            users_to_notify.append(work_order.created_by)
        
        # Add maintenance managers
        try:
            from apps.accounts.models import UserProfile
            managers = UserProfile.objects.filter(
                organization=work_order.asset.organization,
                role__in=['administrator', 'maintenance_manager']
            ).select_related('user')
            users_to_notify.extend([manager.user for manager in managers])
        except:
            pass
        
        # Create notifications for each user
        notification_data = {
            'work_order_id': work_order.id,
            'work_order_number': work_order.work_order_number,
            'asset_name': work_order.asset.name if work_order.asset else '',
            'status': work_order.status,
            'priority': work_order.priority
        }
        
        for user in set(users_to_notify):  # Remove duplicates
            try:
                if notification_type == 'work_order_created':
                    title = f"New Work Order: {work_order.work_order_number}"
                    message = f"A new work order has been created for {work_order.asset.name if work_order.asset else 'Unknown Asset'}"
                elif notification_type == 'work_order_assigned':
                    title = f"Work Order Assigned: {work_order.work_order_number}"
                    message = f"You have been assigned to work order {work_order.work_order_number}"
                elif notification_type == 'work_order_status_changed':
                    title = f"Work Order Status Changed: {work_order.work_order_number}"
                    message = f"Work order {work_order.work_order_number} status changed to {work_order.get_status_display()}"
                elif notification_type == 'work_order_completed':
                    title = f"Work Order Completed: {work_order.work_order_number}"
                    message = f"Work order {work_order.work_order_number} has been completed"
                elif notification_type == 'work_order_overdue':
                    title = f"Work Order Overdue: {work_order.work_order_number}"
                    message = f"Work order {work_order.work_order_number} is overdue"
                else:
                    continue
                
                notification = NotificationService.create_notification(
                    user=user,
                    notification_type=notification_type,
                    title=title,
                    message=message,
                    severity='warning' if notification_type == 'work_order_overdue' else 'info',
                    data=notification_data
                )
                
                # Send notification asynchronously
                from .tasks import send_notification_task
                send_notification_task.delay(str(notification.id))
                
            except Exception as e:
                logger.error(f"Error creating notification for user {user.email}: {str(e)}")
        
        return {
            "status": "completed",
            "work_order_id": work_order_id,
            "notification_type": notification_type,
            "users_notified": len(set(users_to_notify))
        }
        
    except WorkOrder.DoesNotExist:
        logger.error(f"Work order {work_order_id} not found")
        return {"status": "error", "message": "Work order not found"}
    except Exception as e:
        logger.error(f"Error in work order notifications task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))
