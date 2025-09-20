from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal


class Location(models.Model):
    """Represents physical locations where equipment is installed"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class EquipmentCategory(models.Model):
    """Categories for organizing equipment types"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent_category = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Equipment Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Equipment(models.Model):
    """Main equipment/asset model"""
    STATUS_CHOICES = [
        ('operational', 'Operational'),
        ('out_of_service', 'Out of Service'),
        ('maintenance', 'Under Maintenance'),
        ('retired', 'Retired'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    # Basic Information
    name = models.CharField(max_length=200)
    tag_number = models.CharField(max_length=50, unique=True)
    serial_number = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    
    # Classification
    category = models.ForeignKey(EquipmentCategory, on_delete=models.PROTECT)
    location = models.ForeignKey(Location, on_delete=models.PROTECT)
    
    # Status and Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='operational')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Dates
    installation_date = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)
    last_maintenance_date = models.DateField(null=True, blank=True)
    next_maintenance_date = models.DateField(null=True, blank=True)
    
    # Financial
    purchase_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    current_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Additional Information
    description = models.TextField(blank=True)
    specifications = models.JSONField(default=dict, blank=True)
    image = models.ImageField(upload_to='equipment_images/', null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_equipment')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['tag_number']
        verbose_name_plural = "Equipment"

    def __str__(self):
        return f"{self.tag_number} - {self.name}"

    @property
    def is_overdue_maintenance(self):
        """Check if equipment is overdue for maintenance"""
        if self.next_maintenance_date:
            return self.next_maintenance_date < timezone.now().date()
        return False


class MaintenanceType(models.Model):
    """Types of maintenance activities"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    frequency_days = models.PositiveIntegerField(help_text="Days between maintenance cycles")
    estimated_duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class WorkOrder(models.Model):
    """Work orders for maintenance tasks"""
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('on_hold', 'On Hold'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
        ('emergency', 'Emergency'),
    ]

    # Basic Information
    title = models.CharField(max_length=200)
    description = models.TextField()
    work_order_number = models.CharField(max_length=50, unique=True)
    
    # Equipment and Maintenance
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='work_orders')
    maintenance_type = models.ForeignKey(MaintenanceType, on_delete=models.PROTECT, null=True, blank=True)
    
    # Status and Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Assignment
    assigned_to = models.ForeignKey(User, on_delete=models.PROTECT, related_name='assigned_work_orders', null=True, blank=True)
    requested_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='requested_work_orders')
    
    # Scheduling
    scheduled_date = models.DateTimeField(null=True, blank=True)
    started_date = models.DateTimeField(null=True, blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    estimated_duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    actual_duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Costs
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Additional Information
    notes = models.TextField(blank=True)
    resolution_notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"WO-{self.work_order_number}: {self.title}"

    @property
    def is_overdue(self):
        """Check if work order is overdue"""
        if self.scheduled_date and self.status in ['open', 'in_progress']:
            return self.scheduled_date < timezone.now()
        return False


class MaintenanceTask(models.Model):
    """Individual tasks within a work order"""
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    completed_by = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.work_order.work_order_number} - {self.title}"


class SparePart(models.Model):
    """Spare parts inventory"""
    name = models.CharField(max_length=200)
    part_number = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    supplier = models.CharField(max_length=100, blank=True)
    
    # Inventory
    current_stock = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Equipment Compatibility
    compatible_equipment = models.ManyToManyField(Equipment, blank=True, related_name='compatible_parts')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.part_number} - {self.name}"

    @property
    def is_low_stock(self):
        """Check if part is below minimum stock level"""
        return self.current_stock <= self.minimum_stock


class WorkOrderPart(models.Model):
    """Parts used in work orders"""
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='parts_used')
    spare_part = models.ForeignKey(SparePart, on_delete=models.PROTECT)
    quantity_used = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ['work_order', 'spare_part']

    def __str__(self):
        return f"{self.work_order.work_order_number} - {self.spare_part.name}"

    def save(self, *args, **kwargs):
        if self.unit_cost and self.quantity_used:
            self.total_cost = self.unit_cost * self.quantity_used
        super().save(*args, **kwargs)


class MaintenanceSchedule(models.Model):
    """Scheduled maintenance for equipment"""
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='maintenance_schedules')
    maintenance_type = models.ForeignKey(MaintenanceType, on_delete=models.CASCADE)
    frequency_days = models.PositiveIntegerField()
    last_performed = models.DateTimeField(null=True, blank=True)
    next_due = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['next_due']

    def __str__(self):
        return f"{self.equipment.tag_number} - {self.maintenance_type.name}"

    def save(self, *args, **kwargs):
        if self.last_performed and not self.next_due:
            from datetime import timedelta
            self.next_due = self.last_performed + timedelta(days=self.frequency_days)
        super().save(*args, **kwargs)


class MaintenanceLog(models.Model):
    """Log of maintenance activities performed"""
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='maintenance_logs')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.SET_NULL, null=True, blank=True)
    performed_by = models.ForeignKey(User, on_delete=models.PROTECT)
    maintenance_type = models.ForeignKey(MaintenanceType, on_delete=models.PROTECT)
    performed_at = models.DateTimeField(default=timezone.now)
    duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    description = models.TextField()
    notes = models.TextField(blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ['-performed_at']

    def __str__(self):
        return f"{self.equipment.tag_number} - {self.maintenance_type.name} - {self.performed_at.date()}"


class Vendor(models.Model):
    """Vendors/suppliers for parts and services"""
    name = models.CharField(max_length=200, unique=True)
    contact_person = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
