"""
Admin interface for work order management.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    WorkOrder, WorkOrderComment, WorkOrderChecklist, 
    WorkOrderChecklistItem, WorkOrderAttachment
)


class WorkOrderCommentInline(admin.TabularInline):
    model = WorkOrderComment
    extra = 0
    fields = ['author', 'comment', 'is_internal', 'created_at']
    readonly_fields = ['created_at']


class WorkOrderChecklistInline(admin.TabularInline):
    model = WorkOrderChecklist
    extra = 0
    fields = ['title', 'description', 'is_required']


class WorkOrderAttachmentInline(admin.TabularInline):
    model = WorkOrderAttachment
    extra = 0
    fields = ['name', 'file', 'file_type', 'description', 'uploaded_by', 'uploaded_at']
    readonly_fields = ['uploaded_at']


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = [
        'work_order_number', 'title', 'status', 'priority', 'building', 
        'asset', 'assigned_to', 'requested_date', 'due_date', 
        'is_overdue_display', 'is_sla_breach_display', 'total_cost'
    ]
    list_filter = [
        'status', 'priority', 'work_order_type', 'building', 'organization',
        'is_emergency', 'requires_approval', 'is_approved', 'created_at'
    ]
    search_fields = [
        'work_order_number', 'title', 'description', 'asset__tag_number',
        'assigned_to__first_name', 'assigned_to__last_name'
    ]
    readonly_fields = [
        'work_order_number', 'created_at', 'updated_at', 
        'is_overdue_display', 'is_sla_breach_display'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('work_order_number', 'title', 'description', 'work_order_type')
        }),
        ('Organization & Location', {
            'fields': ('organization', 'building', 'location', 'asset')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority', 'is_emergency')
        }),
        ('Assignment', {
            'fields': ('requested_by', 'assigned_to', 'created_by')
        }),
        ('Dates & SLA', {
            'fields': (
                'requested_date', 'scheduled_date', 'started_date', 
                'completed_date', 'due_date', 'sla_hours'
            )
        }),
        ('Approval', {
            'fields': ('requires_approval', 'is_approved', 'approved_by', 'approved_date')
        }),
        ('Costs', {
            'fields': (
                'estimated_labor_hours', 'actual_labor_hours', 'labor_cost_per_hour',
                'total_labor_cost', 'total_parts_cost', 'total_cost'
            )
        }),
        ('Resolution', {
            'fields': ('resolution_notes',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'is_overdue_display', 'is_sla_breach_display'),
            'classes': ('collapse',)
        }),
    )
    raw_id_fields = ['building', 'location', 'asset', 'assigned_to', 'requested_by', 'created_by', 'approved_by']
    inlines = [WorkOrderCommentInline, WorkOrderChecklistInline, WorkOrderAttachmentInline]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']

    def is_overdue_display(self, obj):
        if obj.is_overdue:
            return format_html('<span style="color: red; font-weight: bold;">OVERDUE</span>')
        return format_html('<span style="color: green;">On Time</span>')
    is_overdue_display.short_description = 'Overdue Status'

    def is_sla_breach_display(self, obj):
        if obj.is_sla_breach:
            return format_html('<span style="color: red; font-weight: bold;">SLA BREACH</span>')
        return format_html('<span style="color: green;">Within SLA</span>')
    is_sla_breach_display.short_description = 'SLA Status'


@admin.register(WorkOrderComment)
class WorkOrderCommentAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'author', 'is_internal', 'created_at']
    list_filter = ['is_internal', 'created_at', 'work_order__organization']
    search_fields = ['work_order__work_order_number', 'author__first_name', 'author__last_name', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['work_order', 'author']


@admin.register(WorkOrderChecklist)
class WorkOrderChecklistAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'title', 'is_required', 'created_at']
    list_filter = ['is_required', 'created_at', 'work_order__organization']
    search_fields = ['work_order__work_order_number', 'title']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['work_order']


@admin.register(WorkOrderChecklistItem)
class WorkOrderChecklistItemAdmin(admin.ModelAdmin):
    list_display = ['checklist', 'item_text', 'is_completed', 'completed_by', 'completed_at', 'order']
    list_filter = ['is_completed', 'created_at', 'checklist__work_order__organization']
    search_fields = ['checklist__title', 'item_text', 'completed_by__first_name', 'completed_by__last_name']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['checklist', 'completed_by']
    ordering = ['checklist', 'order']


@admin.register(WorkOrderAttachment)
class WorkOrderAttachmentAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'name', 'file_type', 'uploaded_by', 'uploaded_at']
    list_filter = ['file_type', 'uploaded_at', 'work_order__organization']
    search_fields = ['work_order__work_order_number', 'name', 'uploaded_by__first_name', 'uploaded_by__last_name']
    readonly_fields = ['uploaded_at']
    raw_id_fields = ['work_order', 'uploaded_by']