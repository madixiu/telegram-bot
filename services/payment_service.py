from typing import Tuple
from database.database import SessionLocal
from database import crud
import httpx
from config import config
import uuid
from utils.http_client import async_client

async def create_payment_invoice(user_id: int, plan_id: str, amount: float, description: str) -> Tuple[str, str]:
    """Create an invoice using NOWPayments API
    
    Args:
        user_id: Telegram user ID
        plan_id: Subscription plan ID
        amount: Amount in USD
        description: Payment description
        
    Returns:
        Tuple of (payment_url, payment_id)
    """
    # Build order ID - format: userId_planId_randomNumber
    # This format is used in webhooks to extract user and plan info
    order_id = f"{user_id}_{plan_id}_{int(uuid.uuid4().int % 1000000)}"
    
    # Construct the IPN callback URL - replace localhost with your production domain
    # For development, you may need to use a tunnel service like ngrok
    ipn_callback_url = f"https://yourdomain.com/webhooks/nowpayments"  # CHANGE THIS
    
    # Prepare payload for NOWPayments API
    payload = {
        "price_amount": amount,
        "price_currency": "usd",
        "order_id": order_id,
        "order_description": description,
        "ipn_callback_url": ipn_callback_url
    }
    
    # Set API key header for authentication
    headers = {"x-api-key": config.NOWPAYMENTS_API_KEY}
    
    try:
        # Call NOWPayments API to create invoice
        async with httpx.AsyncClient() as client:
            resp = await client.post("https://api.nowpayments.io/v1/invoice", json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        
        # Store payment record in database
        db = SessionLocal()
        try:
            payment = crud.create_payment(db, user_id, plan_id, amount, data.get("id"))
        finally:
            db.close()
        
        # Return payment URL and invoice ID
        payment_url = data.get("invoice_url") or data.get("pay_address") or ""
        payment_id = data.get("id")
        
        return payment_url, payment_id
        
    except httpx.HTTPStatusError as e:
        # Handle 4xx/5xx errors from API
        print(f"API Error: {e.response.status_code} - {e.response.text}")
        raise
    except httpx.RequestError as e:
        # Handle network issues and timeouts
        print(f"Network Error: {e}")
        raise