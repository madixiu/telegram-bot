import asyncio
import threading
from bot.main import start_bot, bot, dp
from web.main import start_server
from config import config
from services.subscription_service import SubscriptionService

class Application:
    def __init__(self):
        self.bot = bot
        self.dp = dp
        self.subscription_service = SubscriptionService()
    
    async def grant_channel_access(self, user_id: int, plan_id: str):
        """Grant channel access to user - called from webhooks"""
        try:
            from database import crud
            from database.database import SessionLocal
            from config import config
            
            db = SessionLocal()
            try:
                # Create invite link
                invite_link = await self.bot.create_chat_invite_link(
                    chat_id=config.CHANNEL_ID,
                    member_limit=1
                )
                
                # Save invite to database
                crud.create_channel_invite(db, user_id, invite_link.invite_link)
                
                # Send message to user
                await self.bot.send_message(
                    user_id,
                    f"🎉 <b>Payment Confirmed!</b>\n\n"
                    f"Your subscription has been activated!\n"
                    f"Plan: {plan_id}\n\n"
                    f"Click here to join the private channel:\n"
                    f"<code>{invite_link.invite_link}</code>\n\n"
                    f"This link is valid for one use only.",
                    parse_mode="HTML"
                )
                
                print(f"✅ Granted channel access to user {user_id}")
            finally:
                db.close()
                
        except Exception as e:
            print(f"❌ Error granting access: {e}")

def run_fastapi():
    start_server()

def run_bot():
    # start_bot is synchronous (uses executor.start_polling); call directly
    start_bot()

if __name__ == "__main__":
    # Create application instance
    app = Application()
    
    # Set global bot instance for webhooks (set on web.main module)
    web_main.bot_instance = app
    
    # Start FastAPI in a separate thread
    fastapi_thread = threading.Thread(target=run_fastapi, daemon=True)
    fastapi_thread.start()
    
    # Start AIogram bot in main thread
    print("🚀 Starting Telegram Bot + FastAPI Server...")
    run_bot()