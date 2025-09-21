from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrganizationViewSet, OrganizationInvitationViewSet

app_name = 'organizations'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'organizations', OrganizationViewSet, basename='organization')
router.register(r'invitations', OrganizationInvitationViewSet, basename='organizationinvitation')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
