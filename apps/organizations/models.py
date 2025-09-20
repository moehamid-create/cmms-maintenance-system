"""
Organization and multi-tenancy models for CMMS.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.accounts.models import User


class Organization(models.Model):
    """
    Organization model for multi-tenancy support.
    """
    name = models.CharField(
        _("organization name"),
        max_length=200,
        unique=True
    )
    slug = models.SlugField(
        _("slug"),
        max_length=200,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[a-z0-9-]+$',
                message=_("Slug can only contain lowercase letters, numbers, and hyphens.")
            )
        ]
    )
    description = models.TextField(
        _("description"),
        blank=True
    )
    logo = models.ImageField(
        _("logo"),
        upload_to="organizations/logos/",
        blank=True,
        null=True
    )
    
    # Contact information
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
    phone = models.CharField(
        _("phone"),
        max_length=20,
        blank=True
    )
    email = models.EmailField(
        _("email"),
        blank=True
    )
    website = models.URLField(
        _("website"),
        blank=True
    )
    
    # Settings
    timezone = models.CharField(
        _("timezone"),
        max_length=50,
        default="UTC"
    )
    currency = models.CharField(
        _("currency"),
        max_length=3,
        default="USD"
    )
    language = models.CharField(
        _("language"),
        max_length=10,
        default="en"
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
        related_name="created_organizations",
        verbose_name=_("created by")
    )

    class Meta:
        verbose_name = _("Organization")
        verbose_name_plural = _("Organizations")
        db_table = "organizations_organization"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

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
        """Return the absolute URL for this organization."""
        return f"/organizations/{self.slug}/"


class OrganizationSettings(models.Model):
    """
    Organization-specific settings and configuration.
    """
    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name="settings",
        verbose_name=_("organization")
    )
    
    # CMMS Settings
    work_order_prefix = models.CharField(
        _("work order prefix"),
        max_length=10,
        default="WO"
    )
    asset_prefix = models.CharField(
        _("asset prefix"),
        max_length=10,
        default="AST"
    )
    part_prefix = models.CharField(
        _("part prefix"),
        max_length=10,
        default="PRT"
    )
    
    # SLA Settings
    default_work_order_sla_hours = models.PositiveIntegerField(
        _("default work order SLA hours"),
        default=24
    )
    emergency_work_order_sla_hours = models.PositiveIntegerField(
        _("emergency work order SLA hours"),
        default=2
    )
    
    # Notification Settings
    notification_email_from = models.EmailField(
        _("notification email from"),
        default="noreply@cmms.com"
    )
    notification_sms_enabled = models.BooleanField(
        _("SMS notifications enabled"),
        default=False
    )
    
    # Report Settings
    report_retention_days = models.PositiveIntegerField(
        _("report retention days"),
        default=90
    )
    weekly_report_enabled = models.BooleanField(
        _("weekly report enabled"),
        default=True
    )
    monthly_report_enabled = models.BooleanField(
        _("monthly report enabled"),
        default=True
    )
    
    # Maintenance Settings
    pm_generation_hour = models.PositiveIntegerField(
        _("PM generation hour"),
        default=6
    )
    pm_overdue_check_minutes = models.PositiveIntegerField(
        _("PM overdue check minutes"),
        default=15
    )
    
    # Inventory Settings
    low_stock_threshold_percentage = models.PositiveIntegerField(
        _("low stock threshold percentage"),
        default=20
    )
    auto_reorder_enabled = models.BooleanField(
        _("auto reorder enabled"),
        default=False
    )
    
    # QR Code Settings
    qr_code_base_url = models.URLField(
        _("QR code base URL"),
        blank=True
    )
    
    # Timestamps
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Organization Settings")
        verbose_name_plural = _("Organization Settings")
        db_table = "organizations_organization_settings"

    def __str__(self) -> str:
        return f"{self.organization.name} Settings"

    def save(self, *args, **kwargs):
        """Save the organization settings."""
        if not self.pk:
            # Set default QR code base URL if not provided
            if not self.qr_code_base_url:
                self.qr_code_base_url = f"https://{self.organization.slug}.cmms.com"
        super().save(*args, **kwargs)


class OrganizationInvitation(models.Model):
    """
    Invitation model for inviting users to organizations.
    """
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        ACCEPTED = "accepted", _("Accepted")
        DECLINED = "declined", _("Declined")
        EXPIRED = "expired", _("Expired")

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="invitations",
        verbose_name=_("organization")
    )
    email = models.EmailField(
        _("email"),
        max_length=254
    )
    role = models.CharField(
        _("role"),
        max_length=20,
        choices=[
            ("admin", _("Administrator")),
            ("maintenance_manager", _("Maintenance Manager")),
            ("technician", _("Technician")),
            ("requester", _("Requester")),
            ("viewer", _("Viewer")),
        ]
    )
    status = models.CharField(
        _("status"),
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )
    token = models.CharField(
        _("token"),
        max_length=100,
        unique=True
    )
    expires_at = models.DateTimeField(
        _("expires at")
    )
    invited_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="sent_invitations",
        verbose_name=_("invited by")
    )
    accepted_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="accepted_invitations",
        verbose_name=_("accepted by"),
        null=True,
        blank=True
    )
    accepted_at = models.DateTimeField(
        _("accepted at"),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Organization Invitation")
        verbose_name_plural = _("Organization Invitations")
        db_table = "organizations_organization_invitation"
        unique_together = ["organization", "email"]

    def __str__(self) -> str:
        return f"{self.email} - {self.organization.name}"

    @property
    def is_expired(self) -> bool:
        """Check if the invitation has expired."""
        from django.utils import timezone
        return timezone.now() > self.expires_at

    def accept(self, user: "User") -> bool:
        """Accept the invitation for a user."""
        if self.status != self.Status.PENDING or self.is_expired:
            return False
        
        self.status = self.Status.ACCEPTED
        self.accepted_by = user
        self.accepted_at = timezone.now()
        self.save()
        
        # Create user profile
        from apps.accounts.models import UserProfile
        UserProfile.objects.create(
            user=user,
            role=self.role,
            organization=self.organization
        )
        
        return True

    def decline(self) -> bool:
        """Decline the invitation."""
        if self.status != self.Status.PENDING:
            return False
        
        self.status = self.Status.DECLINED
        self.save()
        return True