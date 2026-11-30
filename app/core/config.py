import os

# Sheet-music / audio-to-notes feature switch (NOTATION_ENABLED env var).
NOTATION_ENABLED = os.getenv("NOTATION_ENABLED", "").strip().lower() in ("1", "true", "yes")
