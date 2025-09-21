"""
Preventive Maintenance models for CMMS system.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta
import uuid


class PMTemplate(models.Model):
    """Template for preventive maintenance tasks."""
    
    FREQUENCY_CHOICES = [
        ('daily', _('Daily')),
        ('weekly', _('Weekly')),
        ('monthly', _('Monthly')),
        ('quarterly', _('Quarterly')),
        ('semi_annually', _('Semi-Annually')),
        ('annually', _('Annually')),
        ('custom', _('Custom')),
    ]
    
    TRIGGER_CHOICES = [
        ('time_based', _('Time Based')),
        ('meter_based', _('Meter Based')),
        ('condition_based', _('Condition Based')),
        ('hybrid', _('Hybrid (Time + Meter)')),
    ]
    
    name = models.CharField(
        max_length=200,
        verbose_name=_("Template Name"),
        help_text=_("Name of the preventive maintenance template")
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("Description"),
        help_text=_("Detailed description of the maintenance task")
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='pm_templates',
        verbose_name=_("Organization")
    )
    category = models.ForeignKey(
        'assets.AssetCategory',
        on_delete=models.CASCADE,
        related_name='pm_templates',
        verbose_name=_("Asset Category"),
        help_text=_("Category of assets this template applies to")
    )
    frequency = models.CharField(
        max_length=20,
        choices=FREQUENCY_CHOICES,
        default='monthly',
        verbose_name=_("Frequency")
    )
    frequency_value = models.PositiveIntegerField(
        default=1,
        verbose_name=_("Frequency Value"),
        help_text=_("Number of frequency units (e.g., 3 for every 3 months)")
    )
    trigger_type = models.CharField(
        max_length=20,
        choices=TRIGGER_CHOICES,
        default='time_based',
        verbose_name=_("Trigger Type")
    )
    estimated_duration = models.DurationField(
        verbose_name=_("Estimated Duration"),
        help_text=_("Expected time to complete this maintenance task")
    )
    tolerance_days = models.PositiveIntegerField(
        default=7,
        verbose_name=_("Tolerance Days"),
        help_text=_("Days before/after due date when task can be performed")
    )
    auto_generate = models.BooleanField(
        default=True,
        verbose_name=_("Auto Generate"),
        help_text=_("Automatically generate work orders from this template")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Is Active")
    )
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_pm_templates',
        verbose_name=_("Created By")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("PM Template")
        verbose_name_plural = _("PM Templates")
        ordering = ['name']
        indexes = [
            models.Index(fields=['organization', 'category']),
            models.Index(fields=['frequency', 'is_active']),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_frequency_display()})"

    def get_next_due_date(self, last_run=None):
        """Calculate next due date based on frequency."""
        if last_run is None:
            last_run = timezone.now()
        
        if self.frequency == 'daily':
            return last_run + timedelta(days=self.frequency_value)
        elif self.frequency == 'weekly':
            return last_run + timedelta(weeks=self.frequency_value)
        elif self.frequency == 'monthly':
            return last_run + timedelta(days=30 * self.frequency_value)
        elif self.frequency == 'quarterly':
            return last_run + timedelta(days=90 * self.frequency_value)
        elif self.frequency == 'semi_annually':
            return last_run + timedelta(days=180 * self.frequency_value)
        elif self.frequency == 'annually':
            return last_run + timedelta(days=365 * self.frequency_value)
        else:
            # Custom frequency - would need additional logic
            return last_run + timedelta(days=30)


class PMSchedule(models.Model):
    """Schedule for preventive maintenance on specific assets."""
    
    STATUS_CHOICES = [
        ('active', _('Active')),
        ('paused', _('Paused')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    template = models.ForeignKey(
        PMTemplate,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name=_("PM Template")
    )
    asset = models.ForeignKey(
        'assets.Asset',
        on_delete=models.CASCADE,
        related_name='pm_schedules',
        verbose_name=_("Asset")
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name=_("Status")
    )
    next_due_at = models.DateTimeField(
        verbose_name=_("Next Due Date"),
        help_text=_("When the next maintenance is due")
    )
    last_run_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Last Run Date"),
        help_text=_("When this maintenance was last performed")
    )
    last_work_order = models.ForeignKey(
        'workorders.WorkOrder',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pm_schedule',
        verbose_name=_("Last Work Order")
    )
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_pm_schedules',
        verbose_name=_("Created By")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("PM Schedule")
        verbose_name_plural = _("PM Schedules")
        ordering = ['next_due_at']
        unique_together = ['template', 'asset']
        indexes = [
            models.Index(fields=['asset', 'status']),
            models.Index(fields=['next_due_at', 'status']),
            models.Index(fields=['template', 'status']),
        ]

    def __str__(self):
        return f"{self.asset} - {self.template.name}"

    def is_overdue(self):
        """Check if this schedule is overdue."""
        if self.status != 'active':
            return False
        return timezone.now() > self.next_due_at

    def is_due(self):
        """Check if this schedule is due for maintenance."""
        if self.status != 'active':
            return False
        now = timezone.now()
        tolerance = timedelta(days=self.template.tolerance_days)
        return now >= (self.next_due_at - tolerance)

    def calculate_next_due(self):
        """Calculate the next due date based on template frequency."""
        last_run = self.last_run_at or self.created_at
        return self.template.get_next_due_date(last_run)

    def mark_completed(self, work_order=None):
        """Mark this schedule as completed and calculate next due date."""
        self.last_run_at = timezone.now()
        self.last_work_order = work_order
        self.next_due_at = self.calculate_next_due()
        self.save()


class PMTask(models.Model):
    """Individual tasks within a PM template."""
    
    template = models.ForeignKey(
        PMTemplate,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name=_("PM Template")
    )
    name = models.CharField(
        max_length=200,
        verbose_name=_("Task Name")
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Order"),
        help_text=_("Order of execution for this task")
    )
    estimated_duration = models.DurationField(
        null=True,
        blank=True,
        verbose_name=_("Estimated Duration"),
        help_text=_("Expected time to complete this specific task")
    )
    is_required = models.BooleanField(
        default=True,
        verbose_name=_("Is Required"),
        help_text=_("Whether this task is required for completion")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("PM Task")
        verbose_name_plural = _("PM Tasks")
        ordering = ['template', 'order', 'name']
        unique_together = ['template', 'order']

    def __str__(self):
        return f"{self.template.name} - {self.name}"


class PMChecklist(models.Model):
    """Checklist items for PM tasks."""
    
    task = models.ForeignKey(
        PMTask,
        on_delete=models.CASCADE,
        related_name='checklist_items',
        verbose_name=_("PM Task")
    )
    item = models.CharField(
        max_length=500,
        verbose_name=_("Checklist Item")
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Order")
    )
    is_required = models.BooleanField(
        default=True,
        verbose_name=_("Is Required")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("PM Checklist Item")
        verbose_name_plural = _("PM Checklist Items")
        ordering = ['task', 'order']

    def __str__(self):
        return f"{self.task.name} - {self.item[:50]}"


class PMExecution(models.Model):
    """Record of PM execution with results."""
    
    schedule = models.ForeignKey(
        PMSchedule,
        on_delete=models.CASCADE,
        related_name='executions',
        verbose_name=_("PM Schedule")
    )
    work_order = models.ForeignKey(
        'workorders.WorkOrder',
        on_delete=models.CASCADE,
        related_name='pm_execution',
        verbose_name=_("Work Order")
    )
    executed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='executed_pm',
        verbose_name=_("Executed By")
    )
    executed_at = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Executed At")
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Completed At")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Execution Notes")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("PM Execution")
        verbose_name_plural = _("PM Executions")
        ordering = ['-executed_at']

    def __str__(self):
        return f"{self.schedule} - {self.executed_at.strftime('%Y-%m-%d')}"

    @property
    def duration(self):
        """Calculate execution duration."""
        if self.completed_at and self.executed_at:
            return self.completed_at - self.executed_at
        return None