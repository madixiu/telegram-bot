from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

def get_main_menu_keyboard():
    """Main menu reply keyboard"""
    keyboard = ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=False
    )
    keyboard.add(
        KeyboardButton("📋 Subscription Plans"),
        KeyboardButton("🔍 My Subscription")
    )
    keyboard.add(
        KeyboardButton("🆘 Help"),
        KeyboardButton("👤 Profile")
    )
    return keyboard

def get_plans_keyboard(include_check_subscription=True):
    """Inline keyboard for subscription plans"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    
    # Subscription plans
    keyboard.add(
        InlineKeyboardButton("1 Month - $10", callback_data="plan_1month"),
        InlineKeyboardButton("3 Months - $25", callback_data="plan_3months"),
        InlineKeyboardButton("1 Year - $80", callback_data="plan_1year")
    )
    
    if include_check_subscription:
        keyboard.add(InlineKeyboardButton("🔍 Check My Subscription", callback_data="check_subscription"))
    
    return keyboard

def get_payment_keyboard(payment_url: str, payment_id: str):
    """Keyboard for payment process"""
    keyboard = InlineKeyboardMarkup()
    keyboard.row(
        InlineKeyboardButton("💳 Pay Now", url=payment_url),
        InlineKeyboardButton("🔄 Check Status", callback_data=f"check_{payment_id}")
    )
    keyboard.add(InlineKeyboardButton("📋 Back to Plans", callback_data="back_to_plans"))
    return keyboard

def get_admin_keyboard():
    """Admin panel keyboard"""
    keyboard = InlineKeyboardMarkup()
    keyboard.row(
        InlineKeyboardButton("📊 Statistics", callback_data="admin_stats"),
        InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")
    )
    keyboard.row(
        InlineKeyboardButton("👥 Users", callback_data="admin_users"),
        InlineKeyboardButton("💰 Payments", callback_data="admin_payments")
    )
    return keyboard

def get_back_to_plans_keyboard():
    """Simple back to plans keyboard"""
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("📋 Back to Plans", callback_data="back_to_plans"))
    return keyboard

def get_help_keyboard():
    """Help section keyboard"""
    keyboard = InlineKeyboardMarkup()
    keyboard.row(
        InlineKeyboardButton("📞 Support", url="https://t.me/your_support"),
        InlineKeyboardButton("📚 FAQ", callback_data="faq")
    )
    keyboard.add(InlineKeyboardButton("💳 Payment Issues", callback_data="payment_help"))
    return keyboard