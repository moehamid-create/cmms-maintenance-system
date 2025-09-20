"""
User and authentication models for CMMS.
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.organizations.models import Organization


class UserManager(BaseUserManager):
    """Custom user manager for email-based authentication."""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and return a regular user with an email and password."""
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Create and return a superuser with an email and password."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom user model for CMMS system.
    """
    email = models.EmailField(_("email address"), unique=True)
    first_name = models.CharField(_("first name"), max_length=150)
    last_name = models.CharField(_("last name"), max_length=150)
    phone = models.CharField(_("phone number"), max_length=20, blank=True)
    avatar = models.ImageField(_("avatar"), upload_to="avatars/", blank=True, null=True)
    is_verified = models.BooleanField(_("verified"), default=False)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    # Remove username field since we use email
    username = None
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
    
    objects = UserManager()

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        db_table = "accounts_user"

    def __str__(self) -> str:
        return f"{self.get_full_name()} ({self.email})"

    @property
    def full_name(self) -> str:
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}".strip()

    def get_full_name(self) -> str:
        """Return the user's full name."""
        return self.full_name

    def get_short_name(self) -> str:
        """Return the user's first name."""
        return self.first_name


class UserProfile(models.Model):
    """
    Extended user profile with CMMS-specific information.
    """
    class Role(models.TextChoices):
        ADMIN = "admin", _("Administrator")
        MAINTENANCE_MANAGER = "maintenance_manager", _("Maintenance Manager")
        TECHNICIAN = "technician", _("Technician")
        REQUESTER = "requester", _("Requester")
        VIEWER = "viewer", _("Viewer")

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name=_("user")
    )
    role = models.CharField(
        _("role"),
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER
    )
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="users",
        verbose_name=_("organization"),
        null=True,
        blank=True
    )
    employee_id = models.CharField(
        _("employee ID"),
        max_length=50,
        blank=True
    )
    department = models.CharField(
        _("department"),
        max_length=100,
        blank=True
    )
    job_title = models.CharField(
        _("job title"),
        max_length=100,
        blank=True
    )
    hire_date = models.DateField(
        _("hire date"),
        null=True,
        blank=True
    )
    emergency_contact_name = models.CharField(
        _("emergency contact name"),
        max_length=100,
        blank=True
    )
    emergency_contact_phone = models.CharField(
        _("emergency contact phone"),
        max_length=20,
        blank=True
    )
    timezone = models.CharField(
        _("timezone"),
        max_length=50,
        default="UTC"
    )
    language = models.CharField(
        _("language"),
        max_length=10,
        default="en"
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("User Profile")
        verbose_name_plural = _("User Profiles")
        db_table = "accounts_user_profile"

    def __str__(self) -> str:
        return f"{self.user.get_full_name()} - {self.get_role_display()}"

    @property
    def is_admin(self) -> bool:
        """Check if user is an administrator."""
        return self.role == self.Role.ADMIN

    @property
    def is_maintenance_manager(self) -> bool:
        """Check if user is a maintenance manager."""
        return self.role == self.Role.MAINTENANCE_MANAGER

    @property
    def is_technician(self) -> bool:
        """Check if user is a technician."""
        return self.role == self.Role.TECHNICIAN

    @property
    def is_requester(self) -> bool:
        """Check if user is a requester."""
        return self.role == self.Role.REQUESTER

    @property
    def is_viewer(self) -> bool:
        """Check if user is a viewer."""
        return self.role == self.Role.VIEWER

    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        if self.is_admin:
            return True
        
        # Define role-based permissions
        permissions_map = {
            self.Role.MAINTENANCE_MANAGER: [
                "view_asset", "add_asset", "change_asset", "delete_asset",
                "view_workorder", "add_workorder", "change_workorder", "delete_workorder",
                "view_maintenance", "add_maintenance", "change_maintenance", "delete_maintenance",
                "view_inventory", "add_inventory", "change_inventory", "delete_inventory",
                "view_vendor", "add_vendor", "change_vendor", "delete_vendor",
                "view_report", "add_report", "change_report", "delete_report",
            ],
            self.Role.TECHNICIAN: [
                "view_asset", "change_asset",
                "view_workorder", "change_workorder",
                "view_maintenance", "add_maintenance", "change_maintenance",
                "view_inventory", "change_inventory",
                "view_vendor",
            ],
            self.Role.REQUESTER: [
                "view_asset",
                "view_workorder", "add_workorder",
                "view_maintenance",
            ],
            self.Role.VIEWER: [
                "view_asset",
                "view_workorder",
                "view_maintenance",
                "view_inventory",
                "view_vendor",
            ],
        }
        
        return permission in permissions_map.get(self.role, [])


class UserPreference(models.Model):
    """
    User preferences for notifications and UI settings.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="preferences",
        verbose_name=_("user")
    )
    
    # Notification preferences
    email_notifications = models.BooleanField(
        _("email notifications"),
        default=True
    )
    sms_notifications = models.BooleanField(
        _("SMS notifications"),
        default=False
    )
    push_notifications = models.BooleanField(
        _("push notifications"),
        default=True
    )
    
    # Notification types
    notify_workorder_assigned = models.BooleanField(
        _("notify when work order assigned"),
        default=True
    )
    notify_workorder_status_change = models.BooleanField(
        _("notify on work order status change"),
        default=True
    )
    notify_workorder_comment = models.BooleanField(
        _("notify on work order comment"),
        default=True
    )
    notify_workorder_overdue = models.BooleanField(
        _("notify on work order overdue"),
        default=True
    )
    notify_pm_upcoming = models.BooleanField(
        _("notify on upcoming PM"),
        default=True
    )
    notify_pm_overdue = models.BooleanField(
        _("notify on overdue PM"),
        default=True
    )
    notify_low_stock = models.BooleanField(
        _("notify on low stock"),
        default=True
    )
    notify_vendor_cert_expiring = models.BooleanField(
        _("notify on vendor cert expiring"),
        default=True
    )
    
    # Digest preferences
    digest_mode = models.BooleanField(
        _("digest mode"),
        default=False
    )
    digest_frequency = models.CharField(
        _("digest frequency"),
        max_length=10,
        choices=[
            ("daily", _("Daily")),
            ("weekly", _("Weekly")),
            ("monthly", _("Monthly")),
        ],
        default="daily"
    )
    digest_hour = models.PositiveIntegerField(
        _("digest hour"),
        default=9
    )
    
    # UI preferences
    items_per_page = models.PositiveIntegerField(
        _("items per page"),
        default=20
    )
    default_dashboard = models.CharField(
        _("default dashboard"),
        max_length=50,
        choices=[
            ("overview", _("Overview")),
            ("workorders", _("Work Orders")),
            ("assets", _("Assets")),
            ("maintenance", _("Maintenance")),
        ],
        default="overview"
    )
    theme = models.CharField(
        _("theme"),
        max_length=20,
        choices=[
            ("light", _("Light")),
            ("dark", _("Dark")),
            ("auto", _("Auto")),
        ],
        default="light"
    )
    
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("User Preference")
        verbose_name_plural = _("User Preferences")
        db_table = "accounts_user_preference"

    def __str__(self) -> str:
        return f"{self.user.get_full_name()} Preferences"