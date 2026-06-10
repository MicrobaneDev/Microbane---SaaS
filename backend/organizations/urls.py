from django.urls import path
from .views import MyOrganizationsView, OrganizationCreateView

urlpatterns = [
    path("", MyOrganizationsView.as_view(), name="my-organizations"),
    path("create/", OrganizationCreateView.as_view(), name="organization-create"),
]
