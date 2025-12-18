# RAG Chatbot Backend

Backend API for the Physical AI & Humanoid Robotics book RAG chatbot system.

## Features

- **RAG Chatbot**: Answer questions about book content using OpenAI and Qdrant
- **Text Selection Queries**: Ask questions about specific selected text
- **User Authentication**: Signup/signin with user background questionnaire
- **Content Personalization**: Adapt content based on user's software/hardware background
- **Urdu Translation**: Translate chapters to Urdu language
- **Chat History**: Store and retrieve conversation history

## Tech Stack

- **Framework**: FastAPI
- **Database**: Neon Serverless Postgres
- **Vector DB**: Qdrant Cloud
- **AI**: OpenAI API, Cohere Embeddings
- **Auth**: JWT tokens with bcrypt password hashing

## Setup

1. **Install dependencies**:
   ```bash
   uv sync
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and credentials
   ```

3. **Index book content**:
   ```bash
   uv run python main.py
   ```

4. **Run migrations**:
   ```bash
   uv run alembic upgrade head
   ```

5. **Start development server**:
   ```bash
   uv run uvicorn app.main:app --reload
   ```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── dependencies.py      # Dependency injection
│   ├── core/               # Core utilities
│   ├── models/             # Database models
│   ├── schemas/            # Pydantic schemas
│   ├── routers/            # API routes
│   └── services/           # Business logic
├── alembic/                # Database migrations
├── main.py                 # Content indexing script
└── pyproject.toml          # Dependencies
```

## Environment Variables

See `.env.example` for required environment variables.
