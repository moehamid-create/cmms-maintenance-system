"""
Services for Preventive Maintenance operations.
"""
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta
from typing import List, Optional, Dict, Any

from .models import PMTemplate, PMSchedule, PMTask, PMChecklist, PMExecution
from apps.workorders.models import WorkOrder, WorkOrderChecklist, WorkOrderChecklistItem
from apps.assets.models import Asset


class PMTemplateService:
    """Service for managing PM templates."""
    
    @staticmethod
    def create_template(
        name: str,
        organization,
        category,
        frequency: str = 'monthly',
        frequency_value: int = 1,
        trigger_type: str = 'time_based',
        estimated_duration: timedelta = None,
        tolerance_days: int = 7,
        auto_generate: bool = True,
        created_by=None,
        **kwargs
    ) -> PMTemplate:
        """Create a new PM template."""
        if estimated_duration is None:
            estimated_duration = timedelta(hours=2)
        
        template = PMTemplate.objects.create(
            name=name,
            organization=organization,
            category=category,
            frequency=frequency,
            frequency_value=frequency_value,
            trigger_type=trigger_type,
            estimated_duration=estimated_duration,
            tolerance_days=tolerance_days,
            auto_generate=auto_generate,
            created_by=created_by,
            **kwargs
        )
        
        return template
    
    @staticmethod
    def add_task_to_template(
        template: PMTemplate,
        name: str,
        description: str = '',
        order: int = 0,
        estimated_duration: timedelta = None,
        is_required: bool = True
    ) -> PMTask:
        """Add a task to a PM template."""
        if estimated_duration is None:
            estimated_duration = timedelta(minutes=30)
        
        # Auto-increment order if not provided
        if order == 0:
            order = template.tasks.count() + 1
        
        task = PMTask.objects.create(
            template=template,
            name=name,
            description=description,
            order=order,
            estimated_duration=estimated_duration,
            is_required=is_required
        )
        
        return task
    
    @staticmethod
    def add_checklist_item_to_task(
        task: PMTask,
        item: str,
        order: int = 0,
        is_required: bool = True
    ) -> PMChecklist:
        """Add a checklist item to a PM task."""
        # Auto-increment order if not provided
        if order == 0:
            order = task.checklist_items.count() + 1
        
        checklist_item = PMChecklist.objects.create(
            task=task,
            item=item,
            order=order,
            is_required=is_required
        )
        
        return checklist_item


class PMScheduleService:
    """Service for managing PM schedules."""
    
    @staticmethod
    def create_schedule(
        template: PMTemplate,
        asset: Asset,
        next_due_at: timezone.datetime = None,
        created_by=None
    ) -> PMSchedule:
        """Create a new PM schedule for an asset."""
        if next_due_at is None:
            next_due_at = template.get_next_due_date()
        
        schedule = PMSchedule.objects.create(
            template=template,
            asset=asset,
            next_due_at=next_due_at,
            created_by=created_by
        )
        
        return schedule
    
    @staticmethod
    def get_due_schedules(
        organization=None,
        asset=None,
        template=None,
        hours_ahead: int = 24
    ) -> List[PMSchedule]:
        """Get schedules that are due for maintenance."""
        now = timezone.now()
        due_time = now + timedelta(hours=hours_ahead)
        
        queryset = PMSchedule.objects.filter(
            status='active',
            next_due_at__lte=due_time
        ).select_related('template', 'asset', 'template__organization')
        
        if organization:
            queryset = queryset.filter(template__organization=organization)
        
        if asset:
            queryset = queryset.filter(asset=asset)
        
        if template:
            queryset = queryset.filter(template=template)
        
        return list(queryset)
    
    @staticmethod
    def get_overdue_schedules(
        organization=None,
        asset=None,
        template=None
    ) -> List[PMSchedule]:
        """Get schedules that are overdue."""
        now = timezone.now()
        
        queryset = PMSchedule.objects.filter(
            status='active',
            next_due_at__lt=now
        ).select_related('template', 'asset', 'template__organization')
        
        if organization:
            queryset = queryset.filter(template__organization=organization)
        
        if asset:
            queryset = queryset.filter(asset=asset)
        
        if template:
            queryset = queryset.filter(template=template)
        
        return list(queryset)
    
    @staticmethod
    def mark_completed(
        schedule: PMSchedule,
        work_order: WorkOrder = None,
        executed_by=None,
        notes: str = ''
    ) -> PMExecution:
        """Mark a PM schedule as completed."""
        with transaction.atomic():
            # Create execution record
            execution = PMExecution.objects.create(
                schedule=schedule,
                work_order=work_order,
                executed_by=executed_by,
                notes=notes
            )
            
            # Update schedule
            schedule.mark_completed(work_order)
            
            return execution
    
    @staticmethod
    def reschedule(
        schedule: PMSchedule,
        new_due_date: timezone.datetime,
        reason: str = ''
    ) -> PMSchedule:
        """Reschedule a PM to a new date."""
        schedule.next_due_at = new_due_date
        schedule.save()
        
        return schedule
    
    @staticmethod
    def pause_schedule(schedule: PMSchedule, reason: str = '') -> PMSchedule:
        """Pause a PM schedule."""
        schedule.status = 'paused'
        schedule.save()
        
        return schedule
    
    @staticmethod
    def resume_schedule(schedule: PMSchedule) -> PMSchedule:
        """Resume a paused PM schedule."""
        schedule.status = 'active'
        schedule.save()
        
        return schedule


class PMWorkOrderService:
    """Service for generating work orders from PM schedules."""
    
    @staticmethod
    def generate_work_order(
        schedule: PMSchedule,
        assigned_to=None,
        priority: str = 'medium',
        created_by=None
    ) -> WorkOrder:
        """Generate a work order from a PM schedule."""
        template = schedule.template
        asset = schedule.asset
        
        # Generate work order number
        work_order_number = WorkOrder.generate_work_order_number()
        
        # Create work order
        work_order = WorkOrder.objects.create(
            work_order_number=work_order_number,
            title=f"PM: {template.name} - {asset.name}",
            description=template.description,
            asset=asset,
            location=asset.location,
            priority=priority,
            work_order_type='preventive',
            status='new',
            assigned_to=assigned_to,
            created_by=created_by,
            estimated_duration=template.estimated_duration,
            due_date=schedule.next_due_at
        )
        
        # Create checklist from PM template tasks
        PMWorkOrderService._create_checklist_from_template(work_order, template)
        
        return work_order
    
    @staticmethod
    def _create_checklist_from_template(work_order: WorkOrder, template: PMTemplate):
        """Create work order checklist from PM template tasks."""
        for task in template.tasks.all():
            # Create work order checklist
            wo_checklist = WorkOrderChecklist.objects.create(
                work_order=work_order,
                name=task.name,
                description=task.description,
                is_required=task.is_required
            )
            
            # Create checklist items
            for checklist_item in task.checklist_items.all():
                WorkOrderChecklistItem.objects.create(
                    checklist=wo_checklist,
                    item=checklist_item.item,
                    order=checklist_item.order,
                    is_required=checklist_item.is_required
                )
    
    @staticmethod
    def generate_work_orders_for_due_schedules(
        organization=None,
        assigned_to=None,
        priority: str = 'medium',
        created_by=None
    ) -> List[WorkOrder]:
        """Generate work orders for all due PM schedules."""
        due_schedules = PMScheduleService.get_due_schedules(organization=organization)
        work_orders = []
        
        for schedule in due_schedules:
            if schedule.template.auto_generate:
                work_order = PMWorkOrderService.generate_work_order(
                    schedule=schedule,
                    assigned_to=assigned_to,
                    priority=priority,
                    created_by=created_by
                )
                work_orders.append(work_order)
        
        return work_orders


class PMAnalyticsService:
    """Service for PM analytics and reporting."""
    
    @staticmethod
    def get_pm_compliance_rate(
        organization=None,
        template=None,
        start_date: timezone.datetime = None,
        end_date: timezone.datetime = None
    ) -> Dict[str, Any]:
        """Calculate PM compliance rate."""
        if start_date is None:
            start_date = timezone.now() - timedelta(days=30)
        if end_date is None:
            end_date = timezone.now()
        
        queryset = PMSchedule.objects.filter(
            next_due_at__range=[start_date, end_date]
        )
        
        if organization:
            queryset = queryset.filter(template__organization=organization)
        
        if template:
            queryset = queryset.filter(template=template)
        
        total_schedules = queryset.count()
        completed_schedules = queryset.filter(
            last_run_at__isnull=False,
            last_run_at__range=[start_date, end_date]
        ).count()
        
        compliance_rate = (completed_schedules / total_schedules * 100) if total_schedules > 0 else 0
        
        return {
            'total_schedules': total_schedules,
            'completed_schedules': completed_schedules,
            'compliance_rate': round(compliance_rate, 2),
            'period': {
                'start_date': start_date,
                'end_date': end_date
            }
        }
    
    @staticmethod
    def get_overdue_analysis(organization=None) -> Dict[str, Any]:
        """Analyze overdue PM schedules."""
        overdue_schedules = PMScheduleService.get_overdue_schedules(organization=organization)
        
        analysis = {
            'total_overdue': len(overdue_schedules),
            'by_template': {},
            'by_asset_category': {},
            'by_days_overdue': {
                '1-7_days': 0,
                '8-30_days': 0,
                '31-90_days': 0,
                '90+_days': 0
            }
        }
        
        now = timezone.now()
        
        for schedule in overdue_schedules:
            # By template
            template_name = schedule.template.name
            analysis['by_template'][template_name] = analysis['by_template'].get(template_name, 0) + 1
            
            # By asset category
            category_name = schedule.asset.category.name
            analysis['by_asset_category'][category_name] = analysis['by_asset_category'].get(category_name, 0) + 1
            
            # By days overdue
            days_overdue = (now - schedule.next_due_at).days
            if days_overdue <= 7:
                analysis['by_days_overdue']['1-7_days'] += 1
            elif days_overdue <= 30:
                analysis['by_days_overdue']['8-30_days'] += 1
            elif days_overdue <= 90:
                analysis['by_days_overdue']['31-90_days'] += 1
            else:
                analysis['by_days_overdue']['90+_days'] += 1
        
        return analysis