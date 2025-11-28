from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager

from config import config
from .webhooks import router as webhooks_router
from database.database import init_db

# Global reference to bot (will be set from main)
# This allows webhook handlers to call bot methods
bot_instance = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager
    
    Startup: Initialize database and run migrations
    Shutdown: Clean up resources
    """
    # Startup
    print("🚀 Starting FastAPI server...")
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("❌ FastAPI server stopped")

# Create FastAPI application
app = FastAPI(
    title="Telegram Payment Bot API",
    description="Backend for Telegram payment bot with subscription management",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include webhook router (handles /webhooks/* routes)
app.include_router(webhooks_router, prefix="/webhooks", tags=["webhooks"])

@app.get("/")
async def root():
    """Root endpoint - check if API is running"""
    return {"status": "active", "service": "Telegram Payment Bot API"}

@app.get("/health")
async def health_check():
    """Health check endpoint - used by monitoring systems"""
    return {"status": "healthy"}

def start_server():
    """Start the uvicorn server
    
    Configuration:
    - auto_reload disabled for production
    - Set reload=True for development with auto-restart on file changes
    """
    uvicorn.run(
        "web.main:app",
        host=config.WEB_SERVER_HOST,
        port=config.WEB_SERVER_PORT,
        reload=False  # Set to True for development
    )