# -*- coding: utf-8 -*-
"""Shared page shell: head, nav, footer, sticky CTA. Every page is built with page()."""
import html, json, urllib.parse, os, hashlib

BASE = "https://chica126.github.io/braveheart/"
WA_NUM = "6287714425196"
E = html.escape
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _ver(rel):
    try:
        return hashlib.md5(open(os.path.join(_ROOT, rel), "rb").read()).hexdigest()[:8]
    except OSError:
        return "1"

def wa(text):
    return "https://api.whatsapp.com/send?phone=%s&text=%s" % (WA_NUM, urllib.parse.quote(text))

DEFAULT_WA = wa("Halo BraveHeart Care, saya ingin berkonsultasi. Mohon informasinya.")

def btn(text, href=None, lc=None, watext=None, cls="btn btn-primary", icon="ph-whatsapp-logo", label=None, external=True):
    if href is None:
        href = wa(watext) if watext else DEFAULT_WA
    a = ' data-lc="%s"' % lc if lc else ""
    al = ' aria-label="%s"' % E(label) if label else ""
    ext = ' target="_blank" rel="noopener"' if external else ""
    ic = '<i class="ph %s" aria-hidden="true"></i>' % icon if icon else ""
    return '<a class="%s" href="%s"%s%s%s>%s<span>%s</span></a>' % (cls, E(href), a, al, ext, ic, E(text))

def img(src, alt, remote=None, cls="", w=None, h=None, lazy=True):
    a = ['src="%s"' % E(src), 'alt="%s"' % E(alt)]
    if cls: a.append('class="%s"' % cls)
    if w: a.append('width="%d" height="%d"' % (w, h))
    a.append('loading="%s" decoding="async"' % ("lazy" if lazy else "eager"))
    if remote:
        a.append('data-remote="%s" onerror="this.onerror=null;this.src=this.dataset.remote"' % E(remote))
    return "<img %s>" % " ".join(a)

NAV = [("Layanan", "layanan/"), ("Dokter", "dokter/"), ("Teknologi", "#teknologi"), ("Check Up", "#checkup"), ("Artikel", "artikel/"), ("Lokasi", "#lokasi")]

def nav_href(R, href, is_home):
    if href.startswith("#"):
        return href if is_home else R + href
    return R + href

def page(path, title, desc, main, schema=None, og_image="images/og-image.jpg", current=None, extra_head="", crumbs=None):
    """path: output path relative to site root, e.g. 'index.html' or 'dokter/todung-silalahi/index.html'"""
    depth = path.count("/")
    R = "../" * depth
    is_home = path == "index.html"
    url = BASE + (path[:-10] if path.endswith("index.html") else path)
    links = []
    for label, href in NAV:
        cur = ' aria-current="page"' if current and href.startswith(current) else ""
        links.append('<a href="%s"%s>%s</a>' % (nav_href(R, href, is_home), cur, label))
    mlinks = "".join('<a class="m-link" href="%s">%s</a>' % (nav_href(R, h, is_home), l) for l, h in NAV)
    graph = []
    if crumbs:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]})
    if schema:
        graph += schema if isinstance(schema, list) else [schema]
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) if graph else ""
    home_href = "#top" if is_home else R
    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<!-- Sementara di GitHub Pages: noindex agar tidak bersaing dengan braveheart.co.id. Hapus saat pindah ke domain utama. -->
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{E(url)}">
<meta name="theme-color" content="#854399">
<meta property="og:type" content="{'article' if path.startswith('artikel/') and depth > 1 else 'website'}">
<meta property="og:locale" content="id_ID">
<meta property="og:site_name" content="BraveHeart Cardiovascular Center">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(BASE + og_image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{R}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{R}images/favicon-32.png">
<link rel="apple-touch-icon" href="{R}images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@phosphor-icons/web@2.1.1/src/regular/style.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@phosphor-icons/web@2.1.1/src/fill/style.css">
<link rel="stylesheet" href="{R}assets/css/site.css?v={_ver("assets/css/site.css")}">
{extra_head}{ld}
</head>
<body class="no-js">
<a class="skip" href="#main">Langsung ke konten utama</a>
<div class="emg" role="note">
  <div class="wrap caption-1">
    <i class="ph-fill ph-siren" aria-hidden="true"></i>
    <span class="emg-long">Nyeri dada hebat atau sesak mendadak? Jangan tunggu balasan chat. Hubungi Call Center 24/7 <a href="tel:150160">150160</a> atau datang ke IGD terdekat.</span><span class="emg-short">Darurat jantung? Hubungi <a href="tel:150160">150160</a> atau ke IGD terdekat.</span>
  </div>
</div>
<header class="nav" id="nav">
  <a class="nav-logo" href="{home_href}" aria-label="BraveHeart, ke beranda"><img src="{R}images/brand-braveheart-logo.png" alt="BraveHeart Brawijaya Hospital" width="116" height="40"></a>
  <nav class="nav-links body-5" aria-label="Navigasi utama">{''.join(links)}</nav>
  {btn("Buat janji temu", lc="bravehear-homepage", cls="btn btn-primary btn-sm nav-cta")}
  {btn("Janji temu", lc="bravehear-homepage", cls="btn btn-primary btn-sm nav-cta-sm", label="Buat janji temu via WhatsApp")}
  <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="mmenu" aria-label="Buka menu"><span></span><span></span></button>
</header>
<div class="mmenu" id="mmenu" aria-hidden="true">
  {mlinks}
  {btn("Konsultasi via WhatsApp", lc="bravehear-homepage", cls="btn btn-primary btn-lg")}
</div>
{main}
<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-col">
        <a class="foot-logo" href="{home_href}" aria-label="BraveHeart, ke beranda"><img src="{R}images/brand-braveheart-logo.png" alt="BraveHeart Brawijaya Hospital" width="139" height="48" loading="lazy"></a>
        <p class="body-6 muted">BraveHeart Cardiovascular Center adalah bagian dari Brawijaya Hospital.</p>
        <p class="body-6 muted">Brawijaya Hospital Saharjo, Lantai 8<br>Jl. Dr. Saharjo No. 199, Tebet Barat, Jakarta Selatan 12810</p>
        <div class="social">
          <a href="https://www.instagram.com/braveheartcenter/" target="_blank" rel="noopener" aria-label="Instagram BraveHeart"><i class="ph ph-instagram-logo" aria-hidden="true"></i></a>
          <a href="https://www.facebook.com/profile.php?id=61561547956523" target="_blank" rel="noopener" aria-label="Facebook BraveHeart"><i class="ph ph-facebook-logo" aria-hidden="true"></i></a>
          <a href="https://www.youtube.com/@BrawijayaHealthcare" target="_blank" rel="noopener" aria-label="YouTube Brawijaya Healthcare"><i class="ph ph-youtube-logo" aria-hidden="true"></i></a>
          <a href="https://www.linkedin.com/company/braveheart-cardiovascular-center/" target="_blank" rel="noopener" aria-label="LinkedIn BraveHeart"><i class="ph ph-linkedin-logo" aria-hidden="true"></i></a>
        </div>
      </div>
      <div class="foot-col body-6">
        <p class="title-4">Layanan</p>
        <a href="{R}layanan/">Semua layanan</a>
        <a href="{R}layanan/high-quality-pci/">High Quality PCI</a>
        <a href="{R}layanan/arrhythmia-device-therapy/">Aritmia dan terapi alat</a>
        <a href="{nav_href(R, '#checkup', is_home)}">BraveHeart Check Up</a>
      </div>
      <div class="foot-col body-6">
        <p class="title-4">Pasien</p>
        <a href="{R}dokter/">Cari dokter</a>
        <a href="{R}artikel/">Artikel kesehatan jantung</a>
        <a href="{nav_href(R, '#luar-kota', is_home)}">Pasien luar kota</a>
        <a href="{nav_href(R, '#lokasi', is_home)}">Lokasi</a>
      </div>
      <div class="foot-col body-6">
        <p class="title-4">Hubungi kami</p>
        <a href="{E(DEFAULT_WA)}" data-lc="bravehear-homepage" target="_blank" rel="noopener">WhatsApp 0877 1442 5196</a>
        <a href="tel:150160">Call Center 24/7: 150160</a>
        <a href="https://brawijayahospital.com/" target="_blank" rel="noopener">brawijayahospital.com</a>
      </div>
    </div>
    <div class="foot-bottom caption-2 muted">
      <span>&copy; 2026 BraveHeart, Brawijaya Hospital. Seluruh hak dilindungi.</span>
      <nav aria-label="Legal"><a href="{R}legal.html#privasi">Kebijakan privasi</a><a href="{R}legal.html#syarat">Syarat dan ketentuan</a></nav>
    </div>
  </div>
</footer>
<a class="wa-float" href="{E(DEFAULT_WA)}" data-lc="bravehear-homepage" target="_blank" rel="noopener" aria-label="Chat BraveHeart Care via WhatsApp"><i class="ph-fill ph-whatsapp-logo" aria-hidden="true"></i><span class="wa-label">Chat via WhatsApp</span></a>
<script src="{R}assets/js/site.js?v={_ver("assets/js/site.js")}" defer></script>
</body>
</html>
'''

def crumbs_html(R, items):
    """items: list of (label, href or None)"""
    out = []
    for i, (l, h) in enumerate(items):
        if h is not None and i < len(items) - 1:
            out.append('<a href="%s">%s</a>' % (R + h, E(l)))
        else:
            out.append('<span aria-current="page">%s</span>' % E(l))
    return '<nav class="crumbs caption-2" aria-label="Breadcrumb">%s</nav>' % '<i class="ph ph-caret-right" aria-hidden="true"></i>'.join(out)

# ASSET_V: css/js diberi ?v=hash agar browser selalu memuat versi terbaru
