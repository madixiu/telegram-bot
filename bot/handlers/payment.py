from aiogram import Dispatcher, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from services.payment_service import create_payment_invoice
from database import crud
from database.database import get_db
import logging

logger = logging.getLogger(__name__)

async def handle_plan_selection(callback_query: types.CallbackQuery):
    """Handle user clicking on a subscription plan"""
    # Extract plan ID from callback data
    plan_id = callback_query.data.replace("plan_", "")
    
    # Get database session and fetch plan details
    db = next(get_db())
    try:
        plan = crud.get_plan_by_id(db, plan_id)
        
        if not plan:
            await callback_query.answer("Invalid plan selected.", show_alert=True)
            return
        
        # Show loading message while creating payment
        await callback_query.message.edit_text(
            f"🔄 Creating payment for <b>{plan.plan_name}</b>..."
        )
        
        try:
            # Create NOWPayments invoice
            payment_url, payment_id = await create_payment_invoice(
                user_id=callback_query.from_user.id,
                plan_id=plan_id,
                amount=plan.price_usd,
                description=plan.plan_name
            )
            
            # Create inline keyboard with payment button
            keyboard = InlineKeyboardMarkup().add(
                InlineKeyboardButton("💳 Pay Now", url=payment_url),
                InlineKeyboardButton("🔄 Check Status", callback_data=f"check_{payment_id}")
            )
            
            # Show payment details and payment button
            await callback_query.message.edit_text(
                f"💰 <b>Payment Details</b>\n\n"
                f"• Plan: {plan.plan_name}\n"
                f"• Amount: ${plan.price_usd}\n"
                f"• Payment ID: <code>{payment_id}</code>\n\n"
                f"Click the button below to complete your payment:",
                reply_markup=keyboard
            )
            
        except Exception as e:
            logger.error(f"Payment creation error: {e}")
            await callback_query.message.edit_text(
                "❌ Error creating payment. Please try again later."
            )
    finally:
        # Always close database session to prevent memory leaks
        db.close()


async def handle_check_subscription(callback_query: types.CallbackQuery):
    """Handle user checking their active subscription"""
    # Get database session and fetch user's active subscription
    db = next(get_db())
    try:
        subscription = crud.get_active_subscription(db, callback_query.from_user.id)
        
        if subscription:
            from datetime import datetime
            # Calculate days remaining until subscription expires
            days_left = (subscription.end_date - datetime.utcnow()).days
            
            # Display active subscription info
            await callback_query.message.edit_text(
                f"✅ <b>Active Subscription</b>\n\n"
                f"• Plan: {subscription.plan.plan_name}\n"
                f"• Start: {subscription.start_date.strftime('%Y-%m-%d')}\n"
                f"• End: {subscription.end_date.strftime('%Y-%m-%d')}\n"
                f"• Days Left: {days_left}\n\n"
                f"Your channel access is active! 🎉"
            )
        else:
            # No active subscription - show plans again
            await callback_query.message.edit_text(
                "❌ No active subscription found.\n\n"
                "Please choose a plan to get access to our private channel."
            )
            # Import and call show_plans function
            from .start import show_plans
            await show_plans(callback_query.message)
    finally:
        # Always close database session to prevent memory leaks
        db.close()


def register_handlers(dp: Dispatcher):
    """Register payment-related handlers"""
    # Handler for plan selection callback
    dp.register_callback_query_handler(handle_plan_selection, lambda c: c.data.startswith('plan_'))
    
    # Handler for checking subscription status
    dp.register_callback_query_handler(handle_check_subscription, lambda c: c.data == 'check_subscription')