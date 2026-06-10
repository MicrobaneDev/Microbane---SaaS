from rest_framework import serializers
from .models import Organization
from accounts.models import User
from organizations.models import OrganizationMember

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["id", "name", "slug", "legal_name", "gstin", "phone", "email", "logo_url", "timezone", "currency_code", "status", "created_at", "updated_at",]
        read_only_fields = ["id", "slug", "status", "created_at", "updated_at"]

class OrganizationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["name", "legal_name", "gstin", "phone", "email", "logo_url", "timezone", "currency_code", ]
    
    def create(self, validated_data):
        request = self.context["request"]
        user = request.user

        organization = Organization.objects.create(
            created_by_user = user,
            **validated_data
        )

        OrganizationMember.objects.create(
            organization=organization,
            user = user,
            member_status="active",
            joined_at=organization.created_at,
            invited_by_user = user,
        )
        return organization