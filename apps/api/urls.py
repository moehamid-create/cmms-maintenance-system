"""
API URL configuration for CMMS system.
"""
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

app_name = 'api'

urlpatterns = [
    # API Documentation
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='api:schema'), name='swagger-ui'),
    path('redoc/', SpectacularRedocView.as_view(url_name='api:schema'), name='redoc'),
    
    # API v1
    path('v1/', include([
        path('auth/', include('apps.accounts.urls')),
        path('organizations/', include('apps.organizations.urls')),
        path('buildings/', include('apps.buildings.urls')),
        path('assets/', include('apps.assets.urls')),
        path('workorders/', include('apps.workorders.urls')),
        path('maintenance/', include('apps.maintenance.urls')),
        path('inventory/', include('apps.inventory.urls')),
        path('vendors/', include('apps.vendors.urls')),
        path('notifications/', include('apps.notifications.urls')),
        path('reports/', include('apps.reports.urls')),
        path('dashboard/', include('apps.dashboard.urls')),
    ])),
]
