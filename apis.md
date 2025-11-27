# Service Membership API Documentation

Version: 1.0.0

Base URL: `http://localhost:8000`

## Table of Contents

- [Members](#members)
- [Plans](#plans)
- [Subscriptions](#subscriptions)
- [Attendance](#attendance)
- [Schemas](#schemas)
- [Error Responses](#error-responses)

---

## Members

Manage service members and their information.

### Create Member

Create a new member in the system.

**Endpoint:** `POST /api/members/`

**Request Body:**

```json
{
  "name": "string (required)",
  "phone": "string (required)",
  "status": "active | inactive (optional, default: active)",
  "total_check_ins": "integer (optional, default: 0)"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/members/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "9876543210"
  }'
```

**Success Response (201 Created):**

```json
{
  "id": 1,
  "name": "John Doe",
  "phone": "9876543210",
  "status": "active",
  "total_check_ins": 0,
  "created_at": "2024-01-15T10:30:00"
}
```

**Error Responses:**

- `409 Conflict`: Phone number already exists
- `422 Unprocessable Entity`: Invalid input data

---

### List All Members

Retrieve a list of all members with optional filtering by status.

**Endpoint:** `GET /api/members/`

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| status | string | No | - | Filter by member status (active/inactive) |
| offset | integer | No | 0 | Number of records to skip |
| limit | integer | No | 100 | Maximum number of records to return |

**Example Requests:**

```bash
# Get all members
curl "http://localhost:8000/api/members/"

# Get only active members
curl "http://localhost:8000/api/members/?status=active"

# Pagination
curl "http://localhost:8000/api/members/?offset=10&limit=20"
```

**Success Response (200 OK):**

```json
[
  {
    "id": 1,
    "name": "John Doe",
    "phone": "9876543210",
    "status": "active",
    "total_check_ins": 5,
    "created_at": "2024-01-15T10:30:00"
  },
  {
    "id": 2,
    "name": "Jane Smith",
    "phone": "9876543211",
    "status": "active",
    "total_check_ins": 12,
    "created_at": "2024-01-16T11:00:00"
  }
]
```

---

### Get Member's Current Subscription

Retrieve a member's active subscriptions based on current date.

**Endpoint:** `GET /api/members/{member_id}/current-subscription`

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| member_id | integer | Yes | The ID of the member |

**Example Request:**

```bash
curl "http://localhost:8000/api/members/1/current-subscription"
```

**Success Response (200 OK):**

```json
{
  "id": 1,
  "name": "John Doe",
  "phone": "9876543210",
  "status": "active",
  "total_check_ins": 5,
  "created_at": "2024-01-15T10:30:00",
  "subscriptions": [
    {
      "id": 1,
      "member_id": 1,
      "plan_id": 1,
      "start_date": "2024-01-15T00:00:00",
      "end_date": "2024-02-14T00:00:00"
    }
  ]
}
```

**Error Responses:**

- `404 Not Found`: Member not found

---

### Get Member's Attendance Records

Retrieve all attendance records for a specific member.

**Endpoint:** `GET /api/members/{member_id}/attendance`

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| member_id | integer | Yes | The ID of the member |

**Example Request:**

```bash
curl "http://localhost:8000/api/members/1/attendance"
```

**Success Response (200 OK):**

```json
[
  {
    "id": 1,
    "member_id": 1,
    "check": "in",
    "time": "2024-01-15T09:00:00"
  },
  {
    "id": 2,
    "member_id": 1,
    "check": "out",
    "time": "2024-01-15T11:00:00"
  },
  {
    "id": 3,
    "member_id": 1,
    "check": "in",
    "time": "2024-01-16T09:30:00"
  }
]
```

**Error Responses:**

- `404 Not Found`: Member not found

---

### Get Member's Total Check-ins

Retrieve the total number of check-ins for a specific member. This count is automatically maintained by a database trigger.

**Endpoint:** `GET /api/members/{member_id}/check-ins`

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| member_id | integer | Yes | The ID of the member |

**Example Request:**

```bash
curl "http://localhost:8000/api/members/1/check-ins"
```

**Success Response (200 OK):**

```json
5
```

**Error Responses:**

- `404 Not Found`: Member not found

---

## Plans

Manage subscription plans with pricing and duration.

### Create Plan

Create a new subscription plan.

**Endpoint:** `POST /api/plans/`

**Request Body:**

```json
{
  "name": "string (required)",
  "price": "number (required)",
  "duration": "integer (required, days)"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/plans/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Monthly Premium",
    "price": 999.00,
    "duration": 30
  }'
```

**Success Response (201 Created):**

```json
{
  "id": 1,
  "name": "Monthly Premium",
  "price": 999.00,
  "duration": 30,
  "created_at": "2024-01-15T10:30:00"
}
```

**Error Responses:**

- `409 Conflict`: Plan name already exists
- `422 Unprocessable Entity`: Invalid input data

---

### List All Plans

Retrieve a list of all available plans.

**Endpoint:** `GET /api/plans/`

**Example Request:**

```bash
curl "http://localhost:8000/api/plans/"
```

**Success Response (200 OK):**

```json
[
  {
    "id": 1,
    "name": "Monthly Premium",
    "price": 999.00,
    "duration": 30,
    "created_at": "2024-01-15T10:30:00"
  },
  {
    "id": 2,
    "name": "Quarterly Elite",
    "price": 2799.00,
    "duration": 90,
    "created_at": "2024-01-15T10:35:00"
  },
  {
    "id": 3,
    "name": "Annual VIP",
    "price": 9999.00,
    "duration": 365,
    "created_at": "2024-01-15T10:40:00"
  }
]
```

---

## Subscriptions

Manage member subscriptions to plans.

### Create Subscription

Create a new subscription for a member. The end date is automatically calculated based on the plan's duration.

**Endpoint:** `POST /api/subscriptions/`

**Request Body:**

```json
{
  "member_id": "integer (required)",
  "plan_id": "integer (required)",
  "start_date": "string (required, ISO 8601 datetime)",
  "end_date": "string (optional, calculated automatically)"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/subscriptions/" \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1,
    "plan_id": 1,
    "start_date": "2024-01-15T00:00:00"
  }'
```

**Success Response (201 Created):**

```json
{
  "id": 1,
  "member_id": 1,
  "plan_id": 1,
  "start_date": "2024-01-15T00:00:00",
  "end_date": "2024-02-14T00:00:00"
}
```

**Error Responses:**

- `404 Not Found`: Member or plan not found
- `409 Conflict`: Subscription already exists for this member-plan combination
- `422 Unprocessable Entity`: Invalid input data

---

### List All Subscriptions

Retrieve a list of all subscriptions with pagination support.

**Endpoint:** `GET /api/subscriptions/`

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| offset | integer | No | 0 | Number of records to skip |
| limit | integer | No | 100 | Maximum number of records to return |

**Example Requests:**

```bash
# Get all subscriptions
curl "http://localhost:8000/api/subscriptions/"

# With pagination
curl "http://localhost:8000/api/subscriptions/?offset=0&limit=10"
```

**Success Response (200 OK):**

```json
[
  {
    "id": 1,
    "member_id": 1,
    "plan_id": 1,
    "start_date": "2024-01-15T00:00:00",
    "end_date": "2024-02-14T00:00:00"
  },
  {
    "id": 2,
    "member_id": 2,
    "plan_id": 2,
    "start_date": "2024-01-16T00:00:00",
    "end_date": "2024-04-15T00:00:00"
  }
]
```

---

## Attendance

Manage member check-ins and check-outs.

### Check In

Create a check-in record for a member. Requires an active subscription.

**Endpoint:** `POST /api/attendance/check-in`

**Request Body:**

```json
{
  "member_id": "integer (required)"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/attendance/check-in" \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1
  }'
```

**Success Response (201 Created):**

```json
{
  "id": 1,
  "member_id": 1,
  "check": "in",
  "time": "2024-01-15T09:00:00"
}
```

**Error Responses:**

- `403 Forbidden`: Member does not have an active subscription
- `404 Not Found`: Member not found
- `422 Unprocessable Entity`: Invalid input data

**Business Logic:**
- Validates that the member has an active subscription (current date between start_date and end_date)
- Automatically increments the member's `total_check_ins` counter via database trigger
- Records the current timestamp

---

### Check Out

Create a check-out record for a member. Requires an active subscription.

**Endpoint:** `POST /api/attendance/check-out`

**Request Body:**

```json
{
  "member_id": "integer (required)"
}
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/attendance/check-out" \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1
  }'
```

**Success Response (201 Created):**

```json
{
  "id": 2,
  "member_id": 1,
  "check": "out",
  "time": "2024-01-15T11:00:00"
}
```

**Error Responses:**

- `403 Forbidden`: Member does not have an active subscription
- `404 Not Found`: Member not found
- `422 Unprocessable Entity`: Invalid input data

**Business Logic:**
- Validates that the member has an active subscription (current date between start_date and end_date)
- Does NOT increment the check-ins counter (only check-ins are counted)
- Records the current timestamp

---

## Schemas

### AttendanceCheck (Enum)

```json
{
  "type": "string",
  "enum": ["in", "out"]
}
```

### MemberStatus (Enum)

```json
{
  "type": "string",
  "enum": ["active", "inactive"]
}
```

### MemberCreate

```json
{
  "name": "string (required)",
  "phone": "string (required)",
  "status": "MemberStatus (optional, default: active)",
  "total_check_ins": "integer (optional, default: 0)"
}
```

### MemberRead

```json
{
  "id": "integer",
  "name": "string",
  "phone": "string",
  "status": "MemberStatus",
  "total_check_ins": "integer",
  "created_at": "datetime (ISO 8601)"
}
```

### PlanCreate

```json
{
  "name": "string (required)",
  "price": "number (required)",
  "duration": "integer (required, days)"
}
```

### PlanRead

```json
{
  "id": "integer",
  "name": "string",
  "price": "number",
  "duration": "integer",
  "created_at": "datetime (ISO 8601)"
}
```

### SubscriptionCreate

```json
{
  "member_id": "integer (required)",
  "plan_id": "integer (required)",
  "start_date": "datetime (ISO 8601, required)",
  "end_date": "datetime (ISO 8601, optional)"
}
```

### SubscriptionRead

```json
{
  "id": "integer",
  "member_id": "integer",
  "plan_id": "integer",
  "start_date": "datetime (ISO 8601)",
  "end_date": "datetime (ISO 8601, nullable)"
}
```

### AttendanceBase

```json
{
  "member_id": "integer (required)"
}
```

### AttendanceRead

```json
{
  "id": "integer",
  "member_id": "integer",
  "check": "AttendanceCheck (in|out)",
  "time": "datetime (ISO 8601)"
}
```

---


