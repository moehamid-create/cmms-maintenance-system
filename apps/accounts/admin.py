from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for custom User model."""
    list_display = [
        'email', 'first_name', 'last_name', 'is_verified', 
        'is_staff', 'is_active', 'created_at'
    ]
    list_filter = [
        'is_verified', 'is_staff', 'is_superuser', 'is_active', 'created_at'
    ]
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('email', 'password', 'first_name', 'last_name', 'avatar')
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified', 'groups', 'user_permissions')
        }),
        (_('Important Dates'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (_('Basic Information'), {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified'),
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin configuration for UserProfile model."""
    list_display = [
        'user', 'organization', 'role', 'employee_id', 
        'created_at'
    ]
    list_filter = [
        'organization', 'role', 'created_at'
    ]
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name', 
        'employee_id', 'department'
    ]
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['user', 'organization']
    
    fieldsets = (
        (_('User Information'), {
            'fields': ('user', 'organization', 'role')
        }),
        (_('Contact Details'), {
            'fields': ('employee_id', 'department', 'job_title', 'hire_date')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_active(self, obj):
        """Display if the user is active."""
        return obj.user.is_active
    is_active.boolean = True
    is_active.short_description = _('Active')
