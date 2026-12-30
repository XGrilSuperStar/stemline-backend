import logging
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response

from app.content.header import page_file, with_menu
from app.content.legal import PRIVACY_HTML, TERMS_HTML
from app.content.site import ABOUT_HTML, CONTACT_EMAIL, CONTACT_HTML, FAQ_HTML
from app.core.config import NOTATION_ENABLED
from app.core.paths import BASE_DIR
from guides_more import SLUGS as MORE_GUIDE_SLUGS

logger = logging.getLogger(__name__)

router = APIRouter()


# ─── LANDING PAGE (with admin-only shortcut button) ─────────────────────
LANDING_PAGE_FILE = os.path.join(str(BASE_DIR), "stemline101_landing_page.html")

# Added to the landing page when it is served. It asks the API whether the
# logged-in account is the admin, and only then adds a "Reviews admin"
# button to the top nav. Everyone else sees nothing different.
ADMIN_SHORTCUT_SNIPPET = r"""
<script>
(function () {
  try {
    var t = localStorage.getItem('soundlounge101_token');
    if (!t) return;
    fetch('/api/v1/me?token=' + encodeURIComponent(t))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.is_admin) return;
        var group = document.getElementById('navAccountGroup');
        if (!group || document.getElementById('navAdminReviewsBtn')) return;
        var a = document.createElement('a');
        a.id = 'navAdminReviewsBtn';
        a.href = '/admin/reviews';
        a.className = 'nav-cta';
        a.textContent = 'Review queue';
        a.style.cssText = 'text-decoration:none;background:#2A4E4B;';
        group.insertBefore(a, group.firstChild);
      })
      .catch(function () {});
  } catch (e) {}
})();
</script>
"""

def serve_landing_page():
    try:
        with open(LANDING_PAGE_FILE, "r", encoding="utf-8") as f:
            html = f.read()
    except Exception as e:
        logger.error(f"Could not read landing page for injection, serving as-is: {e}")
        return FileResponse("stemline101_landing_page.html", media_type="text/html")
    idx = html.rfind("</body>")
    if idx == -1:
        html = html + ADMIN_SHORTCUT_SNIPPET
    else:
        html = html[:idx] + ADMIN_SHORTCUT_SNIPPET + html[idx:]
    return HTMLResponse(content=html)

@router.get("/")
def root():
    return FileResponse("decks.html", media_type="text/html")

@router.get("/mixer")
def mixer_home():
    return serve_landing_page()

@router.get("/reset-password")
def reset_password_page():
    return FileResponse("decks.html", media_type="text/html")

DEMO_STEMS = {"vocals", "drums", "bass", "other"}

@router.get("/demo/{stem}.mp3")
def demo_stem(stem: str):
    if stem not in DEMO_STEMS:
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(
        os.path.join("demo", stem + ".mp3"),
        media_type="audio/mpeg",
        headers={"Cache-Control": "public, max-age=86400"},
    )

@router.get("/favicon.ico")
def favicon_ico():
    return FileResponse("favicon.ico", media_type="image/x-icon")

@router.get("/favicon.svg")
def favicon_svg():
    return FileResponse("favicon.svg", media_type="image/svg+xml")

@router.get("/icon-180.png")
def icon_180():
    return FileResponse("icon-180.png", media_type="image/png")

@router.get("/icon-192.png")
def icon_192():
    return FileResponse("icon-192.png", media_type="image/png")

@router.get("/icon-512.png")
def icon_512():
    return FileResponse("icon-512.png", media_type="image/png")

@router.get("/ads.txt")
def ads_txt():
    return Response(content="google.com, pub-1970454477202193, DIRECT, f08c47fec0942fa0", media_type="text/plain")

@router.get("/api/v1/health")
def health():
    return {"status": "Stemline API is running"}

@router.get("/terms", response_class=HTMLResponse)
async def terms_of_service():
    return with_menu(TERMS_HTML)

@router.get("/privacy", response_class=HTMLResponse)
async def privacy_policy():
    return with_menu(PRIVACY_HTML)

@router.get("/about", response_class=HTMLResponse)
async def about_page():
    return with_menu(ABOUT_HTML, "/about")

@router.get("/how-to-sample", response_class=HTMLResponse)
async def how_to_sample_page():
    return page_file("how_to_sample.html", "/how-to-sample")

@router.get("/faq", response_class=HTMLResponse)
async def faq_page():
    return with_menu(FAQ_HTML, "/faq")

@router.get("/reviews", response_class=HTMLResponse)
async def reviews_page():
    return page_file("reviews_page.html")

@router.get("/contact", response_class=HTMLResponse)
async def contact_page():
    return with_menu(CONTACT_HTML.replace("%%EMAIL%%", CONTACT_EMAIL), "/contact")

@router.get("/robots.txt", response_class=Response)
async def robots_txt():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /api/\n"
        "\n"
        "Sitemap: https://stemline101.com/sitemap.xml\n"
    )
    return Response(content=body, media_type="text/plain")

@router.get("/sitemap.xml", response_class=Response)
async def sitemap_xml():
    pages = [
        "", "how-to-sample", "about", "faq", "contact", "privacy", "terms",
        "guides",
        "guides/what-are-stems",
        "guides/how-ai-stem-separation-works",
        "guides/mixing-stems-bpm-and-key",
        "guides/getting-cleaner-stems",
    ] + [f"guides/{s}" for s in MORE_GUIDE_SLUGS]
    if NOTATION_ENABLED:
        pages.insert(6, "notation-viewer")
        pages.insert(7, "audio-to-midi")
    urls = "".join(
        f"  <url><loc>https://stemline101.com/{p}</loc></url>\n" for p in pages
    )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}"
        "</urlset>\n"
    )
    return Response(content=body, media_type="application/xml")

@router.get("/googlecc9edcf10a64534a.html", response_class=Response)
async def google_site_verification():
    return Response(
        content="google-site-verification: googlecc9edcf10a64534a.html",
        media_type="text/html",
    )
