#!/usr/bin/env python
"""
CMMS System Setup Script

This script sets up the CMMS system for development or production.
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import List, Optional

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def run_command(command: str, cwd: Optional[Path] = None) -> bool:
    """Run a shell command and return success status."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd or project_root,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✅ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"Error: {e.stderr}")
        return False


def check_requirements() -> bool:
    """Check if required tools are installed."""
    print("🔍 Checking requirements...")
    
    requirements = [
        ("python", "python --version"),
        ("pip", "pip --version"),
        ("docker", "docker --version"),
        ("docker-compose", "docker-compose --version"),
    ]
    
    all_good = True
    for name, command in requirements:
        if run_command(command):
            print(f"✅ {name} is installed")
        else:
            print(f"❌ {name} is not installed")
            all_good = False
    
    return all_good


def create_directories() -> bool:
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = [
        "logs",
        "media",
        "static",
        "staticfiles",
        "reports",
        "backups",
        "fixtures",
    ]
    
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(exist_ok=True)
        print(f"✅ Created {directory}/")
    
    return True


def setup_environment(env_type: str = "development") -> bool:
    """Setup environment configuration."""
    print(f"⚙️ Setting up {env_type} environment...")
    
    env_file = project_root / ".env"
    env_example = project_root / "env.example"
    
    if not env_file.exists() and env_example.exists():
        # Copy example environment file
        with open(env_example, "r") as f:
            content = f.read()
        
        # Update for development
        if env_type == "development":
            content = content.replace("DEBUG=False", "DEBUG=True")
            content = content.replace("SECRET_KEY=your-secret-key-here", "SECRET_KEY=dev-secret-key-change-in-production")
        
        with open(env_file, "w") as f:
            f.write(content)
        
        print("✅ Created .env file from template")
    else:
        print("ℹ️ .env file already exists")
    
    return True


def install_dependencies(env_type: str = "development") -> bool:
    """Install Python dependencies."""
    print(f"📦 Installing {env_type} dependencies...")
    
    if env_type == "development":
        requirements_file = "requirements/dev.txt"
    else:
        requirements_file = "requirements/prod.txt"
    
    return run_command(f"pip install -r {requirements_file}")


def setup_database(env_type: str = "development") -> bool:
    """Setup database."""
    print("🗄️ Setting up database...")
    
    if env_type == "development":
        # Use Docker for development
        if not run_command("docker-compose up -d postgres redis"):
            return False
        
        # Wait for services to be ready
        print("⏳ Waiting for services to be ready...")
        import time
        time.sleep(10)
    
    # Run migrations
    if not run_command("python manage.py migrate"):
        return False
    
    print("✅ Database setup complete")
    return True


def create_superuser() -> bool:
    """Create superuser account."""
    print("👤 Creating superuser account...")
    
    # Check if superuser already exists
    try:
        result = subprocess.run(
            "python manage.py shell -c \"from django.contrib.auth import get_user_model; User = get_user_model(); print('Superuser exists' if User.objects.filter(is_superuser=True).exists() else 'No superuser')\"",
            shell=True,
            capture_output=True,
            text=True
        )
        
        if "Superuser exists" in result.stdout:
            print("ℹ️ Superuser already exists")
            return True
    except:
        pass
    
    # Create superuser
    print("Please create a superuser account:")
    return run_command("python manage.py createsuperuser")


def load_sample_data() -> bool:
    """Load sample data."""
    print("📊 Loading sample data...")
    
    # Check if sample data exists
    fixtures_dir = project_root / "fixtures"
    if not fixtures_dir.exists():
        print("ℹ️ No fixtures directory found, skipping sample data")
        return True
    
    # Load sample data
    return run_command("python manage.py loaddata fixtures/sample_data.json")


def setup_pre_commit() -> bool:
    """Setup pre-commit hooks."""
    print("🔧 Setting up pre-commit hooks...")
    
    return run_command("pre-commit install")


def run_tests() -> bool:
    """Run tests."""
    print("🧪 Running tests...")
    
    return run_command("pytest")


def start_services(env_type: str = "development") -> bool:
    """Start services."""
    print(f"🚀 Starting {env_type} services...")
    
    if env_type == "development":
        # Start Django development server
        print("Starting Django development server...")
        print("You can now access the application at http://localhost:8000/")
        print("Press Ctrl+C to stop the server")
        
        # Start Celery worker in background
        print("Starting Celery worker...")
        subprocess.Popen(["celery", "-A", "cmms_project", "worker", "-l", "info"])
        
        # Start Django server
        return run_command("python manage.py runserver")
    else:
        # Start production services
        return run_command("docker-compose up -d")


def main():
    """Main setup function."""
    parser = argparse.ArgumentParser(description="CMMS System Setup")
    parser.add_argument(
        "--env",
        choices=["development", "production"],
        default="development",
        help="Environment type"
    )
    parser.add_argument(
        "--skip-tests",
        action="store_true",
        help="Skip running tests"
    )
    parser.add_argument(
        "--skip-sample-data",
        action="store_true",
        help="Skip loading sample data"
    )
    parser.add_argument(
        "--skip-superuser",
        action="store_true",
        help="Skip creating superuser"
    )
    
    args = parser.parse_args()
    
    print("🏢 CMMS System Setup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please install missing tools.")
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("\n❌ Failed to create directories.")
        sys.exit(1)
    
    # Setup environment
    if not setup_environment(args.env):
        print("\n❌ Failed to setup environment.")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies(args.env):
        print("\n❌ Failed to install dependencies.")
        sys.exit(1)
    
    # Setup database
    if not setup_database(args.env):
        print("\n❌ Failed to setup database.")
        sys.exit(1)
    
    # Create superuser
    if not args.skip_superuser:
        if not create_superuser():
            print("\n❌ Failed to create superuser.")
            sys.exit(1)
    
    # Load sample data
    if not args.skip_sample_data:
        if not load_sample_data():
            print("\n❌ Failed to load sample data.")
            sys.exit(1)
    
    # Setup pre-commit
    if args.env == "development":
        if not setup_pre_commit():
            print("\n⚠️ Failed to setup pre-commit hooks (non-critical).")
    
    # Run tests
    if not args.skip_tests:
        if not run_tests():
            print("\n❌ Tests failed.")
            sys.exit(1)
    
    print("\n🎉 Setup complete!")
    print("=" * 50)
    
    if args.env == "development":
        print("\nNext steps:")
        print("1. Access the application at http://localhost:8000/")
        print("2. Access the admin at http://localhost:8000/admin/")
        print("3. Access the API docs at http://localhost:8000/api/docs/")
        print("\nTo start the development server:")
        print("  python manage.py runserver")
        print("\nTo start Celery worker (in another terminal):")
        print("  celery -A cmms_project worker -l info")
    else:
        print("\nProduction setup complete!")
        print("Services are running in Docker containers.")
        print("Check logs with: docker-compose logs -f")


if __name__ == "__main__":
    main()
