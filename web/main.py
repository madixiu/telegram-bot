from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager

from config import config
from .webhooks import router as webhooks_router
from database.database import init_db

# Global reference to bot (will be set from main)
bot_instance = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting FastAPI server...")
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("❌ FastAPI server stopped")

app = FastAPI(
    title="Telegram Payment Bot API",
    description="Backend for Telegram payment bot",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(webhooks_router, prefix="/webhooks", tags=["webhooks"])

@app.get("/")
async def root():
    return {"status": "active", "service": "Telegram Payment Bot API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

def start_server():
    uvicorn.run(
        "web.main:app",
        host=config.WEB_SERVER_HOST,
        port=config.WEB_SERVER_PORT,
        reload=False  # Set to True for development
    )