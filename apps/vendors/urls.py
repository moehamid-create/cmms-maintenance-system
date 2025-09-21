"""
URL patterns for vendors app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VendorViewSet
from .views_additional import (
    ContractViewSet, VendorPerformanceViewSet, VendorContactViewSet,
    ServiceLevelAgreementViewSet
)

app_name = 'vendors'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'vendors', VendorViewSet, basename='vendor')
router.register(r'contracts', ContractViewSet, basename='contract')
router.register(r'performance', VendorPerformanceViewSet, basename='vendorperformance')
router.register(r'contacts', VendorContactViewSet, basename='vendorcontact')
router.register(r'slas', ServiceLevelAgreementViewSet, basename='servicelevelagreement')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]