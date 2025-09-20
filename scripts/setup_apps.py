#!/usr/bin/env python
"""
Script to create Django apps and basic structure.
"""
import os
import subprocess
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cmms_project.settings.development')

import django
django.setup()

from django.core.management import execute_from_command_line

def create_app(app_name):
    """Create a Django app with proper structure."""
    app_path = project_root / "apps" / app_name
    
    # Create the app directory if it doesn't exist
    app_path.mkdir(exist_ok=True)
    
    # Create __init__.py
    (app_path / "__init__.py").write_text("")
    
    # Create apps.py
    apps_py_content = f'''from django.apps import AppConfig


class {app_name.title()}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.{app_name}'
    verbose_name = '{app_name.title()}'
'''
    (app_path / "apps.py").write_text(apps_py_content)
    
    # Create models.py
    (app_path / "models.py").write_text("from django.db import models\n\n# Create your models here.\n")
    
    # Create admin.py
    (app_path / "admin.py").write_text("from django.contrib import admin\n\n# Register your models here.\n")
    
    # Create views.py
    (app_path / "views.py").write_text("from django.shortcuts import render\n\n# Create your views here.\n")
    
    # Create urls.py
    urls_py_content = f'''from django.urls import path
from . import views

app_name = '{app_name}'

urlpatterns = [
    # Add your URL patterns here
]
'''
    (app_path / "urls.py").write_text(urls_py_content)
    
    # Create serializers.py
    (app_path / "serializers.py").write_text("from rest_framework import serializers\n\n# Create your serializers here.\n")
    
    # Create services.py
    (app_path / "services.py").write_text("from typing import Any, Dict, List, Optional\n\n# Create your services here.\n")
    
    # Create selectors.py
    (app_path / "selectors.py").write_text("from typing import Any, Dict, List, Optional\nfrom django.db.models import QuerySet\n\n# Create your selectors here.\n")
    
    # Create tasks.py
    (app_path / "tasks.py").write_text("from celery import shared_task\n\n# Create your Celery tasks here.\n")
    
    # Create permissions.py
    (app_path / "permissions.py").write_text("from rest_framework import permissions\n\n# Create your permissions here.\n")
    
    # Create tests.py
    (app_path / "tests.py").write_text("from django.test import TestCase\n\n# Create your tests here.\n")
    
    # Create migrations directory
    migrations_path = app_path / "migrations"
    migrations_path.mkdir(exist_ok=True)
    (migrations_path / "__init__.py").write_text("")
    
    print(f"Created app: {app_name}")

def main():
    """Main function to create all apps."""
    apps = [
        "accounts",
        "organizations", 
        "buildings",
        "assets",
        "workorders",
        "maintenance",
        "inventory",
        "vendors",
        "notifications",
        "reports",
        "portal",
        "audit"
    ]
    
    for app in apps:
        create_app(app)
    
    print("All apps created successfully!")

if __name__ == "__main__":
    main()
