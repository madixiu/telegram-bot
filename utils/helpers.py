import re
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Any, Dict
import random
import string

def validate_telegram_user(user_data: Dict) -> bool:
    """Validate Telegram user data"""
    if not user_data.get('id'):
        return False
    
    if not user_data.get('first_name'):
        return False
    
    return True

def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency amount"""
    if currency.upper() == "USD":
        return f"${amount:.2f}"
    elif currency.upper() == "EUR":
        return f"€{amount:.2f}"
    else:
        return f"{amount:.2f} {currency.upper()}"

def format_duration(days: int) -> str:
    """Format duration in human readable format"""
    if days < 30:
        return f"{days} day{'s' if days != 1 else ''}"
    elif days < 365:
        months = days // 30
        return f"{months} month{'s' if months != 1 else ''}"
    else:
        years = days // 365
        months = (days % 365) // 30
        if months > 0:
            return f"{years} year{'s' if years != 1 else ''} and {months} month{'s' if months != 1 else ''}"
        return f"{years} year{'s' if years != 1 else ''}"

def generate_random_string(length: int = 8) -> str:
    """Generate random string for various uses"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def is_valid_email(email: str) -> bool:
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

async def async_retry(operation, max_retries: int = 3, delay: float = 1.0):
    """Retry an async operation with exponential backoff"""
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            return await operation()
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = delay * (2 ** attempt)  # Exponential backoff
                await asyncio.sleep(wait_time)
    
    raise last_exception

def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert value to int"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert value to float"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to maximum length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def format_datetime(dt: datetime, format_type: str = "full") -> str:
    """Format datetime in different styles"""
    formats = {
        "full": "%Y-%m-%d %H:%M:%S",
        "date": "%Y-%m-%d",
        "time": "%H:%M:%S",
        "human": "%b %d, %Y at %H:%M",
        "short": "%d/%m/%Y"
    }
    format_str = formats.get(format_type, formats["full"])
    return dt.strftime(format_str)

def calculate_days_remaining(end_date: datetime) -> int:
    """Calculate days remaining until end date"""
    now = datetime.utcnow()
    if end_date < now:
        return 0
    return (end_date - now).days

def get_time_until_next_hour() -> int:
    """Get seconds until next full hour"""
    now = datetime.now()
    next_hour = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    return int((next_hour - now).total_seconds())

def format_user_display(user_data: Dict) -> str:
    """Format user data for display"""
    parts = []
    if user_data.get('first_name'):
        parts.append(user_data['first_name'])
    if user_data.get('last_name'):
        parts.append(user_data['last_name'])
    if user_data.get('username'):
        parts.append(f"(@{user_data['username']})")
    
    return ' '.join(parts) if parts else f"User {user_data.get('id', 'Unknown')}"

# Currency conversion rates (example - you'd use real API in production)
CURRENCY_RATES = {
    "USD": 1.0,
    "EUR": 0.85,
    "GBP": 0.73,
    "CAD": 1.25
}

def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
    """Simple currency conversion (for demo - use real API in production)"""
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()
    
    if from_currency not in CURRENCY_RATES or to_currency not in CURRENCY_RATES:
        return amount
    
    usd_amount = amount / CURRENCY_RATES[from_currency]
    return usd_amount * CURRENCY_RATES[to_currency]