import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.content.admin_reviews import ADMIN_REVIEWS_HTML
from app.content.header import with_menu
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models import Review

logger = logging.getLogger(__name__)

router = APIRouter()


class ReviewRequest(BaseModel):
    display_name: str
    stars: int
    comment: str

@router.post("/api/v1/reviews")
def submit_review(body: ReviewRequest, token: str = None, db: Session = Depends(get_db)):
    # Anyone logged in can submit one; it's held as unapproved until the
    # admin account approves it via the admin endpoints below. Nothing here
    # is publicly visible until that happens.
    user_id = get_current_user(token)
    name = body.display_name.strip()
    comment = body.comment.strip()
    if not name or len(name) > 80:
        raise HTTPException(status_code=400, detail="Name must be 1-80 characters.")
    if not comment or len(comment) > 2000:
        raise HTTPException(status_code=400, detail="Review must be 1-2000 characters.")
    if body.stars < 1 or body.stars > 5:
        raise HTTPException(status_code=400, detail="Stars must be between 1 and 5.")
    review = Review(
        user_id=user_id,
        display_name=name,
        stars=body.stars,
        comment=comment,
        approved=False,
        rejected=False,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return {"id": review.id, "status": "pending"}

@router.get("/api/v1/reviews")
def list_public_reviews(db: Session = Depends(get_db)):
    # Public endpoint — only ever returns approved reviews, newest first.
    # Rejected reviews have approved = False, so they never show up here.
    reviews = db.query(Review).filter(Review.approved == True).order_by(Review.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "display_name": r.display_name,
            "stars": r.stars,
            "comment": r.comment,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reviews
    ]

# ─── ADMIN: REVIEW QUEUE ────────────────────────────────────────────────
class ReviewActionRequest(BaseModel):
    # Optional private reply, saved next to the review. If it is left out
    # (None) the saved reply is untouched; an empty string clears it.
    reply: Optional[str] = None

def review_status(r: "Review") -> str:
    if r.approved:
        return "approved"
    if r.rejected:
        return "rejected"
    return "pending"

def admin_review_dict(r: "Review") -> dict:
    return {
        "id": r.id,
        "display_name": r.display_name,
        "stars": r.stars,
        "comment": r.comment,
        "created_at": r.created_at.isoformat() if r.created_at else None,
        "admin_reply": r.admin_reply,
        "status": review_status(r),
    }

def apply_admin_reply(review: "Review", reply: Optional[str]):
    if reply is None:
        return
    reply = reply.strip()
    if len(reply) > 2000:
        raise HTTPException(status_code=400, detail="Reply must be 2000 characters or fewer.")
    review.admin_reply = reply or None

def find_review_or_404(review_id: int, db: Session) -> "Review":
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found.")
    return review

@router.get("/api/v1/admin/reviews")
def list_admin_reviews(status: str = "pending", token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    if status not in ("pending", "approved", "rejected"):
        raise HTTPException(status_code=400, detail="Status must be pending, approved, or rejected.")
    base = db.query(Review)
    if status == "approved":
        query = base.filter(Review.approved == True).order_by(Review.created_at.desc())
    elif status == "rejected":
        query = base.filter(Review.approved == False, Review.rejected == True).order_by(Review.created_at.desc())
    else:
        query = base.filter(Review.approved == False, Review.rejected.isnot(True)).order_by(Review.created_at.asc())
    reviews = query.all()
    counts = {
        "pending": db.query(Review).filter(Review.approved == False, Review.rejected.isnot(True)).count(),
        "approved": db.query(Review).filter(Review.approved == True).count(),
        "rejected": db.query(Review).filter(Review.approved == False, Review.rejected == True).count(),
    }
    return {"status": status, "counts": counts, "reviews": [admin_review_dict(r) for r in reviews]}

@router.get("/api/v1/admin/reviews/pending")
def list_pending_reviews(token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    reviews = db.query(Review).filter(Review.approved == False, Review.rejected.isnot(True)).order_by(Review.created_at.asc()).all()
    return [
        {
            "id": r.id,
            "display_name": r.display_name,
            "stars": r.stars,
            "comment": r.comment,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reviews
    ]

@router.post("/api/v1/admin/reviews/{review_id}/approve")
def approve_review(review_id: int, body: Optional[ReviewActionRequest] = None, token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    review = find_review_or_404(review_id, db)
    review.approved = True
    review.rejected = False
    apply_admin_reply(review, body.reply if body else None)
    db.commit()
    return {"id": review.id, "status": "approved"}

@router.post("/api/v1/admin/reviews/{review_id}/reject")
def reject_review(review_id: int, body: Optional[ReviewActionRequest] = None, token: str = None, db: Session = Depends(get_db)):
    # Keeps the review on file (hidden from the public) instead of deleting
    # it, so your reply stays next to it. Use DELETE to remove it for good.
    require_admin(token, db)
    review = find_review_or_404(review_id, db)
    review.approved = False
    review.rejected = True
    apply_admin_reply(review, body.reply if body else None)
    db.commit()
    return {"id": review.id, "status": "rejected"}

@router.post("/api/v1/admin/reviews/{review_id}/restore")
def restore_review(review_id: int, body: Optional[ReviewActionRequest] = None, token: str = None, db: Session = Depends(get_db)):
    # Puts an approved or rejected review back in the pending queue.
    require_admin(token, db)
    review = find_review_or_404(review_id, db)
    review.approved = False
    review.rejected = False
    apply_admin_reply(review, body.reply if body else None)
    db.commit()
    return {"id": review.id, "status": "pending"}

@router.post("/api/v1/admin/reviews/{review_id}/reply")
def save_review_reply(review_id: int, body: ReviewActionRequest, token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    review = find_review_or_404(review_id, db)
    apply_admin_reply(review, body.reply if body.reply is not None else "")
    db.commit()
    return {"id": review.id, "admin_reply": review.admin_reply}

@router.delete("/api/v1/admin/reviews/{review_id}")
def delete_review(review_id: int, token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    review = find_review_or_404(review_id, db)
    db.delete(review)
    db.commit()
    return {"id": review_id, "status": "deleted"}

@router.get("/admin/reviews", response_class=HTMLResponse)
def admin_reviews_page():
    # The page itself is just HTML and shows nothing on its own. Every
    # review it displays comes from the admin API above, which checks the
    # logged-in account is the admin.
    return HTMLResponse(content=with_menu(ADMIN_REVIEWS_HTML), headers={"Cache-Control": "no-store"})
