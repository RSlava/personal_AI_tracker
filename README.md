# Kanban Board

A Trello-like Kanban board with fully customizable columns, drag-and-drop cards, and AI integration via OpenAI-compatible API.

## Quick Start

```bash
docker compose up --build
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## Services

| Service  | Port  | Description              |
|----------|-------|--------------------------|
| Frontend | 5173  | React + TypeScript UI    |
| Backend  | 8000  | FastAPI REST API         |
| Database | 5432  | PostgreSQL 16            |

## Production

```bash
docker compose -f docker-compose.prod.yml up --build
```

Frontend served on port 80 via nginx.

## Development (without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## AI Integration

1. Open a board
2. Click "AI Assistant"
3. Enter your OpenAI-compatible API endpoint, key, and model
4. Ask for suggestions — the AI will see your board state and respond

## Project Structure

```
apps/kanban-board/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app
│   │   ├── config.py         # Settings
│   │   ├── database.py       # Async SQLAlchemy
│   │   ├── deps.py           # Auth dependencies
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── routes/           # API routes
│   │   └── services/         # Business logic
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/             # Axios client + endpoints
│   │   ├── pages/           # BoardList, BoardView, Auth
│   │   └── App.tsx          # Router + auth state
│   └── Dockerfile
├── docker-compose.yml
└── docker-compose.prod.yml
```
