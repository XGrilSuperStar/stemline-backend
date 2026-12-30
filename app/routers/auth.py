import hashlib
import logging
import secrets
from datetime import datetime, timedelta

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.email import FRONTEND_URL, send_email
from app.core.security import (
    JWT_ALGORITHM,
    JWT_EXPIRATION_HOURS,
    JWT_SECRET_KEY,
    effective_is_premium,
    get_current_user,
    is_admin_user,
    is_strong_password,
)
from app.models import User

logger = logging.getLogger(__name__)

router = APIRouter()


class SignupRequest(BaseModel):
    email: str
    username: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ForgotUsernameRequest(BaseModel):
    email: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

@router.get("/api/v1/me")
def get_me(token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    FREE_SPLITS_PER_PERIOD = 5
    premium = effective_is_premium(db, user)
    splits_used = user.splits_this_period or 0
    period_start = user.splits_period_start
    if period_start and (datetime.utcnow() - period_start).days >= 30:
        splits_used = 0
    return {
        "email": user.email,
        "is_premium": premium,
        "is_admin": is_admin_user(db, user.id),
        "has_subscription": bool(user.is_premium and user.stripe_customer_id),
        "show_ads": not premium,
        "splits_used_this_period": splits_used,
        "splits_limit": None if premium else FREE_SPLITS_PER_PERIOD,
    }

@router.post("/api/v1/signup")
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    email = body.email
    username = body.username
    password = body.password
    logger.info(f"Signup attempt for email: {email}")
    try:
        email = email.lower()
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")

        if not is_strong_password(password):
            raise HTTPException(status_code=400, detail="Password must be at least 8 characters, with 1 capital letter, 1 number, and 1 symbol.")

        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        new_user = User(email=email, username=username, password_hash=password_hash)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        token = jwt.encode(
            {"user_id": new_user.id, "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)},
            JWT_SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )
        logger.info(f"User {new_user.id} signed up successfully")
        return {"user_id": new_user.id, "email": new_user.email, "username": new_user.username, "token": token}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/v1/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    email = body.email
    password = body.password
    logger.info(f"Login attempt for email: {email}")
    try:
        email = email.lower()
        user = db.query(User).filter(User.email == email).first()
        if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        token = jwt.encode(
            {"user_id": user.id, "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)},
            JWT_SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )
        logger.info(f"User {user.id} logged in successfully")
        return {"user_id": user.id, "email": user.email, "username": user.username, "token": token}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/v1/forgot-username")
def forgot_username(body: ForgotUsernameRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.query(User).filter(User.email == email).first()
    if user:
        send_email(
            email,
            "Your Stemline username",
            f"Hi,\n\nYour Stemline username is: {user.username}\n\nIf you didn't request this, you can ignore this email.",
        )
    # Same response either way, so we don't reveal which emails are registered
    return {"message": "If that email is registered, we've sent the username to it."}

@router.post("/api/v1/forgot-password")
def forgot_password(body: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.query(User).filter(User.email == email).first()
    if user:
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
        user.reset_token_hash = token_hash
        user.reset_token_expires = datetime.utcnow() + timedelta(minutes=30)
        db.commit()
        reset_link = f"{FRONTEND_URL}/reset-password?token={raw_token}"
        send_email(
            email,
            "Reset your Stemline password",
            f"Hi,\n\nClick the link below to reset your Stemline password. This link expires in 30 minutes.\n\n{reset_link}\n\nIf you didn't request this, you can ignore this email.",
        )
    return {"message": "If that email is registered, we've sent a password reset link to it."}

@router.post("/api/v1/reset-password")
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(body.token.encode()).hexdigest()
    user = db.query(User).filter(User.reset_token_hash == token_hash).first()
    if not user or not user.reset_token_expires or user.reset_token_expires < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired reset link")
    if not is_strong_password(body.new_password):
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters, with 1 capital letter, 1 number, and 1 symbol.")
    user.password_hash = bcrypt.hashpw(body.new_password.encode(), bcrypt.gensalt()).decode()
    user.reset_token_hash = None
    user.reset_token_expires = None
    db.commit()
    logger.info(f"Password reset successfully for user {user.id}")
    return {"message": "Password updated. You can now log in with your new password."}
