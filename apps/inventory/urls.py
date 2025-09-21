"""
URL patterns for inventory app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LocationViewSet, PartCategoryViewSet
)
from .views_additional import (
    PartViewSet, PurchaseOrderViewSet, TransactionViewSet, StockAlertViewSet
)

app_name = 'inventory'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'locations', LocationViewSet, basename='location')
router.register(r'categories', PartCategoryViewSet, basename='partcategory')
router.register(r'parts', PartViewSet, basename='part')
router.register(r'purchase-orders', PurchaseOrderViewSet, basename='purchaseorder')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'stock-alerts', StockAlertViewSet, basename='stockalert')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]