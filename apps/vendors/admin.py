"""
Admin configuration for vendors app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import (
    Vendor, VendorContact, Contract, ServiceLevelAgreement, VendorPerformance
)


class VendorContactInline(admin.TabularInline):
    """Inline admin for VendorContact."""
    model = VendorContact
    extra = 1
    fields = ['name', 'position', 'email', 'phone', 'is_primary']


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    """Admin configuration for Vendor model."""
    list_display = [
        'name', 'vendor_code', 'vendor_type', 'status', 'organization', 'rating', 'is_active', 'created_at'
    ]
    list_filter = [
        'vendor_type', 'status', 'organization', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'vendor_code', 'email', 'phone', 'city', 'country']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization']
    inlines = [VendorContactInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'vendor_code', 'vendor_type', 'status', 'organization')
        }),
        (_('Contact Information'), {
            'fields': ('contact_person', 'email', 'phone', 'website')
        }),
        (_('Address'), {
            'fields': ('address', 'city', 'state', 'postal_code', 'country')
        }),
        (_('Business Information'), {
            'fields': ('tax_id', 'payment_terms', 'credit_limit', 'rating')
        }),
        (_('Additional Information'), {
            'fields': ('notes',)
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VendorContact)
class VendorContactAdmin(admin.ModelAdmin):
    """Admin configuration for VendorContact model."""
    list_display = [
        'name', 'vendor', 'position', 'email', 'is_primary', 'created_at'
    ]
    list_filter = [
        'vendor', 'is_primary', 'created_at'
    ]
    search_fields = ['name', 'position', 'email', 'phone', 'mobile']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['vendor']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('vendor', 'name', 'position')
        }),
        (_('Contact Details'), {
            'fields': ('email', 'phone', 'mobile', 'is_primary')
        }),
        (_('Additional Information'), {
            'fields': ('notes',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class ServiceLevelAgreementInline(admin.TabularInline):
    """Inline admin for ServiceLevelAgreement."""
    model = ServiceLevelAgreement
    extra = 1
    fields = ['service_name', 'priority_level', 'response_time_hours', 'resolution_time_hours', 'is_active']


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    """Admin configuration for Contract model."""
    list_display = [
        'contract_number', 'title', 'vendor', 'contract_type', 'status', 'start_date', 'end_date', 'total_value', 'created_at'
    ]
    list_filter = [
        'vendor', 'contract_type', 'status', 'start_date', 'end_date', 'created_at'
    ]
    search_fields = ['contract_number', 'title', 'description']
    readonly_fields = ['contract_number', 'created_at', 'updated_at']
    raw_id_fields = ['vendor', 'created_by']
    inlines = [ServiceLevelAgreementInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('contract_number', 'vendor', 'contract_type', 'title', 'description')
        }),
        (_('Dates'), {
            'fields': ('start_date', 'end_date', 'status')
        }),
        (_('Financial Information'), {
            'fields': ('total_value', 'currency', 'payment_terms')
        }),
        (_('Terms and Conditions'), {
            'fields': ('renewal_terms', 'termination_clause')
        }),
        (_('Document'), {
            'fields': ('contract_file',)
        }),
        (_('Additional Information'), {
            'fields': ('created_by',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ServiceLevelAgreement)
class ServiceLevelAgreementAdmin(admin.ModelAdmin):
    """Admin configuration for ServiceLevelAgreement model."""
    list_display = [
        'service_name', 'contract', 'priority_level', 'response_time_hours', 'resolution_time_hours', 'is_active', 'created_at'
    ]
    list_filter = [
        'contract', 'priority_level', 'is_active', 'created_at'
    ]
    search_fields = ['service_name', 'description', 'contract__contract_number']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['contract']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('contract', 'service_name', 'description', 'priority_level')
        }),
        (_('Performance Metrics'), {
            'fields': ('response_time_hours', 'resolution_time_hours', 'availability_percentage')
        }),
        (_('Penalties and Measurement'), {
            'fields': ('penalty_per_incident', 'measurement_period')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VendorPerformance)
class VendorPerformanceAdmin(admin.ModelAdmin):
    """Admin configuration for VendorPerformance model."""
    list_display = [
        'vendor', 'contract', 'period_start', 'period_end', 'overall_rating', 'performance_score', 'created_at'
    ]
    list_filter = [
        'vendor', 'contract', 'period_start', 'period_end', 'created_at'
    ]
    search_fields = ['vendor__name', 'contract__contract_number', 'notes']
    readonly_fields = ['performance_score', 'created_at', 'updated_at']
    raw_id_fields = ['vendor', 'contract', 'evaluated_by']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('vendor', 'contract', 'period_start', 'period_end')
        }),
        (_('Performance Metrics'), {
            'fields': ('on_time_delivery_rate', 'quality_rating', 'response_time_avg', 'resolution_time_avg', 'availability_percentage')
        }),
        (_('Financial Metrics'), {
            'fields': ('total_orders', 'total_value', 'cost_savings')
        }),
        (_('Issues and Penalties'), {
            'fields': ('incidents_count', 'penalties_applied')
        }),
        (_('Overall Rating'), {
            'fields': ('overall_rating', 'performance_score')
        }),
        (_('Additional Information'), {
            'fields': ('notes', 'evaluated_by')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('vendor', 'contract', 'evaluated_by')