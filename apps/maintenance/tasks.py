"""
Celery tasks for Preventive Maintenance operations.
"""
from celery import shared_task
from django.utils import timezone
from django.db import transaction
from datetime import timedelta
import logging

from .models import PMSchedule, PMTemplate
from .services import PMScheduleService, PMWorkOrderService, PMAnalyticsService
from apps.workorders.models import WorkOrder
from apps.notifications.models import Notification
from apps.accounts.models import UserProfile

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def generate_pm_work_orders(self, organization_id=None):
    """
    Generate work orders for due PM schedules.
    
    This task runs every hour to check for due PM schedules
    and automatically generate work orders.
    """
    try:
        logger.info(f"Starting PM work order generation for organization: {organization_id}")
        
        # Get due schedules
        due_schedules = PMScheduleService.get_due_schedules(organization_id=organization_id)
        
        if not due_schedules:
            logger.info("No due PM schedules found")
            return {"status": "success", "message": "No due schedules found", "generated": 0}
        
        generated_count = 0
        errors = []
        
        for schedule in due_schedules:
            try:
                with transaction.atomic():
                    # Check if work order already exists for this schedule
                    if schedule.last_work_order and schedule.last_work_order.status in ['new', 'approved', 'assigned', 'in_progress']:
                        logger.info(f"Work order already exists for schedule {schedule.id}")
                        continue
                    
                    # Generate work order
                    work_order = PMWorkOrderService.generate_work_order(
                        schedule=schedule,
                        priority='medium',
                        created_by=None  # System generated
                    )
                    
                    generated_count += 1
                    logger.info(f"Generated work order {work_order.work_order_number} for schedule {schedule.id}")
                    
            except Exception as e:
                error_msg = f"Error generating work order for schedule {schedule.id}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        result = {
            "status": "success",
            "message": f"Generated {generated_count} work orders",
            "generated": generated_count,
            "errors": errors
        }
        
        logger.info(f"PM work order generation completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in generate_pm_work_orders task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def check_overdue_pm_schedules(self, organization_id=None):
    """
    Check for overdue PM schedules and send notifications.
    
    This task runs every 15 minutes to check for overdue schedules
    and send escalation notifications.
    """
    try:
        logger.info(f"Checking overdue PM schedules for organization: {organization_id}")
        
        # Get overdue schedules
        overdue_schedules = PMScheduleService.get_overdue_schedules(organization_id=organization_id)
        
        if not overdue_schedules:
            logger.info("No overdue PM schedules found")
            return {"status": "success", "message": "No overdue schedules found", "notifications": 0}
        
        notification_count = 0
        errors = []
        
        for schedule in overdue_schedules:
            try:
                # Calculate days overdue
                days_overdue = (timezone.now() - schedule.next_due_at).days
                
                # Send notification based on overdue severity
                if days_overdue == 1:
                    # First day overdue - notify assigned technician
                    if schedule.asset.assigned_to:
                        _send_pm_overdue_notification(
                            schedule=schedule,
                            user=schedule.asset.assigned_to,
                            severity='warning',
                            days_overdue=days_overdue
                        )
                        notification_count += 1
                
                elif days_overdue == 3:
                    # 3 days overdue - notify maintenance manager
                    _send_pm_overdue_notification_to_managers(
                        schedule=schedule,
                        severity='high',
                        days_overdue=days_overdue
                    )
                    notification_count += 1
                
                elif days_overdue == 7:
                    # 1 week overdue - escalate to administrators
                    _send_pm_overdue_notification_to_admins(
                        schedule=schedule,
                        severity='critical',
                        days_overdue=days_overdue
                    )
                    notification_count += 1
                
                elif days_overdue % 7 == 0:  # Weekly reminders
                    _send_pm_overdue_notification_to_managers(
                        schedule=schedule,
                        severity='critical',
                        days_overdue=days_overdue
                    )
                    notification_count += 1
                
            except Exception as e:
                error_msg = f"Error processing overdue schedule {schedule.id}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        result = {
            "status": "success",
            "message": f"Processed {len(overdue_schedules)} overdue schedules",
            "notifications": notification_count,
            "errors": errors
        }
        
        logger.info(f"Overdue PM check completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in check_overdue_pm_schedules task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@shared_task(bind=True, max_retries=3)
def generate_pm_reports(self, organization_id=None):
    """
    Generate PM compliance and analytics reports.
    
    This task runs daily to generate PM reports and send them
    to maintenance managers and administrators.
    """
    try:
        logger.info(f"Generating PM reports for organization: {organization_id}")
        
        # Get PM compliance data
        compliance_data = PMAnalyticsService.get_pm_compliance_rate(organization_id=organization_id)
        overdue_analysis = PMAnalyticsService.get_overdue_analysis(organization_id=organization_id)
        
        # Generate report data
        report_data = {
            'compliance_rate': compliance_data['compliance_rate'],
            'total_schedules': compliance_data['total_schedules'],
            'completed_schedules': compliance_data['completed_schedules'],
            'overdue_count': overdue_analysis['total_overdue'],
            'overdue_by_template': overdue_analysis['by_template'],
            'overdue_by_category': overdue_analysis['by_asset_category'],
            'generated_at': timezone.now().isoformat()
        }
        
        # Send reports to managers
        _send_pm_reports_to_managers(organization_id, report_data)
        
        result = {
            "status": "success",
            "message": "PM reports generated and sent",
            "compliance_rate": compliance_data['compliance_rate'],
            "overdue_count": overdue_analysis['total_overdue']
        }
        
        logger.info(f"PM report generation completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in generate_pm_reports task: {str(e)}")
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


def _send_pm_overdue_notification(schedule, user, severity, days_overdue):
    """Send PM overdue notification to a specific user."""
    try:
        Notification.objects.create(
            user=user,
            title=f"PM Overdue: {schedule.template.name}",
            message=f"Preventive maintenance for {schedule.asset.name} is {days_overdue} days overdue. Due date: {schedule.next_due_at.strftime('%Y-%m-%d')}",
            notification_type='pm_overdue',
            severity=severity,
            data={
                'schedule_id': schedule.id,
                'asset_id': schedule.asset.id,
                'template_id': schedule.template.id,
                'days_overdue': days_overdue
            }
        )
    except Exception as e:
        logger.error(f"Error sending PM overdue notification: {str(e)}")


def _send_pm_overdue_notification_to_managers(schedule, severity, days_overdue):
    """Send PM overdue notification to maintenance managers."""
    try:
        # Get maintenance managers in the same organization
        managers = UserProfile.objects.filter(
            organization=schedule.template.organization,
            role__in=['administrator', 'maintenance_manager']
        ).select_related('user')
        
        for manager in managers:
            Notification.objects.create(
                user=manager.user,
                title=f"PM Overdue Alert: {schedule.template.name}",
                message=f"Preventive maintenance for {schedule.asset.name} is {days_overdue} days overdue. Immediate attention required.",
                notification_type='pm_overdue_escalation',
                severity=severity,
                data={
                    'schedule_id': schedule.id,
                    'asset_id': schedule.asset.id,
                    'template_id': schedule.template.id,
                    'days_overdue': days_overdue
                }
            )
    except Exception as e:
        logger.error(f"Error sending PM overdue notification to managers: {str(e)}")


def _send_pm_overdue_notification_to_admins(schedule, severity, days_overdue):
    """Send PM overdue notification to administrators."""
    try:
        # Get administrators in the same organization
        admins = UserProfile.objects.filter(
            organization=schedule.template.organization,
            role='administrator'
        ).select_related('user')
        
        for admin in admins:
            Notification.objects.create(
                user=admin.user,
                title=f"PM Critical Overdue: {schedule.template.name}",
                message=f"Preventive maintenance for {schedule.asset.name} is {days_overdue} days overdue. Critical escalation required.",
                notification_type='pm_overdue_critical',
                severity=severity,
                data={
                    'schedule_id': schedule.id,
                    'asset_id': schedule.asset.id,
                    'template_id': schedule.template.id,
                    'days_overdue': days_overdue
                }
            )
    except Exception as e:
        logger.error(f"Error sending PM overdue notification to admins: {str(e)}")


def _send_pm_reports_to_managers(organization_id, report_data):
    """Send PM reports to maintenance managers."""
    try:
        # Get maintenance managers
        managers = UserProfile.objects.filter(
            organization_id=organization_id,
            role__in=['administrator', 'maintenance_manager']
        ).select_related('user')
        
        for manager in managers:
            Notification.objects.create(
                user=manager.user,
                title="Daily PM Report",
                message=f"PM Compliance Rate: {report_data['compliance_rate']}%, Overdue Schedules: {report_data['overdue_count']}",
                notification_type='pm_report',
                severity='info',
                data=report_data
            )
    except Exception as e:
        logger.error(f"Error sending PM reports to managers: {str(e)}")