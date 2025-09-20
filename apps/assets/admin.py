"""
Admin interface for asset management.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import AssetCategory, Asset, AssetMeter, AssetAttachment


@admin.register(AssetCategory)
class AssetCategoryAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category_type', 'organization', 'parent', 'is_active', 'created_at'
    ]
    list_filter = ['category_type', 'organization', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category_type', 'description')
        }),
        ('Organization', {
            'fields': ('organization',)
        }),
        ('Hierarchy', {
            'fields': ('parent',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class AssetMeterInline(admin.TabularInline):
    model = AssetMeter
    extra = 0
    fields = ['name', 'meter_type', 'unit', 'current_reading', 'is_active']


class AssetAttachmentInline(admin.TabularInline):
    model = AssetAttachment
    extra = 0
    fields = ['name', 'file', 'file_type', 'description']


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = [
        'tag_number', 'name', 'category', 'building', 'location', 'status', 
        'priority', 'next_maintenance_date', 'is_overdue_maintenance_display', 'created_at'
    ]
    list_filter = [
        'status', 'priority', 'category', 'building', 'organization', 'created_at'
    ]
    search_fields = [
        'tag_number', 'name', 'serial_number', 'model', 'manufacturer'
    ]
    readonly_fields = [
        'created_at', 'updated_at', 'is_overdue_maintenance_display', 'is_under_warranty_display'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'tag_number', 'serial_number', 'model', 'manufacturer')
        }),
        ('Organization & Location', {
            'fields': ('organization', 'building', 'location', 'category')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority')
        }),
        ('Dates', {
            'fields': (
                'installation_date', 'warranty_expiry', 'last_maintenance_date', 
                'next_maintenance_date'
            )
        }),
        ('Financial', {
            'fields': ('purchase_cost', 'current_value')
        }),
        ('Additional Information', {
            'fields': ('description', 'specifications', 'image')
        }),
        ('QR Code', {
            'fields': ('qr_code',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': (
                'created_by', 'created_at', 'updated_at', 
                'is_overdue_maintenance_display', 'is_under_warranty_display'
            ),
            'classes': ('collapse',)
        }),
    )
    raw_id_fields = ['created_by', 'building', 'location']
    inlines = [AssetMeterInline, AssetAttachmentInline]

    def is_overdue_maintenance_display(self, obj):
        if obj.is_overdue_maintenance:
            return format_html('<span style="color: red; font-weight: bold;">OVERDUE</span>')
        return format_html('<span style="color: green;">On Schedule</span>')
    is_overdue_maintenance_display.short_description = 'Maintenance Status'

    def is_under_warranty_display(self, obj):
        if obj.is_under_warranty:
            return format_html('<span style="color: green;">Under Warranty</span>')
        return format_html('<span style="color: gray;">Warranty Expired</span>')
    is_under_warranty_display.short_description = 'Warranty Status'


@admin.register(AssetMeter)
class AssetMeterAdmin(admin.ModelAdmin):
    list_display = [
        'asset', 'name', 'meter_type', 'unit', 'current_reading', 
        'last_reading_date', 'is_active'
    ]
    list_filter = ['meter_type', 'is_active', 'asset__organization']
    search_fields = ['asset__tag_number', 'asset__name', 'name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AssetAttachment)
class AssetAttachmentAdmin(admin.ModelAdmin):
    list_display = [
        'asset', 'name', 'file_type', 'uploaded_by', 'uploaded_at'
    ]
    list_filter = ['file_type', 'uploaded_at', 'asset__organization']
    search_fields = ['asset__tag_number', 'asset__name', 'name']
    readonly_fields = ['uploaded_at']