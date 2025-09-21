from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Organization, OrganizationSettings, OrganizationInvitation


class OrganizationSerializer(serializers.ModelSerializer):
    """Serializer for Organization model."""
    user_count = serializers.SerializerMethodField()
    building_count = serializers.SerializerMethodField()
    asset_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'slug', 'description', 'logo', 'address', 'city',
            'state', 'postal_code', 'country', 'phone', 'email', 'website',
            'timezone', 'currency', 'language', 'is_active', 'created_at',
            'updated_at', 'user_count', 'building_count', 'asset_count'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_user_count(self, obj):
        """Get number of users in this organization."""
        return obj.user_profiles.count()

    def get_building_count(self, obj):
        """Get number of buildings in this organization."""
        return obj.buildings.count()

    def get_asset_count(self, obj):
        """Get number of assets in this organization."""
        return obj.assets.count()


class OrganizationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for organization lists."""
    user_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'slug', 'email', 'phone', 'city', 'country',
            'is_active', 'user_count', 'created_at'
        ]

    def get_user_count(self, obj):
        """Get number of users in this organization."""
        return obj.user_profiles.count()


class OrganizationSettingsSerializer(serializers.ModelSerializer):
    """Serializer for OrganizationSettings model."""
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    
    class Meta:
        model = OrganizationSettings
        fields = [
            'id', 'organization', 'organization_name', 'work_order_prefix',
            'asset_prefix', 'part_prefix', 'default_work_order_sla_hours',
            'emergency_work_order_sla_hours', 'notification_email_from',
            'notification_sms_enabled', 'report_retention_days',
            'weekly_report_enabled', 'monthly_report_enabled',
            'pm_generation_hour', 'pm_overdue_check_minutes',
            'low_stock_threshold_percentage', 'auto_reorder_enabled',
            'qr_code_base_url', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrganizationInvitationSerializer(serializers.ModelSerializer):
    """Serializer for OrganizationInvitation model."""
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    invited_by_name = serializers.CharField(source='invited_by.get_full_name', read_only=True)
    accepted_by_name = serializers.CharField(source='accepted_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = OrganizationInvitation
        fields = [
            'id', 'organization', 'organization_name', 'email', 'role', 'role_display',
            'status', 'status_display', 'token', 'expires_at', 'invited_by',
            'invited_by_name', 'accepted_by', 'accepted_by_name', 'accepted_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'token', 'invited_by', 'accepted_by', 'accepted_at',
            'created_at', 'updated_at'
        ]

    def create(self, validated_data):
        """Create invitation with token generation."""
        import secrets
        import string
        from django.utils import timezone
        from datetime import timedelta
        
        # Generate secure token
        token = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
        validated_data['token'] = token
        
        # Set expiration date (7 days from now)
        validated_data['expires_at'] = timezone.now() + timedelta(days=7)
        
        return super().create(validated_data)


class OrganizationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating organizations with settings."""
    settings = OrganizationSettingsSerializer(required=False)
    
    class Meta:
        model = Organization
        fields = [
            'name', 'description', 'logo', 'address', 'city', 'state',
            'postal_code', 'country', 'phone', 'email', 'website',
            'timezone', 'currency', 'language', 'settings'
        ]

    def create(self, validated_data):
        """Create organization with default settings."""
        settings_data = validated_data.pop('settings', {})
        organization = Organization.objects.create(**validated_data)
        
        # Create default settings
        OrganizationSettings.objects.create(
            organization=organization,
            **settings_data
        )
        
        return organization
