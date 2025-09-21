"""
Serializers for vendors app.
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import (
    Vendor, VendorContact, Contract, ServiceLevelAgreement, VendorPerformance
)


class VendorSerializer(serializers.ModelSerializer):
    """Serializer for Vendor model."""
    vendor_type_display = serializers.CharField(source='get_vendor_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    contacts = serializers.SerializerMethodField()
    contracts_count = serializers.SerializerMethodField()
    performance_score = serializers.SerializerMethodField()
    
    class Meta:
        model = Vendor
        fields = [
            'id', 'name', 'vendor_code', 'vendor_type', 'vendor_type_display',
            'status', 'status_display', 'organization', 'organization_name',
            'contact_person', 'email', 'phone', 'website', 'address', 'city',
            'state', 'postal_code', 'country', 'tax_id', 'payment_terms',
            'credit_limit', 'rating', 'notes', 'is_active', 'contacts',
            'contracts_count', 'performance_score', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_contacts(self, obj):
        contacts = obj.contacts.all()
        return VendorContactSerializer(contacts, many=True).data

    def get_contracts_count(self, obj):
        return obj.contracts.count()

    def get_performance_score(self, obj):
        latest_performance = obj.performance_records.first()
        if latest_performance:
            return latest_performance.performance_score
        return 0


class VendorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for Vendor lists."""
    vendor_type_display = serializers.CharField(source='get_vendor_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    contracts_count = serializers.SerializerMethodField()
    performance_score = serializers.SerializerMethodField()
    
    class Meta:
        model = Vendor
        fields = [
            'id', 'name', 'vendor_code', 'vendor_type', 'vendor_type_display',
            'status', 'status_display', 'organization', 'organization_name',
            'email', 'phone', 'city', 'country', 'rating', 'is_active',
            'contracts_count', 'performance_score', 'created_at'
        ]

    def get_contracts_count(self, obj):
        return obj.contracts.count()

    def get_performance_score(self, obj):
        latest_performance = obj.performance_records.first()
        if latest_performance:
            return latest_performance.performance_score
        return 0


class VendorContactSerializer(serializers.ModelSerializer):
    """Serializer for VendorContact model."""
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    
    class Meta:
        model = VendorContact
        fields = [
            'id', 'vendor', 'vendor_name', 'name', 'position', 'email',
            'phone', 'mobile', 'is_primary', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceLevelAgreementSerializer(serializers.ModelSerializer):
    """Serializer for ServiceLevelAgreement model."""
    priority_level_display = serializers.CharField(source='get_priority_level_display', read_only=True)
    contract_number = serializers.CharField(source='contract.contract_number', read_only=True)
    vendor_name = serializers.CharField(source='contract.vendor.name', read_only=True)
    
    class Meta:
        model = ServiceLevelAgreement
        fields = [
            'id', 'contract', 'contract_number', 'vendor_name', 'service_name',
            'description', 'priority_level', 'priority_level_display',
            'response_time_hours', 'resolution_time_hours', 'availability_percentage',
            'penalty_per_incident', 'measurement_period', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ContractSerializer(serializers.ModelSerializer):
    """Serializer for Contract model."""
    contract_type_display = serializers.CharField(source='get_contract_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    organization_name = serializers.CharField(source='vendor.organization.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    slas = ServiceLevelAgreementSerializer(many=True, read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Contract
        fields = [
            'id', 'contract_number', 'vendor', 'vendor_name', 'organization_name',
            'contract_type', 'contract_type_display', 'title', 'description',
            'start_date', 'end_date', 'status', 'status_display', 'total_value',
            'currency', 'payment_terms', 'renewal_terms', 'termination_clause',
            'contract_file', 'created_by', 'created_by_name', 'is_active',
            'days_until_expiry', 'slas', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'contract_number', 'is_active', 'days_until_expiry',
            'created_at', 'updated_at'
        ]


class ContractListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for Contract lists."""
    contract_type_display = serializers.CharField(source='get_contract_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Contract
        fields = [
            'id', 'contract_number', 'vendor', 'vendor_name', 'contract_type',
            'contract_type_display', 'title', 'start_date', 'end_date',
            'status', 'status_display', 'total_value', 'currency', 'is_active',
            'days_until_expiry', 'created_at'
        ]


class VendorPerformanceSerializer(serializers.ModelSerializer):
    """Serializer for VendorPerformance model."""
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    contract_number = serializers.CharField(source='contract.contract_number', read_only=True)
    evaluated_by_name = serializers.CharField(source='evaluated_by.get_full_name', read_only=True)
    performance_score = serializers.DecimalField(max_digits=3, decimal_places=2, read_only=True)
    
    class Meta:
        model = VendorPerformance
        fields = [
            'id', 'vendor', 'vendor_name', 'contract', 'contract_number',
            'period_start', 'period_end', 'on_time_delivery_rate', 'quality_rating',
            'response_time_avg', 'resolution_time_avg', 'availability_percentage',
            'total_orders', 'total_value', 'cost_savings', 'incidents_count',
            'penalties_applied', 'overall_rating', 'performance_score', 'notes',
            'evaluated_by', 'evaluated_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'performance_score', 'created_at', 'updated_at'
        ]


class VendorPerformanceListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for VendorPerformance lists."""
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    contract_number = serializers.CharField(source='contract.contract_number', read_only=True)
    performance_score = serializers.DecimalField(max_digits=3, decimal_places=2, read_only=True)
    
    class Meta:
        model = VendorPerformance
        fields = [
            'id', 'vendor', 'vendor_name', 'contract', 'contract_number',
            'period_start', 'period_end', 'on_time_delivery_rate', 'quality_rating',
            'overall_rating', 'performance_score', 'created_at'
        ]


class VendorStatsSerializer(serializers.Serializer):
    """Serializer for vendor statistics."""
    total_vendors = serializers.IntegerField()
    active_vendors = serializers.IntegerField()
    inactive_vendors = serializers.IntegerField()
    total_contracts = serializers.IntegerField()
    active_contracts = serializers.IntegerField()
    expiring_contracts = serializers.IntegerField()
    expired_contracts = serializers.IntegerField()
    by_type = serializers.DictField()
    by_status = serializers.DictField()
    top_performers = VendorPerformanceListSerializer(many=True)
    recent_contracts = ContractListSerializer(many=True)
    performance_trends = serializers.DictField()


class ContractStatsSerializer(serializers.Serializer):
    """Serializer for contract statistics."""
    total_contracts = serializers.IntegerField()
    active_contracts = serializers.IntegerField()
    expiring_contracts = serializers.IntegerField()
    expired_contracts = serializers.IntegerField()
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2)
    by_type = serializers.DictField()
    by_status = serializers.DictField()
    by_vendor = serializers.DictField()
    upcoming_expirations = ContractListSerializer(many=True)