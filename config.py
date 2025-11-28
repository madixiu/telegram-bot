import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class - loads all settings from environment variables
    
    Environment variables needed:
    - BOT_TOKEN: Telegram bot API token
    - NOWPAYMENTS_API_KEY: NOWPayments API key
    - NOWPAYMENTS_IPN_SECRET: NOWPayments IPN webhook secret
    - CHANNEL_ID: Telegram channel ID where users get access
    - ADMIN_IDS: Comma-separated list of admin user IDs
    - DATABASE_URL: Database connection string (optional, defaults to SQLite)
    """
    
    # ==================== Telegram Bot ====================
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    
    # ==================== Payment Gateway (NOWPayments) ====================
    NOWPAYMENTS_API_KEY = os.getenv("NOWPAYMENTS_API_KEY")
    NOWPAYMENTS_IPN_SECRET = os.getenv("NOWPAYMENTS_IPN_SECRET")
    # Use sandbox mode for testing (default: True)
    NOWPAYMENTS_SANDBOX = os.getenv("NOWPAYMENTS_SANDBOX", "True").lower() == "true"
    
    # ==================== Database ====================
    # SQLite by default; use PostgreSQL for production:
    # postgresql://user:password@localhost/db_name
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bot_database.db")
    
    # ==================== Web Server ====================
    WEB_SERVER_HOST = os.getenv("WEB_SERVER_HOST", "0.0.0.0")
    WEB_SERVER_PORT = int(os.getenv("WEB_SERVER_PORT", 8000))
    
    # ==================== Telegram Channel ====================
    # Telegram channel ID where paid members get invited (e.g., -1001234567890)
    CHANNEL_ID = os.getenv("CHANNEL_ID")
    
    # ==================== Admin Access ====================
    # Parse comma-separated admin IDs from environment
    # Example: ADMIN_IDS="123456789,987654321"
    ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x]

# Create global config instance
config = Config()