from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Organization, OrganizationSettings


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    """Admin configuration for Organization model."""
    list_display = [
        'name', 'slug', 'email', 'phone', 
        'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug', 'email', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'slug', 'description')
        }),
        (_('Contact Information'), {
            'fields': ('email', 'phone', 'address', 'city', 'state', 'postal_code', 'country')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(OrganizationSettings)
class OrganizationSettingsAdmin(admin.ModelAdmin):
    """Admin configuration for OrganizationSettings model."""
    list_display = [
        'organization', 'work_order_prefix', 'created_at'
    ]
    list_filter = ['created_at']
    search_fields = ['organization__name']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization']
    
    fieldsets = (
        (_('Organization'), {
            'fields': ('organization',)
        }),
        (_('Work Order Settings'), {
            'fields': ('work_order_prefix', 'work_order_number_length')
        }),
        (_('Regional Settings'), {
            'fields': ('timezone', 'currency', 'date_format', 'time_format')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
