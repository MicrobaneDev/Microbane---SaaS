import uuid

from django.conf import settings
from django.db import models
from django.utils.text import slugify

from common.models import TimeStampedUUIDModel

class OrganizationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    INACTIVE = "inactive", "Inactive"

class Organization(TimeStampedUUIDModel):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    legal_name = models.CharField(max_length=250, null=True, blank=True)
    gstin = models.CharField(max_length=20, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    logo_url = models.TextField(null=True, blank=True)
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    currency_code = models.CharField(max_length=3, default="INR")
    status = models.CharField(max_length=20, choices=OrganizationStatus.choices, default=OrganizationStatus.ACTIVE)
    created_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_organizations",
    )

    class Meta:
        db_table = "organizations"
        indexes = [
            models.Index(fields=["slug"], name="idx_organizations_slug"),
            models.Index(fields=["status"], name="idx_organizations_status"),
            models.Index(fields=["created_by_user"], name="idx_organizations_created_by"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug and self.name:
            base = slugify(self.name)
            slug = base
            counter = 1
            while Organization.objects.filter(slug=slug).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class OrganizationMemberStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    INVITED = "invited", "Invited"
    DISABLED = "disabled", "Disabled"


class OrganizationMember(TimeStampedUUIDModel):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organization_memberships",
    )
    member_status = models.CharField(
        max_length=20,
        choices=OrganizationMemberStatus.choices,
        default=OrganizationMemberStatus.ACTIVE,
    )
    joined_at = models.DateTimeField(null=True, blank=True)
    invited_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="sent_invites",
    )

    class Meta:
        db_table = "organization_members"
        constraints = [
            models.UniqueConstraint(fields=["organization", "user"], name="uniq_organization_user"),
        ]
        indexes = [
            models.Index(fields=["organization"], name="idx_org_members_org"),
            models.Index(fields=["user"], name="idx_org_members_user"),
            models.Index(fields=["member_status"], name="idx_org_members_status"),
        ]

    def __str__(self):
        return f"{self.user.email} @ {self.organization.name}"