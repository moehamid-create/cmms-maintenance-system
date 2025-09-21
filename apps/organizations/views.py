from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Organization, OrganizationSettings, OrganizationInvitation
from .serializers import (
    OrganizationSerializer, OrganizationListSerializer, OrganizationCreateSerializer,
    OrganizationSettingsSerializer, OrganizationInvitationSerializer
)
from apps.accounts.permissions import IsAdminOrReadOnly, IsOrganizationMember


@extend_schema_view(
    list=extend_schema(
        summary=_("List organizations"),
        description=_("Get a list of all organizations"),
        tags=["Organizations"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve organization"),
        description=_("Get details of a specific organization"),
        tags=["Organizations"]
    ),
    create=extend_schema(
        summary=_("Create organization"),
        description=_("Create a new organization"),
        tags=["Organizations"]
    ),
    update=extend_schema(
        summary=_("Update organization"),
        description=_("Update organization information"),
        tags=["Organizations"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update organization"),
        description=_("Partially update organization information"),
        tags=["Organizations"]
    ),
    destroy=extend_schema(
        summary=_("Delete organization"),
        description=_("Delete an organization"),
        tags=["Organizations"]
    ),
)
class OrganizationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing organizations.
    
    Provides CRUD operations for organizations with role-based permissions.
    """
    queryset = Organization.objects.all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'country', 'currency', 'language']
    search_fields = ['name', 'description', 'email', 'phone', 'city']
    ordering_fields = ['name', 'created_at', 'updated_at']
    ordering = ['name']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return OrganizationListSerializer
        elif self.action == 'create':
            return OrganizationCreateSerializer
        return OrganizationSerializer

    @extend_schema(
        summary=_("Get organization statistics"),
        description=_("Get detailed statistics for an organization"),
        tags=["Organizations"]
    )
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get organization statistics."""
        organization = self.get_object()
        
        stats = {
            'users': organization.user_profiles.count(),
            'buildings': organization.buildings.count(),
            'assets': organization.assets.count(),
            'work_orders': organization.work_orders.count(),
            'active_work_orders': organization.work_orders.filter(
                status__in=['new', 'approved', 'assigned', 'in_progress']
            ).count(),
            'completed_work_orders': organization.work_orders.filter(
                status='completed'
            ).count(),
        }
        
        return Response(stats)

    @extend_schema(
        summary=_("Get organization settings"),
        description=_("Get settings for an organization"),
        tags=["Organizations"]
    )
    @action(detail=True, methods=['get'])
    def settings(self, request, pk=None):
        """Get organization settings."""
        organization = self.get_object()
        try:
            settings = organization.settings
            serializer = OrganizationSettingsSerializer(settings)
            return Response(serializer.data)
        except OrganizationSettings.DoesNotExist:
            return Response(
                {'error': _('Organization settings not found')},
                status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary=_("Update organization settings"),
        description=_("Update settings for an organization"),
        tags=["Organizations"]
    )
    @action(detail=True, methods=['put', 'patch'])
    def update_settings(self, request, pk=None):
        """Update organization settings."""
        organization = self.get_object()
        try:
            settings = organization.settings
            serializer = OrganizationSettingsSerializer(
                settings,
                data=request.data,
                partial=request.method == 'PATCH'
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except OrganizationSettings.DoesNotExist:
            return Response(
                {'error': _('Organization settings not found')},
                status=status.HTTP_404_NOT_FOUND
            )


@extend_schema_view(
    list=extend_schema(
        summary=_("List organization invitations"),
        description=_("Get a list of organization invitations"),
        tags=["Organizations"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve organization invitation"),
        description=_("Get details of a specific organization invitation"),
        tags=["Organizations"]
    ),
    create=extend_schema(
        summary=_("Create organization invitation"),
        description=_("Create a new organization invitation"),
        tags=["Organizations"]
    ),
    update=extend_schema(
        summary=_("Update organization invitation"),
        description=_("Update organization invitation"),
        tags=["Organizations"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update organization invitation"),
        description=_("Partially update organization invitation"),
        tags=["Organizations"]
    ),
    destroy=extend_schema(
        summary=_("Delete organization invitation"),
        description=_("Delete an organization invitation"),
        tags=["Organizations"]
    ),
)
class OrganizationInvitationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing organization invitations.
    
    Provides CRUD operations for organization invitations.
    """
    queryset = OrganizationInvitation.objects.all().select_related(
        'organization', 'invited_by', 'accepted_by'
    )
    serializer_class = OrganizationInvitationSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['organization', 'status', 'role']
    search_fields = ['email', 'organization__name']
    ordering_fields = ['email', 'created_at', 'expires_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see invitations for their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Accept invitation"),
        description=_("Accept an organization invitation"),
        tags=["Organizations"]
    )
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Accept an organization invitation."""
        invitation = self.get_object()
        
        if invitation.status != 'pending':
            return Response(
                {'error': _('Invitation is not pending')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if invitation.is_expired():
            return Response(
                {'error': _('Invitation has expired')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update invitation status
        invitation.status = 'accepted'
        invitation.accepted_by = request.user
        invitation.save()
        
        # Create user profile for the organization
        from apps.accounts.models import UserProfile
        UserProfile.objects.create(
            user=request.user,
            organization=invitation.organization,
            role=invitation.role
        )
        
        return Response({'message': _('Invitation accepted successfully')})

    @extend_schema(
        summary=_("Reject invitation"),
        description=_("Reject an organization invitation"),
        tags=["Organizations"]
    )
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject an organization invitation."""
        invitation = self.get_object()
        
        if invitation.status != 'pending':
            return Response(
                {'error': _('Invitation is not pending')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        invitation.status = 'rejected'
        invitation.save()
        
        return Response({'message': _('Invitation rejected successfully')})
