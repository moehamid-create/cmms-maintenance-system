"""
Vendor models for CMMS system.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal


class Vendor(models.Model):
    """Vendor information and contact details."""
    
    VENDOR_TYPES = [
        ('supplier', _('Supplier')),
        ('contractor', _('Contractor')),
        ('service_provider', _('Service Provider')),
        ('manufacturer', _('Manufacturer')),
        ('distributor', _('Distributor')),
    ]
    
    STATUS_CHOICES = [
        ('active', _('Active')),
        ('inactive', _('Inactive')),
        ('suspended', _('Suspended')),
        ('blacklisted', _('Blacklisted')),
    ]
    
    name = models.CharField(max_length=200, verbose_name=_("Vendor Name"))
    vendor_code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Vendor Code")
    )
    vendor_type = models.CharField(
        max_length=20,
        choices=VENDOR_TYPES,
        default='supplier',
        verbose_name=_("Vendor Type")
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name=_("Status")
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='vendors',
        verbose_name=_("Organization")
    )
    contact_person = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Contact Person")
    )
    email = models.EmailField(blank=True, verbose_name=_("Email"))
    phone = models.CharField(max_length=50, blank=True, verbose_name=_("Phone"))
    website = models.URLField(blank=True, verbose_name=_("Website"))
    address = models.TextField(blank=True, verbose_name=_("Address"))
    city = models.CharField(max_length=100, blank=True, verbose_name=_("City"))
    state = models.CharField(max_length=100, blank=True, verbose_name=_("State"))
    postal_code = models.CharField(max_length=20, blank=True, verbose_name=_("Postal Code"))
    country = models.CharField(max_length=100, blank=True, verbose_name=_("Country"))
    tax_id = models.CharField(max_length=50, blank=True, verbose_name=_("Tax ID"))
    payment_terms = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Payment Terms")
    )
    credit_limit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Credit Limit")
    )
    rating = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name=_("Rating")
    )
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Vendor")
        verbose_name_plural = _("Vendors")
        ordering = ['name']
        indexes = [
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['vendor_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.name} ({self.vendor_code})"


class VendorContact(models.Model):
    """Vendor contact information."""
    
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='contacts',
        verbose_name=_("Vendor")
    )
    name = models.CharField(max_length=200, verbose_name=_("Contact Name"))
    position = models.CharField(max_length=100, blank=True, verbose_name=_("Position"))
    email = models.EmailField(blank=True, verbose_name=_("Email"))
    phone = models.CharField(max_length=50, blank=True, verbose_name=_("Phone"))
    mobile = models.CharField(max_length=50, blank=True, verbose_name=_("Mobile"))
    is_primary = models.BooleanField(default=False, verbose_name=_("Is Primary"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Vendor Contact")
        verbose_name_plural = _("Vendor Contacts")
        ordering = ['vendor', 'name']

    def __str__(self):
        return f"{self.name} - {self.vendor.name}"


class Contract(models.Model):
    """Vendor contracts and agreements."""
    
    CONTRACT_TYPES = [
        ('service', _('Service Contract')),
        ('supply', _('Supply Contract')),
        ('maintenance', _('Maintenance Contract')),
        ('consulting', _('Consulting Contract')),
        ('other', _('Other')),
    ]
    
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('active', _('Active')),
        ('expired', _('Expired')),
        ('terminated', _('Terminated')),
        ('renewed', _('Renewed')),
    ]
    
    contract_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("Contract Number")
    )
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='contracts',
        verbose_name=_("Vendor")
    )
    contract_type = models.CharField(
        max_length=20,
        choices=CONTRACT_TYPES,
        default='service',
        verbose_name=_("Contract Type")
    )
    title = models.CharField(max_length=200, verbose_name=_("Contract Title"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    start_date = models.DateField(verbose_name=_("Start Date"))
    end_date = models.DateField(verbose_name=_("End Date"))
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_("Status")
    )
    total_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name=_("Total Value")
    )
    currency = models.CharField(
        max_length=3,
        default='USD',
        verbose_name=_("Currency")
    )
    payment_terms = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Payment Terms")
    )
    renewal_terms = models.TextField(blank=True, verbose_name=_("Renewal Terms"))
    termination_clause = models.TextField(blank=True, verbose_name=_("Termination Clause"))
    contract_file = models.FileField(
        upload_to='contracts/',
        blank=True,
        null=True,
        verbose_name=_("Contract File")
    )
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_contracts',
        verbose_name=_("Created By")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Contract")
        verbose_name_plural = _("Contracts")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['vendor', 'status']),
            models.Index(fields=['contract_type', 'status']),
            models.Index(fields=['start_date', 'end_date']),
        ]

    def __str__(self):
        return f"{self.contract_number} - {self.title}"

    @property
    def is_active(self):
        """Check if contract is currently active."""
        today = timezone.now().date()
        return (self.status == 'active' and 
                self.start_date <= today <= self.end_date)

    @property
    def days_until_expiry(self):
        """Calculate days until contract expires."""
        if self.status != 'active':
            return None
        today = timezone.now().date()
        if self.end_date > today:
            return (self.end_date - today).days
        return 0


class ServiceLevelAgreement(models.Model):
    """Service Level Agreements for vendors."""
    
    PRIORITY_LEVELS = [
        ('low', _('Low')),
        ('medium', _('Medium')),
        ('high', _('High')),
        ('critical', _('Critical')),
    ]
    
    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name='slas',
        verbose_name=_("Contract")
    )
    service_name = models.CharField(max_length=200, verbose_name=_("Service Name"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    priority_level = models.CharField(
        max_length=20,
        choices=PRIORITY_LEVELS,
        default='medium',
        verbose_name=_("Priority Level")
    )
    response_time_hours = models.PositiveIntegerField(
        verbose_name=_("Response Time (Hours)")
    )
    resolution_time_hours = models.PositiveIntegerField(
        verbose_name=_("Resolution Time (Hours)")
    )
    availability_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=99.0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name=_("Availability Percentage")
    )
    penalty_per_incident = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Penalty per Incident")
    )
    measurement_period = models.CharField(
        max_length=50,
        default='monthly',
        verbose_name=_("Measurement Period")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Service Level Agreement")
        verbose_name_plural = _("Service Level Agreements")
        ordering = ['contract', 'service_name']

    def __str__(self):
        return f"{self.service_name} - {self.contract.contract_number}"


class VendorPerformance(models.Model):
    """Vendor performance tracking and metrics."""
    
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='performance_records',
        verbose_name=_("Vendor")
    )
    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name='performance_records',
        null=True,
        blank=True,
        verbose_name=_("Contract")
    )
    period_start = models.DateField(verbose_name=_("Period Start"))
    period_end = models.DateField(verbose_name=_("Period End"))
    
    # Performance Metrics
    on_time_delivery_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name=_("On-Time Delivery Rate (%)")
    )
    quality_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name=_("Quality Rating (1-5)")
    )
    response_time_avg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        verbose_name=_("Average Response Time (Hours)")
    )
    resolution_time_avg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        verbose_name=_("Average Resolution Time (Hours)")
    )
    availability_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name=_("Availability Percentage")
    )
    
    # Financial Metrics
    total_orders = models.PositiveIntegerField(default=0, verbose_name=_("Total Orders"))
    total_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name=_("Total Value")
    )
    cost_savings = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name=_("Cost Savings")
    )
    
    # Issues and Penalties
    incidents_count = models.PositiveIntegerField(default=0, verbose_name=_("Incidents Count"))
    penalties_applied = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Penalties Applied")
    )
    
    # Overall Rating
    overall_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name=_("Overall Rating (1-5)")
    )
    
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    evaluated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vendor_evaluations',
        verbose_name=_("Evaluated By")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Vendor Performance")
        verbose_name_plural = _("Vendor Performance Records")
        ordering = ['-period_end', 'vendor']
        unique_together = ['vendor', 'period_start', 'period_end']

    def __str__(self):
        return f"{self.vendor.name} - {self.period_start} to {self.period_end}"

    @property
    def performance_score(self):
        """Calculate overall performance score."""
        # Weighted average of key metrics
        weights = {
            'on_time_delivery': 0.25,
            'quality': 0.25,
            'response_time': 0.20,
            'availability': 0.30
        }
        
        # Normalize response time (lower is better)
        response_score = max(0, 5 - (self.response_time_avg / 24))  # Convert hours to days
        
        score = (
            (self.on_time_delivery_rate / 100) * 5 * weights['on_time_delivery'] +
            self.quality_rating * weights['quality'] +
            response_score * weights['response_time'] +
            (self.availability_percentage / 100) * 5 * weights['availability']
        )
        
        return round(score, 2)