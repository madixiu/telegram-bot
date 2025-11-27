from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from .models import User, SubscriptionPlan, Payment, Subscription, ChannelInvite

# User operations
def get_or_create_user(db: Session, user_id: int, username: str = None, first_name: str = None):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        user = User(user_id=user_id, username=username, first_name=first_name)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.user_id == user_id).first()

# Subscription Plan operations
def get_subscription_plans(db: Session):
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()

def get_plan_by_id(db: Session, plan_id: str):
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.plan_id == plan_id).first()

# Payment operations
def create_payment(db: Session, user_id: int, plan_id: str, amount: float, nowpayments_invoice_id: str):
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
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if payment:
        payment.payment_status = status
        if status == "finished":
            payment.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(payment)
    return payment

# Subscription operations
def create_subscription(db: Session, user_id: int, plan_id: str, payment_id: str):
    plan = get_plan_by_id(db, plan_id)
    if not plan:
        return None
    
    # Deactivate any existing active subscriptions
    db.query(Subscription).filter(
        and_(Subscription.user_id == user_id, Subscription.is_active == True)
    ).update({"is_active": False})
    
    # Create new subscription
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=plan.duration_days)
    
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
    return db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.utcnow()
        )
    ).first()

# Invite operations
def create_channel_invite(db: Session, user_id: int, invite_link: str, expires_hours: int = 24):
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