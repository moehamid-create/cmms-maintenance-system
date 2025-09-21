"""
Views for inventory app.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, Count, Sum, Avg, F
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.accounts.permissions import IsAdminOrReadOnly, IsOrganizationMember
from .models import (
    Location, PartCategory, Part, PartLocation, PurchaseOrder, PurchaseOrderItem,
    StockAlert, Transaction
)
from .serializers import (
    LocationSerializer, PartCategorySerializer, PartSerializer, PartListSerializer,
    PartLocationSerializer, PurchaseOrderSerializer, PurchaseOrderListSerializer,
    PurchaseOrderItemSerializer, StockAlertSerializer, TransactionSerializer,
    TransactionListSerializer, InventoryStatsSerializer
)


@extend_schema_view(
    list=extend_schema(
        summary=_("List locations"),
        description=_("Get a list of all locations"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve location"),
        description=_("Get details of a specific location"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create location"),
        description=_("Create a new location"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update location"),
        description=_("Update location information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update location"),
        description=_("Partially update location information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete location"),
        description=_("Delete a location"),
        tags=["Inventory"]
    ),
)
class LocationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing locations.
    
    Provides CRUD operations for locations.
    """
    queryset = Location.objects.all().select_related('organization', 'building', 'floor')
    serializer_class = LocationSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['organization', 'building', 'floor', 'location_type', 'is_active']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see locations from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset


@extend_schema_view(
    list=extend_schema(
        summary=_("List part categories"),
        description=_("Get a list of all part categories"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve part category"),
        description=_("Get details of a specific part category"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create part category"),
        description=_("Create a new part category"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update part category"),
        description=_("Update part category information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update part category"),
        description=_("Partially update part category information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete part category"),
        description=_("Delete a part category"),
        tags=["Inventory"]
    ),
)
class PartCategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing part categories.
    
    Provides CRUD operations for part categories.
    """
    queryset = PartCategory.objects.all().select_related('organization', 'parent')
    serializer_class = PartCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['organization', 'parent', 'is_active']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'code', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see categories from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset