"""
Views for vendors app.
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
    Vendor, VendorContact, Contract, ServiceLevelAgreement, VendorPerformance
)
from .serializers import (
    VendorSerializer, VendorListSerializer, VendorContactSerializer,
    ContractSerializer, ContractListSerializer, ServiceLevelAgreementSerializer,
    VendorPerformanceSerializer, VendorPerformanceListSerializer,
    VendorStatsSerializer, ContractStatsSerializer
)


@extend_schema_view(
    list=extend_schema(
        summary=_("List vendors"),
        description=_("Get a list of all vendors"),
        tags=["Vendors"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve vendor"),
        description=_("Get details of a specific vendor"),
        tags=["Vendors"]
    ),
    create=extend_schema(
        summary=_("Create vendor"),
        description=_("Create a new vendor"),
        tags=["Vendors"]
    ),
    update=extend_schema(
        summary=_("Update vendor"),
        description=_("Update vendor information"),
        tags=["Vendors"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update vendor"),
        description=_("Partially update vendor information"),
        tags=["Vendors"]
    ),
    destroy=extend_schema(
        summary=_("Delete vendor"),
        description=_("Delete a vendor"),
        tags=["Vendors"]
    ),
)
class VendorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing vendors.
    
    Provides CRUD operations for vendors.
    """
    queryset = Vendor.objects.all().select_related('organization')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['vendor_type', 'status', 'organization', 'is_active']
    search_fields = ['name', 'vendor_code', 'email', 'phone', 'city', 'country']
    ordering_fields = ['name', 'vendor_code', 'rating', 'created_at']
    ordering = ['name']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return VendorListSerializer
        return VendorSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see vendors from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Add contact to vendor"),
        description=_("Add a contact to a vendor"),
        request=VendorContactSerializer,
        responses={201: VendorContactSerializer},
        tags=["Vendors"]
    )
    @action(detail=True, methods=['post'])
    def add_contact(self, request, pk=None):
        """Add a contact to a vendor."""
        vendor = self.get_object()
        serializer = VendorContactSerializer(data=request.data)
        
        if serializer.is_valid():
            contact = serializer.save(vendor=vendor)
            return Response(VendorContactSerializer(contact).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary=_("Get vendor statistics"),
        description=_("Get vendor statistics and analytics"),
        tags=["Vendors"]
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get vendor statistics."""
        queryset = self.get_queryset()
        
        # Basic counts
        total_vendors = queryset.count()
        active_vendors = queryset.filter(is_active=True).count()
        inactive_vendors = queryset.filter(is_active=False).count()
        
        # Contract counts
        total_contracts = Contract.objects.filter(vendor__in=queryset).count()
        active_contracts = Contract.objects.filter(
            vendor__in=queryset,
            status='active'
        ).count()
        expiring_contracts = Contract.objects.filter(
            vendor__in=queryset,
            status='active',
            end_date__lte=timezone.now().date() + timezone.timedelta(days=30)
        ).count()
        expired_contracts = Contract.objects.filter(
            vendor__in=queryset,
            status='expired'
        ).count()
        
        # By type
        by_type = dict(
            queryset.values('vendor_type').annotate(count=Count('id')).values_list('vendor_type', 'count')
        )
        
        # By status
        by_status = dict(
            queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')
        )
        
        # Top performers
        top_performers = VendorPerformance.objects.filter(
            vendor__in=queryset
        ).order_by('-performance_score')[:5]
        
        # Recent contracts
        recent_contracts = Contract.objects.filter(
            vendor__in=queryset
        ).order_by('-created_at')[:10]
        
        stats = {
            'total_vendors': total_vendors,
            'active_vendors': active_vendors,
            'inactive_vendors': inactive_vendors,
            'total_contracts': total_contracts,
            'active_contracts': active_contracts,
            'expiring_contracts': expiring_contracts,
            'expired_contracts': expired_contracts,
            'by_type': by_type,
            'by_status': by_status,
            'top_performers': VendorPerformanceListSerializer(top_performers, many=True).data,
            'recent_contracts': ContractListSerializer(recent_contracts, many=True).data,
            'performance_trends': {}  # Could be implemented with time-series data
        }
        
        serializer = VendorStatsSerializer(stats)
        return Response(serializer.data)