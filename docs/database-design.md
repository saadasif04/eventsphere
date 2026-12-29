# EventSphere — Database Design

## 1. Technology

- PostgreSQL 17
- SQLAlchemy ORM
- Psycopg 3
- Alembic for database migrations

## 2. Database Tables

### Users

Stores registered platform users.

| Column | Type | Constraints |
|---|---|---|
| id | Integer | Primary key, indexed |
| name | String(100) | Not null |
| email | String(255) | Unique, indexed |
| password_hash | String(255) | Not null |
| role | String(30) | Default: customer |
| created_at | DateTime | Default: UTC timestamp |

### Events

Stores events created by organizers.

| Column | Type | Constraints |
|---|---|---|
| id | Integer | Primary key, indexed |
| title | String(150) | Not null |
| description | Text | Nullable |
| category | String(100) | Not null |
| location | String(255) | Not null |
| starts_at | DateTime | Not null |
| capacity | Integer | Must be greater than 0 |
| organizer_id | Integer | Foreign key → users.id |
| created_at | DateTime | Default: UTC timestamp |

### Bookings

Stores customer bookings for events.

| Column | Type | Constraints |
|---|---|---|
| id | Integer | Primary key, indexed |
| user_id | Integer | Foreign key → users.id |
| event_id | Integer | Foreign key → events.id |
| quantity | Integer | Must be greater than 0 |
| status | String(30) | Default: confirmed |
| created_at | DateTime | Default: UTC timestamp |

## 3. Relationships

- One User can organize multiple Events.
- Each Event belongs to one Organizer.
- One User can have multiple Bookings.
- One Event can have multiple Bookings.
- Each Booking belongs to one User and one Event.

### Relationship overview

```text
User
 ├── organized_events (one-to-many)
 │      └── Event
 │           └── bookings (one-to-many)
 │                └── Booking
 │
 └── bookings (one-to-many)
        └── Booking
```

SQLAlchemy `relationship()` defines ORM navigation between objects, while `ForeignKey` enforces database-level references.

## 4. Database Constraints

- User email must be unique.
- Event capacity must be greater than zero.
- Booking quantity must be greater than zero.
- Event organizer references an existing user.
- Booking user and event references must point to existing records.

## 5. Database Sessions

SQLAlchemy sessions are managed through FastAPI dependency injection.

`get_db()` creates a database session for each request and closes it after the request finishes.

## 6. Database Migrations

Alembic manages database schema changes.

Commands:

```bash
alembic revision --autogenerate -m "migration description"
alembic upgrade head
alembic downgrade -1
alembic current
alembic history
```

The initial migration creates the Users, Events, and Bookings tables.

## 7. Important Implementation Note

Event creation currently uses a temporary hardcoded organizer ID for development and API testing. This will be replaced with the authenticated user's ID when authentication and authorization are implemented.