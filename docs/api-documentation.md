# EventSphere — API Documentation

## 1. Overview

EventSphere provides REST API endpoints for managing events.

**Base URL:** `http://localhost:8000`

**API prefix:** `/api`

Interactive API documentation is available through FastAPI Swagger UI:

`http://localhost:8000/docs`

## 2. Event Endpoints

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/api/events/` | Create an event | 201 |
| GET | `/api/events/` | List events | 200 |
| GET | `/api/events/{event_id}` | Retrieve an event | 200 |
| PUT | `/api/events/{event_id}` | Update an event | 200 |
| DELETE | `/api/events/{event_id}` | Delete an event | 204 |

## 3. Create Event

**POST** `/api/events/`

Request body:

```json
{
  "title": "EventSphere Tech Conference",
  "description": "A technology conference in Islamabad",
  "category": "Technology",
  "location": "Islamabad",
  "starts_at": "2027-02-15T10:00:00",
  "capacity": 100
}
```

The backend validates the request using the `EventCreate` Pydantic schema.

The organizer ID is currently assigned temporarily by the backend.

## 4. List Events

**GET** `/api/events/`

Supported query parameters:

| Parameter | Description | Default |
|---|---|---|
| page | Page number (minimum 1) | 1 |
| limit | Results per page (1–100) | 10 |
| search | Partial title search | None |
| category | Case-insensitive category filter | None |
| location | Partial location search | None |

Example:

`GET /api/events/?page=1&limit=10&search=Tech&category=Technology&location=Islamabad`

Response structure:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "limit": 10,
  "pages": 0
}
```

## 5. Retrieve Event

**GET** `/api/events/{event_id}`

Example:

`GET /api/events/5`

Returns the requested event or `404 Not Found` if it does not exist.

## 6. Update Event

**PUT** `/api/events/{event_id}`

Example request:

```json
{
  "title": "Updated EventSphere Conference",
  "location": "Rawalpindi",
  "capacity": 150
}
```

Only supplied fields are updated. Unspecified fields retain their existing values.

## 7. Delete Event

**DELETE** `/api/events/{event_id}`

Example:

`DELETE /api/events/5`

Returns `204 No Content` when deletion succeeds.

## 8. Error Responses

| Status | Meaning |
|---|---|
| 404 | Requested event does not exist |
| 422 | Request validation failed |

Swagger UI provides interactive request execution and response inspection.