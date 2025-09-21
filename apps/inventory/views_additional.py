"""
Additional views for inventory app.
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
        summary=_("List parts"),
        description=_("Get a list of all parts"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve part"),
        description=_("Get details of a specific part"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create part"),
        description=_("Create a new part"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update part"),
        description=_("Update part information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update part"),
        description=_("Partially update part information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete part"),
        description=_("Delete a part"),
        tags=["Inventory"]
    ),
)
class PartViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing parts.
    
    Provides CRUD operations for parts.
    """
    queryset = Part.objects.all().select_related('category', 'category__organization')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'category__organization', 'manufacturer', 'is_active']
    search_fields = ['part_number', 'name', 'description', 'manufacturer', 'model_number']
    ordering_fields = ['part_number', 'name', 'current_stock', 'unit_cost', 'created_at']
    ordering = ['part_number']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return PartListSerializer
        return PartSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see parts from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Get low stock parts"),
        description=_("Get parts that are below reorder point"),
        tags=["Inventory"]
    )
    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get parts that are below reorder point."""
        queryset = self.get_queryset().filter(
            current_stock__lte=F('reorder_point')
        )
        serializer = PartListSerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Get out of stock parts"),
        description=_("Get parts that are out of stock"),
        tags=["Inventory"]
    )
    @action(detail=False, methods=['get'])
    def out_of_stock(self, request):
        """Get parts that are out of stock."""
        queryset = self.get_queryset().filter(current_stock=0)
        serializer = PartListSerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Get inventory statistics"),
        description=_("Get inventory statistics and analytics"),
        tags=["Inventory"]
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get inventory statistics."""
        queryset = self.get_queryset()
        
        # Basic counts
        total_parts = queryset.count()
        active_parts = queryset.filter(is_active=True).count()
        low_stock_parts = queryset.filter(current_stock__lte=F('reorder_point')).count()
        out_of_stock_parts = queryset.filter(current_stock=0).count()
        
        # Total value
        total_value = queryset.aggregate(
            total=Sum(F('current_stock') * F('unit_cost'))
        )['total'] or 0
        
        # By category
        by_category = dict(
            queryset.values('category__name').annotate(count=Count('id')).values_list('category__name', 'count')
        )
        
        # By location
        by_location = dict(
            PartLocation.objects.filter(part__in=queryset).values('location__name').annotate(
                count=Count('id')
            ).values_list('location__name', 'count')
        )
        
        # Recent transactions
        recent_transactions = Transaction.objects.filter(
            part__in=queryset
        ).select_related('part', 'work_order').order_by('-created_at')[:10]
        
        # Stock alerts
        stock_alerts = StockAlert.objects.filter(
            part__in=queryset,
            is_resolved=False
        ).select_related('part')
        
        stats = {
            'total_parts': total_parts,
            'active_parts': active_parts,
            'low_stock_parts': low_stock_parts,
            'out_of_stock_parts': out_of_stock_parts,
            'total_value': total_value,
            'total_transactions': Transaction.objects.filter(part__in=queryset).count(),
            'pending_orders': PurchaseOrder.objects.filter(
                organization__in=queryset.values_list('organization', flat=True),
                status='pending'
            ).count(),
            'by_category': by_category,
            'by_location': by_location,
            'recent_transactions': TransactionListSerializer(recent_transactions, many=True).data,
            'stock_alerts': StockAlertSerializer(stock_alerts, many=True).data
        }
        
        serializer = InventoryStatsSerializer(stats)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary=_("List purchase orders"),
        description=_("Get a list of all purchase orders"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve purchase order"),
        description=_("Get details of a specific purchase order"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create purchase order"),
        description=_("Create a new purchase order"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update purchase order"),
        description=_("Update purchase order information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update purchase order"),
        description=_("Partially update purchase order information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete purchase order"),
        description=_("Delete a purchase order"),
        tags=["Inventory"]
    ),
)
class PurchaseOrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing purchase orders.
    
    Provides CRUD operations for purchase orders.
    """
    queryset = PurchaseOrder.objects.all().select_related('vendor', 'vendor__organization', 'created_by')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['vendor__organization', 'vendor', 'status']
    search_fields = ['po_number', 'vendor__name', 'notes']
    ordering_fields = ['po_number', 'order_date', 'expected_delivery_date', 'created_at']
    ordering = ['-order_date']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return PurchaseOrderListSerializer
        return PurchaseOrderSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see purchase orders from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Add item to purchase order"),
        description=_("Add an item to a purchase order"),
        request=PurchaseOrderItemSerializer,
        responses={201: PurchaseOrderItemSerializer},
        tags=["Inventory"]
    )
    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        """Add an item to a purchase order."""
        purchase_order = self.get_object()
        serializer = PurchaseOrderItemSerializer(data=request.data)
        
        if serializer.is_valid():
            item = serializer.save(purchase_order=purchase_order)
            return Response(PurchaseOrderItemSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary=_("Receive purchase order"),
        description=_("Mark a purchase order as received"),
        tags=["Inventory"]
    )
    @action(detail=True, methods=['post'])
    def receive(self, request, pk=None):
        """Mark a purchase order as received."""
        purchase_order = self.get_object()
        
        if purchase_order.status != 'pending':
            return Response(
                {'error': _('Only pending purchase orders can be received')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        purchase_order.status = 'received'
        purchase_order.actual_delivery_date = timezone.now().date()
        purchase_order.save()
        
        # Update stock levels for each item
        for item in purchase_order.items.all():
            part = item.part
            part.current_stock += item.quantity_received
            part.save()
            
            # Create transaction record
            Transaction.objects.create(
                transaction_type='receipt',
                part=part,
                quantity=item.quantity_received,
                unit_cost=item.unit_cost,
                work_order=None,
                reference_number=purchase_order.po_number,
                notes=f"Received from PO {purchase_order.po_number}",
                created_by=request.user
            )
        
        return Response({'message': _('Purchase order received successfully')})


@extend_schema_view(
    list=extend_schema(
        summary=_("List transactions"),
        description=_("Get a list of all transactions"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve transaction"),
        description=_("Get details of a specific transaction"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create transaction"),
        description=_("Create a new transaction"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update transaction"),
        description=_("Update transaction information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update transaction"),
        description=_("Partially update transaction information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete transaction"),
        description=_("Delete a transaction"),
        tags=["Inventory"]
    ),
)
class TransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing transactions.
    
    Provides CRUD operations for transactions.
    """
    queryset = Transaction.objects.all().select_related('part', 'work_order', 'created_by')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['transaction_type', 'part', 'work_order', 'created_by']
    search_fields = ['part__name', 'part__part_number', 'reference_number', 'notes']
    ordering_fields = ['created_at', 'quantity', 'unit_cost']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return TransactionListSerializer
        return TransactionSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see transactions from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(part__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset


@extend_schema_view(
    list=extend_schema(
        summary=_("List stock alerts"),
        description=_("Get a list of all stock alerts"),
        tags=["Inventory"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve stock alert"),
        description=_("Get details of a specific stock alert"),
        tags=["Inventory"]
    ),
    create=extend_schema(
        summary=_("Create stock alert"),
        description=_("Create a new stock alert"),
        tags=["Inventory"]
    ),
    update=extend_schema(
        summary=_("Update stock alert"),
        description=_("Update stock alert information"),
        tags=["Inventory"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update stock alert"),
        description=_("Partially update stock alert information"),
        tags=["Inventory"]
    ),
    destroy=extend_schema(
        summary=_("Delete stock alert"),
        description=_("Delete a stock alert"),
        tags=["Inventory"]
    ),
)
class StockAlertViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing stock alerts.
    
    Provides CRUD operations for stock alerts.
    """
    queryset = StockAlert.objects.all().select_related('part', 'resolved_by')
    serializer_class = StockAlertSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['alert_type', 'is_resolved', 'part']
    search_fields = ['part__name', 'part__part_number', 'message']
    ordering_fields = ['created_at', 'resolved_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see alerts from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(part__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Resolve stock alert"),
        description=_("Mark a stock alert as resolved"),
        tags=["Inventory"]
    )
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark a stock alert as resolved."""
        alert = self.get_object()
        
        if alert.is_resolved:
            return Response(
                {'error': _('Alert is already resolved')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        alert.is_resolved = True
        alert.resolved_at = timezone.now()
        alert.resolved_by = request.user
        alert.save()
        
        return Response({'message': _('Stock alert resolved successfully')})
