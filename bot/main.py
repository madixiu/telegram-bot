from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.types import ParseMode
from aiogram.utils import executor
import asyncio
from config import config

# Initialize bot with token and parse_mode HTML for formatted messages
bot = Bot(token=config.BOT_TOKEN, parse_mode=ParseMode.HTML)

# Initialize memory storage for user conversation states (FSM)
storage = MemoryStorage()

# Create dispatcher to handle updates and route them to handlers
dp = Dispatcher(bot, storage=storage)

async def setup_bot():
    """Setup bot commands and import handlers
    
    This function:
    1. Imports all handler modules
    2. Registers handlers for different message types and callbacks
    3. Sets bot commands visible in the Telegram UI
    """
    from .handlers import start, payment, admin
    
    # Register handlers from different modules
    start.register_handlers(dp)
    payment.register_handlers(dp)
    admin.register_handlers(dp)
    
    # Define bot commands (shown when users type /)
    commands = [
        types.BotCommand("start", "Start the bot"),
        types.BotCommand("plans", "View subscription plans"),
        types.BotCommand("subscription", "Check your subscription"),
        types.BotCommand("help", "Get help")
    ]
    
    # Add admin command if admin IDs are configured
    if config.ADMIN_IDS:
        commands.append(types.BotCommand("stats", "Admin statistics"))
    
    # Set commands in Telegram
    await bot.set_my_commands(commands)

async def on_startup(dp):
    """Bot startup handler - called when bot starts polling"""
    await setup_bot()
    print("🤖 Bot started!")

async def on_shutdown(dp):
    """Bot shutdown handler - called when bot stops polling"""
    await bot.close()
    print("❌ Bot stopped!")

def start_bot():
    """Start the bot polling
    
    This function blocks until the bot is stopped with Ctrl+C
    or through shutdown signal
    """
    executor.start_polling(dp, on_startup=on_startup, on_shutdown=on_shutdown)