from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Location, EquipmentCategory, Equipment, MaintenanceType, WorkOrder,
    MaintenanceTask, SparePart, WorkOrderPart, MaintenanceSchedule,
    MaintenanceLog, Vendor
)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at']


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent_category', 'description', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['parent_category', 'created_at']
    ordering = ['name']


class MaintenanceTaskInline(admin.TabularInline):
    model = MaintenanceTask
    extra = 0
    fields = ['title', 'description', 'is_completed', 'completed_by', 'completed_at', 'order']


class WorkOrderPartInline(admin.TabularInline):
    model = WorkOrderPart
    extra = 0
    fields = ['spare_part', 'quantity_used', 'unit_cost', 'total_cost']


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = [
        'tag_number', 'name', 'category', 'location', 'status', 'priority',
        'next_maintenance_date', 'is_overdue_maintenance_display', 'created_at'
    ]
    list_filter = ['status', 'priority', 'category', 'location', 'created_at']
    search_fields = ['tag_number', 'name', 'serial_number', 'model', 'manufacturer']
    readonly_fields = ['created_at', 'updated_at', 'is_overdue_maintenance_display']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'tag_number', 'serial_number', 'model', 'manufacturer')
        }),
        ('Classification', {
            'fields': ('category', 'location')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority')
        }),
        ('Dates', {
            'fields': ('installation_date', 'warranty_expiry', 'last_maintenance_date', 'next_maintenance_date')
        }),
        ('Financial', {
            'fields': ('purchase_cost', 'current_value')
        }),
        ('Additional Information', {
            'fields': ('description', 'specifications', 'image')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at', 'is_overdue_maintenance_display'),
            'classes': ('collapse',)
        }),
    )
    raw_id_fields = ['created_by']

    def is_overdue_maintenance_display(self, obj):
        if obj.is_overdue_maintenance:
            return format_html('<span style="color: red; font-weight: bold;">OVERDUE</span>')
        return format_html('<span style="color: green;">On Schedule</span>')
    is_overdue_maintenance_display.short_description = 'Maintenance Status'


@admin.register(MaintenanceType)
class MaintenanceTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'frequency_days', 'estimated_duration_hours', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at']


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = [
        'work_order_number', 'title', 'equipment', 'status', 'priority',
        'assigned_to', 'scheduled_date', 'is_overdue_display', 'created_at'
    ]
    list_filter = ['status', 'priority', 'assigned_to', 'maintenance_type', 'created_at']
    search_fields = ['work_order_number', 'title', 'description', 'equipment__tag_number']
    readonly_fields = ['created_at', 'updated_at', 'is_overdue_display']
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'work_order_number')
        }),
        ('Equipment & Maintenance', {
            'fields': ('equipment', 'maintenance_type')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority')
        }),
        ('Assignment', {
            'fields': ('assigned_to', 'requested_by')
        }),
        ('Scheduling', {
            'fields': ('scheduled_date', 'started_date', 'completed_date', 'estimated_duration_hours', 'actual_duration_hours')
        }),
        ('Costs', {
            'fields': ('estimated_cost', 'actual_cost')
        }),
        ('Additional Information', {
            'fields': ('notes', 'resolution_notes')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'is_overdue_display'),
            'classes': ('collapse',)
        }),
    )
    raw_id_fields = ['equipment', 'assigned_to', 'requested_by']
    inlines = [MaintenanceTaskInline, WorkOrderPartInline]

    def is_overdue_display(self, obj):
        if obj.is_overdue:
            return format_html('<span style="color: red; font-weight: bold;">OVERDUE</span>')
        return format_html('<span style="color: green;">On Schedule</span>')
    is_overdue_display.short_description = 'Overdue Status'


@admin.register(MaintenanceTask)
class MaintenanceTaskAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'title', 'is_completed', 'completed_by', 'completed_at', 'order']
    list_filter = ['is_completed', 'completed_at', 'work_order__status']
    search_fields = ['title', 'description', 'work_order__work_order_number']
    raw_id_fields = ['work_order', 'completed_by']


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    list_display = [
        'part_number', 'name', 'category', 'current_stock', 'minimum_stock',
        'is_low_stock_display', 'unit_cost', 'created_at'
    ]
    list_filter = ['category', 'manufacturer', 'created_at']
    search_fields = ['part_number', 'name', 'description', 'manufacturer']
    filter_horizontal = ['compatible_equipment']
    readonly_fields = ['created_at', 'updated_at', 'is_low_stock_display']

    def is_low_stock_display(self, obj):
        if obj.is_low_stock:
            return format_html('<span style="color: red; font-weight: bold;">LOW STOCK</span>')
        return format_html('<span style="color: green;">In Stock</span>')
    is_low_stock_display.short_description = 'Stock Status'


@admin.register(WorkOrderPart)
class WorkOrderPartAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'spare_part', 'quantity_used', 'unit_cost', 'total_cost']
    list_filter = ['work_order__status', 'spare_part__category']
    search_fields = ['work_order__work_order_number', 'spare_part__name', 'spare_part__part_number']
    raw_id_fields = ['work_order', 'spare_part']


@admin.register(MaintenanceSchedule)
class MaintenanceScheduleAdmin(admin.ModelAdmin):
    list_display = ['equipment', 'maintenance_type', 'frequency_days', 'last_performed', 'next_due', 'is_active']
    list_filter = ['is_active', 'maintenance_type', 'equipment__category', 'equipment__location']
    search_fields = ['equipment__tag_number', 'equipment__name', 'maintenance_type__name']
    raw_id_fields = ['equipment', 'maintenance_type']


@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ['equipment', 'maintenance_type', 'performed_by', 'performed_at', 'duration_hours', 'cost']
    list_filter = ['performed_at', 'maintenance_type', 'equipment__category', 'equipment__location']
    search_fields = ['equipment__tag_number', 'equipment__name', 'performed_by__username', 'description']
    raw_id_fields = ['equipment', 'work_order', 'performed_by']
    date_hierarchy = 'performed_at'


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'contact_person', 'email', 'phone']
    readonly_fields = ['created_at']


# Customize admin site
admin.site.site_header = "CMMS Administration"
admin.site.site_title = "CMMS Admin"
admin.site.index_title = "Welcome to CMMS Administration"
