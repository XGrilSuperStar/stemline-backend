import logging
import os

from sqlalchemy import text

from app.core.database import Base, engine
from app import models  # noqa: F401  (registers the tables before create_all)

logger = logging.getLogger(__name__)


Base.metadata.create_all(bind=engine)

# One-time migration: add rejected/admin_reply columns to reviews table if
# they don't exist yet. Existing reviews get rejected = FALSE so they keep
# behaving exactly as before.
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE reviews ADD COLUMN IF NOT EXISTS rejected BOOLEAN DEFAULT FALSE"))
        conn.execute(text("ALTER TABLE reviews ADD COLUMN IF NOT EXISTS admin_reply TEXT"))
        conn.execute(text("UPDATE reviews SET rejected = FALSE WHERE rejected IS NULL"))
        conn.commit()
except Exception as e:
    logger.warning(f"reviews rejected/admin_reply column migration skipped or already applied: {e}")

# One-time migration: add status/error_message columns to stems table if they
# don't exist yet, backfilling old rows as "done" so they still show up
# normally in My Stems.
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS status VARCHAR DEFAULT 'done'"))
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS error_message VARCHAR"))
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS parent_stem_id INTEGER"))
        conn.execute(text("UPDATE stems SET status = 'done' WHERE status IS NULL"))
        # zip_path was originally created NOT NULL, back when every row got
        # its zip_path set at creation time. Now a "processing" row is
        # inserted with zip_path=None before Demucs has run, which violates
        # that old constraint and crashes the request with a 500. Drop it.
        conn.execute(text("ALTER TABLE stems ALTER COLUMN zip_path DROP NOT NULL"))
        conn.commit()
except Exception as e:
    logger.warning(f"stems status/error_message column migration skipped or already applied: {e}")

# One-time migration: add username column to users table if it doesn't exist yet
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS username VARCHAR"))
        conn.commit()
except Exception as e:
    logger.warning(f"Username column migration skipped or already applied: {e}")

# One-time migration: fix users.id so it auto-generates values (was missing a sequence/default)
try:
    with engine.connect() as conn:
        col_type = conn.execute(text(
            "SELECT data_type FROM information_schema.columns WHERE table_name='users' AND column_name='id'"
        )).scalar()
        if col_type != "integer":
            logger.warning(f"users.id has type {col_type}, converting to integer")

            # Drop any foreign keys referencing users.id so the type change isn't blocked
            fk_rows = conn.execute(text("""
                SELECT tc.constraint_name, tc.table_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.constraint_column_usage ccu
                  ON tc.constraint_name = ccu.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY' AND ccu.table_name = 'users'
            """)).fetchall()
            for constraint_name, table_name in fk_rows:
                conn.execute(text(f'ALTER TABLE "{table_name}" DROP CONSTRAINT "{constraint_name}"'))
            conn.commit()

            conn.execute(text("ALTER TABLE users ALTER COLUMN id TYPE INTEGER USING id::integer"))
            conn.commit()

            # Bring stems.user_id into line so it can still be compared/joined against users.id
            stems_col_type = conn.execute(text(
                "SELECT data_type FROM information_schema.columns WHERE table_name='stems' AND column_name='user_id'"
            )).scalar()
            if stems_col_type and stems_col_type != "integer":
                conn.execute(text("ALTER TABLE stems ALTER COLUMN user_id TYPE INTEGER USING NULLIF(user_id, '')::integer"))
                conn.commit()

        conn.execute(text("CREATE SEQUENCE IF NOT EXISTS users_id_seq OWNED BY users.id"))
        conn.execute(text("SELECT setval('users_id_seq', COALESCE((SELECT MAX(id) FROM users), 0) + 1, false)"))
        conn.execute(text("ALTER TABLE users ALTER COLUMN id SET DEFAULT nextval('users_id_seq')"))
        conn.commit()
except Exception as e:
    logger.warning(f"users.id sequence migration skipped or already applied: {e}")

# One-time migration: fix stems.id the same way (was also character varying, no working default)
try:
    with engine.connect() as conn:
        col_type = conn.execute(text(
            "SELECT data_type FROM information_schema.columns WHERE table_name='stems' AND column_name='id'"
        )).scalar()
        if col_type != "integer":
            logger.warning(f"stems.id has type {col_type}, converting to integer")
            conn.execute(text("ALTER TABLE stems ALTER COLUMN id TYPE INTEGER USING id::integer"))
            conn.commit()

        conn.execute(text("CREATE SEQUENCE IF NOT EXISTS stems_id_seq OWNED BY stems.id"))
        conn.execute(text("SELECT setval('stems_id_seq', COALESCE((SELECT MAX(id) FROM stems), 0) + 1, false)"))
        conn.execute(text("ALTER TABLE stems ALTER COLUMN id SET DEFAULT nextval('stems_id_seq')"))
        conn.commit()
except Exception as e:
    logger.warning(f"stems.id sequence migration skipped or already applied: {e}")

# One-time migration: add instrument column to stems table if missing
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS instrument VARCHAR"))
        conn.commit()
except Exception as e:
    logger.warning(f"Instrument column migration skipped or already applied: {e}")

# One-time migration: add bpm column to stems table if missing
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS bpm DOUBLE PRECISION"))
        conn.commit()
except Exception as e:
    logger.warning(f"bpm column migration skipped or already applied: {e}")

# One-time migration: add orig_path column to stems table if missing
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE stems ADD COLUMN IF NOT EXISTS orig_path VARCHAR"))
        conn.commit()
except Exception as e:
    logger.warning(f"orig_path column migration skipped or already applied: {e}")

# One-time cleanup: originals used to be kept permanently alongside each
# song's stems zip (see split_stem_task), which is what filled up the disk.
# Delete any of those leftover "_original.*" files and clear orig_path so
# the "Download song" link stops being offered for them.
try:
    saved_splits_dir = "/data/stemline_uploads/saved_splits"
    if os.path.isdir(saved_splits_dir):
        removed = 0
        for fname in os.listdir(saved_splits_dir):
            if "_original." in fname:
                try:
                    os.remove(os.path.join(saved_splits_dir, fname))
                    removed += 1
                except Exception as rm_err:
                    logger.warning(f"Could not remove leftover original {fname}: {rm_err}")
        if removed:
            logger.info(f"Removed {removed} leftover original-song files to reclaim disk space")
    with engine.connect() as conn:
        conn.execute(text("UPDATE stems SET orig_path = NULL WHERE orig_path IS NOT NULL"))
        conn.commit()
except Exception as e:
    logger.warning(f"Original-file cleanup skipped or already applied: {e}")

# One-time migration: add password-reset columns to users table if missing
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS reset_token_hash VARCHAR"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS reset_token_expires TIMESTAMP"))
        conn.commit()
except Exception as e:
    logger.warning(f"Reset token column migration skipped or already applied: {e}")

# One-time migration: add premium/subscription columns to users table
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_premium BOOLEAN DEFAULT FALSE"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS stripe_customer_id VARCHAR"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS premium_expires_at TIMESTAMP"))
        conn.commit()
except Exception as e:
    logger.warning(f"Premium column migration skipped or already applied: {e}")

# One-time migration: add free-tier split usage columns to users table
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS splits_this_period INTEGER DEFAULT 0"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS splits_period_start TIMESTAMP"))
        conn.commit()
except Exception as e:
    logger.warning(f"Split usage column migration skipped or already applied: {e}")

# One-time migration: free-tier sheet music usage columns
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS notation_month VARCHAR"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS notation_used TEXT"))
        conn.commit()
except Exception as e:
    logger.warning(f"Notation usage column migration skipped or already applied: {e}")

# ONE-TIME wipe of the admin's own stems. Runs only while the Railway variable
# WIPE_ADMIN_STEMS is "yes"; deletes only stems owned by the ADMIN_EMAIL account.
if os.getenv("WIPE_ADMIN_STEMS", "").strip().lower() == "yes" and os.getenv("ADMIN_EMAIL"):
    try:
        with engine.connect() as conn:
            res = conn.execute(
                text("DELETE FROM stems WHERE user_id IN (SELECT id FROM users WHERE lower(email) = lower(:e))"),
                {"e": os.getenv("ADMIN_EMAIL")},
            )
            conn.commit()
            logger.warning(f"WIPE_ADMIN_STEMS: deleted {res.rowcount} stems for the admin account")
    except Exception as e:
        logger.warning(f"WIPE_ADMIN_STEMS failed: {e}")
