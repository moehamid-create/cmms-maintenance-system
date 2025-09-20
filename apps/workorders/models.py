"""
Work Order management models for CMMS.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.organizations.models import Organization
    from apps.buildings.models import Building, Location
    from apps.assets.models import Asset
    from apps.accounts.models import User


class WorkOrder(models.Model):
    """
    Main work order model for CMMS.
    """
    class Status(models.TextChoices):
        NEW = "new", _("New")
        APPROVED = "approved", _("Approved")
        ASSIGNED = "assigned", _("Assigned")
        IN_PROGRESS = "in_progress", _("In Progress")
        ON_HOLD = "on_hold", _("On Hold")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    class Priority(models.TextChoices):
        LOW = "low", _("Low")
        MEDIUM = "medium", _("Medium")
        HIGH = "high", _("High")
        CRITICAL = "critical", _("Critical")

    class WorkOrderType(models.TextChoices):
        PREVENTIVE = "preventive", _("Preventive Maintenance")
        CORRECTIVE = "corrective", _("Corrective Maintenance")
        EMERGENCY = "emergency", _("Emergency Repair")
        INSPECTION = "inspection", _("Inspection")
        OTHER = "other", _("Other")

    # Basic Information
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="work_orders",
        verbose_name=_("organization")
    )
    work_order_number = models.CharField(
        _("work order number"),
        max_length=50,
        unique=True
    )
    title = models.CharField(
        _("title"),
        max_length=200
    )
    description = models.TextField(
        _("description")
    )
    work_order_type = models.CharField(
        _("work order type"),
        max_length=20,
        choices=WorkOrderType.choices,
        default=WorkOrderType.CORRECTIVE
    )
    
    # Location and Asset
    building = models.ForeignKey(
        "buildings.Building",
        on_delete=models.CASCADE,
        related_name="work_orders",
        verbose_name=_("building")
    )
    location = models.ForeignKey(
        "buildings.Location",
        on_delete=models.CASCADE,
        related_name="work_orders",
        verbose_name=_("location"),
        null=True,
        blank=True
    )
    asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.CASCADE,
        related_name="work_orders",
        verbose_name=_("asset"),
        null=True,
        blank=True
    )
    
    # Status and Priority
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )
    priority = models.CharField(
        _("priority"),
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    
    # Assignment
    assigned_to = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="assigned_work_orders",
        verbose_name=_("assigned to"),
        null=True,
        blank=True
    )
    requested_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="requested_work_orders",
        verbose_name=_("requested by")
    )
    
    # Dates and SLA
    requested_date = models.DateTimeField(
        _("requested date"),
        default=timezone.now
    )
    scheduled_date = models.DateTimeField(
        _("scheduled date"),
        null=True,
        blank=True
    )
    started_date = models.DateTimeField(
        _("started date"),
        null=True,
        blank=True
    )
    completed_date = models.DateTimeField(
        _("completed date"),
        null=True,
        blank=True
    )
    due_date = models.DateTimeField(
        _("due date"),
        null=True,
        blank=True
    )
    sla_hours = models.PositiveIntegerField(
        _("SLA hours"),
        null=True,
        blank=True,
        help_text=_("Service Level Agreement in hours")
    )
    
    # Costs
    estimated_labor_hours = models.DecimalField(
        _("estimated labor hours"),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    actual_labor_hours = models.DecimalField(
        _("actual labor hours"),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    labor_cost_per_hour = models.DecimalField(
        _("labor cost per hour"),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    total_labor_cost = models.DecimalField(
        _("total labor cost"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    total_parts_cost = models.DecimalField(
        _("total parts cost"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    total_cost = models.DecimalField(
        _("total cost"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    # Additional Information
    resolution_notes = models.TextField(
        _("resolution notes"),
        blank=True
    )
    is_emergency = models.BooleanField(
        _("emergency"),
        default=False
    )
    requires_approval = models.BooleanField(
        _("requires approval"),
        default=False
    )
    is_approved = models.BooleanField(
        _("approved"),
        default=False
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="approved_work_orders",
        verbose_name=_("approved by"),
        null=True,
        blank=True
    )
    approved_date = models.DateTimeField(
        _("approved date"),
        null=True,
        blank=True
    )
    
    # Metadata
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="created_work_orders",
        verbose_name=_("created by")
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Work Order")
        verbose_name_plural = _("Work Orders")
        db_table = "workorders_workorder"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
            models.Index(fields=["building"]),
            models.Index(fields=["asset"]),
            models.Index(fields=["assigned_to"]),
            models.Index(fields=["due_date"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.work_order_number} - {self.title}"

    def save(self, *args, **kwargs):
        """Override save to calculate costs and set work order number."""
        if not self.work_order_number:
            self.work_order_number = self.generate_work_order_number()
        
        # Calculate total costs
        self.calculate_costs()
        
        super().save(*args, **kwargs)

    def generate_work_order_number(self) -> str:
        """Generate unique work order number."""
        from datetime import datetime
        import random
        prefix = getattr(self.organization.settings, 'work_order_prefix', 'WO') if hasattr(self.organization, 'settings') else 'WO'
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_suffix = random.randint(1000, 9999)
        return f"{prefix}-{timestamp}-{random_suffix}"

    def calculate_costs(self):
        """Calculate total costs."""
        if self.actual_labor_hours and self.labor_cost_per_hour:
            self.total_labor_cost = self.actual_labor_hours * self.labor_cost_per_hour
        
        if self.total_labor_cost and self.total_parts_cost:
            self.total_cost = self.total_labor_cost + self.total_parts_cost
        elif self.total_labor_cost:
            self.total_cost = self.total_labor_cost
        elif self.total_parts_cost:
            self.total_cost = self.total_parts_cost

    @property
    def is_overdue(self) -> bool:
        """Check if work order is overdue."""
        if not self.due_date:
            return False
        return timezone.now() > self.due_date

    @property
    def is_sla_breach(self) -> bool:
        """Check if SLA has been breached."""
        if not self.sla_hours or not self.requested_date:
            return False
        sla_deadline = self.requested_date + timezone.timedelta(hours=self.sla_hours)
        return timezone.now() > sla_deadline

    @property
    def status_display_class(self) -> str:
        """Get CSS class for status display."""
        status_classes = {
            self.Status.NEW: 'badge-secondary',
            self.Status.APPROVED: 'badge-info',
            self.Status.ASSIGNED: 'badge-warning',
            self.Status.IN_PROGRESS: 'badge-primary',
            self.Status.ON_HOLD: 'badge-warning',
            self.Status.COMPLETED: 'badge-success',
            self.Status.CANCELLED: 'badge-danger',
        }
        return status_classes.get(self.status, 'badge-secondary')

    @property
    def priority_display_class(self) -> str:
        """Get CSS class for priority display."""
        priority_classes = {
            self.Priority.LOW: 'badge-success',
            self.Priority.MEDIUM: 'badge-info',
            self.Priority.HIGH: 'badge-warning',
            self.Priority.CRITICAL: 'badge-danger',
        }
        return priority_classes.get(self.priority, 'badge-info')

    def get_absolute_url(self) -> str:
        """Return the absolute URL for this work order."""
        return f"/workorders/{self.id}/"


class WorkOrderComment(models.Model):
    """
    Comments on work orders.
    """
    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name=_("work order")
    )
    comment = models.TextField(
        _("comment")
    )
    author = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="work_order_comments",
        verbose_name=_("author")
    )
    is_internal = models.BooleanField(
        _("internal comment"),
        default=False,
        help_text=_("Internal comments are only visible to staff")
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Work Order Comment")
        verbose_name_plural = _("Work Order Comments")
        db_table = "workorders_workordercomment"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.work_order.work_order_number} - Comment by {self.author.get_full_name()}"


class WorkOrderChecklist(models.Model):
    """
    Checklist for work orders.
    """
    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.CASCADE,
        related_name="checklists",
        verbose_name=_("work order")
    )
    title = models.CharField(
        _("checklist title"),
        max_length=200
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    is_required = models.BooleanField(
        _("required"),
        default=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Work Order Checklist")
        verbose_name_plural = _("Work Order Checklists")
        db_table = "workorders_workorderchecklist"
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.work_order.work_order_number} - {self.title}"


class WorkOrderChecklistItem(models.Model):
    """
    Individual checklist items.
    """
    checklist = models.ForeignKey(
        WorkOrderChecklist,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("checklist")
    )
    item_text = models.CharField(
        _("item text"),
        max_length=500
    )
    is_completed = models.BooleanField(
        _("completed"),
        default=False
    )
    completed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="completed_checklist_items",
        verbose_name=_("completed by"),
        null=True,
        blank=True
    )
    completed_at = models.DateTimeField(
        _("completed at"),
        null=True,
        blank=True
    )
    notes = models.TextField(
        _("notes"),
        blank=True
    )
    order = models.PositiveIntegerField(
        _("order"),
        default=0
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Work Order Checklist Item")
        verbose_name_plural = _("Work Order Checklist Items")
        db_table = "workorders_workorderchecklistitem"
        ordering = ["order", "created_at"]

    def __str__(self) -> str:
        return f"{self.checklist.title} - {self.item_text}"

    def save(self, *args, **kwargs):
        """Override save to set completion details."""
        if self.is_completed and not self.completed_at:
            self.completed_at = timezone.now()
        elif not self.is_completed:
            self.completed_at = None
            self.completed_by = None
        super().save(*args, **kwargs)


class WorkOrderAttachment(models.Model):
    """
    Attachments for work orders.
    """
    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name=_("work order")
    )
    name = models.CharField(
        _("attachment name"),
        max_length=200
    )
    file = models.FileField(
        _("file"),
        upload_to="workorders/attachments/"
    )
    file_type = models.CharField(
        _("file type"),
        max_length=50,
        blank=True
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="uploaded_work_order_attachments",
        verbose_name=_("uploaded by")
    )
    uploaded_at = models.DateTimeField(_("uploaded at"), auto_now_add=True)

    class Meta:
        verbose_name = _("Work Order Attachment")
        verbose_name_plural = _("Work Order Attachments")
        db_table = "workorders_workorderattachment"
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return f"{self.work_order.work_order_number} - {self.name}"