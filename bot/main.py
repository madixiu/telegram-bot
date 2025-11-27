from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.types import ParseMode
from aiogram.utils import executor
import asyncio
from config import config

# Initialize bot and dispatcher
bot = Bot(token=config.BOT_TOKEN, parse_mode=ParseMode.HTML)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

async def setup_bot():
    """Setup bot commands and import handlers"""
    from .handlers import start, payment, admin
    
    # Register handlers
    start.register_handlers(dp)
    payment.register_handlers(dp)
    admin.register_handlers(dp)
    
    # Set bot commands
    commands = [
        types.BotCommand("start", "Start the bot"),
        types.BotCommand("plans", "View subscription plans"),
        types.BotCommand("subscription", "Check your subscription"),
        types.BotCommand("help", "Get help")
    ]
    
    if config.ADMIN_IDS:
        commands.append(types.BotCommand("stats", "Admin statistics"))
    
    await bot.set_my_commands(commands)

async def on_startup(dp):
    await setup_bot()
    print("🤖 Bot started!")

async def on_shutdown(dp):
    await bot.close()
    print("❌ Bot stopped!")

def start_bot():
    """Start the bot (to be called from main application)"""
    executor.start_polling(dp, on_startup=on_startup, on_shutdown=on_shutdown)