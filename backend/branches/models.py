from django.conf import settings
from django.db import models

from common.models import TimeStampedUUIDModel


class BranchStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    CLOSED = "closed", "Closed"


class Branch(TimeStampedUUIDModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="branches",
    )
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=150)
    address_line1 = models.TextField(null=True, blank=True)
    address_line2 = models.TextField(null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    pincode = models.CharField(max_length=20, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=BranchStatus.choices, default=BranchStatus.ACTIVE)
    created_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_branches",
    )

    class Meta:
        db_table = "branches"
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uniq_branch_code_per_org"),
        ]
        indexes = [
            models.Index(fields=["organization"], name="idx_branches_org"),
            models.Index(fields=["status"], name="idx_branches_status"),
            models.Index(fields=["organization", "is_primary"], name="idx_branches_primary"),
        ]

    def __str__(self):
        return f"{self.organization.name} - {self.name}"


class BranchSettings(models.Model):
    branch = models.OneToOneField(Branch, on_delete=models.CASCADE, primary_key=True, related_name="settings")
    qr_ordering_enabled = models.BooleanField(default=True)
    kitchen_display_enabled = models.BooleanField(default=True)
    printer_enabled = models.BooleanField(default=True)
    tax_mode = models.CharField(max_length=20, default="gst")
    currency_code = models.CharField(max_length=3, default="INR")
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "branch_settings"

    def __str__(self):
        return f"Settings for {self.branch.name}"