"""
Asset management models for CMMS.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.organizations.models import Organization
    from apps.buildings.models import Building, Location
    from apps.accounts.models import User


class AssetCategory(models.Model):
    """
    Asset categories for organizing different types of equipment.
    """
    class CategoryType(models.TextChoices):
        HVAC = "hvac", _("HVAC")
        ELECTRICAL = "electrical", _("Electrical")
        PLUMBING = "plumbing", _("Plumbing")
        ELEVATOR = "elevator", _("Elevator")
        FIRE_SAFETY = "fire_safety", _("Fire Safety")
        ACCESS_CONTROL = "access_control", _("Access Control")
        LIGHTING = "lighting", _("Lighting")
        ROOFING = "roofing", _("Roofing")
        FACADE = "facade", _("Facade")
        PARKING = "parking", _("Parking")
        LANDSCAPING = "landscaping", _("Landscaping")
        CLEANING = "cleaning", _("Cleaning")
        OTHER = "other", _("Other")

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="asset_categories",
        verbose_name=_("organization")
    )
    name = models.CharField(
        _("category name"),
        max_length=100
    )
    category_type = models.CharField(
        _("category type"),
        max_length=20,
        choices=CategoryType.choices
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name=_("parent category")
    )
    is_active = models.BooleanField(
        _("active"),
        default=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Asset Category")
        verbose_name_plural = _("Asset Categories")
        db_table = "assets_asset_category"
        ordering = ["organization", "name"]
        unique_together = ["organization", "name"]

    def __str__(self) -> str:
        return f"{self.organization.name} - {self.name}"


class Asset(models.Model):
    """
    Main asset/equipment model for CMMS.
    """
    class Status(models.TextChoices):
        OPERATIONAL = "operational", _("Operational")
        OUT_OF_SERVICE = "out_of_service", _("Out of Service")
        MAINTENANCE = "maintenance", _("Under Maintenance")
        RETIRED = "retired", _("Retired")

    class Priority(models.TextChoices):
        LOW = "low", _("Low")
        MEDIUM = "medium", _("Medium")
        HIGH = "high", _("High")
        CRITICAL = "critical", _("Critical")

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="assets",
        verbose_name=_("organization")
    )
    building = models.ForeignKey(
        "buildings.Building",
        on_delete=models.CASCADE,
        related_name="assets",
        verbose_name=_("building")
    )
    location = models.ForeignKey(
        "buildings.Location",
        on_delete=models.CASCADE,
        related_name="assets",
        verbose_name=_("location"),
        null=True,
        blank=True
    )
    category = models.ForeignKey(
        AssetCategory,
        on_delete=models.PROTECT,
        related_name="assets",
        verbose_name=_("category")
    )
    
    # Basic Information
    name = models.CharField(
        _("asset name"),
        max_length=200
    )
    tag_number = models.CharField(
        _("tag number"),
        max_length=50,
        unique=True
    )
    serial_number = models.CharField(
        _("serial number"),
        max_length=100,
        blank=True
    )
    model = models.CharField(
        _("model"),
        max_length=100,
        blank=True
    )
    manufacturer = models.CharField(
        _("manufacturer"),
        max_length=100,
        blank=True
    )
    
    # Status and Priority
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=Status.choices,
        default=Status.OPERATIONAL
    )
    priority = models.CharField(
        _("priority"),
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    
    # Dates
    installation_date = models.DateField(
        _("installation date"),
        null=True,
        blank=True
    )
    warranty_expiry = models.DateField(
        _("warranty expiry"),
        null=True,
        blank=True
    )
    last_maintenance_date = models.DateField(
        _("last maintenance date"),
        null=True,
        blank=True
    )
    next_maintenance_date = models.DateField(
        _("next maintenance date"),
        null=True,
        blank=True
    )
    
    # Financial Information
    purchase_cost = models.DecimalField(
        _("purchase cost"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    current_value = models.DecimalField(
        _("current value"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Additional Information
    description = models.TextField(
        _("description"),
        blank=True
    )
    specifications = models.JSONField(
        _("specifications"),
        default=dict,
        blank=True
    )
    image = models.ImageField(
        _("image"),
        upload_to="assets/images/",
        null=True,
        blank=True
    )
    
    # QR Code
    qr_code = models.ImageField(
        _("QR code"),
        upload_to="assets/qr_codes/",
        null=True,
        blank=True
    )
    
    # Metadata
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="created_assets",
        verbose_name=_("created by")
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Asset")
        verbose_name_plural = _("Assets")
        db_table = "assets_asset"
        ordering = ["tag_number"]
        unique_together = ["organization", "tag_number"]

    def __str__(self) -> str:
        return f"{self.tag_number} - {self.name}"

    @property
    def is_overdue_maintenance(self) -> bool:
        """Check if the asset is overdue for maintenance."""
        if not self.next_maintenance_date:
            return False
        from django.utils import timezone
        return timezone.now().date() > self.next_maintenance_date

    @property
    def is_under_warranty(self) -> bool:
        """Check if the asset is still under warranty."""
        if not self.warranty_expiry:
            return False
        from django.utils import timezone
        return timezone.now().date() < self.warranty_expiry

    def get_absolute_url(self) -> str:
        """Return the absolute URL for this asset."""
        return f"/assets/{self.id}/"


class AssetMeter(models.Model):
    """
    Asset meter readings for usage-based maintenance.
    """
    class MeterType(models.TextChoices):
        HOURS = "hours", _("Operating Hours")
        MILES = "miles", _("Miles")
        CYCLES = "cycles", _("Cycles")
        UNITS = "units", _("Units Produced")
        OTHER = "other", _("Other")

    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name="meters",
        verbose_name=_("asset")
    )
    name = models.CharField(
        _("meter name"),
        max_length=100
    )
    meter_type = models.CharField(
        _("meter type"),
        max_length=10,
        choices=MeterType.choices
    )
    unit = models.CharField(
        _("unit"),
        max_length=20,
        help_text=_("Unit of measurement (e.g., hours, miles, cycles)")
    )
    current_reading = models.DecimalField(
        _("current reading"),
        max_digits=15,
        decimal_places=2,
        default=0
    )
    last_reading_date = models.DateTimeField(
        _("last reading date"),
        null=True,
        blank=True
    )
    is_active = models.BooleanField(
        _("active"),
        default=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Asset Meter")
        verbose_name_plural = _("Asset Meters")
        db_table = "assets_asset_meter"
        ordering = ["asset", "name"]

    def __str__(self) -> str:
        return f"{self.asset.tag_number} - {self.name}"


class AssetAttachment(models.Model):
    """
    Asset attachments and documents.
    """
    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name=_("asset")
    )
    name = models.CharField(
        _("attachment name"),
        max_length=200
    )
    file = models.FileField(
        _("file"),
        upload_to="assets/attachments/"
    )
    file_type = models.CharField(
        _("file type"),
        max_length=50,
        blank=True
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="uploaded_attachments",
        verbose_name=_("uploaded by")
    )
    uploaded_at = models.DateTimeField(_("uploaded at"), auto_now_add=True)

    class Meta:
        verbose_name = _("Asset Attachment")
        verbose_name_plural = _("Asset Attachments")
        db_table = "assets_asset_attachment"
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return f"{self.asset.tag_number} - {self.name}"