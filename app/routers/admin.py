import logging
import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.content.header import with_menu
from app.content.admin_users import ADMIN_USERS_HTML
from app.core.database import get_db
from app.core.security import get_current_user, is_admin_user, require_admin
from app.core.storage import is_r2_key, r2_delete
from app.models import Stem, User

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/api/v1/admin/user-count")
def admin_user_count(token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    count = db.query(User).count()
    return {"user_count": count}

@router.get("/api/v1/admin/disk-usage")
def admin_disk_usage(token: str = None, db: Session = Depends(get_db)):
    # Diagnostic: breaks down what's actually consuming space on the
    # /data Railway volume, since the local-disk-stems cleanup (which
    # only removes files tied to known DB rows) may not account for
    # everything sitting there — orphaned files, old cache dirs, etc.
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    root = "/data"
    breakdown = []
    total_bytes = 0
    file_count = 0
    if os.path.exists(root):
        for entry in os.listdir(root):
            full_path = os.path.join(root, entry)
            size = 0
            count = 0
            if os.path.isdir(full_path):
                for dirpath, _, filenames in os.walk(full_path):
                    for fn in filenames:
                        fp = os.path.join(dirpath, fn)
                        try:
                            size += os.path.getsize(fp)
                            count += 1
                        except OSError:
                            pass
            else:
                try:
                    size = os.path.getsize(full_path)
                    count = 1
                except OSError:
                    pass
            breakdown.append({"path": full_path, "bytes": size, "file_count": count})
            total_bytes += size
            file_count += count
    breakdown.sort(key=lambda x: -x["bytes"])
    return {"root": root, "total_bytes": total_bytes, "total_file_count": file_count, "breakdown": breakdown}

@router.get("/api/v1/admin/db-size")
def admin_db_size(token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    total = db.execute(text("SELECT pg_database_size(current_database())")).scalar()
    rows = db.execute(text("""
        SELECT relname AS table_name,
               pg_total_relation_size(relid) AS bytes
        FROM pg_catalog.pg_statio_user_tables
        ORDER BY bytes DESC
        LIMIT 15
    """)).fetchall()
    return {
        "total_bytes": total,
        "tables": [{"table": r[0], "bytes": r[1]} for r in rows],
    }

@router.delete("/api/v1/admin/my-stems")
def admin_delete_my_stems(token: str = None, db: Session = Depends(get_db)):
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    deleted = db.query(Stem).filter(Stem.user_id == user_id).delete()
    db.commit()
    return {"deleted": deleted}

@router.delete("/api/v1/admin/all-stems")
def admin_delete_all_stems(token: str = None, db: Session = Depends(get_db)):
    # Wipes every stem for every user: deletes the R2 (or local-disk) files
    # behind each row, then the rows themselves. One-off full reset.
    user_id = get_current_user(token)
    if not is_admin_user(db, user_id):
        raise HTTPException(status_code=403, detail="Admin only.")
    rows = db.query(Stem).all()
    r2_files_deleted = 0
    local_files_deleted = 0
    bytes_freed = 0
    for row in rows:
        for path in (row.zip_path, row.orig_path):
            if not path:
                continue
            if is_r2_key(path):
                try:
                    r2_delete(path)
                    r2_files_deleted += 1
                except Exception as e:
                    logger.warning(f"Could not delete R2 key {path}: {e}")
            elif os.path.exists(path):
                try:
                    bytes_freed += os.path.getsize(path)
                    os.remove(path)
                    local_files_deleted += 1
                except Exception as e:
                    logger.warning(f"Could not remove local stem file {path}: {e}")
    rows_deleted = len(rows)
    for row in rows:
        db.delete(row)
    db.commit()
    return {
        "rows_deleted": rows_deleted,
        "r2_files_deleted": r2_files_deleted,
        "local_files_deleted": local_files_deleted,
        "bytes_freed": bytes_freed,
    }

@router.get("/api/v1/admin/users")
def admin_users(token: str = None, db: Session = Depends(get_db)):
    require_admin(token, db)
    users = db.query(User).order_by(User.created_at.desc()).all()
    return {"users": [
        {
            "email": u.email,
            "username": u.username,
            "joined": u.created_at.isoformat() + "Z" if u.created_at else None,
            "premium": bool(u.is_premium),
        }
        for u in users
    ]}

@router.get("/admin/users", response_class=HTMLResponse)
def admin_users_page():
    # The page holds no data. The list comes from the admin-only API above.
    return HTMLResponse(content=with_menu(ADMIN_USERS_HTML), headers={"Cache-Control": "no-store"})
