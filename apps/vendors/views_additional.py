"""
Additional views for vendors app.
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
        summary=_("List contracts"),
        description=_("Get a list of all contracts"),
        tags=["Vendors"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve contract"),
        description=_("Get details of a specific contract"),
        tags=["Vendors"]
    ),
    create=extend_schema(
        summary=_("Create contract"),
        description=_("Create a new contract"),
        tags=["Vendors"]
    ),
    update=extend_schema(
        summary=_("Update contract"),
        description=_("Update contract information"),
        tags=["Vendors"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update contract"),
        description=_("Partially update contract information"),
        tags=["Vendors"]
    ),
    destroy=extend_schema(
        summary=_("Delete contract"),
        description=_("Delete a contract"),
        tags=["Vendors"]
    ),
)
class ContractViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing contracts.
    
    Provides CRUD operations for contracts.
    """
    queryset = Contract.objects.all().select_related('vendor', 'created_by')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['vendor', 'contract_type', 'status', 'created_by']
    search_fields = ['contract_number', 'title', 'description']
    ordering_fields = ['contract_number', 'title', 'start_date', 'end_date', 'total_value', 'created_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return ContractListSerializer
        return ContractSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see contracts from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(vendor__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Add SLA to contract"),
        description=_("Add a service level agreement to a contract"),
        request=ServiceLevelAgreementSerializer,
        responses={201: ServiceLevelAgreementSerializer},
        tags=["Vendors"]
    )
    @action(detail=True, methods=['post'])
    def add_sla(self, request, pk=None):
        """Add a service level agreement to a contract."""
        contract = self.get_object()
        serializer = ServiceLevelAgreementSerializer(data=request.data)
        
        if serializer.is_valid():
            sla = serializer.save(contract=contract)
            return Response(ServiceLevelAgreementSerializer(sla).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary=_("Get contract statistics"),
        description=_("Get contract statistics and analytics"),
        tags=["Vendors"]
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get contract statistics."""
        queryset = self.get_queryset()
        
        # Basic counts
        total_contracts = queryset.count()
        active_contracts = queryset.filter(status='active').count()
        expiring_contracts = queryset.filter(
            status='active',
            end_date__lte=timezone.now().date() + timezone.timedelta(days=30)
        ).count()
        expired_contracts = queryset.filter(status='expired').count()
        
        # Total value
        total_value = queryset.aggregate(
            total=Sum('total_value')
        )['total'] or 0
        
        # By type
        by_type = dict(
            queryset.values('contract_type').annotate(count=Count('id')).values_list('contract_type', 'count')
        )
        
        # By status
        by_status = dict(
            queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')
        )
        
        # By vendor
        by_vendor = dict(
            queryset.values('vendor__name').annotate(count=Count('id')).values_list('vendor__name', 'count')
        )
        
        # Upcoming expirations
        upcoming_expirations = queryset.filter(
            status='active',
            end_date__lte=timezone.now().date() + timezone.timedelta(days=90)
        ).order_by('end_date')[:10]
        
        stats = {
            'total_contracts': total_contracts,
            'active_contracts': active_contracts,
            'expiring_contracts': expiring_contracts,
            'expired_contracts': expired_contracts,
            'total_value': total_value,
            'by_type': by_type,
            'by_status': by_status,
            'by_vendor': by_vendor,
            'upcoming_expirations': ContractListSerializer(upcoming_expirations, many=True).data
        }
        
        serializer = ContractStatsSerializer(stats)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary=_("List vendor performance records"),
        description=_("Get a list of all vendor performance records"),
        tags=["Vendors"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve vendor performance record"),
        description=_("Get details of a specific vendor performance record"),
        tags=["Vendors"]
    ),
    create=extend_schema(
        summary=_("Create vendor performance record"),
        description=_("Create a new vendor performance record"),
        tags=["Vendors"]
    ),
    update=extend_schema(
        summary=_("Update vendor performance record"),
        description=_("Update vendor performance record information"),
        tags=["Vendors"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update vendor performance record"),
        description=_("Partially update vendor performance record information"),
        tags=["Vendors"]
    ),
    destroy=extend_schema(
        summary=_("Delete vendor performance record"),
        description=_("Delete a vendor performance record"),
        tags=["Vendors"]
    ),
)
class VendorPerformanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing vendor performance records.
    
    Provides CRUD operations for vendor performance records.
    """
    queryset = VendorPerformance.objects.all().select_related('vendor', 'contract', 'evaluated_by')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['vendor', 'contract', 'evaluated_by']
    search_fields = ['vendor__name', 'contract__contract_number', 'notes']
    ordering_fields = ['period_start', 'period_end', 'overall_rating', 'performance_score', 'created_at']
    ordering = ['-period_end']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return VendorPerformanceListSerializer
        return VendorPerformanceSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see performance records from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(vendor__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset


@extend_schema_view(
    list=extend_schema(
        summary=_("List vendor contacts"),
        description=_("Get a list of all vendor contacts"),
        tags=["Vendors"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve vendor contact"),
        description=_("Get details of a specific vendor contact"),
        tags=["Vendors"]
    ),
    create=extend_schema(
        summary=_("Create vendor contact"),
        description=_("Create a new vendor contact"),
        tags=["Vendors"]
    ),
    update=extend_schema(
        summary=_("Update vendor contact"),
        description=_("Update vendor contact information"),
        tags=["Vendors"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update vendor contact"),
        description=_("Partially update vendor contact information"),
        tags=["Vendors"]
    ),
    destroy=extend_schema(
        summary=_("Delete vendor contact"),
        description=_("Delete a vendor contact"),
        tags=["Vendors"]
    ),
)
class VendorContactViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing vendor contacts.
    
    Provides CRUD operations for vendor contacts.
    """
    queryset = VendorContact.objects.all().select_related('vendor')
    serializer_class = VendorContactSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['vendor', 'is_primary']
    search_fields = ['name', 'position', 'email', 'phone', 'mobile']
    ordering_fields = ['name', 'position', 'created_at']
    ordering = ['vendor', 'name']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see contacts from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(vendor__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset


@extend_schema_view(
    list=extend_schema(
        summary=_("List service level agreements"),
        description=_("Get a list of all service level agreements"),
        tags=["Vendors"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve service level agreement"),
        description=_("Get details of a specific service level agreement"),
        tags=["Vendors"]
    ),
    create=extend_schema(
        summary=_("Create service level agreement"),
        description=_("Create a new service level agreement"),
        tags=["Vendors"]
    ),
    update=extend_schema(
        summary=_("Update service level agreement"),
        description=_("Update service level agreement information"),
        tags=["Vendors"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update service level agreement"),
        description=_("Partially update service level agreement information"),
        tags=["Vendors"]
    ),
    destroy=extend_schema(
        summary=_("Delete service level agreement"),
        description=_("Delete a service level agreement"),
        tags=["Vendors"]
    ),
)
class ServiceLevelAgreementViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing service level agreements.
    
    Provides CRUD operations for service level agreements.
    """
    queryset = ServiceLevelAgreement.objects.all().select_related('contract', 'contract__vendor')
    serializer_class = ServiceLevelAgreementSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['contract', 'priority_level', 'is_active']
    search_fields = ['service_name', 'description', 'contract__contract_number']
    ordering_fields = ['service_name', 'priority_level', 'response_time_hours', 'created_at']
    ordering = ['contract', 'service_name']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see SLAs from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(contract__vendor__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset
