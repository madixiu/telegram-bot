from typing import List, Optional, Dict
from datetime import datetime, timedelta
import logging
from database import crud
from database.database import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self):
        self.db = next(get_db())
    
    async def get_user_profile(self, user_id: int) -> Dict:
        """Get comprehensive user profile"""
        try:
            user = crud.get_user(self.db, user_id)
            if not user:
                return {"error": "User not found"}
            
            subscription = crud.get_active_subscription(self.db, user_id)
            payments = self.db.query(crud.Payment).filter(
                crud.Payment.user_id == user_id
            ).order_by(crud.Payment.created_at.desc()).limit(5).all()
            
            total_spent_result = self.db.query(crud.Payment).filter(
                crud.Payment.user_id == user_id,
                crud.Payment.payment_status == "finished"
            ).with_entities(crud.db.func.sum(crud.Payment.amount)).scalar()
            total_spent = total_spent_result or 0
            
            profile = {
                "user_id": user.user_id,
                "username": user.username,
                "first_name": user.first_name,
                "join_date": user.join_date,
                "has_active_subscription": subscription is not None,
                "total_payments": len(payments),
                "total_spent": total_spent,
                "recent_payments": [
                    {
                        "amount": p.amount,
                        "status": p.payment_status,
                        "date": p.created_at,
                        "plan": p.plan.plan_name if p.plan else "N/A"
                    } for p in payments
                ]
            }
            
            if subscription:
                profile.update({
                    "current_plan": subscription.plan.plan_name,
                    "subscription_start": subscription.start_date,
                    "subscription_end": subscription.end_date,
                    "days_remaining": (subscription.end_date - datetime.utcnow()).days
                })
            
            return profile
            
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return {"error": str(e)}
    
    async def get_users_analytics(self) -> Dict:
        """Get users analytics for admin"""
        try:
            total_users = self.db.query(crud.User).count()
            
            # New users in last 7 days
            week_ago = datetime.utcnow() - timedelta(days=7)
            new_users = self.db.query(crud.User).filter(
                crud.User.join_date >= week_ago
            ).count()
            
            # Users with active subscriptions
            users_with_subs = self.db.query(crud.Subscription).filter(
                crud.Subscription.is_active == True
            ).distinct(crud.Subscription.user_id).count()
            
            # Growth rate (simplified)
            two_weeks_ago = datetime.utcnow() - timedelta(days=14)
            users_two_weeks_ago = self.db.query(crud.User).filter(
                crud.User.join_date <= two_weeks_ago
            ).count()
            
            previous_period_users = total_users - new_users
            growth_rate = ((total_users - previous_period_users) / previous_period_users * 100) if previous_period_users > 0 else 0
            
            return {
                "total_users": total_users,
                "new_users_week": new_users,
                "users_with_subscriptions": users_with_subs,
                "conversion_rate": (users_with_subs / total_users * 100) if total_users > 0 else 0,
                "growth_rate": growth_rate
            }
            
        except Exception as e:
            logger.error(f"Error getting users analytics: {e}")
            return {}
    
    async def get_recent_users(self, limit: int = 10) -> List[Dict]:
        """Get recent users for admin panel"""
        try:
            users = self.db.query(crud.User).order_by(
                crud.User.join_date.desc()
            ).limit(limit).all()
            
            recent_users = []
            for user in users:
                has_subscription = crud.get_active_subscription(self.db, user.user_id) is not None
                recent_users.append({
                    "user_id": user.user_id,
                    "username": user.username,
                    "first_name": user.first_name,
                    "join_date": user.join_date,
                    "has_subscription": has_subscription
                })
            
            return recent_users
            
        except Exception as e:
            logger.error(f"Error getting recent users: {e}")
            return []
    
    async def search_users(self, query: str) -> List[Dict]:
        """Search users by username or first name"""
        try:
            users = self.db.query(crud.User).filter(
                crud.db.or_(
                    crud.User.username.ilike(f"%{query}%"),
                    crud.User.first_name.ilike(f"%{query}%")
                )
            ).limit(20).all()
            
            return [
                {
                    "user_id": user.user_id,
                    "username": user.username,
                    "first_name": user.first_name,
                    "join_date": user.join_date
                } for user in users
            ]
            
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            return []

# Global instance
user_service = UserService()