# OmniSavant - Local Setup Guide

A multi-tenant customer intelligence platform for managing support tickets and customer data.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Database Setup](#database-setup)
- [Creating Admin User](#creating-admin-user)
- [Multi-Tenancy Architecture](#multi-tenancy-architecture)
- [Running the Application](#running-the-application)
- [Importing Sample Data](#importing-sample-data)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

- Python 3.12 or higher
- pip (Python package manager)
- Git (optional, for version control)

---

## Installation

### 1. Create Virtual Environment

Create a virtual environment in the `.venv` directory:

```bash
python3 -m venv .venv
```

### 2. Activate Virtual Environment

**On Linux/macOS:**
```bash
source .venv/bin/activate
```

**On Windows:**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

The project uses `pyproject.toml` to manage dependencies. Install them using pip:

```bash
pip install -e .
```

This will install:
- Django 6.0
- pytest 9.0.2
- pytest-django 4.11.1

**Alternative:** Install from requirements if you prefer:
```bash
pip install Django pytest pytest-django
```

---

## Database Setup

The application uses **SQLite** as the database (configured in `settings.py`). SQLite is file-based and requires no additional setup.

### 1. Run Migrations

Apply database migrations to create the necessary tables:

```bash
python manage.py migrate
```

This creates a `db.sqlite3` file in the project root with all required tables.

---

## Creating Admin User

### 1. Create Superuser

Create an admin user to access the Django admin panel:

```bash
python manage.py createsuperuser
```

You'll be prompted to enter:
- Email address (used as username)
- Password
- Password confirmation

**Important:** When creating a superuser, you'll need to provide a tenant. You can create a tenant first via the Django shell or skip tenant validation temporarily.

### 2. Create Tenant via Django Shell

Before creating users, create at least one tenant:

```bash
python manage.py shell
```

In the shell:
```python
from apps.users.models import Tenant
from common.tenant_context import set_current_tenant

# Create a tenant
tenant = Tenant.objects.create(
    name="acme",
    billing_id="ACME-001"
)

print(f"Created tenant: {tenant.name} (ID: {tenant.id})")
exit()
```

### 3. Create Superuser with Tenant

Now create the superuser. When prompted, the system will associate it with a tenant:

```bash
python manage.py createsuperuser
```

---

## Multi-Tenancy Architecture

### Overview

OmniSavant implements **row-level multi-tenancy** where:
- Each tenant's data is isolated within the same database
- All tenant-aware models inherit from `TenantAwareModel`
- Tenant context is managed via **context variables** (thread-safe)
- Middleware automatically sets tenant context based on request parameters

### Key Components

#### 1. **Tenant Context (`common/tenant_context.py`)**

Uses Python's `contextvars` for thread-safe tenant tracking:

```python
from contextvars import ContextVar

_current_tenant_id: ContextVar[UUID | None] = ContextVar("current_tenant_id", default=None)

def set_current_tenant(tenant_id: UUID) -> None:
    _current_tenant_id.set(tenant_id)

def get_current_tenant() -> UUID | None:
    return _current_tenant_id.get()
```

**Why contextvars?**
- Thread-safe (unlike global variables)
- Request-scoped (automatic cleanup)
- Works with async/await

#### 2. **Tenant Managers (`common/managers.py`)**

Custom model managers that automatically filter by tenant:

- **`TenantManager`**: Filters all queries by current tenant
- **`UnscopedManager`**: Bypasses tenant filtering (for admin/system operations)

```python
class TenantManager(models.Manager):
    def get_queryset(self):
        tenant_id = get_current_tenant()
        if not tenant_id:
            raise ValueError("Tenant ID is not present")
        return super().get_queryset().filter(tenant_id=tenant_id)
```

#### 3. **Middleware (`common/middleware.py`)**

Two middleware components manage tenant context:

**a) `AdminContextMiddleware`**
- Detects admin requests (`/admin/*`)
- Marks requests as admin context
- Allows unscoped queries in admin panel

**b) `CurrentTenantMiddleware`**
- Extracts `tenant` query parameter from requests
- Sets tenant context for the request lifecycle
- **Critical:** All non-admin requests MUST include `?tenant=<tenant_name>`

```python
class CurrentTenantMiddleware:
    def __call__(self, request):
        if not request.path.startswith("/admin"):
            tenant_name = request.GET.get("tenant")
            tenant = Tenant.objects.get(name=tenant_name)
            set_current_tenant(tenant.id)
        response = self.get_response(request)
        return response
```

#### 4. **TenantAwareModel (`apps/users/models.py`)**

Base model for all tenant-scoped entities:

```python
class TenantAwareModel(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    
    objects = TenantManager()
    unscoped_objects = UnscopedManager()
    
    class Meta:
        abstract = True
    
    def save(self, *args, **kwargs):
        if not self.tenant_id:
            tenant_id = get_current_tenant()
            if not tenant_id:
                raise ValueError("Tenant ID is not present")
            self.tenant_id = tenant_id
        super().save(*args, **kwargs)
```

### How Multi-Tenancy Works

1. **Request arrives** with `?tenant=acme`
2. **Middleware** extracts tenant name and sets context
3. **Models** automatically filter by tenant via `TenantManager`
4. **Saves** automatically associate records with current tenant
5. **Response** returns only tenant-specific data

---

## Running the Application

### 1. Start Development Server

```bash
python manage.py runserver
```

The server starts at `http://127.0.0.1:8000/`

### 2. Access with Tenant Parameter

**Important:** All URLs (except `/admin/`) require the `tenant` query parameter:

```
http://127.0.0.1:8000/?tenant=acme
http://127.0.0.1:8000/login/?tenant=acme
http://127.0.0.1:8000/support-tickets/tickets/?tenant=acme
```

### 3. Access Admin Panel

The admin panel bypasses tenant filtering:

```
http://127.0.0.1:8000/admin/
```

Login with your superuser credentials.

---

## Importing Sample Data

### 1. Download Sample Dataset

First, download the JIRA dataset (if using the provided script):

```bash
bash download_sample_dataset.sh
```

Or manually place `GFG_FINAL.csv` in `jira-dataset/` directory.

### 2. Import via Web Interface

1. Navigate to home: `http://127.0.0.1:8000/?tenant=acme`
2. Click **"Import Sample Data"** button
3. Wait for import to complete (imports 100 tickets)
4. Success message will show count of imported tickets

### 3. Import via Django Shell

Alternatively, import programmatically:

```bash
python manage.py shell
```

```python
from apps.support_tickets.services.importer import ImporterService
from apps.users.models import Tenant
from common.tenant_context import set_current_tenant

# Set tenant context
tenant = Tenant.objects.get(name="acme")
set_current_tenant(tenant.id)

# Import data
result = ImporterService.import_dummy_data()
print(result)
```

---

## Setting Tenant Manually in Local Development

### Method 1: Query Parameters (Recommended)

Always append `?tenant=<tenant_name>` to URLs:

```python
# In templates
<a href="{% url 'ticket_list' %}?tenant={{ tenant }}">View Tickets</a>

# In views (redirect)
return redirect(f'/?tenant={tenant}')
```

### Method 2: Django Shell

For testing/debugging:

```python
from common.tenant_context import set_current_tenant
from apps.users.models import Tenant

tenant = Tenant.objects.get(name="acme")
set_current_tenant(tenant.id)

# Now all queries are tenant-scoped
from apps.support_tickets.models import SupportTicket
tickets = SupportTicket.objects.all()  # Only returns acme's tickets
```

### Method 3: Unscoped Queries (Admin Only)

Use `unscoped_objects` to bypass tenant filtering:

```python
# Get all tickets across all tenants
all_tickets = SupportTicket.unscoped_objects.all()

# Get all tenants
all_tenants = Tenant.objects.all()  # Tenant model itself is not tenant-scoped
```

---

## Project Structure

```
multi_tenancy_test/
├── apps/
│   ├── users/              # User and tenant management
│   │   ├── models.py       # Tenant, User, Subscription models
│   │   ├── views.py        # Login, home, import views
│   │   ├── admin.py        # Admin configuration
│   │   └── templates/      # Login and home templates
│   └── support_tickets/    # Support ticket management
│       ├── models.py       # Ticket, Priority, Status, Impact models
│       ├── views.py        # List views for entities
│       ├── services/       # Business logic
│       │   └── importer.py # Data import service
│       └── templates/      # Ticket list templates
├── common/                 # Shared multi-tenancy infrastructure
│   ├── tenant_context.py   # Context variable management
│   ├── managers.py         # Tenant-aware model managers
│   ├── querysets.py        # Tenant-aware querysets
│   └── middleware.py       # Tenant and admin middleware
├── multi_tenancy_test/     # Project settings
│   ├── settings.py         # Django configuration
│   ├── urls.py             # URL routing
│   └── wsgi.py             # WSGI configuration
├── db.sqlite3              # SQLite database (created after migrate)
├── manage.py               # Django management script
└── pyproject.toml          # Project dependencies
```

---

## Troubleshooting

### Issue: "Tenant ID is not present while filtering models"

**Cause:** Accessing tenant-scoped models without setting tenant context.

**Solution:**
- Ensure `?tenant=<name>` is in the URL
- In shell, use `set_current_tenant(tenant.id)` before queries
- For admin operations, use `unscoped_objects`

### Issue: "Cannot import name 'ImporterService'"

**Cause:** Missing `__init__.py` in services directory.

**Solution:**
```python
# In apps/support_tickets/services/__init__.py
from .importer import ImporterService
__all__ = ['ImporterService']
```

### Issue: Date format errors during import

**Cause:** CSV dates don't match Django's expected format.

**Solution:** Already handled by `parse_date()` method in `importer.py`

### Issue: Admin panel shows no data

**Cause:** Admin uses `unscoped_objects` but may need tenant selection.

**Solution:** Use Django admin's built-in filtering or access via shell with tenant context.

---

## Development Workflow

1. **Activate virtual environment**
   ```bash
   source .venv/bin/activate
   ```

2. **Make model changes**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Run tests**
   ```bash
   pytest
   ```

4. **Start server**
   ```bash
   python manage.py runserver
   ```

5. **Access application**
   ```
   http://127.0.0.1:8000/?tenant=acme
   ```

---

## Key URLs

| URL | Description | Requires Tenant? |
|-----|-------------|------------------|
| `/` | Home dashboard | Yes |
| `/login/` | Login page | No |
| `/logout/` | Logout | No |
| `/admin/` | Admin panel | No |
| `/import-data/` | Import sample data | Yes |
| `/support-tickets/tickets/` | Ticket list | Yes |
| `/support-tickets/priorities/` | Priority list | Yes |
| `/support-tickets/statuses/` | Status list | Yes |
| `/support-tickets/impacts/` | Impact list | Yes |

---

## Next Steps

- Create additional tenants for testing multi-tenancy
- Import sample data for each tenant
- Explore the admin panel to manage users and tenants
- Build additional features on top of the multi-tenant infrastructure

For questions or issues, refer to the Django documentation or the project's inline code comments.
