"""
Celery configuration for CMMS project.
"""
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cmms_project.settings.development')

app = Celery('cmms_project')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery configuration
app.conf.update(
    # Task routing
    task_routes={
        'apps.notifications.tasks.*': {'queue': 'notifications'},
        'apps.maintenance.tasks.*': {'queue': 'maintenance'},
        'apps.reports.tasks.*': {'queue': 'reports'},
        'apps.workorders.tasks.*': {'queue': 'workorders'},
    },
    
    # Task execution
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone=settings.TIME_ZONE,
    enable_utc=True,
    
    # Task result backend
    result_backend=settings.CELERY_RESULT_BACKEND,
    result_expires=3600,
    
    # Task execution settings
    task_always_eager=settings.CELERY_TASK_ALWAYS_EAGER,
    task_eager_propagates=settings.CELERY_TASK_EAGER_PROPAGATES,
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=True,
    
    # Task retry settings
    task_acks_late=True,
    worker_reject_on_worker_lost=True,
    
    # Beat schedule
    beat_schedule={
        'generate-preventive-maintenance': {
            'task': 'apps.maintenance.tasks.generate_preventive_maintenance',
            'schedule': 3600.0,  # Every hour
        },
        'check-overdue-work-orders': {
            'task': 'apps.workorders.tasks.check_overdue_work_orders',
            'schedule': 900.0,  # Every 15 minutes
        },
        'check-sla-breaches': {
            'task': 'apps.workorders.tasks.check_sla_breaches',
            'schedule': 300.0,  # Every 5 minutes
        },
        'check-low-stock': {
            'task': 'apps.inventory.tasks.check_low_stock',
            'schedule': 3600.0,  # Every hour
        },
        'check-vendor-certifications': {
            'task': 'apps.vendors.tasks.check_vendor_certifications',
            'schedule': 86400.0,  # Every day
        },
        'send-weekly-reports': {
            'task': 'apps.reports.tasks.send_weekly_reports',
            'schedule': 604800.0,  # Every week
        },
        'send-monthly-reports': {
            'task': 'apps.reports.tasks.send_monthly_reports',
            'schedule': 2592000.0,  # Every month
        },
        'cleanup-old-reports': {
            'task': 'apps.reports.tasks.cleanup_old_reports',
            'schedule': 86400.0,  # Every day
        },
        'send-notification-digests': {
            'task': 'apps.notifications.tasks.send_notification_digests',
            'schedule': 3600.0,  # Every hour
        },
    },
    
    # Error handling
    task_annotations={
        '*': {
            'rate_limit': '100/m',
            'time_limit': 300,
            'soft_time_limit': 240,
        },
        'apps.notifications.tasks.*': {
            'rate_limit': '50/m',
            'time_limit': 60,
            'soft_time_limit': 45,
        },
        'apps.reports.tasks.*': {
            'rate_limit': '10/m',
            'time_limit': 1800,
            'soft_time_limit': 1500,
        },
    },
    
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
    
    # Security
    worker_hijack_root_logger=False,
    worker_log_color=False,
)

# Celery signals
@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery."""
    print(f'Request: {self.request!r}')


# Error handling
@app.task(bind=True, autoretry_for=(Exception,), retry_kwargs={'max_retries': 3, 'countdown': 60})
def retry_task(self, *args, **kwargs):
    """Generic retry task with exponential backoff."""
    try:
        # Your task logic here
        pass
    except Exception as exc:
        # Log the error
        self.retry(countdown=60 * (2 ** self.request.retries))


# Health check task
@app.task
def health_check():
    """Health check task for monitoring."""
    return {
        'status': 'healthy',
        'worker': 'celery',
        'timestamp': '2024-01-01T00:00:00Z'
    }
