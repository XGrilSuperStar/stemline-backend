"""Stemline 101 backend entry point.

The code lives in the app/ folder:
  app/core/      database, storage (R2), security, email, config, migrations
  app/models/    database tables (User, Stem, Review)
  app/routers/   the web endpoints, one file per area
  app/services/  the heavy lifting (splitting songs, GPU calls, bass cleaner, tempo)
  app/content/   long page text (terms, privacy, about, FAQ, admin reviews page)
Run with:  uvicorn main:app
"""
import logging
import os

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.paths import BASE_DIR

logging.basicConfig(level=logging.INFO)

app = FastAPI()

# Homepage CSS/JS files
class NoCacheStaticFiles(StaticFiles):
    """Browsers re-check the file each visit (cheap 304 if unchanged), so new deploys show up right away."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


app.mount("/static", NoCacheStaticFiles(directory=os.path.join(str(BASE_DIR), "static")), name="static")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importing migrations creates the tables and runs the one-time column fixes.
from app.core import migrations  # noqa: E402,F401
from app.routers import admin, auth, notation, pages, payments, reviews, stems  # noqa: E402

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(payments.router)
app.include_router(reviews.router)
app.include_router(pages.router)
app.include_router(stems.router)
app.include_router(notation.router)

from guides import router as guides_router  # noqa: E402

app.include_router(guides_router)

from app.services.tempo import warm_up  # noqa: E402

warm_up()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8080)))
