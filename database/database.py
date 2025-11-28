from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool  # Use NullPool for SQLite compatibility
from .models import Base
from config import config

# Configure connection arguments based on database type
sqlite_connect_args = {}
if config.DATABASE_URL.startswith("sqlite"):
    # SQLite requires check_same_thread=False for multi-threaded access
    sqlite_connect_args = {"check_same_thread": False}

# Create database engine
# NullPool: Don't maintain persistent connections (good for SQLite)
# For PostgreSQL production, use QueuePool with pool_size and max_overflow
engine = create_engine(
    config.DATABASE_URL,
    poolclass=NullPool,
    # Uncomment for PostgreSQL production:
    # poolclass=QueuePool,
    # pool_size=10,
    # max_overflow=20,
    connect_args=sqlite_connect_args,
)

# Create sessionmaker for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database - create tables and insert default subscription plans
    
    This function:
    1. Creates all tables based on SQLAlchemy models
    2. Inserts default subscription plans if they don't exist
    """
    # Create all tables from models
    Base.metadata.create_all(bind=engine)
    
    # Insert default subscription plans
    db = SessionLocal()
    try:
        from .models import SubscriptionPlan
        from .crud import get_plan_by_id
        
        # Define default subscription plans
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
        
        # Add plans if they don't already exist
        for plan in default_plans:
            if not get_plan_by_id(db, plan.plan_id):
                db.add(plan)
        
        db.commit()
        print("✅ Database initialized with default plans")
    except Exception as e:
        db.rollback()
        print(f"❌ Error initializing database: {e}")
    finally:
        db.close()

def get_db():
    """Dependency for FastAPI to get database session
    
    Usage in FastAPI handlers:
        @app.get("/users")
        async def get_users(db: Session = Depends(get_db)):
            # db session is automatically injected
    
    Yields:
        Database session (automatically closed after use)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()