from aiogram import Dispatcher, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from database import crud
from database.database import get_db
from sqlalchemy.orm import Session

async def start_command(message: types.Message):
    db = next(get_db())
    
    # Create or get user
    user = crud.get_or_create_user(
        db, 
        message.from_user.id, 
        message.from_user.username, 
        message.from_user.first_name
    )
    
    # Check active subscription
    subscription = crud.get_active_subscription(db, user.user_id)
    
    if subscription:
        await message.answer(
            f"✅ <b>Welcome back!</b>\n\n"
            f"You have an active <b>{subscription.plan.plan_name}</b> subscription.\n"
            f"Expires: {subscription.end_date.strftime('%Y-%m-%d')}\n\n"
            f"Use /plans to extend your subscription."
        )
    else:
        await show_plans(message)

async def show_plans_command(message: types.Message):
    await show_plans(message)

async def show_plans(message: types.Message):
    db = next(get_db())
    plans = crud.get_subscription_plans(db)
    
    keyboard = InlineKeyboardMarkup(row_width=1)
    
    for plan in plans:
        keyboard.add(InlineKeyboardButton(
            f"{plan.plan_name} - ${plan.price_usd}",
            callback_data=f"plan_{plan.plan_id}"
        ))
    
    keyboard.add(InlineKeyboardButton("🔍 Check Subscription", callback_data="check_subscription"))
    
    await message.answer(
        "📋 <b>Choose your subscription plan:</b>\n\n"
        "• <b>1 Month</b>: $10\n"
        "• <b>3 Months</b>: $25 (Save $5)\n"  
        "• <b>1 Year</b>: $80 (Save $40)\n\n"
        "Select a plan below:",
        reply_markup=keyboard
    )

def register_handlers(dp: Dispatcher):
    dp.register_message_handler(start_command, commands=["start"])
    dp.register_message_handler(show_plans_command, commands=["plans"])