"""The site menu shown at the top of every page.

The front page (decks.html) carries its own copy because its Log in button
opens a box on the page. If you change the menu there, change it here too.
"""
from fastapi.responses import HTMLResponse

_STYLE = r"""<style>
  .site-nav { --amber: #E7A33E; --cyan: #3CFDE0; --chrome: #D8DCE2; --chrome-dim: rgba(216,220,226,0.62); line-height: normal; }
  .site-nav, .site-nav * { box-sizing: border-box; }
  .site-nav { display: flex; align-items: center; gap: 1.4rem; flex-wrap: wrap; padding: 0.7rem 1.5rem; background: linear-gradient(180deg, #1d1d21, #121214); border-bottom: 1px solid rgba(216,220,226,0.14); }
  .site-nav .brand { display: inline-flex; align-items: center; gap: 10px; }
  .site-nav .brand .mark { width: 38px; height: 38px; display: block; }
  .site-nav .brand { font: 800 1.35rem 'Big Shoulders Stencil', sans-serif; letter-spacing: 0.05em; color: var(--chrome); text-decoration: none; }
  .site-nav nav { display: flex; gap: 1.1rem; flex-wrap: wrap; margin-left: auto; }
  .site-nav nav a { font: 600 0.8rem 'Inter', sans-serif; color: var(--chrome-dim); text-decoration: none; }
  .site-nav nav a:hover { color: var(--amber); }
  .site-nav nav a.here { color: var(--amber); border-bottom: 2px solid var(--amber); }
  /* ---------- phones: header links live behind one Menu button ---------- */
  #menuBtn { display: none; }
  @media (max-width: 760px), (min-width: 560px) and (max-height: 500px) and (pointer: coarse) {
    .site-nav { gap: 0 10px; padding: 0.5rem 0.8rem; }
    .site-nav .brand { font-size: 1.1rem; } .site-nav .brand .mark { width: 32px; height: 32px; }
    .site-nav nav { display: contents; }
    .site-nav nav > * { order: 5; display: none !important; }
    .site-nav nav > #authBtn { order: 2; display: flex !important; align-items: center; min-height: 44px; margin-left: auto; padding: 0 6px; font-size: 0.9rem; }
    #menuBtn { order: 3; display: block; min-height: 44px; padding: 0 14px; border: 1px solid var(--cyan); border-radius: 8px; background: #0a1a18; color: var(--cyan); font: 700 0.9rem 'Inter', sans-serif; cursor: pointer; }
    .site-nav.open nav > a:not(#authBtn):not(#navAdmin) { display: flex !important; align-items: center; flex: 0 0 calc(50% - 5px); min-height: 46px; padding: 0 8px; border-bottom: 1px solid rgba(216,220,226,0.12); font-size: 0.95rem; color: var(--chrome); }
    .site-nav.open nav > a.here { color: var(--amber); }
  }
</style>
"""

_HEADER = r"""<header class="site-nav">
  <a class="brand" href="/"><svg class="mark" viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="wg" gradientUnits="userSpaceOnUse" x1="30" y1="110" x2="190" y2="110"><stop offset="0%" stop-color="#FFB020"/><stop offset="100%" stop-color="#3CFDE0"/></linearGradient></defs><circle cx="110" cy="110" r="98" fill="#0E1013"/><circle cx="110" cy="110" r="98" fill="none" stroke="#3ab6ff" stroke-width="4" opacity="0.6"/><g stroke="url(#wg)" stroke-width="10" stroke-linecap="round" fill="none"><line x1="40" y1="110" x2="40" y2="110"/><line x1="60" y1="90" x2="60" y2="130"/><line x1="80" y1="65" x2="80" y2="155"/><line x1="100" y1="100" x2="100" y2="120"/><line x1="120" y1="45" x2="120" y2="175"/><line x1="140" y1="80" x2="140" y2="140"/><line x1="160" y1="95" x2="160" y2="125"/><line x1="180" y1="105" x2="180" y2="115"/></g></svg><span>STEMLINE 101</span></a>
  <nav>
    <a href="/#how-to-use">How to use</a>
    <a href="/how-to-sample">How to sample</a>
    <a href="/">Decks</a>
    <a href="/notation-viewer">Sheet music</a>
    <a href="/audio-to-midi">Audio to MIDI</a>
    <a href="/guides">Guides</a>
    <a href="/#pricing">Pricing</a>
    <span id="authTier" style="font:600 0.75rem 'JetBrains Mono',monospace;color:var(--chrome-dim);display:none"></span>
    <a href="/#login" id="authBtn" style="color:var(--amber)">Log in</a>
  </nav>
  <button type="button" id="menuBtn" aria-expanded="false">Menu</button>
</header>
<script>
(function () {
  var h = document.querySelector('.site-nav'), b = document.getElementById('menuBtn');
  function set(o) { h.classList.toggle('open', o); b.setAttribute('aria-expanded', o ? 'true' : 'false'); b.textContent = o ? 'Close' : 'Menu'; }
  b.addEventListener('click', function () { set(!h.classList.contains('open')); });
  h.querySelector('nav').addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
})();
</script>
<script>
(function () {
  // Log in / Log out, plan, and the Admin link. Admin is only added when the server says this login is the admin.
  var KEY = 'soundlounge101_token', t = null, btn = document.getElementById('authBtn');
  try { t = localStorage.getItem(KEY); } catch (e) {}
  if (!t) return;
  btn.textContent = 'Log out';
  btn.addEventListener('click', function (e) { if (!t) return; e.preventDefault(); try { localStorage.removeItem(KEY); } catch (x) {} location.reload(); });
  fetch('/api/v1/me?token=' + encodeURIComponent(t)).then(function (r) { if (r.status === 401) { t = null; btn.textContent = 'Log in'; } return r.ok ? r.json() : null; }).then(function (d) {
    if (!d) return;
    var tier = document.getElementById('authTier');
    tier.textContent = d.is_premium ? 'PREMIUM' : 'FREE \u00b7 ' + d.splits_used_this_period + '/' + d.splits_limit + ' SPLITS'; tier.style.display = '';
    if (d.has_subscription) { tier.innerHTML = '<a href="/#plan" title="Your plan">PREMIUM</a>'; }
    if (d.is_admin) {
      var a = document.createElement('a'); a.id = 'navAdmin'; a.href = '/admin/users'; a.textContent = 'Admin'; a.style.color = '#3CFDE0';
      btn.parentNode.insertBefore(a, btn);
    }
  }).catch(function () {});
})();
</script>"""

_FONTS = '<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Stencil:wght@800&family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">\n'

# plain text pages set their width on <body>; move that to a wrapper so the menu can run full width
_PAGE_STYLE = """<style>
  body.with-menu { max-width: none; margin: 0; padding: 0; }
  .menu-page { max-width: 760px; margin: 0 auto; padding: 1.6rem 1.25rem 4rem; }
</style>
"""

MARK = "<!-- SITE_HEADER -->"


# The same bottom links as the front page, for the plain text pages
_FOOTER = """<footer style="margin-top:3rem;padding-top:1.5rem;border-top:1px solid #333;display:flex;flex-wrap:wrap;gap:0.6rem 1.2rem;justify-content:center;font-size:0.9rem">
  <a href="/privacy">Privacy Policy</a> <a href="/terms">Terms of Service</a> <a href="/about">About</a> <a href="/faq">FAQ</a> <a href="/contact">Contact</a>
</footer>
"""


def header_html(here: str = "") -> str:
    if here:
        return _HEADER.replace(f'<a href="{here}">', f'<a href="{here}" class="here">', 1)
    return _HEADER


def with_menu(html: str, here: str = "") -> str:
    """Put the site menu at the top of a page."""
    if MARK in html:
        html = html.replace("</head>", _STYLE + "</head>", 1)
        return html.replace(MARK, header_html(here), 1)
    html = html.replace("</head>", _FONTS + _STYLE + _PAGE_STYLE + "</head>", 1)
    html = html.replace("<body>", '<body class="with-menu">\n' + header_html(here) + '\n<div class="menu-page">', 1)
    head, sep, tail = html.rpartition("</body>")
    return head + _FOOTER + "</div>\n" + sep + tail


def page_file(name: str, here: str = "") -> HTMLResponse:
    with open(name, encoding="utf-8") as f:
        return HTMLResponse(with_menu(f.read(), here))
