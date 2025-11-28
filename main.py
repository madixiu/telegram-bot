import asyncio
import threading
from bot.main import start_bot, bot, dp
from web.main import start_server
from config import config
from services.subscription_service import SubscriptionService

class Application:
    """Main application class that coordinates bot and web server"""
    
    def __init__(self):
        """Initialize application with bot, dispatcher, and services"""
        self.bot = bot
        self.dp = dp
        self.subscription_service = SubscriptionService()
    
    async def grant_channel_access(self, user_id: int, plan_id: str):
        """Grant channel access to user after successful payment
        
        This method is called from webhooks when payment is confirmed.
        It creates a one-time invite link and sends it to the user.
        
        Args:
            user_id: Telegram user ID
            plan_id: Subscription plan ID
        """
        try:
            from database import crud
            from database.database import SessionLocal
            from config import config
            
            # Create database session
            db = SessionLocal()
            try:
                # Create one-time channel invite link (expires after 1 use)
                invite_link = await self.bot.create_chat_invite_link(
                    chat_id=config.CHANNEL_ID,
                    member_limit=1
                )
                
                # Save invite link to database for tracking
                crud.create_channel_invite(db, user_id, invite_link.invite_link)
                
                # Send payment confirmation and invite link to user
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
    """Start FastAPI web server"""
    start_server()

def run_bot():
    """Start AIogram bot polling
    
    Note: start_bot uses executor.start_polling which is synchronous,
    so we call it directly without async wrapper
    """
    start_bot()

if __name__ == "__main__":
    # Create application instance
    app = Application()
    
    # Set global bot instance for webhooks (set on web.main module)
    # This allows the webhook handler to access bot methods
    from web import main as web_main
    web_main.bot_instance = app
    
    # Start FastAPI in a separate daemon thread
    # Daemon threads don't prevent program exit
    fastapi_thread = threading.Thread(target=run_fastapi, daemon=True)
    fastapi_thread.start()
    
    # Start AIogram bot in main thread
    # This blocks until bot stops
    print("🚀 Starting Telegram Bot + FastAPI Server...")
    run_bot()