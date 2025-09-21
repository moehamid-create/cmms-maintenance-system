"""
Inventory models for CMMS system.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class PartCategory(models.Model):
    """Categories for parts and inventory items."""
    
    name = models.CharField(max_length=200, verbose_name=_("Category Name"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_("Parent Category")
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='part_categories',
        verbose_name=_("Organization")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Part Category")
        verbose_name_plural = _("Part Categories")
        ordering = ['name']
        unique_together = ['name', 'organization']

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Part(models.Model):
    """Parts and inventory items."""
    
    PART_TYPES = [
        ('consumable', _('Consumable')),
        ('repairable', _('Repairable')),
        ('disposable', _('Disposable')),
        ('tool', _('Tool')),
        ('equipment', _('Equipment')),
    ]
    
    UNIT_TYPES = [
        ('each', _('Each')),
        ('box', _('Box')),
        ('case', _('Case')),
        ('pallet', _('Pallet')),
        ('meter', _('Meter')),
        ('liter', _('Liter')),
        ('kilogram', _('Kilogram')),
        ('pound', _('Pound')),
    ]
    
    part_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("Part Number")
    )
    name = models.CharField(max_length=200, verbose_name=_("Part Name"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    category = models.ForeignKey(
        PartCategory,
        on_delete=models.CASCADE,
        related_name='parts',
        verbose_name=_("Category")
    )
    part_type = models.CharField(
        max_length=20,
        choices=PART_TYPES,
        default='consumable',
        verbose_name=_("Part Type")
    )
    unit_type = models.CharField(
        max_length=20,
        choices=UNIT_TYPES,
        default='each',
        verbose_name=_("Unit Type")
    )
    manufacturer = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Manufacturer")
    )
    model_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Model Number")
    )
    serial_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Serial Number")
    )
    barcode = models.CharField(
        max_length=100,
        blank=True,
        unique=True,
        null=True,
        verbose_name=_("Barcode")
    )
    cost_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Cost Per Unit")
    )
    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Selling Price")
    )
    min_stock_level = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Minimum Stock Level")
    )
    max_stock_level = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Maximum Stock Level")
    )
    reorder_point = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Reorder Point")
    )
    reorder_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Reorder Quantity")
    )
    current_stock = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Current Stock")
    )
    reserved_stock = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Reserved Stock")
    )
    available_stock = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Available Stock")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Part")
        verbose_name_plural = _("Parts")
        ordering = ['part_number']
        indexes = [
            models.Index(fields=['part_number']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['current_stock']),
        ]

    def __str__(self):
        return f"{self.part_number} - {self.name}"

    def save(self, *args, **kwargs):
        """Update available stock when saving."""
        self.available_stock = max(0, self.current_stock - self.reserved_stock)
        super().save(*args, **kwargs)

    @property
    def is_low_stock(self):
        """Check if part is at low stock level."""
        return self.current_stock <= self.min_stock_level

    @property
    def is_reorder_needed(self):
        """Check if part needs reordering."""
        return self.current_stock <= self.reorder_point

    @property
    def stock_value(self):
        """Calculate total stock value."""
        return self.current_stock * self.cost_per_unit


class Location(models.Model):
    """Storage locations for parts."""
    
    LOCATION_TYPES = [
        ('warehouse', _('Warehouse')),
        ('storage_room', _('Storage Room')),
        ('tool_room', _('Tool Room')),
        ('shelf', _('Shelf')),
        ('bin', _('Bin')),
        ('cabinet', _('Cabinet')),
    ]
    
    name = models.CharField(max_length=200, verbose_name=_("Location Name"))
    code = models.CharField(
        max_length=50,
        verbose_name=_("Location Code")
    )
    location_type = models.CharField(
        max_length=20,
        choices=LOCATION_TYPES,
        default='warehouse',
        verbose_name=_("Location Type")
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_("Parent Location")
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='inventory_locations',
        verbose_name=_("Organization")
    )
    building = models.ForeignKey(
        'buildings.Building',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inventory_locations',
        verbose_name=_("Building")
    )
    floor = models.ForeignKey(
        'buildings.Floor',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='inventory_locations',
        verbose_name=_("Floor")
    )
    address = models.TextField(blank=True, verbose_name=_("Address"))
    capacity = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Capacity"),
        help_text=_("Maximum number of items this location can hold")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Location")
        verbose_name_plural = _("Locations")
        ordering = ['name']
        unique_together = ['code', 'organization']

    def __str__(self):
        return f"{self.name} ({self.code})"


class PartLocation(models.Model):
    """Association between parts and storage locations."""
    
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='locations',
        verbose_name=_("Part")
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='parts',
        verbose_name=_("Location")
    )
    quantity = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Quantity")
    )
    min_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Minimum Quantity")
    )
    max_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Maximum Quantity")
    )
    is_primary = models.BooleanField(
        default=False,
        verbose_name=_("Is Primary Location")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Part Location")
        verbose_name_plural = _("Part Locations")
        unique_together = ['part', 'location']
        ordering = ['part', 'location']

    def __str__(self):
        return f"{self.part.name} at {self.location.name}"


class Transaction(models.Model):
    """Inventory transactions (receipts, issues, adjustments)."""
    
    TRANSACTION_TYPES = [
        ('receipt', _('Receipt')),
        ('issue', _('Issue')),
        ('adjustment', _('Adjustment')),
        ('transfer', _('Transfer')),
        ('return', _('Return')),
        ('write_off', _('Write Off')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("Transaction Number")
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TRANSACTION_TYPES,
        verbose_name=_("Transaction Type")
    )
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_("Part")
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_("Location")
    )
    quantity = models.IntegerField(
        verbose_name=_("Quantity"),
        help_text=_("Positive for receipts, negative for issues")
    )
    unit_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Unit Cost")
    )
    total_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Total Cost")
    )
    work_order = models.ForeignKey(
        'workorders.WorkOrder',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_transactions',
        verbose_name=_("Work Order")
    )
    reference_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Reference Number")
    )
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_transactions',
        verbose_name=_("Created By")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("Transaction")
        verbose_name_plural = _("Transactions")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['transaction_type', 'created_at']),
            models.Index(fields=['part', 'created_at']),
            models.Index(fields=['work_order']),
        ]

    def __str__(self):
        return f"{self.transaction_number} - {self.part.name}"

    def save(self, *args, **kwargs):
        """Calculate total cost and update part stock."""
        self.total_cost = abs(self.quantity) * self.unit_cost
        
        # Update part stock
        if self.transaction_type in ['receipt', 'return']:
            self.part.current_stock += abs(self.quantity)
        elif self.transaction_type in ['issue', 'write_off']:
            self.part.current_stock -= abs(self.quantity)
        elif self.transaction_type == 'adjustment':
            self.part.current_stock += self.quantity
        
        self.part.save()
        super().save(*args, **kwargs)


class PurchaseOrder(models.Model):
    """Purchase orders for inventory items."""
    
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('pending', _('Pending')),
        ('approved', _('Approved')),
        ('ordered', _('Ordered')),
        ('received', _('Received')),
        ('cancelled', _('Cancelled')),
    ]
    
    po_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("PO Number")
    )
    vendor = models.ForeignKey(
        'vendors.Vendor',
        on_delete=models.CASCADE,
        related_name='purchase_orders',
        verbose_name=_("Vendor")
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_("Status")
    )
    order_date = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Order Date")
    )
    expected_delivery = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Expected Delivery")
    )
    actual_delivery = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Actual Delivery")
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Total Amount")
    )
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_purchase_orders',
        verbose_name=_("Created By")
    )
    approved_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_purchase_orders',
        verbose_name=_("Approved By")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Purchase Order")
        verbose_name_plural = _("Purchase Orders")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'order_date']),
            models.Index(fields=['vendor', 'status']),
        ]

    def __str__(self):
        return f"{self.po_number} - {self.vendor.name}"

    def generate_po_number(self):
        """Generate unique PO number."""
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        return f"PO-{timestamp}"

    def save(self, *args, **kwargs):
        if not self.po_number:
            self.po_number = self.generate_po_number()
        super().save(*args, **kwargs)


class PurchaseOrderItem(models.Model):
    """Items in purchase orders."""
    
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_("Purchase Order")
    )
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='purchase_order_items',
        verbose_name=_("Part")
    )
    quantity_ordered = models.PositiveIntegerField(
        verbose_name=_("Quantity Ordered")
    )
    quantity_received = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Quantity Received")
    )
    unit_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Unit Cost")
    )
    total_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Total Cost")
    )
    notes = models.TextField(blank=True, verbose_name=_("Notes"))

    class Meta:
        verbose_name = _("Purchase Order Item")
        verbose_name_plural = _("Purchase Order Items")
        unique_together = ['purchase_order', 'part']
        ordering = ['purchase_order', 'part']

    def __str__(self):
        return f"{self.purchase_order.po_number} - {self.part.name}"

    def save(self, *args, **kwargs):
        """Calculate total cost."""
        self.total_cost = self.quantity_ordered * self.unit_cost
        super().save(*args, **kwargs)


class StockAlert(models.Model):
    """Stock level alerts and notifications."""
    
    ALERT_TYPES = [
        ('low_stock', _('Low Stock')),
        ('out_of_stock', _('Out of Stock')),
        ('overstock', _('Overstock')),
        ('reorder', _('Reorder Required')),
    ]
    
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='stock_alerts',
        verbose_name=_("Part")
    )
    alert_type = models.CharField(
        max_length=20,
        choices=ALERT_TYPES,
        verbose_name=_("Alert Type")
    )
    current_stock = models.PositiveIntegerField(
        verbose_name=_("Current Stock")
    )
    threshold = models.PositiveIntegerField(
        verbose_name=_("Threshold")
    )
    message = models.TextField(verbose_name=_("Message"))
    is_resolved = models.BooleanField(
        default=False,
        verbose_name=_("Is Resolved")
    )
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Resolved At")
    )
    resolved_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_stock_alerts',
        verbose_name=_("Resolved By")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("Stock Alert")
        verbose_name_plural = _("Stock Alerts")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['part', 'is_resolved']),
            models.Index(fields=['alert_type', 'is_resolved']),
        ]

    def __str__(self):
        return f"{self.part.name} - {self.get_alert_type_display()}"

    def resolve(self, resolved_by=None):
        """Mark alert as resolved."""
        self.is_resolved = True
        self.resolved_at = timezone.now()
        self.resolved_by = resolved_by
        self.save()