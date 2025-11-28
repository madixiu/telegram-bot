from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from .models import User, SubscriptionPlan, Payment, Subscription, ChannelInvite

# ==================== User Operations ====================

def get_or_create_user(db: Session, user_id: int, username: str = None, first_name: str = None):
    """Get existing user or create new one
    
    Args:
        db: Database session
        user_id: Telegram user ID
        username: User's Telegram username (optional)
        first_name: User's first name (optional)
        
    Returns:
        User object
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        # Create new user if doesn't exist
        user = User(user_id=user_id, username=username, first_name=first_name)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

def get_user(db: Session, user_id: int):
    """Get user by ID
    
    Args:
        db: Database session
        user_id: Telegram user ID
        
    Returns:
        User object or None if not found
    """
    return db.query(User).filter(User.user_id == user_id).first()

# ==================== Subscription Plan Operations ====================

def get_subscription_plans(db: Session):
    """Get all active subscription plans
    
    Args:
        db: Database session
        
    Returns:
        List of active SubscriptionPlan objects
    """
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()

def get_plan_by_id(db: Session, plan_id: str):
    """Get subscription plan by ID
    
    Args:
        db: Database session
        plan_id: Subscription plan ID (e.g., '1month', '3months')
        
    Returns:
        SubscriptionPlan object or None if not found
    """
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.plan_id == plan_id).first()

# ==================== Payment Operations ====================

def create_payment(db: Session, user_id: int, plan_id: str, amount: float, nowpayments_invoice_id: str):
    """Create a payment record
    
    Called when user initiates payment via NOWPayments API.
    Payment status starts as 'pending' until webhook confirms completion.
    
    Args:
        db: Database session
        user_id: Telegram user ID
        plan_id: Subscription plan ID
        amount: Payment amount in USD
        nowpayments_invoice_id: NOWPayments invoice ID
        
    Returns:
        Payment object
    """
    payment = Payment(
        user_id=user_id,
        plan_id=plan_id,
        amount=amount,
        nowpayments_invoice_id=nowpayments_invoice_id
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

def update_payment_status(db: Session, payment_id: str, status: str):
    """Update payment status (called from webhook when payment completes)
    
    Args:
        db: Database session
        payment_id: Payment ID
        status: New payment status (e.g., 'finished', 'failed')
        
    Returns:
        Updated Payment object or None if not found
    """
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if payment:
        payment.payment_status = status
        # Set completion time if payment is finished
        if status == "finished":
            payment.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(payment)
    return payment

# ==================== Subscription Operations ====================

def create_subscription(db: Session, user_id: int, plan_id: str, payment_id: str):
    """Create subscription after successful payment
    
    Process:
    1. Fetch subscription plan details to get duration
    2. Deactivate any existing active subscriptions
    3. Create new subscription with calculated end_date
    
    Args:
        db: Database session
        user_id: Telegram user ID
        plan_id: Subscription plan ID
        payment_id: Payment ID (links to payment record)
        
    Returns:
        Subscription object or None if plan not found
    """
    plan = get_plan_by_id(db, plan_id)
    if not plan:
        return None
    
    # Deactivate any existing active subscriptions for this user
    db.query(Subscription).filter(
        and_(Subscription.user_id == user_id, Subscription.is_active == True)
    ).update({"is_active": False})
    
    # Calculate subscription dates
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=plan.duration_days)
    
    # Create new subscription
    subscription = Subscription(
        user_id=user_id,
        plan_id=plan_id,
        payment_id=payment_id,
        start_date=start_date,
        end_date=end_date,
        is_active=True
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return subscription

def get_active_subscription(db: Session, user_id: int):
    """Get user's active subscription (if any)
    
    Checks for:
    1. is_active = True
    2. end_date is in the future
    
    Args:
        db: Database session
        user_id: Telegram user ID
        
    Returns:
        Subscription object or None if no active subscription
    """
    return db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.utcnow()
        )
    ).first()

# ==================== Channel Invite Operations ====================

def create_channel_invite(db: Session, user_id: int, invite_link: str, expires_hours: int = 24):
    """Create and store channel invite link
    
    When user gets access to private channel, we create a one-time
    invite link and track it for expiration.
    
    Args:
        db: Database session
        user_id: Telegram user ID
        invite_link: The actual invite link URL
        expires_hours: How many hours until link expires (default: 24)
        
    Returns:
        ChannelInvite object
    """
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    invite = ChannelInvite(
        user_id=user_id,
        invite_link=invite_link,
        expires_at=expires_at
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)
    return invite