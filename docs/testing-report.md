# EventSphere — Testing Report

## 1. Testing Environment

- Backend: Python + FastAPI
- Database: PostgreSQL 17
- ORM: SQLAlchemy
- API testing tool: FastAPI Swagger UI
- Local server: Uvicorn

## 2. Event CRUD Testing

| Test | Expected Result | Status |
|---|---|---|
| Create event | 201 Created | Passed |
| List events | 200 OK | Passed |
| Retrieve existing event | 200 OK | Passed |
| Update event | 200 OK | Passed |
| Delete event | 204 No Content | Passed |
| Retrieve deleted event | 404 Not Found | Passed |

## 3. Search and Pagination Testing

| Test | Expected Result | Status |
|---|---|---|
| Search by event title | Matching events returned | Passed |
| Filter by category | Matching category returned | Passed |
| Filter by location | Matching location returned | Passed |
| Pagination | Correct page and result limit | Passed |

## 4. Validation and Error Testing

| Test | Expected Result | Status |
|---|---|---|
| Title shorter than minimum length | 422 | Passed |
| Negative event capacity | 422 | Passed |
| Nonexistent event ID | 404 | Passed |
| Page number below minimum | 422 | Passed |
| Limit above maximum | 422 | Passed |

## 5. Database Verification

- Successfully connected FastAPI to PostgreSQL through SQLAlchemy and Psycopg.
- Verified database persistence after event creation.
- Verified organizer foreign-key relationship.
- Verified that event updates persist.
- Verified that deleted events are no longer retrievable.

## 6. Conclusion

The Event CRUD API has been implemented and tested successfully.

The implementation includes request validation, database persistence, pagination, filtering, service-layer separation, and missing-record handling.

Authentication, authorization, booking operations, and automated test suites remain part of subsequent development phases.