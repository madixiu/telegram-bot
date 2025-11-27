import logging
import sys
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime

def setup_logger(name: str = "telegram_bot", log_level: str = "INFO"):
    """Setup comprehensive logger with file and console handlers"""
    
    # Create logs directory if it doesn't exist
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Log format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # File handler - all logs
    file_handler = RotatingFileHandler(
        f"logs/bot_{datetime.now().strftime('%Y%m%d')}.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Error file handler - only errors
    error_handler = RotatingFileHandler(
        f"logs/errors_{datetime.now().strftime('%Y%m%d')}.log",
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    
    return logger

# Create default logger instance
logger = setup_logger()

def log_payment_event(user_id: int, event: str, details: dict = None):
    """Log payment-related events"""
    log_details = f"User {user_id} - {event}"
    if details:
        log_details += f" - {details}"
    logger.info(log_details)

def log_subscription_event(user_id: int, event: str, plan: str = None):
    """Log subscription-related events"""
    log_msg = f"User {user_id} - {event}"
    if plan:
        log_msg += f" - Plan: {plan}"
    logger.info(log_msg)

def log_admin_action(admin_id: int, action: str, target: str = None):
    """Log admin actions for audit"""
    log_msg = f"Admin {admin_id} - {action}"
    if target:
        log_msg += f" - Target: {target}"
    logger.info(log_msg)