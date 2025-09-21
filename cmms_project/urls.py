"""
URL configuration for cmms_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.conf.urls.i18n import i18n_patterns
from . import health

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Health check endpoints
    path('health/', health.health_check, name='health_check'),
    path('health/detailed/', health.health_detailed, name='health_detailed'),
    path('health/ready/', health.health_ready, name='health_ready'),
    path('health/live/', health.health_live, name='health_live'),
    path('health/metrics/', health.health_metrics, name='health_metrics'),
    
    # i18n URLs
    path('i18n/', include('django.conf.urls.i18n')),
    
    # API URLs
    path('api/', include('apps.api.urls')),
]

# Add i18n patterns for the main app
urlpatterns += i18n_patterns(
    # Dashboard
    path('', include('apps.dashboard.urls', namespace='dashboard')),
)

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
