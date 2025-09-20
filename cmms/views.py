from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q, Count, F
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import (
    Equipment, WorkOrder, MaintenanceType, Location, EquipmentCategory,
    SparePart, MaintenanceLog, MaintenanceSchedule, Vendor
)


def home(request):
    """Home page with dashboard overview"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Dashboard statistics
    total_equipment = Equipment.objects.count()
    operational_equipment = Equipment.objects.filter(status='operational').count()
    maintenance_equipment = Equipment.objects.filter(status='maintenance').count()
    overdue_maintenance = Equipment.objects.filter(
        next_maintenance_date__lt=timezone.now().date()
    ).count()
    
    open_work_orders = WorkOrder.objects.filter(status='open').count()
    in_progress_work_orders = WorkOrder.objects.filter(status='in_progress').count()
    overdue_work_orders = WorkOrder.objects.filter(
        scheduled_date__lt=timezone.now(),
        status__in=['open', 'in_progress']
    ).count()
    
    low_stock_parts = SparePart.objects.filter(
        current_stock__lte=F('minimum_stock')
    ).count()
    
    # Recent work orders
    recent_work_orders = WorkOrder.objects.select_related(
        'equipment', 'assigned_to'
    ).order_by('-created_at')[:5]
    
    context = {
        'total_equipment': total_equipment,
        'operational_equipment': operational_equipment,
        'maintenance_equipment': maintenance_equipment,
        'overdue_maintenance': overdue_maintenance,
        'open_work_orders': open_work_orders,
        'in_progress_work_orders': in_progress_work_orders,
        'overdue_work_orders': overdue_work_orders,
        'low_stock_parts': low_stock_parts,
        'recent_work_orders': recent_work_orders,
    }
    
    return render(request, 'cmms/dashboard.html', context)


def login_view(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'cmms/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    return redirect('login')


@login_required
def equipment_list(request):
    """List all equipment with filtering and search"""
    equipment_list = Equipment.objects.select_related('category', 'location', 'created_by')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        equipment_list = equipment_list.filter(
            Q(tag_number__icontains=search_query) |
            Q(name__icontains=search_query) |
            Q(serial_number__icontains=search_query) |
            Q(model__icontains=search_query) |
            Q(manufacturer__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        equipment_list = equipment_list.filter(status=status_filter)
    
    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        equipment_list = equipment_list.filter(category_id=category_filter)
    
    # Filter by location
    location_filter = request.GET.get('location', '')
    if location_filter:
        equipment_list = equipment_list.filter(location_id=location_filter)
    
    # Pagination
    paginator = Paginator(equipment_list, 20)
    page_number = request.GET.get('page')
    equipment = paginator.get_page(page_number)
    
    # Filter options
    categories = EquipmentCategory.objects.all()
    locations = Location.objects.all()
    
    context = {
        'equipment': equipment,
        'categories': categories,
        'locations': locations,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'location_filter': location_filter,
    }
    
    return render(request, 'cmms/equipment_list.html', context)


@login_required
def equipment_detail(request, equipment_id):
    """Detailed view of a specific equipment"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    work_orders = equipment.work_orders.all().order_by('-created_at')[:10]
    maintenance_logs = equipment.maintenance_logs.all().order_by('-performed_at')[:10]
    maintenance_schedules = equipment.maintenance_schedules.filter(is_active=True)
    
    context = {
        'equipment': equipment,
        'work_orders': work_orders,
        'maintenance_logs': maintenance_logs,
        'maintenance_schedules': maintenance_schedules,
    }
    
    return render(request, 'cmms/equipment_detail.html', context)


@login_required
def work_order_list(request):
    """List all work orders with filtering and search"""
    work_orders = WorkOrder.objects.select_related(
        'equipment', 'assigned_to', 'requested_by', 'maintenance_type'
    )
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        work_orders = work_orders.filter(
            Q(work_order_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(equipment__tag_number__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        work_orders = work_orders.filter(status=status_filter)
    
    # Filter by priority
    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        work_orders = work_orders.filter(priority=priority_filter)
    
    # Filter by assigned user
    assigned_filter = request.GET.get('assigned', '')
    if assigned_filter:
        work_orders = work_orders.filter(assigned_to_id=assigned_filter)
    
    # Pagination
    paginator = Paginator(work_orders, 20)
    page_number = request.GET.get('page')
    work_orders = paginator.get_page(page_number)
    
    # Filter options
    from django.contrib.auth.models import User
    users = User.objects.filter(is_active=True)
    
    context = {
        'work_orders': work_orders,
        'users': users,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'assigned_filter': assigned_filter,
    }
    
    return render(request, 'cmms/work_order_list.html', context)


@login_required
def work_order_detail(request, work_order_id):
    """Detailed view of a specific work order"""
    work_order = get_object_or_404(WorkOrder, id=work_order_id)
    tasks = work_order.tasks.all().order_by('order')
    parts_used = work_order.parts_used.all().select_related('spare_part')
    
    context = {
        'work_order': work_order,
        'tasks': tasks,
        'parts_used': parts_used,
    }
    
    return render(request, 'cmms/work_order_detail.html', context)


@login_required
def spare_parts_list(request):
    """List all spare parts with filtering and search"""
    parts = SparePart.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        parts = parts.filter(
            Q(part_number__icontains=search_query) |
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(manufacturer__icontains=search_query)
        )
    
    # Filter by low stock
    low_stock_filter = request.GET.get('low_stock', '')
    if low_stock_filter == 'true':
        parts = parts.filter(current_stock__lte=F('minimum_stock'))
    
    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        parts = parts.filter(category=category_filter)
    
    # Pagination
    paginator = Paginator(parts, 20)
    page_number = request.GET.get('page')
    parts = paginator.get_page(page_number)
    
    # Filter options
    categories = SparePart.objects.values_list('category', flat=True).distinct()
    categories = [cat for cat in categories if cat]  # Remove empty values
    
    context = {
        'parts': parts,
        'categories': categories,
        'search_query': search_query,
        'low_stock_filter': low_stock_filter,
        'category_filter': category_filter,
    }
    
    return render(request, 'cmms/spare_parts_list.html', context)
