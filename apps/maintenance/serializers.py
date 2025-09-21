"""
Serializers for Preventive Maintenance models.
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import PMTemplate, PMSchedule, PMTask, PMChecklist, PMExecution


class PMChecklistSerializer(serializers.ModelSerializer):
    """Serializer for PM checklist items."""
    
    class Meta:
        model = PMChecklist
        fields = [
            'id', 'item', 'order', 'is_required', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PMTaskSerializer(serializers.ModelSerializer):
    """Serializer for PM tasks."""
    checklist_items = PMChecklistSerializer(many=True, read_only=True)
    
    class Meta:
        model = PMTask
        fields = [
            'id', 'name', 'description', 'order', 'estimated_duration',
            'is_required', 'checklist_items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PMTemplateSerializer(serializers.ModelSerializer):
    """Serializer for PM templates."""
    tasks = PMTaskSerializer(many=True, read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)
    trigger_type_display = serializers.CharField(source='get_trigger_type_display', read_only=True)
    
    class Meta:
        model = PMTemplate
        fields = [
            'id', 'name', 'description', 'organization', 'organization_name',
            'category', 'category_name', 'frequency', 'frequency_display',
            'frequency_value', 'trigger_type', 'trigger_type_display',
            'estimated_duration', 'tolerance_days', 'auto_generate',
            'is_active', 'created_by', 'created_by_name', 'tasks',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PMTemplateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for PM template lists."""
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PMTemplate
        fields = [
            'id', 'name', 'organization', 'organization_name',
            'category', 'category_name', 'frequency', 'frequency_value',
            'trigger_type', 'estimated_duration', 'is_active',
            'task_count', 'created_at'
        ]

    def get_task_count(self, obj):
        """Get number of tasks in this template."""
        return obj.tasks.count()


class PMScheduleSerializer(serializers.ModelSerializer):
    """Serializer for PM schedules."""
    template = PMTemplateSerializer(read_only=True)
    template_id = serializers.IntegerField(write_only=True)
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    asset_tag = serializers.CharField(source='asset.tag_number', read_only=True)
    last_work_order_number = serializers.CharField(source='last_work_order.work_order_number', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_overdue = serializers.SerializerMethodField()
    is_due = serializers.SerializerMethodField()
    days_until_due = serializers.SerializerMethodField()
    
    class Meta:
        model = PMSchedule
        fields = [
            'id', 'template', 'template_id', 'asset', 'asset_name', 'asset_tag',
            'status', 'status_display', 'next_due_at', 'last_run_at',
            'last_work_order', 'last_work_order_number', 'created_by',
            'is_overdue', 'is_due', 'days_until_due', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_overdue(self, obj):
        """Check if schedule is overdue."""
        return obj.is_overdue()

    def get_is_due(self, obj):
        """Check if schedule is due."""
        return obj.is_due()

    def get_days_until_due(self, obj):
        """Calculate days until due."""
        from django.utils import timezone
        now = timezone.now()
        if obj.next_due_at:
            delta = obj.next_due_at - now
            return delta.days
        return None


class PMScheduleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for PM schedule lists."""
    template_name = serializers.CharField(source='template.name', read_only=True)
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    asset_tag = serializers.CharField(source='asset.tag_number', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_overdue = serializers.SerializerMethodField()
    
    class Meta:
        model = PMSchedule
        fields = [
            'id', 'template_name', 'asset_name', 'asset_tag',
            'status', 'status_display', 'next_due_at', 'last_run_at',
            'is_overdue', 'created_at'
        ]

    def get_is_overdue(self, obj):
        """Check if schedule is overdue."""
        return obj.is_overdue()


class PMExecutionSerializer(serializers.ModelSerializer):
    """Serializer for PM executions."""
    schedule = PMScheduleSerializer(read_only=True)
    work_order_number = serializers.CharField(source='work_order.work_order_number', read_only=True)
    executed_by_name = serializers.CharField(source='executed_by.get_full_name', read_only=True)
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = PMExecution
        fields = [
            'id', 'schedule', 'work_order', 'work_order_number',
            'executed_by', 'executed_by_name', 'executed_at',
            'completed_at', 'notes', 'duration', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_duration(self, obj):
        """Calculate execution duration."""
        if obj.duration:
            return str(obj.duration)
        return None


class PMTemplateCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating PM templates with tasks."""
    tasks = PMTaskSerializer(many=True, required=False)
    
    class Meta:
        model = PMTemplate
        fields = [
            'name', 'description', 'organization', 'category',
            'frequency', 'frequency_value', 'trigger_type',
            'estimated_duration', 'tolerance_days', 'auto_generate',
            'is_active', 'tasks'
        ]

    def create(self, validated_data):
        """Create PM template with tasks."""
        tasks_data = validated_data.pop('tasks', [])
        template = PMTemplate.objects.create(**validated_data)
        
        for task_data in tasks_data:
            checklist_data = task_data.pop('checklist_items', [])
            task = PMTask.objects.create(template=template, **task_data)
            
            for checklist_item_data in checklist_data:
                PMChecklist.objects.create(task=task, **checklist_item_data)
        
        return template


class PMScheduleCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating PM schedules."""
    
    class Meta:
        model = PMSchedule
        fields = [
            'template', 'asset', 'next_due_at'
        ]

    def create(self, validated_data):
        """Create PM schedule."""
        schedule = PMSchedule.objects.create(**validated_data)
        return schedule


class PMComplianceSerializer(serializers.Serializer):
    """Serializer for PM compliance data."""
    total_schedules = serializers.IntegerField()
    completed_schedules = serializers.IntegerField()
    compliance_rate = serializers.FloatField()
    overdue_count = serializers.IntegerField()
    period = serializers.DictField()


class PMAnalyticsSerializer(serializers.Serializer):
    """Serializer for PM analytics data."""
    compliance_data = PMComplianceSerializer()
    overdue_analysis = serializers.DictField()
    top_templates = serializers.ListField()
    top_categories = serializers.ListField()