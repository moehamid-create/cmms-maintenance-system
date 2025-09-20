"""
Health check endpoints for CMMS system.
"""
import logging
from typing import Dict, Any
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db import connection
from django.core.cache import cache
from django.conf import settings
import redis
import psycopg2
from celery import current_app as celery_app

logger = logging.getLogger(__name__)


@csrf_exempt
@require_http_methods(["GET"])
def health_check(request) -> JsonResponse:
    """
    Basic health check endpoint.
    
    Returns:
        JsonResponse: Health status and basic system information
    """
    return JsonResponse({
        "status": "healthy",
        "service": "cmms",
        "version": "1.0.0",
        "timestamp": "2024-01-01T00:00:00Z"
    })


@csrf_exempt
@require_http_methods(["GET"])
def health_detailed(request) -> JsonResponse:
    """
    Detailed health check endpoint with component status.
    
    Returns:
        JsonResponse: Detailed health status of all components
    """
    health_status = {
        "status": "healthy",
        "service": "cmms",
        "version": "1.0.0",
        "timestamp": "2024-01-01T00:00:00Z",
        "components": {}
    }
    
    # Check database
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            health_status["components"]["database"] = {
                "status": "healthy",
                "type": "postgresql",
                "response_time_ms": 0
            }
    except Exception as e:
        health_status["components"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Check Redis
    try:
        cache.get("health_check")
        health_status["components"]["redis"] = {
            "status": "healthy",
            "type": "redis"
        }
    except Exception as e:
        health_status["components"]["redis"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Check Celery
    try:
        celery_app.control.inspect().stats()
        health_status["components"]["celery"] = {
            "status": "healthy",
            "type": "celery"
        }
    except Exception as e:
        health_status["components"]["celery"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Check file system
    try:
        import tempfile
        with tempfile.NamedTemporaryFile() as f:
            f.write(b"health_check")
        health_status["components"]["filesystem"] = {
            "status": "healthy",
            "type": "local"
        }
    except Exception as e:
        health_status["components"]["filesystem"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Check media directory
    try:
        import os
        media_path = settings.MEDIA_ROOT
        if os.path.exists(media_path) and os.access(media_path, os.W_OK):
            health_status["components"]["media"] = {
                "status": "healthy",
                "path": str(media_path)
            }
        else:
            health_status["components"]["media"] = {
                "status": "unhealthy",
                "error": "Media directory not accessible"
            }
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["components"]["media"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Check static files
    try:
        import os
        static_path = settings.STATIC_ROOT
        if os.path.exists(static_path) and os.access(static_path, os.R_OK):
            health_status["components"]["static"] = {
                "status": "healthy",
                "path": str(static_path)
            }
        else:
            health_status["components"]["static"] = {
                "status": "unhealthy",
                "error": "Static directory not accessible"
            }
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["components"]["static"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Return appropriate HTTP status code
    status_code = 200 if health_status["status"] == "healthy" else 503
    
    return JsonResponse(health_status, status=status_code)


@csrf_exempt
@require_http_methods(["GET"])
def health_ready(request) -> JsonResponse:
    """
    Readiness check endpoint for Kubernetes/Docker.
    
    Returns:
        JsonResponse: Readiness status
    """
    try:
        # Check if database is ready
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        # Check if Redis is ready
        cache.get("health_check")
        
        return JsonResponse({
            "status": "ready",
            "service": "cmms"
        })
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JsonResponse({
            "status": "not_ready",
            "service": "cmms",
            "error": str(e)
        }, status=503)


@csrf_exempt
@require_http_methods(["GET"])
def health_live(request) -> JsonResponse:
    """
    Liveness check endpoint for Kubernetes/Docker.
    
    Returns:
        JsonResponse: Liveness status
    """
    return JsonResponse({
        "status": "alive",
        "service": "cmms"
    })


@csrf_exempt
@require_http_methods(["GET"])
def health_metrics(request) -> JsonResponse:
    """
    Metrics endpoint for monitoring.
    
    Returns:
        JsonResponse: System metrics
    """
    try:
        # Get database metrics
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM django_migrations")
            migration_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM auth_user")
            user_count = cursor.fetchone()[0]
        
        # Get cache metrics
        cache_stats = cache.get_stats() if hasattr(cache, 'get_stats') else {}
        
        # Get Celery metrics
        celery_stats = {}
        try:
            celery_stats = celery_app.control.inspect().stats()
        except:
            pass
        
        metrics = {
            "database": {
                "migrations": migration_count,
                "users": user_count
            },
            "cache": cache_stats,
            "celery": {
                "workers": len(celery_stats) if celery_stats else 0,
                "stats": celery_stats
            },
            "system": {
                "debug": settings.DEBUG,
                "timezone": str(settings.TIME_ZONE),
                "language": settings.LANGUAGE_CODE
            }
        }
        
        return JsonResponse(metrics)
    except Exception as e:
        logger.error(f"Metrics collection failed: {e}")
        return JsonResponse({
            "error": str(e)
        }, status=500)
