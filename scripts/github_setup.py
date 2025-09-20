#!/usr/bin/env python3
"""
GitHub Setup Script for CMMS System
This script helps set up the project for GitHub upload
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        return None

def check_git_installed():
    """Check if Git is installed."""
    try:
        subprocess.run(["git", "--version"], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def setup_git_repo():
    """Initialize Git repository and make initial commit."""
    print("🚀 Setting up Git repository...")
    
    # Initialize git repository
    run_command("git init", "Initializing Git repository")
    
    # Add all files
    run_command("git add .", "Adding files to Git")
    
    # Make initial commit
    run_command('git commit -m "Initial commit: CMMS System with Django 5.x, bilingual support, and admin interface"', "Making initial commit")
    
    print("✅ Git repository setup completed!")

def create_github_instructions():
    """Create instructions for GitHub setup."""
    instructions = """
# 📋 GitHub Setup Instructions

## 1. Install Git (if not already installed)
Download and install Git from: https://git-scm.com/downloads

## 2. Create GitHub Repository
1. Go to https://github.com
2. Click "New repository"
3. Repository name: `CMMS-System` or `cmms-maintenance-system`
4. Description: "Comprehensive CMMS with Django 5.x, bilingual support (Arabic/English), and RTL layout"
5. Make it Public or Private as needed
6. Don't initialize with README (we already have one)
7. Click "Create repository"

## 3. Connect Local Repository to GitHub
After creating the repository on GitHub, run these commands:

```bash
# Add remote origin (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Set main branch
git branch -M main

# Push to GitHub
git push -u origin main
```

## 4. Verify Upload
- Check your GitHub repository
- Verify all files are uploaded
- Test the README.md display
- Check that .gitignore is working

## 5. Optional: Add Repository Topics
Add these topics to your repository:
- django
- cmms
- maintenance-management
- bilingual
- arabic
- rtl
- bootstrap
- facility-management

## 6. Optional: Enable GitHub Pages
If you want to host documentation:
1. Go to repository Settings
2. Scroll to Pages section
3. Select source branch (main)
4. Save

## 7. Optional: Add GitHub Actions
Create `.github/workflows/ci.yml` for automated testing:
```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.13
    - name: Install dependencies
      run: |
        pip install -r requirements/base.txt
    - name: Run tests
      run: |
        python manage.py check
        python manage.py test
```

## 8. Repository Description
Use this description for your GitHub repository:
"🏢 Comprehensive CMMS (Computerized Maintenance Management System) built with Django 5.x, featuring bilingual support (Arabic/English), RTL layout, and complete admin interface for facility maintenance management."

## 9. Repository Topics
Add these topics to make your repository discoverable:
- django
- cmms
- maintenance-management
- bilingual
- arabic
- rtl
- bootstrap
- facility-management
- python
- web-application
- admin-interface
- multi-tenant
- asset-management
- work-order-management

## 10. README Badges
Add these badges to your README.md (after the title):
```markdown
![Python](https://img.shields.io/badge/python-3.13+-blue.svg)
![Django](https://img.shields.io/badge/Django-5.x-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Languages](https://img.shields.io/badge/languages-Arabic%20%7C%20English-orange.svg)
```

## 11. Contributing Guidelines
Create a CONTRIBUTING.md file with guidelines for contributors.

## 12. Issue Templates
Create issue templates for bug reports and feature requests.

## 13. Pull Request Template
Create a pull request template for better PR descriptions.

## 14. Security Policy
Create a SECURITY.md file for security-related issues.

## 15. Code of Conduct
Create a CODE_OF_CONDUCT.md file for community guidelines.

---
**Note**: Make sure to replace YOUR_USERNAME and REPO_NAME with your actual GitHub username and repository name.
"""
    
    with open("GITHUB_SETUP_INSTRUCTIONS.md", "w", encoding="utf-8") as f:
        f.write(instructions)
    
    print("📋 Created GITHUB_SETUP_INSTRUCTIONS.md with detailed instructions")

def main():
    """Main function to set up the project for GitHub."""
    print("🏢 CMMS System - GitHub Setup")
    print("=" * 50)
    
    # Check if Git is installed
    if not check_git_installed():
        print("❌ Git is not installed. Please install Git first:")
        print("   Download from: https://git-scm.com/downloads")
        return
    
    print("✅ Git is installed")
    
    # Check if we're in a Git repository
    if os.path.exists(".git"):
        print("ℹ️  Git repository already exists")
    else:
        setup_git_repo()
    
    # Create GitHub instructions
    create_github_instructions()
    
    print("\n🎉 Setup completed!")
    print("\n📋 Next steps:")
    print("1. Read GITHUB_SETUP_INSTRUCTIONS.md")
    print("2. Create a repository on GitHub")
    print("3. Follow the connection instructions")
    print("4. Push your code to GitHub")
    
    print("\n🔗 Useful commands:")
    print("git status                    # Check repository status")
    print("git add .                     # Add all changes")
    print("git commit -m 'message'       # Commit changes")
    print("git push origin main          # Push to GitHub")

if __name__ == "__main__":
    main()
