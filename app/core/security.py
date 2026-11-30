import logging
import os
import re

import jwt
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import User

logger = logging.getLogger(__name__)


def is_strong_password(password: str) -> bool:
    return (
        len(password) >= 8
        and re.search(r"[A-Z]", password) is not None
        and re.search(r"[0-9]", password) is not None
        and re.search(r"[^A-Za-z0-9]", password) is not None
    )

# JWT config
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default-secret-key")

JWT_ALGORITHM = "HS256"

JWT_EXPIRATION_HOURS = 720

# Dependency: get current user from token
def get_current_user(token: str = None):
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Admin/free-access check. Set the ADMIN_EMAIL environment variable on
# Railway to your account's email (Variables tab on the service) — no code
# change or redeploy needed to change who it is. Comparison is
# case-insensitive.
def is_admin_user(db: Session, user_id: int) -> bool:
    admin_email = os.getenv("ADMIN_EMAIL")
    if not admin_email:
        return False
    user = db.query(User).filter(User.id == user_id).first()
    return bool(user and user.email and user.email.lower() == admin_email.lower())

def effective_is_premium(db: Session, user: "User") -> bool:
    # Admin account gets full premium behavior (unlimited splits, no ads,
    # no upgrade prompt) without needing an actual Stripe subscription.
    if user and is_admin_user(db, user.id):
        return True
    return bool(user and user.is_premium)

def require_admin(token: str, db: Session) -> int:
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    return user_id
