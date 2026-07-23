# API Documentation

Base URL: `/api/v1`

## Authentication

### Register `POST /auth/register`

```json
{ "email": "user@example.com", "username": "johndoe", "password": "secret123" }
```

Response: `User` object

### Login `POST /auth/login`

```json
{ "username": "johndoe", "password": "secret123" }
```

Response: `{ "access_token": "...", "token_type": "bearer" }`

### Get Me `GET /auth/me`

Headers: `Authorization: Bearer <token>`

Response: `User` object

---

## Boards

All endpoints require `Authorization: Bearer <token>`.

### List Boards `GET /boards`

Response: `[Board, ...]`

### Get Board `GET /boards/{id}`

### Create Board `POST /boards`

```json
{ "title": "My Board" }
```

### Update Board `PATCH /boards/{id}`

```json
{ "title": "New Title" }
```

### Delete Board `DELETE /boards/{id}`

---

## Columns

### List Columns `GET /boards/{boardId}/columns`

### Create Column `POST /boards/{boardId}/columns`

```json
{ "title": "To Do", "position": 0 }
```

### Update Column `PATCH /boards/{boardId}/columns/{columnId}`

```json
{ "title": "In Progress", "position": 1 }
```

### Delete Column `DELETE /boards/{boardId}/columns/{columnId}`

---

## Cards

### List Cards `GET /boards/{boardId}/columns/{columnId}/cards`

### Create Card `POST /boards/{boardId}/columns/{columnId}/cards`

```json
{ "title": "Setup CI/CD", "description": "Configure GitHub Actions", "position": 0 }
```

### Update Card `PATCH /boards/{boardId}/columns/{columnId}/cards/{cardId}`

```json
{ "title": "New Title", "description": "Updated desc", "position": 2, "column_id": 5 }
```

### Delete Card `DELETE /boards/{boardId}/columns/{columnId}/cards/{cardId}`

---

## AI

### Ask AI `POST /boards/{boardId}/ai/suggest`

```json
{
  "prompt": "Suggest 3 new tasks for the 'In Progress' column",
  "api_base": "https://api.openai.com/v1",
  "api_key": "sk-...",
  "model": "gpt-4o-mini"
}
```

Response: `{ "reply": "..." }`

---

## Schemas

### User
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Board
```json
{
  "id": 1,
  "title": "My Board",
  "owner_id": 1,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Column
```json
{
  "id": 1,
  "board_id": 1,
  "title": "To Do",
  "position": 0,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Card
```json
{
  "id": 1,
  "column_id": 1,
  "title": "Setup CI/CD",
  "description": "Configure GitHub Actions",
  "position": 0,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

## Example

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"a@b.com","username":"test","password":"pass"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"pass"}' | jq -r '.access_token')

# Create board
curl -X POST http://localhost:8000/api/v1/boards \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Sprint 24"}'

# Create columns
curl -X POST http://localhost:8000/api/v1/boards/1/columns \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"To Do"}'

curl -X POST http://localhost:8000/api/v1/boards/1/columns \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Done"}'

# Create a card
curl -X POST http://localhost:8000/api/v1/boards/1/columns/1/cards \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Write API docs"}'
```
