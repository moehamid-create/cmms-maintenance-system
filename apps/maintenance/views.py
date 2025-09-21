"""
Views for Preventive Maintenance operations.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import PMTemplate, PMSchedule, PMTask, PMChecklist, PMExecution
from .serializers import (
    PMTemplateSerializer, PMTemplateListSerializer, PMTemplateCreateSerializer,
    PMScheduleSerializer, PMScheduleListSerializer, PMScheduleCreateSerializer,
    PMTaskSerializer, PMChecklistSerializer, PMExecutionSerializer,
    PMComplianceSerializer, PMAnalyticsSerializer
)
from .services import (
    PMTemplateService, PMScheduleService, PMWorkOrderService, PMAnalyticsService
)
from apps.accounts.permissions import IsAdminOrReadOnly, IsOrganizationMember


@extend_schema_view(
    list=extend_schema(
        summary=_("List PM templates"),
        description=_("Get a list of all preventive maintenance templates"),
        tags=["Maintenance"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve PM template"),
        description=_("Get details of a specific PM template"),
        tags=["Maintenance"]
    ),
    create=extend_schema(
        summary=_("Create PM template"),
        description=_("Create a new PM template"),
        tags=["Maintenance"]
    ),
    update=extend_schema(
        summary=_("Update PM template"),
        description=_("Update PM template information"),
        tags=["Maintenance"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update PM template"),
        description=_("Partially update PM template information"),
        tags=["Maintenance"]
    ),
    destroy=extend_schema(
        summary=_("Delete PM template"),
        description=_("Delete a PM template"),
        tags=["Maintenance"]
    ),
)
class PMTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing PM templates.
    
    Provides CRUD operations for preventive maintenance templates.
    """
    queryset = PMTemplate.objects.all().select_related('organization', 'category', 'created_by')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['organization', 'category', 'frequency', 'trigger_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at', 'updated_at']
    ordering = ['name']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return PMTemplateListSerializer
        elif self.action == 'create':
            return PMTemplateCreateSerializer
        return PMTemplateSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see templates from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Add task to template"),
        description=_("Add a new task to a PM template"),
        tags=["Maintenance"]
    )
    @action(detail=True, methods=['post'])
    def add_task(self, request, pk=None):
        """Add a task to a PM template."""
        template = self.get_object()
        
        serializer = PMTaskSerializer(data=request.data)
        if serializer.is_valid():
            task = PMTemplateService.add_task_to_template(
                template=template,
                **serializer.validated_data
            )
            return Response(PMTaskSerializer(task).data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    list=extend_schema(
        summary=_("List PM schedules"),
        description=_("Get a list of all PM schedules"),
        tags=["Maintenance"]
    ),
    retrieve=extend_schema(
        summary=_("Retrieve PM schedule"),
        description=_("Get details of a specific PM schedule"),
        tags=["Maintenance"]
    ),
    create=extend_schema(
        summary=_("Create PM schedule"),
        description=_("Create a new PM schedule"),
        tags=["Maintenance"]
    ),
    update=extend_schema(
        summary=_("Update PM schedule"),
        description=_("Update PM schedule information"),
        tags=["Maintenance"]
    ),
    partial_update=extend_schema(
        summary=_("Partially update PM schedule"),
        description=_("Partially update PM schedule information"),
        tags=["Maintenance"]
    ),
    destroy=extend_schema(
        summary=_("Delete PM schedule"),
        description=_("Delete a PM schedule"),
        tags=["Maintenance"]
    ),
)
class PMScheduleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing PM schedules.
    
    Provides CRUD operations for preventive maintenance schedules.
    """
    queryset = PMSchedule.objects.all().select_related(
        'template', 'template__organization', 'template__category',
        'asset', 'last_work_order', 'created_by'
    )
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['template', 'asset', 'status', 'template__organization']
    search_fields = ['template__name', 'asset__name', 'asset__tag_number']
    ordering_fields = ['next_due_at', 'last_run_at', 'created_at']
    ordering = ['next_due_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return PMScheduleListSerializer
        elif self.action == 'create':
            return PMScheduleCreateSerializer
        return PMScheduleSerializer

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-admin users can only see schedules from their organization
        if not self.request.user.is_staff:
            try:
                user_profile = self.request.user.userprofile
                if user_profile.organization:
                    queryset = queryset.filter(template__organization=user_profile.organization)
            except AttributeError:
                queryset = queryset.none()
        
        return queryset

    @extend_schema(
        summary=_("Get due schedules"),
        description=_("Get PM schedules that are due for maintenance"),
        tags=["Maintenance"]
    )
    @action(detail=False, methods=['get'])
    def due(self, request):
        """Get due PM schedules."""
        hours_ahead = int(request.query_params.get('hours_ahead', 24))
        due_schedules = PMScheduleService.get_due_schedules(
            organization_id=request.query_params.get('organization_id'),
            hours_ahead=hours_ahead
        )
        
        serializer = PMScheduleListSerializer(due_schedules, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Get overdue schedules"),
        description=_("Get PM schedules that are overdue"),
        tags=["Maintenance"]
    )
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue PM schedules."""
        overdue_schedules = PMScheduleService.get_overdue_schedules(
            organization_id=request.query_params.get('organization_id')
        )
        
        serializer = PMScheduleListSerializer(overdue_schedules, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary=_("Generate work order"),
        description=_("Generate a work order for this PM schedule"),
        tags=["Maintenance"]
    )
    @action(detail=True, methods=['post'])
    def generate_work_order(self, request, pk=None):
        """Generate a work order for this PM schedule."""
        schedule = self.get_object()
        
        if schedule.status != 'active':
            return Response(
                {'error': _('Schedule is not active')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if schedule.last_work_order and schedule.last_work_order.status in ['new', 'approved', 'assigned', 'in_progress']:
            return Response(
                {'error': _('Work order already exists for this schedule')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        work_order = PMWorkOrderService.generate_work_order(
            schedule=schedule,
            assigned_to=request.data.get('assigned_to'),
            priority=request.data.get('priority', 'medium'),
            created_by=request.user
        )
        
        return Response({
            'message': _('Work order generated successfully'),
            'work_order_id': work_order.id,
            'work_order_number': work_order.work_order_number
        }, status=status.HTTP_201_CREATED)