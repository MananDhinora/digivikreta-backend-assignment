# Service Membership API

A backend API for managing service memberships (gym/coaching centre/salon) built with FastAPI, SQLAlchemy, and PostgreSQL.

## Tech Stack

* **Language**: Python 3.10+
* **Framework**: FastAPI
* **Database**: PostgreSQL (SQLite for testing)
* **ORM**: SQLModel + SQLAlchemy
* **Testing**: pytest, pytest-asyncio
* **Validation**: Pydantic

## Project Structure

```
app/
├── main.py              # FastAPI application entry point
├── database.py          # Database session management
├── models.py            # SQLModel ORM models
├── schemas.py           # Pydantic request/response schemas
└── routers/
    ├── members.py       # Member endpoints
    ├── plans.py         # Plan endpoints
    ├── subscriptions.py # Subscription endpoints
    └── attendance.py    # Attendance endpoints
tests/
├── conftest.py          # Test fixtures and setup
├── test_member.py       # Member endpoint tests
├── test_plan.py         # Plan endpoint tests
├── test_subscription.py # Subscription endpoint tests
└── test_attendance.py   # Attendance endpoint tests
**alembic/**
└── **migration_scripts**          # Database trigger definitions
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/MananDhinora/digivikreta-backend-assignment
cd digivikreta-backend-assignment
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database

Create a `.env` file in the **digivikreta-backend-assignment/app** directory:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/membership_db
```

### 5. Create Tables

To create tables, run Alembic migrations (this will also set up the trigger):

```
alembic upgrade head
```

### 6. Start the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

**Interactive API Documentation:**

* Swagger UI: `http://localhost:8000/docs`
* ReDoc: `http://localhost:8000/redoc`

## Database Trigger

### Location

The trigger SQL is defined in `alembic/versions/78f1b7358615_create_attendance_table_and_trigger_on_member_table.py` and in the test setup (`tests/conftest.py` for SQLite).

### What It Does

The trigger automatically increments the `total_check_ins` counter for a member whenever they check in:

1. **Event**: `AFTER INSERT` on the `attendance` table
2. **Condition**: Only when `check = 'IN'` (check-ins, not check-outs)
3. **Action**: Increments `member.total_check_ins` by 1

**SQLite (Testing):**
The trigger is automatically created in the test setup — see `conftest.py`.

## API Endpoints

Refer to this document for all endpoints: [apis](./apis.md)

## Running Tests

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_member.py
pytest tests/test_attendance.py
pytest tests/test_plan.py
pytest tests/test_subscription.py
```

### Run with Coverage

```bash
pytest --cov=app tests/
```

### Test Configuration

Tests use an in-memory SQLite database with:

* Foreign key constraints enabled
* Automatic trigger creation
* Transaction rollback after each test
* Isolated test sessions

## Data Models

### Member

* `id`: Primary key
* `name`: Member name (required)
* `phone`: Phone number (required, unique)
* `status`: Member status (active/inactive)
* `total_check_ins`: Auto-incremented by trigger
* `created_at`: Creation timestamp

### Plan

* `id`: Primary key
* `name`: Plan name (required, unique)
* `price`: Plan price (required)
* `duration`: Duration in days (required)
* `created_at`: Creation timestamp

### Subscription

* `id`: Primary key
* `member_id`: Foreign key to Member (required)
* `plan_id`: Foreign key to Plan (required)
* `start_date`: Subscription start date (required)
* `end_date`: Automatically calculated from `start_date + plan.duration`

### Attendance

* `id`: Primary key
* `member_id`: Foreign key to Member (required)
* `check`: Check type (IN/OUT)
* `time`: Check-in/out timestamp

---

If you want, I can also:

✅ Improve grammar & readability
✅ Format it as a polished README
✅ Add badges (build, coverage, license)
✅ Add examples of API requests

Just let me know!
