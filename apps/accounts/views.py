from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import UserProfile
from .serializers import (
    UserSerializer, UserProfileSerializer, UserCreateSerializer, UserListSerializer
)
from .permissions import IsOwnerOrReadOnly, IsAdminOrReadOnly

User = get_user_model()


@extend_schema_view(
    list=extend_schema(
        summary=_("List users"),
        description=_("Get a list of all users in the system"),
        tags=["Authentication"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve user"),
        description=_("Get details of a specific user"),
        tags=["Authentication"]
    ),
    create=extend_schema(
        summary=_("Create user"),
        description=_("Create a new user account"),
        tags=["Authentication"]
    ),
    update=extend_schema(
        summary=_("Update user"),
        description=_("Update user information"),
        tags=["Authentication"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update user"),
        description=_("Partially update user information"),
        tags=["Authentication"]
    ),
    destroy=extend_schema(
        summary=_("Delete user"),
        description=_("Delete a user account"),
        tags=["Authentication"]
    ),
)
class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users.
    
    Provides CRUD operations for user accounts with role-based permissions.
    """
    queryset = User.objects.all().select_related('profile')
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'is_verified', 'is_staff']
    search_fields = ['email', 'first_name', 'last_name']
    ordering_fields = ['email', 'first_name', 'last_name', 'created_at', 'last_login']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return UserListSerializer
        elif self.action == 'create':
            return UserCreateSerializer
        return UserSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see users from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(
                        userprofile__organization=user_profile.organization
                    )
            except UserProfile.DoesNotExist:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Get current user"),
        description=_("Get details of the currently authenticated user"),
        tags=["Authentication"]
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user details."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Update current user"),
        description=_("Update details of the currently authenticated user"),
        tags=["Authentication"]
    )
    @action(detail=False, methods=['put', 'patch'], permission_classes=[IsAuthenticated])
    def update_me(self, request):
        """Update current user details."""
        serializer = UserSerializer(
            request.user, 
            data=request.data, 
            partial=request.method == 'PATCH'
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary=_("Change password"),
        description=_("Change user password"),
        tags=["Authentication"]
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        """Change user password."""
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not old_password or not new_password:
            return Response(
                {'error': _('Old password and new password are required')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not user.check_password(old_password):
            return Response(
                {'error': _('Old password is incorrect')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(new_password)
        user.save()
        
        return Response({'message': _('Password changed successfully')})


@extend_schema_view(
    list=extend_schema(
        summary=_("List user profiles"),
        description=_("Get a list of all user profiles"),
        tags=["Authentication"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve user profile"),
        description=_("Get details of a specific user profile"),
        tags=["Authentication"]
    ),
    create=extend_schema(
        summary=_("Create user profile"),
        description=_("Create a new user profile"),
        tags=["Authentication"]
    ),
    update=extend_schema(
        summary=_("Update user profile"),
        description=_("Update user profile information"),
        tags=["Authentication"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update user profile"),
        description=_("Partially update user profile information"),
        tags=["Authentication"]
    ),
    destroy=extend_schema(
        summary=_("Delete user profile"),
        description=_("Delete a user profile"),
        tags=["Authentication"]
    ),
)
class UserProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user profiles.
    
    Provides CRUD operations for user profiles with role-based permissions.
    """
    queryset = UserProfile.objects.all().select_related('user', 'organization')
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'organization']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'phone']
    ordering_fields = ['user__email', 'role', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see profiles from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except UserProfile.DoesNotExist:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Get current user profile"),
        description=_("Get details of the currently authenticated user's profile"),
        tags=["Authentication"]
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile."""
        try:
            profile = request.user.userprofile
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data)
        except UserProfile.DoesNotExist:
            return Response(
                {'error': _('User profile not found')},
                status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary=_("Update current user profile"),
        description=_("Update details of the currently authenticated user's profile"),
        tags=["Authentication"]
    )
    @action(detail=False, methods=['put', 'patch'], permission_classes=[IsAuthenticated])
    def update_me(self, request):
        """Update current user profile."""
        try:
            profile = request.user.userprofile
            serializer = UserProfileSerializer(
                profile,
                data=request.data,
                partial=request.method == 'PATCH'
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except UserProfile.DoesNotExist:
            return Response(
                {'error': _('User profile not found')},
                status=status.HTTP_404_NOT_FOUND
            )
