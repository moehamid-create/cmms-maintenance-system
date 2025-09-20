from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Building, Floor, BuildingSystem, Location


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    """Admin configuration for Building model."""
    list_display = [
        'name', 'organization', 'address', 'building_type', 
        'floors_count', 'is_active', 'created_at'
    ]
    list_filter = [
        'organization', 'building_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'address', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['organization']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'organization', 'address', 'description')
        }),
        (_('Building Details'), {
            'fields': ('building_type', 'floors_count', 'total_area', 'year_built')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def floors_count(self, obj):
        """Display the number of floors for this building."""
        return obj.floors.count()
    floors_count.short_description = _('Floors Count')


@admin.register(Floor)
class FloorAdmin(admin.ModelAdmin):
    """Admin configuration for Floor model."""
    list_display = [
        'name', 'building', 'number', 'area', 
        'is_active', 'created_at'
    ]
    list_filter = [
        'building', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['building']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'building', 'number', 'description')
        }),
        (_('Floor Details'), {
            'fields': ('area',)
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(BuildingSystem)
class BuildingSystemAdmin(admin.ModelAdmin):
    """Admin configuration for BuildingSystem model."""
    list_display = [
        'name', 'building', 'system_type', 
        'is_active', 'created_at'
    ]
    list_filter = [
        'building', 'system_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'description', 'manufacturer', 'model']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['building']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'building', 'description')
        }),
        (_('System Details'), {
            'fields': ('system_type', 'manufacturer', 'model', 'serial_number')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Admin configuration for Location model."""
    list_display = [
        'name', 'building', 'floor', 'code', 
        'location_type', 'is_active', 'created_at'
    ]
    list_filter = [
        'building', 'floor', 'location_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['building', 'floor']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'building', 'floor', 'description')
        }),
        (_('Location Details'), {
            'fields': ('code', 'location_type', 'area', 'capacity')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
