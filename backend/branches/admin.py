from django.contrib import admin

from .models import Branch, BranchSettings


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "organization", "is_primary", "status", "created_at")
    search_fields = ("name", "code", "organization__name", "city", "phone")
    list_filter = ("status", "is_primary")


@admin.register(BranchSettings)
class BranchSettingsAdmin(admin.ModelAdmin):
    list_display = ("branch", "qr_ordering_enabled", "kitchen_display_enabled", "printer_enabled", "updated_at")