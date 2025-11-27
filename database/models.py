from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID  # Add this import
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    join_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    payments = relationship("Payment", back_populates="user")
    subscriptions = relationship("Subscription", back_populates="user")

class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    
    plan_id = Column(String(50), primary_key=True)
    plan_name = Column(String(100), nullable=False)
    duration_days = Column(Integer, nullable=False)
    price_usd = Column(Float, nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="plan")

class Payment(Base):
    __tablename__ = "payments"
    
    # Change to UUID for PostgreSQL (better performance)
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    plan_id = Column(String(50), ForeignKey("subscription_plans.plan_id"))
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="usd")
    payment_status = Column(String(20), default="pending")
    nowpayments_invoice_id = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="payments")
    plan = relationship("SubscriptionPlan")
    subscription = relationship("Subscription", back_populates="payment", uselist=False)

class Subscription(Base):
    __tablename__ = "subscriptions"
    
    # Change to UUID for PostgreSQL
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    plan_id = Column(String(50), ForeignKey("subscription_plans.plan_id"))
    payment_id = Column(String(36), ForeignKey("payments.id"))
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="subscriptions")
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")
    payment = relationship("Payment", back_populates="subscription")

class ChannelInvite(Base):
    __tablename__ = "channel_invites"
    
    # Change to UUID for PostgreSQL
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    invite_link = Column(String(500), nullable=False)
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)