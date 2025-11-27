from typing import Tuple
from database.database import SessionLocal
from database import crud
import httpx
from config import config
import uuid
from utils.http_client import async_client

async def create_payment_invoice(user_id: int, plan_id: str, amount: float, description: str) -> Tuple[str, str]:
    """Create an invoice using NOWPayments (simplified skeleton)"""
    # Build order ID - you used format "userId_planId_timestamp" in webhooks
    order_id = f"{user_id}_{plan_id}_{int(uuid.uuid4().int % 1000000)}"
    
    # Use HTTP client to create payment with nowpayments API (simple skeleton)
    payload = {
        "price_amount": amount,
        "price_currency": "usd",
        "order_id": order_id,
        "order_description": description,
        "ipn_callback_url": f"{config.WEB_SERVER_HOST}:{config.WEB_SERVER_PORT}/webhooks/nowpayments"
    }
    
    headers = {"x-api-key": config.NOWPAYMENTS_API_KEY}
    async with httpx.AsyncClient() as client:
        resp = await client.post("https://api.nowpayments.io/v1/invoice", json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
    
    # Create DB payment record
    db = SessionLocal()
    try:
        payment = crud.create_payment(db, user_id, plan_id, amount, data.get("id"))
    finally:
        db.close()
    
    return data.get("pay_address") or data.get("invoice_url") or "", data.get("id")

async def create_payment_invoice(payload: dict, headers: dict) -> dict:
    try:
        resp = await async_client.post("https://api.nowpayments.io/v1/invoice", json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPStatusError as e:
        # handle 4xx/5xx
        raise
    except httpx.RequestError as e:
        # handle network issues/timeouts
        raise