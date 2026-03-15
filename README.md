# 🚗 C4D – Car Finder for Society

**Full-stack Society Car Management App**
Frontend: Vue.js 3 | Backend: Django + DRF | Database: MySQL | Auth: JWT + Email OTP

---

## 📁 Project Structure
```
c4d-frontend/    ← Vue.js 3 frontend (Vite + Tailwind + Pinia)
c4d-backend/     ← Django 4 REST API (JWT + SMTP OTP + MySQL)
```

---

## ⚡ Quick Start (Local Setup)

### Step 1: MySQL Database Setup
```sql
-- Run in MySQL Workbench / terminal
CREATE DATABASE c4d_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'c4d_user'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON c4d_db.* TO 'c4d_user'@'localhost';
FLUSH PRIVILEGES;
```

---

### Step 2: Backend Setup

```bash
# Go to backend folder
cd c4d-backend

# Create Python virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your DB credentials and SMTP settings
# (file already exists - just update the values)

# Run migrations
python manage.py makemigrations accounts cars core
python manage.py migrate

# Seed initial data (blocks, flats, admin, sample residents)
python manage.py seed_data

# Start Django development server
python manage.py runserver
```

**Backend runs at:** `http://localhost:8000`

---

### Step 3: Frontend Setup

```bash
# Go to frontend folder (new terminal)
cd c4d-frontend

# Install Node dependencies
npm install

# Start Vite dev server
npm run dev
```

**Frontend runs at:** `http://localhost:5173`

---

## 🔐 Demo Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@c4d.com | admin@123 |
| Resident 1 | rahul.sharma@c4d.com | resident@123 |
| Resident 2 | priya.patel@c4d.com | resident@123 |
| Resident 3 | amit.kumar@c4d.com | resident@123 |

---

## 📧 Email OTP Setup (Gmail)

1. Go to Google Account → Security → 2-Step Verification → App Passwords
2. Create App Password for "Mail"
3. Edit `.env` in c4d-backend:
```env
EMAIL_HOST_USER=your-gmail@gmail.com
EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx   # 16-char app password
DEFAULT_FROM_EMAIL=C4D Society <your-gmail@gmail.com>
```

> **Dev Mode:** If SMTP fails, OTP is printed to the Django console automatically.

---

## 🌐 API Endpoints

### Auth
| Method | URL | Description |
|--------|-----|-------------|
| POST | /api/auth/send-otp/ | Send OTP to email |
| POST | /api/auth/verify-otp/ | Verify OTP |
| POST | /api/auth/register/ | Complete registration |
| POST | /api/auth/login/ | Login → JWT tokens |
| POST | /api/auth/logout/ | Blacklist refresh token |
| POST | /api/auth/refresh/ | Refresh access token |

### User
| Method | URL | Description |
|--------|-----|-------------|
| GET/PUT | /api/users/profile/ | Get/update profile |
| GET/POST | /api/users/mobiles/ | List/add mobile |
| DELETE | /api/users/mobiles/<id>/ | Remove mobile |
| GET | /api/users/blocks/ | List blocks (dropdown) |
| GET | /api/users/flats/?block_id=1 | List flats for block |

### Cars
| Method | URL | Description |
|--------|-----|-------------|
| GET/POST | /api/cars/ | List/add car |
| DELETE | /api/cars/<id>/ | Remove car |
| GET | /api/cars/search/?q=1234 | Search by last 4 digits |
| GET | /api/cars/search-qr/?q=C4D:XYZ | Search by QR code |

### Admin
| Method | URL | Description |
|--------|-----|-------------|
| GET | /api/admin/stats/ | Dashboard stats |
| GET | /api/admin/users/ | All users |
| PATCH/DELETE | /api/admin/users/<id>/ | Edit/delete user |
| POST | /api/admin/users/<id>/suspend/ | Suspend user |
| POST | /api/admin/users/<id>/activate/ | Activate user |
| GET/DELETE | /api/admin/cars/ | Manage cars |
| GET | /api/admin/logs/ | Audit logs |

---

## 🏗 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue.js 3 + Composition API |
| State | Pinia |
| Router | Vue Router 4 |
| HTTP | Axios (with JWT interceptor) |
| Styles | Tailwind CSS v3 |
| Build | Vite 5 |
| Backend | Django 4.2 + DRF 3.14 |
| Auth | djangorestframework-simplejwt |
| DB ORM | Django ORM |
| Database | MySQL 8 |
| Email | Django SMTP (Gmail) |
| QR | qrcode library |

---

## 🔒 Security Features
- ✅ JWT Access Token (15 min expiry)
- ✅ JWT Refresh Token (7 days, blacklisted on logout)
- ✅ Email OTP (6-digit, 10-min expiry, single-use)
- ✅ bcrypt password hashing (Django default)
- ✅ Admin `is_active` check on every API call
- ✅ CORS restricted to frontend URL
- ✅ Rate limiting via OTP invalidation
- ✅ SQL injection protected via Django ORM

---

## 📱 Features
- 🌙 Light / Dark theme toggle (persisted)
- 📱 Fully mobile-responsive (PWA-ready)
- 🔍 Search car by last 4 plate digits
- 📷 QR code search (manual input / camera ready)
- 📞 Direct call button to owner
- 👤 Profile management (multiple cars + phones)
- 🛡 Admin panel: user management, suspend, delete, audit logs
- 🏘 Society Block + Flat management

---

## 🚀 Production Build

```bash
# Build frontend
cd c4d-frontend
npm run build
# Output: c4d-frontend/dist/

# Collect Django static files
cd c4d-backend
python manage.py collectstatic

# Use Gunicorn + Nginx in production
pip install gunicorn
gunicorn c4d_project.wsgi:application --bind 0.0.0.0:8000
```
