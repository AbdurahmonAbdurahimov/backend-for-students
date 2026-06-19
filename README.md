# Student Management System API

A production-style REST API built with **FastAPI + PostgreSQL** — designed for frontend students to practise **Axios**, authentication, CRUD, filtering, sorting, and pagination.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI 0.115 |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Auth | JWT (python-jose) |
| Validation | Pydantic v2 |
| Containers | Docker + Docker Compose |
| Docs | Swagger UI (`/docs`) |

---

## Quick Start (Docker)

```bash
# 1. Clone the repo
git clone <repo-url>
cd backend-for-students

# 2. Copy environment file
cp .env.example .env

# 3. Start everything
docker compose up -d

# 4. Open Swagger docs
open http://localhost:8000/docs

# 5. (Optional) Open Adminer DB GUI
open http://localhost:8080
#   System: PostgreSQL | Server: db | User: student_admin | Password: student_password_2024
```

On first start the API automatically:
1. Waits for PostgreSQL to be ready
2. Runs Alembic migrations
3. Seeds demo data (1 admin, 5 teachers, 20 students, 10 courses, random enrollments)

---

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@example.com | admin123 |
| Teacher | teacher1@example.com | teacher123 |
| Student | student_user1@example.com | student123 |

---

## API Reference

### Base URL
```
http://localhost:8000/api
```

### Standard Response Format

**Success:**
```json
{
  "success": true,
  "message": "Student created successfully",
  "data": { ... }
}
```

**Error:**
```json
{
  "success": false,
  "message": "Student not found"
}
```

---

## Authentication

### Register
```
POST /api/auth/register
```
```json
{
  "full_name": "John Doe",
  "email": "john@example.com",
  "password": "password123"
}
```

### Login
```
POST /api/auth/login
```
```json
{
  "email": "john@example.com",
  "password": "password123"
}
```
Response:
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

### Get Current User
```
GET /api/auth/me
Authorization: Bearer <token>
```

---

## Students

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | List with search/filter/sort/pagination |
| GET | `/api/students/{id}` | Get one student |
| POST | `/api/students` | Create student |
| PUT | `/api/students/{id}` | Full update |
| PATCH | `/api/students/{id}` | Partial update |
| DELETE | `/api/students/{id}` | Delete student |

### Query Parameters

```
GET /api/students?search=ali              # search by name or email
GET /api/students?group_name=Frontend-101 # filter by group
GET /api/students?age=20                  # filter by age
GET /api/students?course_id=1             # filter by enrolled course
GET /api/students?sort_by=full_name&order=asc
GET /api/students?page=1&page_size=10
```

### Create Student Body
```json
{
  "full_name": "Alice Smith",
  "email": "alice@example.com",
  "phone": "+998901234567",
  "age": 20,
  "group_name": "Frontend-101"
}
```

### Paginated Response
```json
{
  "success": true,
  "message": "Students retrieved successfully",
  "data": {
    "items": [ ... ],
    "page": 1,
    "page_size": 10,
    "total": 20,
    "total_pages": 2
  }
}
```

---

## Courses

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/courses` | List courses |
| GET | `/api/courses/{id}` | Get one course |
| POST | `/api/courses` | Create course |
| PUT | `/api/courses/{id}` | Update course |
| DELETE | `/api/courses/{id}` | Delete course |

### Create Course Body
```json
{
  "name": "FastAPI",
  "description": "Build REST APIs with FastAPI and Pydantic",
  "duration_weeks": 6
}
```

---

## Enrollments

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/enrollments` | Enroll student in course |
| GET | `/api/students/{id}/courses` | Get student's courses |
| GET | `/api/courses/{id}/students` | Get course's students |
| DELETE | `/api/enrollments/{id}` | Remove enrollment |

### Enroll Body
```json
{
  "student_id": 1,
  "course_id": 3
}
```

---

## Health Check

```
GET /health
```
```json
{ "status": "healthy" }
```

---

## Axios Examples

### 1. Login and Store Token
```javascript
const response = await axios.post('http://localhost:8000/api/auth/login', {
  email: 'admin@example.com',
  password: 'admin123'
});
const token = response.data.access_token;
localStorage.setItem('token', token);
```

### 2. Authenticated GET with Axios Instance
```javascript
const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    Authorization: `Bearer ${localStorage.getItem('token')}`
  }
});

const { data } = await api.get('/students');
console.log(data.data.items);
```

### 3. GET with Query Params
```javascript
const { data } = await api.get('/students', {
  params: {
    search: 'ali',
    group_name: 'Frontend-101',
    sort_by: 'full_name',
    order: 'asc',
    page: 1,
    page_size: 5
  }
});
```

### 4. POST — Create Student
```javascript
const { data } = await api.post('/students', {
  full_name: 'Bob Smith',
  email: 'bob@example.com',
  phone: '+998901234567',
  age: 22,
  group_name: 'Backend-101'
});
console.log(data.message); // "Student created successfully"
```

### 5. PATCH — Partial Update
```javascript
const { data } = await api.patch(`/students/${id}`, {
  group_name: 'Fullstack-101'
});
```

### 6. DELETE
```javascript
const { data } = await api.delete(`/students/${id}`);
console.log(data.message); // "Student deleted successfully"
```

### 7. Error Handling
```javascript
try {
  const { data } = await api.post('/students', payload);
  console.log(data);
} catch (error) {
  if (error.response) {
    // Server responded with error
    console.error(error.response.data.message);
    if (error.response.status === 422) {
      console.error('Validation errors:', error.response.data.errors);
    }
  }
}
```

### 8. Axios Interceptor for Token Injection
```javascript
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

---

## Project Structure

```
app/
├── api/              # Route handlers
│   ├── auth.py
│   ├── students.py
│   ├── courses.py
│   └── enrollments.py
├── core/             # Config, security, logging
├── database/         # SQLAlchemy engine & session
├── models/           # ORM models
├── schemas/          # Pydantic schemas
├── repositories/     # Data access layer
├── services/         # Business logic
├── middleware/       # Request logging
├── dependencies/     # FastAPI dependencies (auth)
├── seed/             # Demo data seeder
└── main.py           # App factory
alembic/              # Database migrations
tests/                # Pytest test suite
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | (change this!) | JWT signing key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 60 | Token lifetime |
| `POSTGRES_USER` | student_admin | DB user |
| `POSTGRES_PASSWORD` | student_password_2024 | DB password |
| `POSTGRES_DB` | student_management | DB name |
| `POSTGRES_HOST` | db | DB host |
| `LOG_LEVEL` | INFO | Logging level |

---

## Deployment on DigitalOcean (Ubuntu 24.04)

### 1. Server Setup
```bash
apt update && apt upgrade -y
apt install -y git curl
```

### 2. Install Docker
```bash
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker
```

### 3. Install Docker Compose
```bash
apt install -y docker-compose-plugin
docker compose version
```

### 4. Deploy the App
```bash
git clone <repo-url> /opt/sms
cd /opt/sms

# Configure environment
cp .env.example .env
nano .env  # Change SECRET_KEY and passwords!

# Start containers
docker compose up -d

# Check logs
docker compose logs -f api
```

### 5. Verify
```bash
curl http://YOUR_SERVER_IP:8000/health
# {"status":"healthy"}

curl http://YOUR_SERVER_IP:8000/docs
```

### 6. Useful Commands
```bash
# View logs
docker compose logs -f api

# Restart API only
docker compose restart api

# Re-run migrations manually
docker compose exec api alembic upgrade head

# Re-run seed manually
docker compose exec api python -m app.seed.seed

# Connect to database
docker compose exec db psql -U student_admin -d student_management

# Stop everything
docker compose down

# Stop and remove volumes (wipes data)
docker compose down -v
```

---

## Running Tests

```bash
# Install deps locally
pip install -r requirements.txt
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v
```

---

## Logs

Request/response logs are written to `./logs/app.log` and rotated at 10 MB.

View live:
```bash
tail -f logs/app.log
```
