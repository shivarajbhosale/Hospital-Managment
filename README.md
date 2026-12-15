# Hospital Management System - Django + React

```
hospital_management/
  core/        Django app (models, serializers, views, permissions)
  frontend/    React (Vite) app
```

## 1. Backend

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
django-admin startproject hospital .
# `core/` is already in place; the project files go next to it
```

### hospital/settings.py

```python
from datetime import timedelta

INSTALLED_APPS += ["rest_framework", "core"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "hospital_db",
        "USER": "root",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "3306",
    }
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}

SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(hours=8)}
```

### hospital/urls.py

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [path("admin/", admin.site.urls), path("api/", include("core.urls"))]
```

### Run

```bash
# in MySQL:  CREATE DATABASE hospital_db;
python manage.py makemigrations core
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## 2. Create users and roles (in /admin/)

1. Add a **User** for each staff member.
2. Add a **User profile** for each, choosing the role: Admin, Doctor, or Receptionist.
   (Superusers are treated as Admin automatically.)
3. For doctors, also add a **Doctor** record linked to that user.

| Role | Patients | Doctors | Appointments | Billing | Prescriptions |
|---|---|---|---|---|---|
| Admin | full | full | full | full | read |
| Doctor | read | read | own only | none | own only, create |
| Receptionist | full | read | full | full | none |

## 3. Frontend

```bash
cd frontend
npm install
npm run dev      # http://localhost:3000 (proxies /api to Django on :8000)
```

## API

| Endpoint | Notes |
|---|---|
| POST /api/auth/token/ | login, returns JWT `access` |
| GET /api/auth/me/ | current user and role |
| /api/patients/ , /api/doctors/ | CRUD, `?search=` |
| /api/appointments/ | CRUD, `?doctor=&patient=&date=&status=`; POST `{id}/cancel/`, `{id}/complete/` |
| /api/invoices/ | CRUD; POST `{id}/pay/`, `{id}/cancel/` |
| /api/prescriptions/ | nested `items`; doctor is set from the logged-in user |

### PDFs

`GET /api/invoices/{id}/pdf/` and `GET /api/prescriptions/{id}/pdf/` return a PDF (same role rules as the data).
Optional settings for the letterhead:

```python
HOSPITAL_NAME = "Your Hospital Name"
HOSPITAL_ADDRESS = "Street, City, State"
```

Lists are unpaginated for simplicity; add DRF pagination once the data grows.
