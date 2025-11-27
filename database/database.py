from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool  # Add this import
from .models import Base
from config import config

# Remove SQLite-specific connection args, use connection pooling for PostgreSQL
sqlite_connect_args = {}
if config.DATABASE_URL.startswith("sqlite"):
    sqlite_connect_args = {"check_same_thread": False}

engine = create_engine(
    config.DATABASE_URL,
    poolclass=NullPool,  # Or use QueuePool for production
    # pool_size=10,       # Uncomment for production
    # max_overflow=20,    # Uncomment for production
    connect_args=sqlite_connect_args,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    # Insert default plans if they don't exist
    db = SessionLocal()
    try:
        from .models import SubscriptionPlan
        from .crud import get_plan_by_id
        
        default_plans = [
            SubscriptionPlan(
                plan_id="1month",
                plan_name="1 Month Access",
                duration_days=30,
                price_usd=10.0,
                description="One month access to private channel"
            ),
            SubscriptionPlan(
                plan_id="3months",
                plan_name="3 Months Access",
                duration_days=90,
                price_usd=25.0,
                description="Three months access (Save $5)"
            ),
            SubscriptionPlan(
                plan_id="1year",
                plan_name="1 Year Access",
                duration_days=365,
                price_usd=80.0,
                description="One year access (Save $40)"
            )
        ]
        
        for plan in default_plans:
            if not get_plan_by_id(db, plan.plan_id):
                db.add(plan)
        
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error initializing database: {e}")
    finally:
        db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()