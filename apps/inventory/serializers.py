"""
Serializers for inventory app.
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import (
    Location, PartCategory, Part, PartLocation, PurchaseOrder, PurchaseOrderItem,
    StockAlert, Transaction
)


class LocationSerializer(serializers.ModelSerializer):
    """Serializer for Location model."""
    location_type_display = serializers.CharField(source='get_location_type_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    building_name = serializers.CharField(source='building.name', read_only=True)
    floor_name = serializers.CharField(source='floor.name', read_only=True)
    
    class Meta:
        model = Location
        fields = [
            'id', 'name', 'code', 'organization', 'organization_name',
            'building', 'building_name', 'floor', 'floor_name',
            'location_type', 'location_type_display', 'address', 'capacity',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PartCategorySerializer(serializers.ModelSerializer):
    """Serializer for PartCategory model."""
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    part_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PartCategory
        fields = [
            'id', 'name', 'organization', 'organization_name',
            'parent', 'parent_name', 'description', 'is_active',
            'part_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_part_count(self, obj):
        return obj.parts.count()


class PartSerializer(serializers.ModelSerializer):
    """Serializer for Part model."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    organization_name = serializers.CharField(source='category.organization.name', read_only=True)
    current_stock_display = serializers.SerializerMethodField()
    total_value = serializers.SerializerMethodField()
    locations = serializers.SerializerMethodField()
    
    class Meta:
        model = Part
        fields = [
            'id', 'part_number', 'name', 'description', 'category', 'category_name',
            'organization_name', 'manufacturer', 'model_number', 'serial_number', 'barcode',
            'part_type', 'unit_type', 'current_stock', 'current_stock_display',
            'min_stock_level', 'max_stock_level', 'reorder_point', 'reorder_quantity',
            'cost_per_unit', 'selling_price', 'total_value', 'is_active', 'locations',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_current_stock_display(self, obj):
        return f"{obj.current_stock} {obj.unit_type}"

    def get_total_value(self, obj):
        return obj.current_stock * obj.unit_cost

    def get_locations(self, obj):
        locations = obj.part_locations.all()
        return PartLocationSerializer(locations, many=True).data


class PartListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for Part lists."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    organization_name = serializers.CharField(source='category.organization.name', read_only=True)
    current_stock_display = serializers.SerializerMethodField()
    total_value = serializers.SerializerMethodField()
    
    class Meta:
        model = Part
        fields = [
            'id', 'part_number', 'name', 'category', 'category_name',
            'organization_name', 'manufacturer', 'model_number',
            'unit_type', 'current_stock', 'current_stock_display',
            'min_stock_level', 'reorder_point', 'cost_per_unit', 'total_value',
            'is_active', 'created_at'
        ]

    def get_current_stock_display(self, obj):
        return f"{obj.current_stock} {obj.unit_type}"

    def get_total_value(self, obj):
        return obj.current_stock * obj.unit_cost


class PartLocationSerializer(serializers.ModelSerializer):
    """Serializer for PartLocation model."""
    part_name = serializers.CharField(source='part.name', read_only=True)
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    
    class Meta:
        model = PartLocation
        fields = [
            'id', 'part', 'part_name', 'part_number', 'location', 'location_name',
            'location_code', 'quantity', 'bin_location', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    """Serializer for PurchaseOrderItem model."""
    part_name = serializers.CharField(source='part.name', read_only=True)
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    total_cost = serializers.SerializerMethodField()
    
    class Meta:
        model = PurchaseOrderItem
        fields = [
            'id', 'purchase_order', 'part', 'part_name', 'part_number',
            'quantity_ordered', 'quantity_received', 'unit_cost', 'total_cost',
            'notes'
        ]
        read_only_fields = ['id']

    def get_total_cost(self, obj):
        return obj.quantity_ordered * obj.unit_cost


class PurchaseOrderSerializer(serializers.ModelSerializer):
    """Serializer for PurchaseOrder model."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    total_value = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'organization_name', 'vendor',
            'vendor_name', 'status', 'status_display', 'order_date',
            'expected_delivery', 'actual_delivery', 'total_value',
            'notes', 'created_by', 'created_by_name', 'items',
            'items_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'po_number', 'total_value', 'created_at', 'updated_at'
        ]

    def get_total_value(self, obj):
        return sum(item.quantity_ordered * item.unit_cost for item in obj.items.all())

    def get_items_count(self, obj):
        return obj.items.count()


class PurchaseOrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for PurchaseOrder lists."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    organization_name = serializers.CharField(source='vendor.organization.name', read_only=True)
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    total_value = serializers.SerializerMethodField()
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'organization_name', 'vendor',
            'vendor_name', 'status', 'status_display', 'order_date',
            'expected_delivery', 'total_value', 'created_at'
        ]

    def get_total_value(self, obj):
        return sum(item.quantity_ordered * item.unit_cost for item in obj.items.all())


class StockAlertSerializer(serializers.ModelSerializer):
    """Serializer for StockAlert model."""
    alert_type_display = serializers.CharField(source='get_alert_type_display', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    organization_name = serializers.CharField(source='part.category.organization.name', read_only=True)
    
    class Meta:
        model = StockAlert
        fields = [
            'id', 'part', 'part_name', 'part_number', 'organization_name',
            'alert_type', 'alert_type_display', 'current_stock',
            'threshold', 'message', 'is_resolved', 'resolved_at',
            'resolved_by', 'created_at'
        ]
        read_only_fields = [
            'id', 'is_resolved', 'resolved_at', 'resolved_by',
            'created_at'
        ]


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model."""
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    work_order_number = serializers.CharField(source='work_order.work_order_number', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    total_value = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_type', 'transaction_type_display', 'part',
            'part_name', 'part_number', 'quantity', 'unit_cost', 'total_value',
            'location', 'work_order', 'work_order_number', 'reference_number',
            'notes', 'created_by', 'created_by_name', 'created_at'
        ]
        read_only_fields = [
            'id', 'total_value', 'created_at'
        ]

    def get_total_value(self, obj):
        return obj.quantity * obj.unit_cost


class TransactionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for Transaction lists."""
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    work_order_number = serializers.CharField(source='work_order.work_order_number', read_only=True)
    total_value = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_type', 'transaction_type_display', 'part',
            'part_name', 'part_number', 'quantity', 'unit_cost', 'total_value',
            'work_order', 'work_order_number', 'reference_number', 'created_at'
        ]

    def get_total_value(self, obj):
        return obj.quantity * obj.unit_cost


class InventoryStatsSerializer(serializers.Serializer):
    """Serializer for inventory statistics."""
    total_parts = serializers.IntegerField()
    active_parts = serializers.IntegerField()
    low_stock_parts = serializers.IntegerField()
    out_of_stock_parts = serializers.IntegerField()
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_transactions = serializers.IntegerField()
    pending_orders = serializers.IntegerField()
    by_category = serializers.DictField()
    by_location = serializers.DictField()
    recent_transactions = TransactionListSerializer(many=True)
    stock_alerts = StockAlertSerializer(many=True)