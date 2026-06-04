from django.conf import settings
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from common.models import TimeStampedUUIDModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, full_name, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        if not full_name:
            raise ValueError("The Full Name field must be set")

        email = self.normalize_email(email)
        user = self.model(email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_verified", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email=email, full_name=full_name, password=password, **extra_fields)


class User(TimeStampedUUIDModel, AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True, db_index=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True, db_index=True)
    is_verified = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    last_login_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "users"
        indexes = [
            models.Index(fields=["email"], name="idx_users_email"),
            models.Index(fields=["phone"], name="idx_users_phone"),
            models.Index(fields=["is_active"], name="idx_users_active"),
        ]

    def __str__(self):
        return self.full_name or self.email


class Role(TimeStampedUUIDModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="roles",
    )
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=100)
    scope = models.CharField(max_length=20, default="organization")

    class Meta:
        db_table = "roles"
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uniq_role_code_per_org"),
        ]
        indexes = [
            models.Index(fields=["organization"], name="idx_roles_org"),
            models.Index(fields=["code"], name="idx_roles_code"),
        ]

    def __str__(self):
        return self.name


class Permission(TimeStampedUUIDModel):
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    module = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = "permissions"
        indexes = [
            models.Index(fields=["code"], name="idx_permissions_code"),
            models.Index(fields=["module"], name="idx_permissions_module"),
        ]

    def __str__(self):
        return self.code


class RolePermission(TimeStampedUUIDModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="permission_roles")

    class Meta:
        db_table = "role_permissions"
        constraints = [
            models.UniqueConstraint(fields=["role", "permission"], name="uniq_role_permission"),
        ]
        indexes = [
            models.Index(fields=["role"], name="idx_rp_role"),
            models.Index(fields=["permission"], name="idx_rp_perm"),
        ]

    def __str__(self):
        return f"{self.role.code} -> {self.permission.code}"


class MemberRole(TimeStampedUUIDModel):
    organization_member = models.ForeignKey(
        "organizations.OrganizationMember",
        on_delete=models.CASCADE,
        related_name="member_roles",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="assigned_members")
    branch = models.ForeignKey(
        "branches.Branch",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="member_roles",
    )

    class Meta:
        db_table = "member_roles"
        indexes = [
            models.Index(fields=["organization_member"], name="idx_member_roles_member"),
            models.Index(fields=["role"], name="idx_member_roles_role"),
            models.Index(fields=["branch"], name="idx_member_roles_branch"),
        ]

    def __str__(self):
        return f"{self.organization_member.user.email} - {self.role.code}"


class EmailVerificationToken(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_tokens")
    token = models.CharField(max_length=255, unique=True)
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "email_verification_tokens"
        indexes = [
            models.Index(fields=["user"], name="idx_email_tokens_user"),
            models.Index(fields=["expires_at"], name="idx_email_tokens_expires"),
        ]


class PasswordResetToken(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reset_tokens")
    token = models.CharField(max_length=255, unique=True)
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "password_reset_tokens"
        indexes = [
            models.Index(fields=["user"], name="idx_reset_tokens_user"),
            models.Index(fields=["expires_at"], name="idx_reset_tokens_expires"),
        ]


class InvitationToken(TimeStampedUUIDModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="invitation_tokens",
    )
    email = models.EmailField(db_index=True)
    role = models.ForeignKey(Role, on_delete=models.RESTRICT, related_name="invitation_tokens")
    token = models.CharField(max_length=255, unique=True)
    expires_at = models.DateTimeField(db_index=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    created_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_invites",
    )

    class Meta:
        db_table = "invitation_tokens"
        indexes = [
            models.Index(fields=["organization"], name="idx_invites_org"),
            models.Index(fields=["email"], name="idx_invites_email"),
            models.Index(fields=["expires_at"], name="idx_invites_expires"),
        ]