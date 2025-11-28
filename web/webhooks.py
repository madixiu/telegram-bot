from fastapi import APIRouter, Request, HTTPException, BackgroundTasks, Depends
import hmac
import hashlib
import json
from datetime import datetime

from config import config
from database import crud
from database.database import SessionLocal, get_db
from sqlalchemy.orm import Session

router = APIRouter()

def verify_ipn_signature(payload: str, signature: str) -> bool:
    """Verify NOWPayments IPN (Instant Payment Notification) signature
    
    NOWPayments sends a signature in the x-nowpayments-sig header.
    We verify it by recreating the HMAC-SHA512 hash and comparing.
    
    Args:
        payload: Raw request body as string
        signature: Signature from x-nowpayments-sig header
        
    Returns:
        True if signature is valid, False otherwise
    """
    if not signature:
        return False
    
    # Recreate expected signature using shared secret
    expected_signature = hmac.new(
        config.NOWPAYMENTS_IPN_SECRET.encode(),
        payload.encode(),
        hashlib.sha512
    ).hexdigest()
    
    # Use compare_digest to prevent timing attacks
    return hmac.compare_digest(signature, expected_signature)

async def process_successful_payment(payment_data: dict):
    """Process successful payment and grant channel access
    
    This is called asynchronously in a background task to avoid blocking
    the webhook response. It:
    1. Extracts user info from order_id
    2. Updates payment status in database
    3. Creates subscription record
    4. Grants channel access via bot
    
    Args:
        payment_data: Payment data from NOWPayments IPN
    """
    db = SessionLocal()
    try:
        payment_status = payment_data.get('payment_status')
        order_id = payment_data.get('order_id')
        
        # Only process if payment is finished and order_id exists
        if payment_status == "finished" and order_id:
            # Extract user_id and plan_id from order_id (format: user_id_plan_id_random)
            order_parts = order_id.split('_')
            if len(order_parts) < 2:
                print(f"❌ Invalid order_id format: {order_id}")
                return
                
            user_id = int(order_parts[0])
            plan_id = order_parts[1]
            
            # Find payment record by NOWPayments invoice ID
            payment = db.query(crud.Payment).filter(
                crud.Payment.nowpayments_invoice_id == payment_data.get('payment_id')
            ).first()
            
            if payment and payment.payment_status != "finished":
                # Update payment status to finished
                crud.update_payment_status(db, payment.id, "finished")
                
                # Create subscription record
                subscription = crud.create_subscription(db, user_id, plan_id, payment.id)
                
                if subscription:
                    # Grant channel access (call bot method)
                    from web.main import bot_instance
                    if bot_instance:
                        await bot_instance.grant_channel_access(user_id, plan_id)
                    
                    print(f"✅ Successfully processed payment for user {user_id}")
            elif payment and payment.payment_status == "finished":
                print(f"⚠️ Payment {payment.id} already processed")
            else:
                print(f"❌ Payment not found for invoice {payment_data.get('payment_id')}")
                
    except Exception as e:
        print(f"❌ Error processing payment: {e}")
    finally:
        db.close()

@router.post("/nowpayments")
async def handle_nowpayments_webhook(
    request: Request, 
    background_tasks: BackgroundTasks
):
    """Handle NOWPayments IPN webhook
    
    Endpoints must verify the signature and process payments asynchronously.
    
    Process:
    1. Get raw body for signature verification
    2. Verify signature with shared secret
    3. Parse JSON payload
    4. Queue payment processing in background
    5. Return response immediately
    
    Args:
        request: FastAPI request object
        background_tasks: BackgroundTasks for async processing
        
    Returns:
        JSON response indicating processing status
    """
    try:
        # Get raw body for signature verification
        body = await request.body()
        payload = body.decode('utf-8')
        data = json.loads(payload)
        
        # Get signature from headers
        signature = request.headers.get('x-nowpayments-sig')
        
        # Verify signature to ensure request is from NOWPayments
        if not verify_ipn_signature(payload, signature):
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        print(f"📥 Received IPN: {data.get('payment_status')} for order {data.get('order_id')}")
        
        # Process payment in background (don't pass session to background task)
        background_tasks.add_task(process_successful_payment, data)
        
        # Return success immediately to NOWPayments
        return {"status": "processed"}
        
    except json.JSONDecodeError:
        print("❌ Invalid JSON in webhook")
        raise HTTPException(status_code=400, detail="Invalid JSON")
    except Exception as e:
        print(f"❌ Webhook error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")