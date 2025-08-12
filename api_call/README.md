# API Client (api_call)

A simple Python CLI client to access the FastAPI server in this repository.

Prerequisites:
- API server running (see project README):
  uvicorn app.main:app --reload
- Database initialized with sample data:
  python -m scripts.init_db

Install client dependency (requests):
  pip install -r requirements.txt

Default base URL: http://127.0.0.1:8000
You can change it with environment variable API_BASE_URL or the --base-url flag.

Seeded users (from scripts/init_db.py):
- admin@example.com / AdminPass123!
- alice@example.com / AlicePass123!
- bob@example.com / BobPass123!

Examples:
- Login and print token:
  python api_call/client.py login --email admin@example.com --password AdminPass123!

- Get current user profile (requires auth):
  python api_call/client.py me --email alice@example.com --password AlicePass123!

- List items (public):
  python api_call/client.py list-items

- Create item (requires auth):
  python api_call/client.py create-item --title "Hello" --description "World" --email alice@example.com --password AlicePass123!

- Delete item (requires owner or admin):
  python api_call/client.py delete-item --id 1 --email admin@example.com --password AdminPass123!
