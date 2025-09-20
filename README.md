# 🏢 CMMS System - نظام إدارة الصيانة

A comprehensive Computerized Maintenance Management System (CMMS) built with Django 5.x, featuring bilingual support (Arabic/English) and RTL layout.

## 🌟 Features

### ✅ Implemented Features

#### 🏗️ **Core Architecture**
- **Django 5.x** with modular app structure
- **Multi-tenant** organization support
- **Bilingual Support** (Arabic/English) with RTL layout
- **Custom User Model** with email-based authentication
- **Role-based Permissions** (Admin, Maintenance Manager, Technician, Requester, Viewer)

#### 📊 **Data Models**
- **Organizations**: Multi-tenant structure with settings
- **Buildings**: Hierarchical facility management (Building → Floor → Location)
- **Assets**: Equipment and asset lifecycle management
- **Work Orders**: Complete work order management with status tracking
- **Users**: Custom user model with profiles and roles

#### 🎨 **User Interface**
- **Bootstrap 5** responsive design
- **Dashboard** with KPIs and interactive charts
- **Django Admin** with comprehensive management
- **Language Switcher** for seamless Arabic/English switching
- **RTL Support** for proper Arabic layout

#### 🔧 **Admin Interface**
- **Complete CRUD** operations for all models
- **Advanced Filtering** and search capabilities
- **Bilingual Admin** with RTL support
- **Bulk Actions** for efficient management
- **Detailed Forms** with organized fieldsets

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Git
- Virtual Environment

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd CMMS-SYSTEM
```

2. **Create virtual environment**
```bash
python -m venv cmms_env
# Windows
cmms_env\Scripts\activate
# Linux/Mac
source cmms_env/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements/base.txt
```

4. **Environment setup**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Database setup**
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

6. **Run the server**
```bash
python manage.py runserver
```

7. **Access the application**
- **Dashboard**: http://localhost:8000/en/ (English) or http://localhost:8000/ar/ (Arabic)
- **Admin**: http://localhost:8000/admin/
- **Default Credentials**: admin@cmms.com / admin123

## 📁 Project Structure

```
CMMS-SYSTEM/
├── apps/
│   ├── accounts/          # User management
│   ├── organizations/     # Multi-tenancy
│   ├── buildings/         # Facility management
│   ├── assets/           # Asset management
│   ├── workorders/       # Work order management
│   └── dashboard/        # Dashboard views
├── settings/             # Django settings
├── templates/            # HTML templates
├── static/              # Static files (CSS, JS, images)
├── locale/              # Translation files
├── requirements/        # Dependencies
├── scripts/            # Setup scripts
└── docker/             # Docker configuration
```

## 🌐 Bilingual Support

### Language Switching
- **Dropdown Menu**: Switch between English and Arabic
- **RTL Layout**: Automatic right-to-left layout for Arabic
- **Admin Interface**: Full bilingual admin support
- **URLs**: Language-prefixed URLs (/en/, /ar/)

### Translation Coverage
- **Dashboard**: All KPIs and interface elements
- **Admin**: Complete admin interface
- **Models**: All model fields and choices
- **Forms**: User-facing form labels

## 📊 Dashboard Features

### KPIs Display
- **Work Orders**: Total, Open, Completed, Overdue
- **Assets**: Total, Operational, Under Maintenance, Out of Service
- **Buildings**: Total count and status
- **Performance Metrics**: Completion rates, MTTR, MTBF

### Interactive Charts
- **Work Order Status Distribution**
- **Asset Status Distribution**
- **Priority Analysis**
- **Trend Analysis**

## 🔐 User Roles

### Administrator
- Full system access
- User management
- Organization settings
- System configuration

### Maintenance Manager
- Work order management
- Asset oversight
- Team coordination
- Reporting access

### Technician
- Work order execution
- Asset maintenance
- Status updates
- Time tracking

### Requester
- Work order creation
- Asset requests
- Status viewing
- Basic reporting

### Viewer
- Read-only access
- Dashboard viewing
- Basic reports
- Status monitoring

## 🛠️ Technology Stack

### Backend
- **Django 5.x**: Web framework
- **PostgreSQL**: Database (production)
- **SQLite**: Database (development)
- **Redis**: Caching and task queue
- **Celery**: Asynchronous task processing

### Frontend
- **Bootstrap 5**: UI framework
- **Chart.js**: Interactive charts
- **Font Awesome**: Icons
- **Custom CSS**: RTL support

### Development Tools
- **Django Debug Toolbar**: Development debugging
- **Django Extensions**: Additional management commands
- **Pre-commit**: Code quality hooks
- **Docker**: Containerization

## 📋 Current Status

### ✅ Completed (Phase 1)
- [x] Project setup and configuration
- [x] Database models and relationships
- [x] Admin interface with full CRUD
- [x] Bilingual support (Arabic/English)
- [x] RTL layout implementation
- [x] Dashboard with KPIs and charts
- [x] User authentication and roles
- [x] Multi-tenant organization support

### 🔄 Next Phase (Phase 2)
- [ ] REST API endpoints
- [ ] Preventive maintenance system
- [ ] Notifications (Email/SMS)
- [ ] Inventory management
- [ ] Vendor management
- [ ] Mobile-responsive improvements
- [ ] Advanced reporting
- [ ] API documentation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🎯 Roadmap

### Phase 2: API & Advanced Features
- REST API with OpenAPI documentation
- Preventive maintenance automation
- Email/SMS notification system
- Inventory and parts management
- Vendor and contract management

### Phase 3: Mobile & Analytics
- Mobile app development
- Advanced analytics and reporting
- Machine learning integration
- IoT device integration
- Advanced workflow automation

---

**Built with ❤️ for efficient facility maintenance management**