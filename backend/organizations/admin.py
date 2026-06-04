from django.contrib import admin

from .models import Organization, OrganizationMember


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "status", "created_by_user", "created_at")
    search_fields = ("name", "slug", "gstin", "phone", "email")
    list_filter = ("status", "timezone")


@admin.register(OrganizationMember)
class OrganizationMemberAdmin(admin.ModelAdmin):
    list_display = ("organization", "user", "member_status", "joined_at", "created_at")
    search_fields = ("organization__name", "user__email", "user__full_name")
    list_filter = ("member_status",)