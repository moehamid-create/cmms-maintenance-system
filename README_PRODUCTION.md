# 🏢 Production CMMS System

A comprehensive, production-ready Computerized Maintenance Management System (CMMS) designed for multi-building facilities maintenance. Built with Django 5.x, DRF, Celery, Redis, and PostgreSQL.

## 🚀 Features

### 🏗️ Multi-Tenant Architecture
- **Organizations**: Complete multi-tenancy with organization-based data isolation
- **Buildings**: Multi-building support with floors, rooms, and hierarchical locations
- **Role-Based Access**: Granular permissions for Admin, Maintenance Manager, Technician, Requester, and Viewer roles

### 🔧 Asset Management
- **Asset Categories**: HVAC, Electrical, Plumbing, Elevators, Fire Safety, Access Control, Lighting, Roofing, Facade, Parking, Landscaping, Cleaning
- **QR Code Integration**: Quick asset access via QR codes
- **Asset Status Tracking**: Operational, Under Maintenance, Out of Service, Retired
- **Criticality Levels**: Critical, High, Medium, Low
- **Meter Readings**: Time-based and usage-based maintenance scheduling

### 📋 Work Order Management
- **Complete Lifecycle**: New → Approved → Assigned → In Progress → On Hold → Completed/Cancelled
- **Priority Levels**: Emergency, Urgent, High, Medium, Low
- **SLA Management**: Automated SLA breach detection and notifications
- **Assignment & Routing**: Intelligent work order assignment based on skills and availability
- **Cost Tracking**: Labor costs, parts costs, and total work order costs
- **Comments & Attachments**: Rich communication and documentation support
- **Checklists & Signatures**: Digital checklists and electronic signatures

### 🔄 Preventive Maintenance
- **Time-Based Schedules**: Daily, weekly, monthly, quarterly, annual maintenance
- **Meter-Based Schedules**: Maintenance triggered by usage meters
- **Auto-Generation**: Automated work order creation from PM schedules
- **Escalation Management**: Overdue PM detection and escalation
- **Skip/Complete/Reschedule**: Flexible PM management workflows

### 📦 Inventory Management
- **Parts Database**: Complete parts catalog with specifications
- **Stock Management**: Real-time inventory tracking with min/max levels
- **Supplier Management**: Vendor relationships and procurement
- **Usage Tracking**: Parts consumption on work orders
- **Reorder Suggestions**: Automated reorder recommendations
- **CSV Import/Export**: Bulk data management capabilities

### 👥 Vendor Management
- **Vendor Directory**: Complete vendor information and contact details
- **Certifications**: Track vendor certifications with expiry reminders
- **SLA Management**: Vendor service level agreements
- **Scorecards**: Vendor performance tracking and rating

### 🔔 Notification System
- **Multi-Channel**: Email, SMS (via adapters), and push notifications
- **Event-Driven**: Real-time notifications for work order events
- **User Preferences**: Customizable notification preferences
- **Digest Mode**: Daily, weekly, or monthly digest options
- **Rate Limiting**: Intelligent throttling to prevent notification spam
- **Retry Logic**: Exponential backoff for failed notifications

### 📊 Reporting & Analytics
- **Dashboard KPIs**: MTTR, MTBF, PM compliance, backlog trends, completion rates
- **Cost Analysis**: Detailed cost breakdowns and trending
- **Export Formats**: CSV, XLSX, and PDF report generation
- **Scheduled Reports**: Automated weekly/monthly report distribution
- **Custom Reports**: Flexible report builder for specific needs

### 🌐 Modern Web Interface
- **Mobile-First Design**: Responsive Bootstrap 5 interface
- **Progressive Web App**: Offline capabilities and mobile app-like experience
- **Real-Time Updates**: WebSocket integration for live updates
- **Dark/Light Themes**: User preference-based theme switching
- **Accessibility**: WCAG 2.1 AA compliant interface

## 🛠️ Technology Stack

### Backend
- **Python 3.11+**: Modern Python with type hints
- **Django 5.x**: Latest Django with async support
- **Django REST Framework**: Comprehensive API framework
- **Celery 5.x**: Distributed task queue with Redis
- **PostgreSQL 15+**: Robust relational database
- **Redis 7**: High-performance caching and message broker

### Frontend
- **Bootstrap 5**: Modern, responsive CSS framework
- **JavaScript ES6+**: Modern JavaScript with async/await
- **Chart.js**: Interactive charts and graphs
- **QR Code Generation**: Client-side QR code creation
- **Progressive Web App**: Service worker and offline support

### DevOps & Deployment
- **Docker**: Containerized deployment
- **Docker Compose**: Multi-service orchestration
- **Nginx**: Reverse proxy and static file serving
- **Gunicorn**: WSGI server for production
- **Sentry**: Error tracking and monitoring
- **GitHub Actions**: CI/CD pipeline

### Development Tools
- **Black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking
- **pytest**: Testing framework
- **pre-commit**: Git hooks for code quality

## 📁 Project Structure

```
cmms-system/
├── apps/                          # Django applications
│   ├── accounts/                  # User management and authentication
│   ├── organizations/             # Multi-tenancy and organization management
│   ├── buildings/                 # Building, floor, and location management
│   ├── assets/                    # Asset management and tracking
│   ├── workorders/                # Work order lifecycle management
│   ├── maintenance/               # Preventive maintenance and scheduling
│   ├── inventory/                 # Parts and inventory management
│   ├── vendors/                   # Vendor and supplier management
│   ├── notifications/             # Notification system
│   ├── reports/                   # Reporting and analytics
│   ├── portal/                    # Public request portal
│   └── audit/                     # Audit logging and compliance
├── cmms_project/                  # Django project settings
│   ├── settings/                  # Environment-specific settings
│   │   ├── base.py               # Base settings
│   │   ├── development.py        # Development settings
│   │   ├── production.py         # Production settings
│   │   └── test.py               # Test settings
│   ├── urls.py                   # URL configuration
│   ├── wsgi.py                   # WSGI application
│   └── asgi.py                   # ASGI application
├── docker/                        # Docker configuration
│   ├── nginx/                    # Nginx configuration
│   └── postgres/                 # PostgreSQL initialization
├── requirements/                  # Python dependencies
│   ├── base.txt                  # Base requirements
│   ├── dev.txt                   # Development requirements
│   └── prod.txt                  # Production requirements
├── scripts/                       # Utility scripts
├── templates/                     # Django templates
├── static/                        # Static files (CSS, JS, images)
├── media/                         # User uploaded files
├── logs/                          # Application logs
├── docker-compose.yml            # Docker Compose configuration
├── Dockerfile                    # Docker image definition
├── pyproject.toml               # Python project configuration
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker and Docker Compose
- Git

### 1. Clone the Repository
```bash
git clone <repository-url>
cd cmms-system
```

### 2. Environment Setup
```bash
# Copy environment template
cp env.example .env

# Edit environment variables
nano .env
```

### 3. Docker Development
```bash
# Start all services
docker-compose up -d

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Load sample data
docker-compose exec web python manage.py loaddata fixtures/sample_data.json

# Run migrations
docker-compose exec web python manage.py migrate
```

### 4. Access the Application
- **Web Interface**: http://localhost:8000/
- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Interface**: http://localhost:8000/admin/

## 🔧 Development Setup

### 1. Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements/dev.txt
```

### 3. Database Setup
```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python manage.py loaddata fixtures/sample_data.json
```

### 4. Start Development Server
```bash
# Start Django server
python manage.py runserver

# Start Celery worker (in another terminal)
celery -A cmms_project worker -l info

# Start Celery beat (in another terminal)
celery -A cmms_project beat -l info
```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test
pytest apps/accounts/tests/test_models.py
```

### Code Quality
```bash
# Format code
black apps/
isort apps/

# Lint code
flake8 apps/

# Type checking
mypy apps/
```

## 📚 API Documentation

The API is fully documented using OpenAPI 3.0 specification:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

### Key API Endpoints

#### Authentication
- `POST /api/v1/auth/login/` - User login
- `POST /api/v1/auth/logout/` - User logout
- `POST /api/v1/auth/register/` - User registration

#### Organizations
- `GET /api/v1/organizations/` - List organizations
- `POST /api/v1/organizations/` - Create organization
- `GET /api/v1/organizations/{id}/` - Get organization details

#### Assets
- `GET /api/v1/assets/` - List assets
- `POST /api/v1/assets/` - Create asset
- `GET /api/v1/assets/{id}/` - Get asset details
- `GET /api/v1/assets/{id}/qr/` - Get asset QR code

#### Work Orders
- `GET /api/v1/workorders/` - List work orders
- `POST /api/v1/workorders/` - Create work order
- `GET /api/v1/workorders/{id}/` - Get work order details
- `PATCH /api/v1/workorders/{id}/status/` - Update work order status

## 🔒 Security Features

### Authentication & Authorization
- **JWT Tokens**: Secure API authentication
- **Session Management**: Secure session handling
- **Password Policies**: Enforced password complexity
- **Account Lockout**: Brute force protection
- **Email Verification**: Account verification via email

### Data Protection
- **Encryption**: Sensitive data encryption at rest
- **HTTPS**: SSL/TLS encryption in transit
- **CORS**: Configurable cross-origin resource sharing
- **CSRF Protection**: Cross-site request forgery protection
- **XSS Protection**: Cross-site scripting prevention

### Audit & Compliance
- **Audit Logging**: Complete audit trail for all actions
- **Data Retention**: Configurable data retention policies
- **GDPR Compliance**: Data protection and privacy controls
- **SOC 2**: Security and compliance framework

## 📊 Monitoring & Observability

### Application Monitoring
- **Sentry Integration**: Error tracking and performance monitoring
- **Health Checks**: Application health monitoring
- **Metrics Collection**: Custom metrics and KPIs
- **Log Aggregation**: Centralized logging

### Performance Monitoring
- **Database Query Optimization**: N+1 query prevention
- **Caching Strategy**: Redis-based caching
- **CDN Integration**: Static file delivery optimization
- **Load Balancing**: Horizontal scaling support

## 🚀 Deployment

### Production Deployment
```bash
# Build production image
docker build -t cmms-system:latest .

# Deploy with Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Run database migrations
docker-compose exec web python manage.py migrate

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

### Environment Variables
Key environment variables for production:

```env
# Security
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgres://user:password@host:port/database

# Redis
REDIS_URL=redis://host:port/0

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Monitoring
SENTRY_DSN=your-sentry-dsn
```

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Run code quality checks (`black`, `flake8`, `mypy`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Code Standards
- **Type Hints**: All functions must have type hints
- **Docstrings**: All classes and functions must have docstrings
- **Tests**: New features must include tests
- **Documentation**: Update documentation for new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- **User Guide**: [User Documentation](docs/user-guide.md)
- **API Reference**: [API Documentation](docs/api-reference.md)
- **Developer Guide**: [Developer Documentation](docs/developer-guide.md)

### Community
- **GitHub Issues**: [Report bugs and request features](https://github.com/your-org/cmms-system/issues)
- **Discussions**: [Community discussions](https://github.com/your-org/cmms-system/discussions)
- **Discord**: [Real-time chat support](https://discord.gg/cmms-system)

### Professional Support
- **Email**: support@cmms.com
- **Phone**: +1 (555) 123-4567
- **Enterprise**: enterprise@cmms.com

## 🗺️ Roadmap

### Version 1.1 (Q2 2024)
- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] IoT sensor integration
- [ ] Predictive maintenance AI

### Version 1.2 (Q3 2024)
- [ ] Multi-language support
- [ ] Advanced reporting builder
- [ ] API rate limiting
- [ ] Webhook integrations

### Version 2.0 (Q4 2024)
- [ ] Microservices architecture
- [ ] GraphQL API
- [ ] Real-time collaboration
- [ ] Advanced workflow engine

---

**Built with ❤️ for facility managers, maintenance teams, and building operators worldwide.**
