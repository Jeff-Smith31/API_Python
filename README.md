# API_Python

A sample RESTful API written in Python using FastAPI and SQLAlchemy. It includes a SQL database with sample data and secure endpoints.

## Features
- SQLite (default) or any SQLAlchemy-supported DB via DATABASE_URL
- SQLAlchemy models (User, Item)
- Secure auth with JWT (password hashing via bcrypt)
- CRUD endpoints for items, user registration, and profile
- Input validation with Pydantic
- CORS support and environment-based config (.env)

## Getting Started

1. Create and activate a virtual environment (recommended)

   - macOS/Linux:
     python3 -m venv .venv
     source .venv/bin/activate

   - Windows (PowerShell):
     py -3 -m venv .venv
     .\.venv\Scripts\Activate.ps1

2. Install dependencies

   pip install -r requirements.txt

3. Configure environment

   cp .env.example .env
   # Edit .env to set JWT_SECRET_KEY to a strong, random value for production

4. Initialize and seed the database

   python -m scripts.init_db

5. Run the API server

   uvicorn app.main:app --reload

Open http://127.0.0.1:8000/docs for interactive API docs.

## Security Best Practices Implemented
- Passwords are hashed with PBKDF2-SHA256 using passlib (never stored in plaintext)
- Legacy bcrypt ($2b$) password hashes are automatically upgraded to PBKDF2-SHA256 upon a user's next successful login
- JWT-based auth with short-lived access tokens
- Principle of least privilege in endpoints (ownership checks on item deletion)
- Avoids sensitive error leakage (generic auth errors)
- CORS configured via environment
- Uses parameterized queries through ORM to mitigate SQL injection

## API Overview
- POST /auth/token: obtain JWT (OAuth2 password flow; username is email)
- POST /users/: register a new user
- GET /users/me: current user's profile (requires Authorization: Bearer <token>)
- GET /items/: list items with pagination (skip, limit) and search (q)
- GET /items/{id}: get a single item
- POST /items/: create an item (requires auth)
- DELETE /items/{id}: delete item (owner or admin)

## Notes
- Default DB is SQLite file at ./data.db. Change DATABASE_URL in .env to use Postgres/MySQL, e.g.:
  DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/mydb
- For production, ensure you:
  - Set a strong JWT_SECRET_KEY
  - Use HTTPS and a robust database
  - Set explicit CORS origins, not '*'
  - Consider adding rate limiting and refresh tokens depending on needs
