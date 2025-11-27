from aiogram import Dispatcher, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from database import crud
from database.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import func
from config import config
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

async def admin_stats(message: types.Message):
    """Admin command to get bot statistics"""
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ Access denied.")
        return

    db = next(get_db())
    
    try:
        # Get statistics
        total_users = db.query(crud.User).count()
        active_subscriptions = db.query(crud.Subscription).filter(
            crud.Subscription.is_active == True,
            crud.Subscription.end_date > datetime.utcnow()
        ).count()
        
        total_payments = db.query(crud.Payment).filter(
            crud.Payment.payment_status == "finished"
        ).count()
        
        total_revenue_result = db.query(func.sum(crud.Payment.amount)).filter(
            crud.Payment.payment_status == "finished"
        ).scalar()
        total_revenue = total_revenue_result or 0
        
        # Recent payments (last 10)
        recent_payments = db.query(crud.Payment).filter(
            crud.Payment.payment_status == "finished"
        ).order_by(crud.Payment.completed_at.desc()).limit(10).all()
        
        stats_text = (
            "📊 <b>Admin Statistics</b>\n\n"
            f"• 👥 Total Users: <b>{total_users}</b>\n"
            f"• ✅ Active Subscriptions: <b>{active_subscriptions}</b>\n"
            f"• 💰 Total Payments: <b>{total_payments}</b>\n"
            f"• 💵 Total Revenue: <b>${total_revenue:.2f}</b>\n\n"
            "<b>Recent Payments:</b>\n"
        )
        
        for payment in recent_payments:
            user = payment.user
            stats_text += f"• {user.first_name} - ${payment.amount} - {payment.completed_at.strftime('%Y-%m-%d %H:%M')}\n"
        
        keyboard = InlineKeyboardMarkup().add(
            InlineKeyboardButton("🔄 Refresh", callback_data="admin_refresh_stats"),
            InlineKeyboardButton("📧 Broadcast", callback_data="admin_broadcast")
        )
        
        await message.answer(stats_text, reply_markup=keyboard, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Admin stats error: {e}")
        await message.answer("❌ Error retrieving statistics.")

async def admin_broadcast_start(message: types.Message):
    """Start broadcast message to all users"""
    if message.from_user.id not in config.ADMIN_IDS:
        return
    
    await message.answer(
        "📢 <b>Broadcast Message</b>\n\n"
        "Send me the message you want to broadcast to all users:",
        parse_mode="HTML"
    )
    # You would set a state here for the next message

async def handle_admin_refresh(callback_query: types.CallbackQuery):
    """Refresh admin statistics"""
    if callback_query.from_user.id not in config.ADMIN_IDS:
        await callback_query.answer("Access denied.", show_alert=True)
        return
    
    # Reuse the admin_stats function logic
    db = next(get_db())
    
    total_users = db.query(crud.User).count()
    active_subscriptions = db.query(crud.Subscription).filter(
        crud.Subscription.is_active == True,
        crud.Subscription.end_date > datetime.utcnow()
    ).count()
    
    total_revenue_result = db.query(func.sum(crud.Payment.amount)).filter(
        crud.Payment.payment_status == "finished"
    ).scalar()
    total_revenue = total_revenue_result or 0
    
    stats_text = (
        "📊 <b>Admin Statistics (Refreshed)</b>\n\n"
        f"• 👥 Total Users: <b>{total_users}</b>\n"
        f"• ✅ Active Subscriptions: <b>{active_subscriptions}</b>\n"
        f"• 💵 Total Revenue: <b>${total_revenue:.2f}</b>\n"
        f"• 🕒 Last Update: <b>{datetime.now().strftime('%H:%M:%S')}</b>"
    )
    
    await callback_query.message.edit_text(stats_text, parse_mode="HTML")

def register_handlers(dp: Dispatcher):
    dp.register_message_handler(admin_stats, commands=["stats"])
    dp.register_message_handler(admin_broadcast_start, commands=["broadcast"])
    dp.register_callback_query_handler(handle_admin_refresh, lambda c: c.data == "admin_refresh_stats")