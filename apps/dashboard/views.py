"""
Dashboard views for CMMS.
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Avg, Sum
from django.utils import timezone
from django.utils.translation import activate
from django.http import HttpResponseRedirect, HttpResponse
from datetime import timedelta
from apps.workorders.models import WorkOrder
from apps.assets.models import Asset
from apps.buildings.models import Building
from apps.organizations.models import Organization


def dashboard(request):
    """
    Main dashboard view with KPIs and charts.
    """
    # Get user's organization
    try:
        user_profile = request.user.userprofile
        organization = user_profile.organization
    except:
        # If no profile, show all data (for superusers)
        organization = None

    # Base querysets
    work_orders_qs = WorkOrder.objects.all()
    assets_qs = Asset.objects.all()
    buildings_qs = Building.objects.all()

    if organization:
        work_orders_qs = work_orders_qs.filter(organization=organization)
        assets_qs = assets_qs.filter(organization=organization)
        buildings_qs = buildings_qs.filter(organization=organization)

    # Work Order KPIs
    total_work_orders = work_orders_qs.count()
    open_work_orders = work_orders_qs.filter(
        status__in=['new', 'approved', 'assigned', 'in_progress', 'on_hold']
    ).count()
    completed_work_orders = work_orders_qs.filter(status='completed').count()
    overdue_work_orders = work_orders_qs.filter(
        due_date__lt=timezone.now(),
        status__in=['new', 'approved', 'assigned', 'in_progress', 'on_hold']
    ).count()
    
    # Work Order Status Breakdown
    work_order_status = work_orders_qs.values('status').annotate(count=Count('id')).order_by('status')
    
    # Work Order Priority Breakdown
    work_order_priority = work_orders_qs.values('priority').annotate(count=Count('id')).order_by('priority')
    
    # Recent Work Orders (last 7 days)
    recent_work_orders = work_orders_qs.filter(
        created_at__gte=timezone.now() - timedelta(days=7)
    ).order_by('-created_at')[:10]
    
    # Asset KPIs
    total_assets = assets_qs.count()
    operational_assets = assets_qs.filter(status='operational').count()
    maintenance_assets = assets_qs.filter(status='maintenance').count()
    out_of_service_assets = assets_qs.filter(status='out_of_service').count()
    
    # Asset Status Breakdown
    asset_status = assets_qs.values('status').annotate(count=Count('id')).order_by('status')
    
    # Asset Priority Breakdown
    asset_priority = assets_qs.values('priority').annotate(count=Count('id')).order_by('priority')
    
    # Building KPIs
    total_buildings = buildings_qs.count()
    
    # Calculate completion rate
    completion_rate = 0
    if total_work_orders > 0:
        completion_rate = (completed_work_orders / total_work_orders) * 100
    
    # Calculate MTTR (Mean Time To Repair) - simplified
    completed_wo_with_times = work_orders_qs.filter(
        status='completed',
        started_date__isnull=False,
        completed_date__isnull=False
    )
    
    mttr_hours = 0
    if completed_wo_with_times.exists():
        total_repair_time = 0
        for wo in completed_wo_with_times:
            repair_time = wo.completed_date - wo.started_date
            total_repair_time += repair_time.total_seconds() / 3600  # Convert to hours
        mttr_hours = total_repair_time / completed_wo_with_times.count()
    
    # Calculate MTBF (Mean Time Between Failures) - simplified
    # This would require more complex logic based on asset failure history
    mtbf_hours = 0  # Placeholder for now
    
    # PM Compliance Rate (simplified)
    pm_work_orders = work_orders_qs.filter(work_order_type='preventive')
    pm_completed = pm_work_orders.filter(status='completed').count()
    pm_compliance_rate = 0
    if pm_work_orders.exists():
        pm_compliance_rate = (pm_completed / pm_work_orders.count()) * 100
    
    # Cost Analysis
    total_labor_cost = work_orders_qs.aggregate(
        total=Sum('total_labor_cost')
    )['total'] or 0
    
    total_parts_cost = work_orders_qs.aggregate(
        total=Sum('total_parts_cost')
    )['total'] or 0
    
    total_cost = work_orders_qs.aggregate(
        total=Sum('total_cost')
    )['total'] or 0
    
    # Convert QuerySets to lists for JSON serialization
    work_order_status_list = list(work_order_status)
    work_order_priority_list = list(work_order_priority)
    asset_status_list = list(asset_status)
    asset_priority_list = list(asset_priority)
    
    # Convert to JSON-safe format
    import json
    work_order_status_json = json.dumps(work_order_status_list)
    work_order_priority_json = json.dumps(work_order_priority_list)
    asset_status_json = json.dumps(asset_status_list)
    asset_priority_json = json.dumps(asset_priority_list)

    context = {
        'organization': organization,
        'total_work_orders': total_work_orders,
        'open_work_orders': open_work_orders,
        'completed_work_orders': completed_work_orders,
        'overdue_work_orders': overdue_work_orders,
        'work_order_status': work_order_status_json,
        'work_order_priority': work_order_priority_json,
        'recent_work_orders': recent_work_orders,
        'total_assets': total_assets,
        'operational_assets': operational_assets,
        'maintenance_assets': maintenance_assets,
        'out_of_service_assets': out_of_service_assets,
        'asset_status': asset_status_json,
        'asset_priority': asset_priority_json,
        'total_buildings': total_buildings,
        'completion_rate': round(completion_rate, 1),
        'mttr_hours': round(mttr_hours, 1),
        'mtbf_hours': round(mtbf_hours, 1),
        'pm_compliance_rate': round(pm_compliance_rate, 1),
        'total_labor_cost': total_labor_cost,
        'total_parts_cost': total_parts_cost,
        'total_cost': total_cost,
    }
    
    return render(request, 'dashboard/dashboard.html', context)

