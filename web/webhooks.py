from fastapi import APIRouter, Request, HTTPException, BackgroundTasks, Depends
import hmac
import hashlib
import json
from datetime import datetime

from config import config
from database import crud
from database.database import SessionLocal  # add this import
from sqlalchemy.orm import Session

router = APIRouter()

def verify_ipn_signature(payload: str, signature: str) -> bool:
    """Verify NowPayments IPN signature"""
    if not signature:
        return False
    expected_signature = hmac.new(
        config.NOWPAYMENTS_IPN_SECRET.encode(),
        payload.encode(),
        hashlib.sha512
    ).hexdigest()
    return hmac.compare_digest(signature, expected_signature)

async def process_successful_payment(payment_data: dict):
    """Process successful payment and grant channel access"""
    db = SessionLocal()
    try:
        payment_status = payment_data.get('payment_status')
        order_id = payment_data.get('order_id')
        
        if payment_status == "finished" and order_id:
            # Extract user_id from order_id (format: user_id_plan_id_timestamp)
            user_id = int(order_id.split('_')[0])
            plan_id = order_id.split('_')[1]
            
            # Find payment record
            payment = db.query(crud.Payment).filter(
                crud.Payment.nowpayments_invoice_id == payment_data.get('payment_id')
            ).first()
            
            if payment and payment.payment_status != "finished":
                crud.update_payment_status(db, payment.id, "finished")
                subscription = crud.create_subscription(db, user_id, plan_id, payment.id)
                if subscription:
                    # Grant channel access (this would call the bot)
                    from web.main import bot_instance
                    if bot_instance:
                        await bot_instance.grant_channel_access(user_id, plan_id)
                    
                    print(f"✅ Successfully processed payment for user {user_id}")
    except Exception as e:
        print(f"❌ Error processing payment: {e}")
    finally:
        db.close()

@router.post("/nowpayments")
async def handle_nowpayments_webhook(
    request: Request, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        # Get raw body for signature verification
        body = await request.body()
        payload = body.decode('utf-8')
        data = json.loads(payload)
        
        signature = request.headers.get('x-nowpayments-sig')
        if not verify_ipn_signature(payload, signature):
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        print(f"📥 Received IPN: {data.get('payment_status')} for order {data.get('order_id')}")
        
        # Don't pass request-scoped session to background task
        background_tasks.add_task(process_successful_payment, data)
        
        return {"status": "processed"}
        
    except Exception as e:
        print(f"❌ Webhook error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")