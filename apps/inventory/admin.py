"""
Admin configuration for inventory app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import (
    Location, PartCategory, Part, PartLocation, PurchaseOrder, PurchaseOrderItem,
    StockAlert, Transaction
)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Admin configuration for Location model."""
    list_display = [
        'name', 'code', 'organization', 'building', 'floor', 'location_type', 'is_active', 'created_at'
    ]
    list_filter = [
        'organization', 'building', 'floor', 'location_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization', 'building', 'floor']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'code', 'organization', 'building', 'floor')
        }),
        (_('Location Details'), {
            'fields': ('location_type', 'description')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PartCategory)
class PartCategoryAdmin(admin.ModelAdmin):
    """Admin configuration for PartCategory model."""
    list_display = [
        'name', 'organization', 'parent', 'is_active', 'created_at'
    ]
    list_filter = [
        'organization', 'parent', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization', 'parent']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'organization', 'parent')
        }),
        (_('Description'), {
            'fields': ('description',)
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class PartLocationInline(admin.TabularInline):
    """Inline admin for PartLocation."""
    model = PartLocation
    extra = 1
    fields = ['location', 'quantity', 'bin_location', 'is_active']


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    """Admin configuration for Part model."""
    list_display = [
        'part_number', 'name', 'category', 'current_stock', 'cost_per_unit', 'is_active', 'created_at'
    ]
    list_filter = [
        'category', 'manufacturer', 'is_active', 'created_at'
    ]
    search_fields = ['part_number', 'name', 'description', 'manufacturer', 'model_number']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['category']
    inlines = [PartLocationInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('part_number', 'name', 'description', 'category')
        }),
        (_('Manufacturer Details'), {
            'fields': ('manufacturer', 'model_number', 'part_type', 'unit_type')
        }),
        (_('Stock Information'), {
            'fields': ('current_stock', 'min_stock_level', 'max_stock_level', 'reorder_point', 'reorder_quantity')
        }),
        (_('Cost Information'), {
            'fields': ('cost_per_unit', 'selling_price')
        }),
        (_('Supplier Information'), {
            'fields': ('supplier', 'supplier_part_number', 'lead_time_days')
        }),
        (_('Additional Details'), {
            'fields': ('shelf_life_days',)
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class PurchaseOrderItemInline(admin.TabularInline):
    """Inline admin for PurchaseOrderItem."""
    model = PurchaseOrderItem
    extra = 1
    fields = ['part', 'quantity_ordered', 'quantity_received', 'unit_cost', 'notes']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    """Admin configuration for PurchaseOrder model."""
    list_display = [
        'po_number', 'vendor', 'status', 'order_date', 'expected_delivery', 'created_at'
    ]
    list_filter = [
        'vendor', 'status', 'order_date', 'created_at'
    ]
    search_fields = ['po_number', 'vendor__name', 'notes']
    readonly_fields = ['po_number', 'created_at', 'updated_at']
    raw_id_fields = ['vendor', 'created_by']
    inlines = [PurchaseOrderItemInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('po_number', 'vendor', 'status')
        }),
        (_('Order Details'), {
            'fields': ('order_date', 'expected_delivery', 'actual_delivery')
        }),
        (_('Financial Information'), {
            'fields': ('currency',)
        }),
        (_('Additional Information'), {
            'fields': ('notes', 'created_by')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    """Admin configuration for PurchaseOrderItem model."""
    list_display = [
        'purchase_order', 'part', 'quantity_ordered', 'quantity_received', 'unit_cost'
    ]
    list_filter = [
        'purchase_order', 'part'
    ]
    search_fields = ['purchase_order__po_number', 'part__name', 'part__part_number', 'notes']
    readonly_fields = []
    raw_id_fields = ['purchase_order', 'part']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('purchase_order', 'part')
        }),
        (_('Quantities'), {
            'fields': ('quantity_ordered', 'quantity_received')
        }),
        (_('Cost Information'), {
            'fields': ('unit_cost',)
        }),
        (_('Additional Information'), {
            'fields': ('notes',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StockAlert)
class StockAlertAdmin(admin.ModelAdmin):
    """Admin configuration for StockAlert model."""
    list_display = [
        'part', 'alert_type', 'current_stock', 'is_resolved', 'created_at'
    ]
    list_filter = [
        'alert_type', 'is_resolved', 'created_at'
    ]
    search_fields = ['part__name', 'part__part_number', 'message']
    readonly_fields = ['created_at', 'resolved_at']
    raw_id_fields = ['part', 'resolved_by']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('part', 'alert_type', 'current_stock')
        }),
        (_('Alert Details'), {
            'fields': ('message',)
        }),
        (_('Resolution'), {
            'fields': ('is_resolved', 'resolved_at', 'resolved_by')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin configuration for Transaction model."""
    list_display = [
        'transaction_type', 'part', 'quantity', 'unit_cost', 'work_order', 'created_at'
    ]
    list_filter = [
        'transaction_type', 'part', 'work_order', 'created_at'
    ]
    search_fields = ['part__name', 'part__part_number', 'reference_number', 'notes']
    readonly_fields = ['created_at']
    raw_id_fields = ['part', 'work_order', 'created_by']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('transaction_type', 'part', 'quantity', 'unit_cost')
        }),
        (_('Location and Reference'), {
            'fields': ('location', 'work_order', 'reference_number')
        }),
        (_('Additional Information'), {
            'fields': ('notes', 'created_by')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )