

ABOUT_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>About — Stemline101</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="About Stemline101: a web app that splits songs into stems and lets you mix stems from different tracks.">
<link rel="canonical" href="https://stemline101.com/about">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Stemline101">
<meta property="og:title" content="About — Stemline101">
<meta property="og:description" content="About Stemline101: a web app that splits songs into stems and lets you mix stems from different tracks.">
<meta property="og:url" content="https://stemline101.com/about">
<meta property="og:image" content="https://stemline101.com/icon-512.png">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="About — Stemline101">
<meta name="twitter:description" content="About Stemline101: a web app that splits songs into stems and lets you mix stems from different tracks.">
<meta name="twitter:image" content="https://stemline101.com/icon-512.png">
<style>
  body { background:#111; color:#eee; font-family: system-ui, sans-serif;
         max-width: 720px; margin: 0 auto; padding: 2rem 1.5rem 4rem; line-height: 1.6; }
  h1 { color: #f0a500; }
  h2 { color: #f0a500; margin-top: 2rem; }
  a { color: #f0a500; }
</style>
</head>
<body>
<a href="/" style="display:inline-block;margin-bottom:1.5rem;color:#f0a500;text-decoration:none;">&larr; Back to Stemline101</a>
<h1>About Stemline101</h1>
<p>Stemline101 lets you split any song into its individual parts — vocals, drums, bass, guitar, and more — using AI-powered audio source separation. Once a track is split, you can remix it, blend stems from different songs together, and build entirely new mixes right in your browser.</p>

<h2>What You Can Do</h2>
<ul>
  <li><strong>Upload and split</strong> — Drop in an MP3 or WAV and Stemline101 automatically separates it into five stems: vocals, drums, bass, guitar, and other instrumentation.</li>
  <li><strong>Build a personal stem library</strong> — Save stems from every track you split so they're ready to load instantly, without re-processing.</li>
  <li><strong>Mix live</strong> — Load stems from multiple songs onto our built-in DJ-style mixing board. Adjust gain, EQ (highs, mids, lows), key, and tempo per channel, then blend them together in real time.</li>
  <li><strong>Key and tempo matching</strong> — Shift the pitch or tempo of any stem so tracks in different keys or BPMs can be mixed cleanly.</li>
  <li><strong>Download your stems</strong> — Export separated stems for use in your own DAW, video projects, or live sets.</li>
</ul>

<h2>Who It's For</h2>
<p>Stemline101 is built for DJs, remixers, producers, and hobbyists who want more creative control over the music they work with. Whether you're isolating an a cappella for a mashup, pulling drum stems for a sample pack, or building a live mashup set that blends vocals from one track over the instrumental of another, Stemline101 gives you the tools to do it without expensive studio software.</p>

<h2>How It Works</h2>
<ol>
  <li><strong>Drop a track</strong> — Upload any MP3 or WAV file.</li>
  <li><strong>Automatic splitting</strong> — Our audio separation engine processes the track into clean stems.</li>
  <li><strong>Load onto the mixer</strong> — Browse your stem library and load any stem onto a channel.</li>
  <li><strong>Mix on the board</strong> — Blend parts from different songs, adjust levels, and shape the sound live.</li>
  <li><strong>Save and reuse</strong> — Every stem you create is saved to your library so it's ready the next time you want to use it.</li>
</ol>

<h2>What to expect from the results</h2>
<p>Separation is an estimate, not a recovery of the original studio tracks. Clean drums and bass usually come out strongest. You may hear a little bleed, such as a faint hi-hat in the vocal stem, especially on dense or heavily reverbed songs. A good source file helps. Our guide on <a href="/guides/getting-cleaner-stems">getting cleaner stems</a> has tips.</p>

<h2>Your files and your library</h2>
<p>Stems you save are stored in your account library so you can reload them without splitting again. You can delete any saved stem from the My Stems list. Read the <a href="/privacy">Privacy Policy</a> for details on what we collect and how it is used.</p>

<h2>Rights</h2>
<p>Separating a song does not change who owns it. Upload music you own or have permission to use, and check the licensing before you perform or release anything built from someone else's recording. See the <a href="/terms">Terms of Service</a>.</p>

<h2>Free to start, Premium for more</h2>
<p>Stemline101 is free to use, with ads and up to 5 song splits per month. Premium removes ads and unlocks unlimited splits for $5.99/month or $39.99/year.</p>

<h2>Contact</h2>
<p>Questions, feedback, or support requests: stemline101@gmail.com</p>

<div id="cookie-banner" style="position:fixed; bottom:0; left:0; right:0; background:#1a1a1a; color:#eee; padding:1rem 1.5rem; border-top:1px solid #333; font-family: system-ui, sans-serif; font-size:0.9rem; z-index:9999; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem;">
  <span>We use cookies for essential site function and, with your consent, for advertising. See our <a href="/privacy" style="color:#f0a500;">Privacy Policy</a>.</span>
  <span>
    <button onclick="document.cookie='stemline_consent=accepted; max-age=31536000; path=/'; document.getElementById('cookie-banner').style.display='none';" style="background:#f0a500; color:#111; border:none; padding:0.5rem 1.2rem; border-radius:4px; font-weight:600; cursor:pointer; margin-right:0.5rem;">Accept</button>
    <button onclick="document.cookie='stemline_consent=denied; max-age=31536000; path=/'; document.getElementById('cookie-banner').style.display='none';" style="background:transparent; color:#eee; border:1px solid #555; padding:0.5rem 1.2rem; border-radius:4px; cursor:pointer;">Deny Non-Essential</button>
  </span>
</div>
<script>
  if (document.cookie.indexOf('stemline_consent=') !== -1) {
    var b = document.getElementById('cookie-banner');
    if (b) b.style.display = 'none';
  }
</script>
</body>
</html>
"""

FAQ_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FAQ — Stemline101</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="Answers to common questions about Stemline101: formats, pricing, stem separation, and using your stems.">
<link rel="canonical" href="https://stemline101.com/faq">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Stemline101">
<meta property="og:title" content="FAQ — Stemline101">
<meta property="og:description" content="Answers to common questions about Stemline101: formats, pricing, stem separation, and using your stems.">
<meta property="og:url" content="https://stemline101.com/faq">
<meta property="og:image" content="https://stemline101.com/icon-512.png">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="FAQ — Stemline101">
<meta name="twitter:description" content="Answers to common questions about Stemline101: formats, pricing, stem separation, and using your stems.">
<meta name="twitter:image" content="https://stemline101.com/icon-512.png">
<style>
  body { background:#111; color:#eee; font-family: system-ui, sans-serif;
         max-width: 720px; margin: 0 auto; padding: 2rem 1.5rem 4rem; line-height: 1.6; }
  h1 { color: #f0a500; }
  h2 { color: #f0a500; margin-top: 2rem; font-size: 1.1rem; }
  a { color: #f0a500; }
</style>
</head>
<body>
<a href="/" style="display:inline-block;margin-bottom:1.5rem;color:#f0a500;text-decoration:none;">&larr; Back to Stemline101</a>
<h1>Frequently Asked Questions</h1>

<h2>What audio formats does Stemline101 accept?</h2>
<p>MP3 and WAV files. If your track is in another format, convert it to one of these before uploading.</p>

<h2>How long does splitting a song take?</h2>
<p>Most tracks finish in under two minutes, depending on the song's length and how busy the server is at the time.</p>

<h2>How does stem separation work?</h2>
<p>Stemline101 uses an AI audio separation model trained to recognize the different instruments and voices layered in a mix. It analyzes the track and pulls each part — vocals, drums, bass, guitar, and other instrumentation — into its own clean audio file, so you can work with them individually instead of the full mix.</p>

<h2>Is Stemline101 free?</h2>
<p>Stemline101 is free to use, with ads and up to 5 song splits per month. If you want more, Premium removes ads and unlocks unlimited splits for $5.99/month or $39.99/year.</p>

<h2>Can I use the stems I download?</h2>
<p>Yes, once you've split a track you own the rights to, the stems are yours to use in your own projects, mixes, and sets. You're responsible for having the rights to any audio you upload — see our <a href="/terms">Terms of Service</a> for details.</p>

<h2>Can I mix stems from different songs together?</h2>
<p>Yes — that's the core of Stemline101. Load stems from more than one song onto the mixer board and blend them together live, like pairing a vocal from one track with the instrumental of another.</p>

<h2>Do my saved stems stick around?</h2>
<p>Yes, any stem you save is stored to your account library so you can reload it anytime without re-splitting the track.</p>

<h2>Can I remove the vocals from a song?</h2>
<p>Yes. Split the song, then mute the vocals channel for an instrumental. <a href="/guides/how-to-remove-vocals-from-a-song">Here is how</a>.</p>

<h2>Why does a stem have a little bleed?</h2>
<p>The model estimates each part from the finished mix, so small traces of other instruments can remain. <a href="/guides/how-ai-stem-separation-works">How AI separation works</a> explains why.</p>

<h2>I have another question.</h2>
<p>Reach out any time: stemline101@gmail.com</p>

<div id="cookie-banner" style="position:fixed; bottom:0; left:0; right:0; background:#1a1a1a; color:#eee; padding:1rem 1.5rem; border-top:1px solid #333; font-family: system-ui, sans-serif; font-size:0.9rem; z-index:9999; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem;">
  <span>We use cookies for essential site function and, with your consent, for advertising. See our <a href="/privacy" style="color:#f0a500;">Privacy Policy</a>.</span>
  <span>
    <button onclick="document.cookie='stemline_consent=accepted; max-age=31536000; path=/'; document.getElementById('cookie-banner').style.display='none';" style="background:#f0a500; color:#111; border:none; padding:0.5rem 1.2rem; border-radius:4px; font-weight:600; cursor:pointer; margin-right:0.5rem;">Accept</button>
    <button onclick="document.cookie='stemline_consent=denied; max-age=31536000; path=/'; document.getElementById('cookie-banner').style.display='none';" style="background:transparent; color:#eee; border:1px solid #555; padding:0.5rem 1.2rem; border-radius:4px; cursor:pointer;">Deny Non-Essential</button>
  </span>
</div>
<script>
  if (document.cookie.indexOf('stemline_consent=') !== -1) {
    var b = document.getElementById('cookie-banner');
    if (b) b.style.display = 'none';
  }
</script>
</body>
</html>
"""

CONTACT_EMAIL = "stemline101@gmail.com"

CONTACT_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Contact — Stemline101</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="Contact Stemline101 for support, feedback, or business questions.">
<link rel="canonical" href="https://stemline101.com/contact">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Stemline101">
<meta property="og:title" content="Contact — Stemline101">
<meta property="og:description" content="Contact Stemline101 for support, feedback, or business questions.">
<meta property="og:url" content="https://stemline101.com/contact">
<meta property="og:image" content="https://stemline101.com/icon-512.png">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="Contact — Stemline101">
<meta name="twitter:description" content="Contact Stemline101 for support, feedback, or business questions.">
<meta name="twitter:image" content="https://stemline101.com/icon-512.png">
<style>
  body { background:#111; color:#eee; font-family: system-ui, sans-serif;
         max-width: 720px; margin: 0 auto; padding: 2rem 1.5rem 6rem; line-height: 1.7; }
  h1 { color: #f0a500; }
  h2 { color: #f0a500; margin-top: 2rem; font-size: 1.1rem; }
  a { color: #f0a500; }
</style>
</head>
<body>
<a href="/" style="display:inline-block;margin-bottom:1.5rem;color:#f0a500;text-decoration:none;">&larr; Back to Stemline101</a>
<h1>Contact Stemline101</h1>
<p>Questions, feedback, bug reports, or business inquiries are all welcome.</p>

<h2>Email</h2>
<p><a href="mailto:%%EMAIL%%">%%EMAIL%%</a></p>
<p>We read every message and aim to reply within a few business days.</p>

<h2>What to include</h2>
<ul>
  <li>For a problem with a split or the mixer, tell us the browser you use and what you were doing when it happened.</li>
  <li>For account or billing questions, write from the email address you signed up with.</li>
  <li>For a rights or takedown concern, include a link to the content and a description of the issue.</li>
</ul>

<h2>Helpful links</h2>
<p><a href="/faq">FAQ</a> · <a href="/guides">Guides</a> · <a href="/about">About</a> · <a href="/privacy">Privacy Policy</a> · <a href="/terms">Terms of Service</a></p>
</body>
</html>
"""
