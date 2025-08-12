from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, engine
from .routers import auth, users, items

settings = get_settings()

# Create tables on startup if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["health"]) 
def read_root():
    return {"status": "ok", "app": settings.app_name, "env": settings.environment}


# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)
