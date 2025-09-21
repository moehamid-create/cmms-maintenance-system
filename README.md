# CMMS Maintenance System

A comprehensive Computerized Maintenance Management System (CMMS) built with Django 5.x and Django REST Framework.

## Features

### 🏢 **Multi-tenant Architecture**
- Organization-based data isolation
- User role management
- Multi-language support (English/Arabic)

### 📊 **Dashboard & Analytics**
- Interactive KPI dashboard
- Real-time charts and metrics
- Work order status tracking
- Asset performance monitoring

### 🔧 **Work Order Management**
- Complete work order lifecycle
- Priority and status tracking
- Assignment and scheduling
- Cost tracking and reporting

### 🏗️ **Asset Management**
- Asset registration and categorization
- Maintenance scheduling
- Performance tracking
- Location management

### 🏢 **Building & Location Management**
- Multi-level building structure
- Floor and room management
- Location-based asset tracking

### 📦 **Inventory Management**
- Parts and supplies tracking
- Purchase order management
- Stock alerts and reorder points
- Transaction history

### 👥 **Vendor Management**
- Vendor profiles and contacts
- Contract management
- Service level agreements
- Performance tracking

### 🔔 **Notification System**
- Real-time alerts
- Email notifications
- Maintenance reminders
- System notifications

### 📱 **API & Documentation**
- RESTful API with Swagger UI
- Complete API documentation
- Authentication and permissions
- Filtering and search capabilities

## Technology Stack

- **Backend**: Django 5.2.6, Django REST Framework
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Frontend**: Bootstrap 5, Chart.js, Font Awesome
- **API Documentation**: drf-spectacular (Swagger/OpenAPI)
- **Authentication**: Django's built-in authentication
- **Internationalization**: Django i18n support

## Installation

### Prerequisites
- Python 3.8+
- pip
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/moehamid-create/cmms-maintenance-system.git
   cd cmms-maintenance-system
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
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

## Usage

### Access Points

- **Dashboard**: http://localhost:8000/
- **Admin Interface**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/
- **API Schema**: http://localhost:8000/api/schema/

### Default Login

After creating a superuser, you can access the admin interface with your credentials.

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/user/` - Current user info

### Work Orders
- `GET /api/workorders/` - List work orders
- `POST /api/workorders/` - Create work order
- `GET /api/workorders/{id}/` - Get work order details
- `PUT /api/workorders/{id}/` - Update work order
- `DELETE /api/workorders/{id}/` - Delete work order

### Assets
- `GET /api/assets/` - List assets
- `POST /api/assets/` - Create asset
- `GET /api/assets/{id}/` - Get asset details
- `PUT /api/assets/{id}/` - Update asset
- `DELETE /api/assets/{id}/` - Delete asset

### Buildings
- `GET /api/buildings/` - List buildings
- `POST /api/buildings/` - Create building
- `GET /api/buildings/{id}/` - Get building details

### Inventory
- `GET /api/inventory/parts/` - List parts
- `POST /api/inventory/parts/` - Create part
- `GET /api/inventory/purchase-orders/` - List purchase orders

### Vendors
- `GET /api/vendors/` - List vendors
- `POST /api/vendors/` - Create vendor
- `GET /api/vendors/{id}/` - Get vendor details

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### Database Configuration

For production, update `settings.py` to use PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'cmms_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Development

### Running Tests
```bash
python manage.py test
```

### Code Quality
```bash
# Check for issues
python manage.py check

# Generate API schema
python manage.py spectacular --file schema.yaml
```

### Adding New Features

1. Create new Django app: `python manage.py startapp app_name`
2. Add to `INSTALLED_APPS` in `settings.py`
3. Create models, serializers, and views
4. Add URL patterns
5. Run migrations: `python manage.py makemigrations && python manage.py migrate`

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue on GitHub or contact the development team.

## Changelog

### v1.0.0
- Initial release
- Complete CMMS functionality
- Multi-tenant architecture
- RESTful API with documentation
- Interactive dashboard
- Multi-language support

---

**Built with ❤️ using Django and Django REST Framework**