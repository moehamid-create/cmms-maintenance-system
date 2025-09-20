"""
Additional Work Order models for CMMS.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from .models import WorkOrder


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
