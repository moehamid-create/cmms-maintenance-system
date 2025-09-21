from rest_framework import permissions
from django.utils.translation import gettext_lazy as _


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object.
        return obj.user == request.user


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow admins to edit objects.
    """
    
    def has_permission(self, request, view):
        # Read permissions are allowed to any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # Write permissions are only allowed to admin users
        return request.user and request.user.is_authenticated and request.user.is_staff


class IsOrganizationMember(permissions.BasePermission):
    """
    Custom permission to only allow users from the same organization.
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow if user is admin
        if request.user.is_staff:
            return True
        
        # Check if user has profile and organization
        try:
            user_profile = request.user.userprofile
            if not user_profile.organization:
                return False
            
            # Check if object has organization field
            if hasattr(obj, 'organization'):
                return obj.organization == user_profile.organization
            
            # Check if object is user profile
            if hasattr(obj, 'user') and hasattr(obj.user, 'userprofile'):
                return obj.user.userprofile.organization == user_profile.organization
            
            return False
        except AttributeError:
            return False


class IsMaintenanceManagerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow maintenance managers to edit work orders.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Read permissions for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions for staff or maintenance managers
        if request.user.is_staff:
            return True
        
        try:
            user_profile = request.user.userprofile
            return user_profile.role in ['administrator', 'maintenance_manager']
        except AttributeError:
            return False


class IsTechnicianOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow technicians to edit assigned work orders.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions for staff
        if request.user.is_staff:
            return True
        
        # Write permissions for technicians assigned to the work order
        try:
            user_profile = request.user.userprofile
            if user_profile.role == 'technician':
                # Check if work order is assigned to this user
                if hasattr(obj, 'assigned_to'):
                    return obj.assigned_to == request.user
            return False
        except AttributeError:
            return False


class IsRequesterOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow requesters to edit their own work orders.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions for staff
        if request.user.is_staff:
            return True
        
        # Write permissions for the requester of the work order
        try:
            user_profile = request.user.userprofile
            if user_profile.role == 'requester':
                # Check if work order was created by this user
                if hasattr(obj, 'created_by'):
                    return obj.created_by == request.user
            return False
        except AttributeError:
            return False


class CanManageAssets(permissions.BasePermission):
    """
    Custom permission for asset management.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can do everything
        if request.user.is_staff:
            return True
        
        try:
            user_profile = request.user.userprofile
            return user_profile.role in [
                'administrator', 'maintenance_manager', 'technician'
            ]
        except AttributeError:
            return False


class CanManageWorkOrders(permissions.BasePermission):
    """
    Custom permission for work order management.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can do everything
        if request.user.is_staff:
            return True
        
        try:
            user_profile = request.user.userprofile
            return user_profile.role in [
                'administrator', 'maintenance_manager', 'technician', 'requester'
            ]
        except AttributeError:
            return False
