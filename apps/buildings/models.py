"""
Building and location models for CMMS.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from mptt.models import MPTTModel, TreeForeignKey
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from apps.organizations.models import Organization


class Building(models.Model):
    """
    Building model for multi-building facilities.
    """
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="buildings",
        verbose_name=_("organization")
    )
    name = models.CharField(
        _("building name"),
        max_length=200
    )
    code = models.CharField(
        _("building code"),
        max_length=20,
        help_text=_("Short code for the building (e.g., BLDG-A)")
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    
    # Address information
    address = models.TextField(
        _("address"),
        blank=True
    )
    city = models.CharField(
        _("city"),
        max_length=100,
        blank=True
    )
    state = models.CharField(
        _("state/province"),
        max_length=100,
        blank=True
    )
    postal_code = models.CharField(
        _("postal code"),
        max_length=20,
        blank=True
    )
    country = models.CharField(
        _("country"),
        max_length=100,
        blank=True
    )
    
    # Building details
    building_type = models.CharField(
        _("building type"),
        max_length=50,
        choices=[
            ("office", _("Office")),
            ("warehouse", _("Warehouse")),
            ("manufacturing", _("Manufacturing")),
            ("retail", _("Retail")),
            ("residential", _("Residential")),
            ("healthcare", _("Healthcare")),
            ("education", _("Education")),
            ("hospitality", _("Hospitality")),
            ("other", _("Other")),
        ]
    )
    year_built = models.PositiveIntegerField(
        _("year built"),
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1800),
            MaxValueValidator(2030)
        ]
    )
    total_area = models.DecimalField(
        _("total area (sq ft)"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    number_of_floors = models.PositiveIntegerField(
        _("number of floors"),
        null=True,
        blank=True
    )
    
    # Contact information
    building_manager = models.CharField(
        _("building manager"),
        max_length=100,
        blank=True
    )
    manager_phone = models.CharField(
        _("manager phone"),
        max_length=20,
        blank=True
    )
    manager_email = models.EmailField(
        _("manager email"),
        blank=True
    )
    
    # Status
    is_active = models.BooleanField(
        _("active"),
        default=True
    )
    
    # Timestamps
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="created_buildings",
        verbose_name=_("created by")
    )

    class Meta:
        verbose_name = _("Building")
        verbose_name_plural = _("Buildings")
        db_table = "buildings_building"
        ordering = ["name"]
        unique_together = ["organization", "code"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"

    @property
    def full_address(self) -> str:
        """Return the full address as a single string."""
        parts = [
            self.address,
            self.city,
            self.state,
            self.postal_code,
            self.country
        ]
        return ", ".join(filter(None, parts))

    def get_absolute_url(self) -> str:
        """Return the absolute URL for this building."""
        return f"/buildings/{self.id}/"


class Floor(models.Model):
    """
    Floor model for buildings.
    """
    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE,
        related_name="floors",
        verbose_name=_("building")
    )
    number = models.IntegerField(
        _("floor number"),
        help_text=_("Floor number (negative for basement floors)")
    )
    name = models.CharField(
        _("floor name"),
        max_length=100,
        blank=True,
        help_text=_("Optional name for the floor (e.g., 'Ground Floor', 'Mezzanine')")
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    area = models.DecimalField(
        _("area (sq ft)"),
        max_digits=10,
        decimal_places=2,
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
        verbose_name = _("Floor")
        verbose_name_plural = _("Floors")
        db_table = "buildings_floor"
        ordering = ["building", "number"]
        unique_together = ["building", "number"]

    def __str__(self) -> str:
        if self.name:
            return f"{self.building.name} - {self.name} (Floor {self.number})"
        return f"{self.building.name} - Floor {self.number}"

    @property
    def display_name(self) -> str:
        """Return the display name for the floor."""
        return self.name or f"Floor {self.number}"


class Location(MPTTModel):
    """
    Hierarchical location model for rooms and areas.
    """
    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE,
        related_name="locations",
        verbose_name=_("building")
    )
    floor = models.ForeignKey(
        Floor,
        on_delete=models.CASCADE,
        related_name="locations",
        verbose_name=_("floor"),
        null=True,
        blank=True
    )
    parent = TreeForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name=_("parent location")
    )
    name = models.CharField(
        _("location name"),
        max_length=200
    )
    code = models.CharField(
        _("location code"),
        max_length=50,
        help_text=_("Short code for the location (e.g., ROOM-101)")
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    
    # Location details
    location_type = models.CharField(
        _("location type"),
        max_length=50,
        choices=[
            ("room", _("Room")),
            ("area", _("Area")),
            ("zone", _("Zone")),
            ("corridor", _("Corridor")),
            ("stairwell", _("Stairwell")),
            ("elevator", _("Elevator")),
            ("utility", _("Utility Room")),
            ("storage", _("Storage")),
            ("office", _("Office")),
            ("conference", _("Conference Room")),
            ("break", _("Break Room")),
            ("restroom", _("Restroom")),
            ("other", _("Other")),
        ]
    )
    area = models.DecimalField(
        _("area (sq ft)"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    capacity = models.PositiveIntegerField(
        _("capacity"),
        null=True,
        blank=True,
        help_text=_("Maximum occupancy capacity")
    )
    
    # Access information
    access_required = models.BooleanField(
        _("access required"),
        default=False,
        help_text=_("Requires special access permissions")
    )
    access_notes = models.TextField(
        _("access notes"),
        blank=True,
        help_text=_("Notes about access requirements")
    )
    
    # Status
    is_active = models.BooleanField(
        _("active"),
        default=True
    )
    
    # Timestamps
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="created_locations",
        verbose_name=_("created by")
    )

    class Meta:
        verbose_name = _("Location")
        verbose_name_plural = _("Locations")
        db_table = "buildings_location"
        ordering = ["building", "floor", "name"]
        unique_together = ["building", "code"]

    class MPTTMeta:
        order_insertion_by = ["name"]

    def __str__(self) -> str:
        return f"{self.building.name} - {self.get_full_path()}"

    def get_full_path(self) -> str:
        """Return the full hierarchical path for this location."""
        ancestors = self.get_ancestors(include_self=True)
        return " > ".join([ancestor.name for ancestor in ancestors])

    def get_absolute_url(self) -> str:
        """Return the absolute URL for this location."""
        return f"/buildings/{self.building.id}/locations/{self.id}/"

    @property
    def full_code(self) -> str:
        """Return the full code including building and floor."""
        parts = [self.building.code]
        if self.floor:
            parts.append(f"F{self.floor.number}")
        parts.append(self.code)
        return "-".join(parts)


class BuildingSystem(models.Model):
    """
    Building systems and infrastructure.
    """
    class SystemType(models.TextChoices):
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

    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE,
        related_name="systems",
        verbose_name=_("building")
    )
    name = models.CharField(
        _("system name"),
        max_length=200
    )
    system_type = models.CharField(
        _("system type"),
        max_length=20,
        choices=SystemType.choices
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    manufacturer = models.CharField(
        _("manufacturer"),
        max_length=100,
        blank=True
    )
    model = models.CharField(
        _("model"),
        max_length=100,
        blank=True
    )
    serial_number = models.CharField(
        _("serial number"),
        max_length=100,
        blank=True
    )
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
    is_active = models.BooleanField(
        _("active"),
        default=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Building System")
        verbose_name_plural = _("Building Systems")
        db_table = "buildings_building_system"
        ordering = ["building", "system_type", "name"]

    def __str__(self) -> str:
        return f"{self.building.name} - {self.name}"

    @property
    def is_under_warranty(self) -> bool:
        """Check if the system is still under warranty."""
        if not self.warranty_expiry:
            return False
        from django.utils import timezone
        return timezone.now().date() < self.warranty_expiry