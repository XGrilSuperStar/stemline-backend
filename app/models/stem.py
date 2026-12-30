import logging
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.core.database import Base

logger = logging.getLogger(__name__)


class Stem(Base):
    __tablename__ = "stems"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    track_name = Column(String)
    zip_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    # Null for a normal split (zip_path points at the full 5-stem zip).
    # Set for a single-channel save (zip_path points at just that one wav).
    instrument = Column(String, nullable=True)
    # "processing" while Demucs runs in the background, then "done" or
    # "error". Old rows (created before this column existed) default to
    # "done" via the migration below, since they only ever got saved after
    # a successful split.
    status = Column(String, nullable=True, default="done")
    error_message = Column(String, nullable=True)
    # Path to the original, un-split upload — kept so the user can download
    # the whole song back, not just the separated stems.
    orig_path = Column(String, nullable=True)
    # For a single-channel save (instrument set): the id of the original
    # full split it was saved out of. Lets My Stems group saved instruments
    # back under the song they came from instead of listing them flat.
    parent_stem_id = Column(Integer, nullable=True)
    # The song's own tempo, worked out once and kept. 0 means none could be found.
    bpm = Column(Float, nullable=True)
