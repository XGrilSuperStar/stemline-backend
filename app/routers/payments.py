import json
import logging
import os

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.email import FRONTEND_URL
from app.core.security import get_current_user
from app.models import User

logger = logging.getLogger(__name__)

router = APIRouter()


# ─── STRIPE SUBSCRIPTIONS ────────────────────────────────────────────────
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

STRIPE_PRICE_MONTHLY = os.getenv("STRIPE_PRICE_MONTHLY")

STRIPE_PRICE_ANNUAL = os.getenv("STRIPE_PRICE_ANNUAL")

class CheckoutRequest(BaseModel):
    plan: str  # "monthly" or "annual"

@router.post("/api/v1/payments/create-checkout")
def create_checkout(body: CheckoutRequest, token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    price_id = STRIPE_PRICE_MONTHLY if body.plan == "monthly" else STRIPE_PRICE_ANNUAL
    if body.plan not in ("monthly", "annual") or not price_id:
        raise HTTPException(status_code=400, detail="Invalid plan.")

    session = stripe.checkout.Session.create(
        line_items=[{"price": price_id, "quantity": 1}],
        mode="subscription",
        customer_email=user.email,
        success_url=f"{FRONTEND_URL}?subscribed=success",
        cancel_url=f"{FRONTEND_URL}?subscribed=cancelled",
        metadata={"user_id": str(user.id)},
    )
    return {"checkout_url": session.url}

@router.post("/api/v1/payments/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status_code=400, detail="Webhook signature verification failed.")

    # Signature is good. Read the event as plain JSON: newer Stripe library
    # objects are not dicts, so .get() on them fails.
    event = json.loads(payload)
    event_type = event["type"]
    data = event["data"]["object"]

    if event_type == "checkout.session.completed":
        user_id = (data.get("metadata") or {}).get("user_id")
        customer_id = data.get("customer")
        if user_id:
            user = db.query(User).filter(User.id == int(user_id)).first()
            if user:
                user.is_premium = True
                user.stripe_customer_id = customer_id
                db.commit()
    elif event_type in ("customer.subscription.deleted",):
        customer_id = data.get("customer")
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
        if user:
            user.is_premium = False
            db.commit()

    return {"status": "ok"}
