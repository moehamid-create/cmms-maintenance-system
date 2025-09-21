from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import PMTemplate, PMSchedule, PMTask, PMChecklist, PMExecution


class PMChecklistInline(admin.TabularInline):
    """Inline admin for PM checklist items."""
    model = PMChecklist
    extra = 0
    fields = ['item', 'order', 'is_required']


class PMTaskInline(admin.TabularInline):
    """Inline admin for PM tasks."""
    model = PMTask
    extra = 0
    fields = ['name', 'order', 'estimated_duration', 'is_required']
    inlines = [PMChecklistInline]


@admin.register(PMTemplate)
class PMTemplateAdmin(admin.ModelAdmin):
    """Admin configuration for PMTemplate model."""
    list_display = [
        'name', 'organization', 'category', 'frequency', 'frequency_value',
        'trigger_type', 'estimated_duration', 'is_active', 'created_at'
    ]
    list_filter = [
        'organization', 'category', 'frequency', 'trigger_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization', 'category', 'created_by']
    inlines = [PMTaskInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'description', 'organization', 'category')
        }),
        (_('Schedule Settings'), {
            'fields': ('frequency', 'frequency_value', 'trigger_type', 'estimated_duration', 'tolerance_days')
        }),
        (_('Automation'), {
            'fields': ('auto_generate',)
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Metadata'), {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PMSchedule)
class PMScheduleAdmin(admin.ModelAdmin):
    """Admin configuration for PMSchedule model."""
    list_display = [
        'template', 'asset', 'status', 'next_due_at', 'last_run_at',
        'is_overdue_display', 'created_at'
    ]
    list_filter = [
        'template__organization', 'template', 'status', 'next_due_at', 'created_at'
    ]
    search_fields = ['template__name', 'asset__name', 'asset__tag_number']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['template', 'asset', 'last_work_order', 'created_by']
    
    fieldsets = (
        (_('Schedule Information'), {
            'fields': ('template', 'asset', 'status')
        }),
        (_('Timing'), {
            'fields': ('next_due_at', 'last_run_at', 'last_work_order')
        }),
        (_('Metadata'), {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def is_overdue_display(self, obj):
        """Display overdue status with color coding."""
        if obj.is_overdue():
            return format_html(
                '<span style="color: red; font-weight: bold;">Overdue</span>'
            )
        elif obj.is_due():
            return format_html(
                '<span style="color: orange; font-weight: bold;">Due</span>'
            )
        else:
            return format_html(
                '<span style="color: green;">On Track</span>'
            )
    is_overdue_display.short_description = _('Status')


@admin.register(PMTask)
class PMTaskAdmin(admin.ModelAdmin):
    """Admin configuration for PMTask model."""
    list_display = [
        'name', 'template', 'order', 'estimated_duration', 'is_required', 'created_at'
    ]
    list_filter = ['template', 'is_required', 'created_at']
    search_fields = ['name', 'description', 'template__name']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['template']
    inlines = [PMChecklistInline]
    
    fieldsets = (
        (_('Task Information'), {
            'fields': ('template', 'name', 'description', 'order')
        }),
        (_('Settings'), {
            'fields': ('estimated_duration', 'is_required')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PMChecklist)
class PMChecklistAdmin(admin.ModelAdmin):
    """Admin configuration for PMChecklist model."""
    list_display = [
        'item', 'task', 'order', 'is_required', 'created_at'
    ]
    list_filter = ['task__template', 'is_required', 'created_at']
    search_fields = ['item', 'task__name', 'task__template__name']
    readonly_fields = ['created_at']
    raw_id_fields = ['task']
    
    fieldsets = (
        (_('Checklist Item'), {
            'fields': ('task', 'item', 'order', 'is_required')
        }),
        (_('Metadata'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(PMExecution)
class PMExecutionAdmin(admin.ModelAdmin):
    """Admin configuration for PMExecution model."""
    list_display = [
        'schedule', 'work_order', 'executed_by', 'executed_at',
        'completed_at', 'duration_display', 'created_at'
    ]
    list_filter = [
        'schedule__template__organization', 'executed_at', 'completed_at', 'created_at'
    ]
    search_fields = [
        'schedule__template__name', 'schedule__asset__name',
        'work_order__work_order_number', 'executed_by__email'
    ]
    readonly_fields = ['created_at']
    raw_id_fields = ['schedule', 'work_order', 'executed_by']
    
    fieldsets = (
        (_('Execution Information'), {
            'fields': ('schedule', 'work_order', 'executed_by')
        }),
        (_('Timing'), {
            'fields': ('executed_at', 'completed_at')
        }),
        (_('Details'), {
            'fields': ('notes',)
        }),
        (_('Metadata'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def duration_display(self, obj):
        """Display execution duration."""
        if obj.duration:
            return str(obj.duration)
        return '-'
    duration_display.short_description = _('Duration')