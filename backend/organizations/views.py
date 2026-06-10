from django.shortcuts import render
from rest_framework import generics, permissions
from .models import Organization
from .serializers import OrganizationCreateSerializer, OrganizationSerializer

class OrganizationCreateView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrganizationCreateSerializer

class MyOrganizationsView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrganizationSerializer

    def get_queryset(self):
        return Organization.objects.filter(members__user=self.request.user).distinct()

