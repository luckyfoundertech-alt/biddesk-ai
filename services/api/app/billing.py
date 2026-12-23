import os, hmac, hashlib, json
import httpx
from fastapi import HTTPException

async def create_order(amount_paise: int, receipt: str, notes: dict | None = None) -> dict:
    key=os.getenv("RAZORPAY_KEY_ID"); secret=os.getenv("RAZORPAY_KEY_SECRET")
    if not key or not secret: raise HTTPException(status_code=503,detail="Razorpay is not configured")
    if amount_paise < 100: raise HTTPException(status_code=400,detail="Minimum order amount is ₹1")
    async with httpx.AsyncClient(timeout=20) as client:
        response=await client.post("https://api.razorpay.com/v1/orders",auth=(key,secret),json={"amount":amount_paise,"currency":"INR","receipt":receipt,"payment_capture":1,"notes":notes or {}})
    if response.status_code>=400: raise HTTPException(status_code=502,detail="Payment provider could not create the order")
    return response.json()

def verify_webhook(raw_body: bytes, signature: str | None) -> dict:
    secret=os.getenv("RAZORPAY_WEBHOOK_SECRET")
    if not secret or not signature: raise HTTPException(status_code=401,detail="Invalid webhook signature")
    expected=hmac.new(secret.encode(),raw_body,hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,signature): raise HTTPException(status_code=401,detail="Invalid webhook signature")
    try: return json.loads(raw_body)
    except Exception: raise HTTPException(status_code=400,detail="Invalid webhook payload")
