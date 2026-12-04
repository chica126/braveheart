# -*- coding: utf-8 -*-
"""Generator situs BraveHeart. Jalankan dari folder repo:  python3 tools/build.py
Membaca tools/data/*.json (hasil parse_source.py) + tools/content.py, menulis halaman ke folder repo."""
import os, re, json, html, sys, shutil, datetime
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import page, btn, img, wa, DEFAULT_WA, BASE, E, crumbs_html
import content as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "data")
SRC_MEDIA = os.path.join(ROOT, "_source", "media")
WP = "https://braveheart.co.id/wp-content/uploads/"
try:
    from PIL import Image
except ImportError:
    Image = None

def load(n):
    p = os.path.join(DATA, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []

def write(path, s):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(s)

REMOTE = []  # (local, url) untuk download-images

def resize_from_source(rel_src, out_rel, maxw=1200, box=None):
    """rel_src: nama file di _source/media. Hasil ke out_rel (relatif root). Return True bila berhasil."""
    if not rel_src or Image is None:
        return False
    src = os.path.join(SRC_MEDIA, rel_src)
    out = os.path.join(ROOT, out_rel)
    if not os.path.exists(src):
        return False
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return True
    try:
        im = Image.open(src)
        im = im.convert("RGB")
        if box:  # crop to aspect then resize
            bw, bh = box
            r = bw / bh
            w, h = im.size
            if w / h > r:
                nw = int(h * r); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
            else:
                nh = int(w / r); im = im.crop((0, 0, w, nh))
            im = im.resize(box, Image.LANCZOS)
        elif im.width > maxw:
            im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out, "JPEG", quality=80, optimize=True, progressive=True)
        return True
    except Exception as e:
        print("gambar gagal", rel_src, e)
        return False

ID_MONTH = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
def tgl(d):
    y, m, dd = d.split("-")
    return "%d %s %s" % (int(dd), ID_MONTH[int(m) - 1], y)

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# ================================================================== DOCTORS
raw_docs = load("doctors.json")
DOCS = []
for wp_slug in C.DOCTOR_ORDER:
    d = raw_docs.get(wp_slug)
    if not d:
        print("dokter tidak ada di sumber:", wp_slug)
        continue
    slug, grp, lc, card_title, locs = C.DOCTOR_META[wp_slug]
    name = C.DOCTOR_NAME_FIX.get(slug, d["title"])
    # foto: thumb 360x480 (sudah ada) atau dibuat dari sumber
    thumb = "images/doctors/%s.jpg" % slug
    if not os.path.exists(os.path.join(ROOT, thumb)):
        resize_from_source(d.get("foto_local"), thumb, box=(360, 480))
    large = "images/doctors/lg/%s.jpg" % slug
    if not resize_from_source(d.get("foto_local"), large, box=(600, 750)):
        large = thumb
    # pasangkan tahun + teks pendidikan/riset
    def pair(items):
        out, i = [], 0
        while i < len(items):
            it = items[i]
            if re.fullmatch(r"(19|20)\d\d", it) and i + 1 < len(items):
                out.append((it, items[i + 1])); i += 2
            else:
                m = re.match(r"^((?:19|20)\d\d)\s*[–:-]?\s*(.+)$", it)
                out.append((m.group(1), m.group(2)) if m else ("", it)); i += 1
        return [(y, t.strip(" –-")) for y, t in out if t.strip(" –-")]
    edu = sorted(pair(d.get("pendidikan", [])), key=lambda x: x[0] or "0")
    res = pair(d.get("riset", []))
    DOCS.append(dict(slug=slug, wp=wp_slug, name=name, short=name.split(",")[0], title=card_title, group=grp, lc=lc, locs=locs,
                     keahlian=[k.strip() for k in d.get("keahlian", []) if k.strip()], jadwal=d.get("jadwal", []),
                     profil=d.get("profil", []), profil_list=d.get("profil_list", []), edu=edu, res=res,
                     thumb=thumb, large=large, remote=d.get("foto")))
DOC_BY = {d["slug"]: d for d in DOCS}

def doc_wa(d):
    return "Halo BraveHeart Care, saya ingin membuat janji dengan %s. Mohon informasi jadwalnya." % d["name"]

def doc_card(d, R, show_book=True):
    chips = "".join('<span class="chip">%s</span>' % C.LOC_NAME[l] for l in d["locs"])
    prof = R + "dokter/%s/" % d["slug"]
    return '''<article class="doc reveal-item" data-loc="%s" data-group="%s">
  <div class="doc-photo"><a href="%s" tabindex="-1" aria-hidden="true">%s</a></div>
  <div class="doc-body">
    <p class="caption-3 doc-group">%s</p>
    <h3 class="title-3 doc-name"><a href="%s">%s</a></h3>
    <p class="body-6 doc-title">%s</p>
    <div class="chips">%s</div>
    <div class="doc-actions">%s%s</div>
  </div>
</article>''' % (" ".join(d["locs"]), d["group"], prof, img(R + d["thumb"], "Foto " + d["short"], d["remote"], w=360, h=480),
                 E(C.GROUP_NAME[d["group"]]), prof, E(d["name"]), E(d["title"]), chips,
                 btn("Buat janji", lc=d["lc"], watext=doc_wa(d), cls="btn btn-primary btn-sm", label="Buat janji dengan " + d["short"]),
                 '<a class="btn btn-outline btn-sm" href="%s"><span>Profil</span></a>' % prof)

# ================================================================== ARTICLES
posts = load("posts.json")
news = load("news.json")
ARTS = []
for p in posts:
    m = C.ARTICLES.get(p["slug"])
    if not m:
        print("artikel tanpa metadata:", p["slug"]); m = dict(c="periksa", k=[], q=[])
    ARTS.append(dict(p, meta=m, kind="artikel"))
for n in news:
    m = C.NEWS_META.get(n["slug"], dict(c="berita"))
    ARTS.append(dict(n, meta=dict(m, k=m.get("k", []), q=m.get("q", [])), kind="berita", author=None, cats=["berita"]))
for a in ARTS:
    m = a["meta"]
    a["new_slug"] = m.get("s") or a["slug"]
    a["title"] = m.get("t") or a["title"]
    a["cluster"] = m.get("c", "periksa")
    # gambar
    local = "images/articles/%s.jpg" % a["new_slug"]
    a["img_local"], a["img_remote"], a["img_credit"] = local, None, None
    if m.get("img", "").startswith("images/"):
        a["img_local"] = m["img"]
    elif m.get("img"):
        a["img_remote"] = m["img"]; a["img_credit"] = "Foto ilustrasi: Unsplash"
        REMOTE.append((local, m["img"]))
    else:
        ok = resize_from_source(a.get("image_local"), local)
        a["img_remote"] = (a.get("image") or "") if not ok else None
        if not ok and not a.get("image"):
            a["img_local"] = "images/cathlab-saharjo.jpg"
    # penulis
    au = (a.get("author") or "").strip()
    au = re.sub(r"^(Author|Written by|Ditulis oleh)\s*:?\s*", "", au, flags=re.I).strip()
    if re.search(r"indah", au, re.I) and not re.search(r"yamin|simon|budi|anisa|wirya|dian", au, re.I):
        au = "dr. Indah Agung Aprilia"
    au = re.sub(r"^dr\.?(?=[A-Z])", "dr. ", au)
    a["author_txt"] = au or "Tim Medis BraveHeart"
    words = len(re.sub(r"<[^>]+>", " ", a["html"]).split())
    a["read"] = max(2, round(words / 200))
ARTS.sort(key=lambda a: a["date"], reverse=True)
ART_BY_OLD = {a["slug"]: a for a in ARTS}

PROMO_H = re.compile(r"(braveheart|brawijaya|konsultasi|konsultasikan|paket pemeriksaan|bisa dilakukan di|dapat dilakukan di|ahlinya|dokter di |kamu bisa|deteksi sejak dini di)", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌✔✖️]+")

def process_body(a, R):
    soup = BeautifulSoup(a["html"], "lxml")
    body = soup.body or soup
    # buang paragraf penulis yang tersisa di awal
    first = body.find(["p"])
    if first and re.match(r"^\s*(Author|Written by|dr\.?\s|Dr\.?\s)", first.get_text(" ", strip=True)) and len(first.get_text()) < 120:
        first.decompose()
    # buang judul duplikat di awal
    f2 = body.find(["p", "h2"])
    if f2 and f2.get_text(" ", strip=True).lower().startswith(a["title"].lower()[:30]):
        f2.decompose()
    # hapus seksi promosi (diganti blok CTA dan dokter di template baru)
    for h in body.find_all("h2"):
        if PROMO_H.search(h.get_text(" ", strip=True)):
            sib = h.find_next_sibling()
            while sib is not None and sib.name not in ("h2",):
                nxt = sib.find_next_sibling(); sib.decompose(); sib = nxt
            h.decompose()
    # rapikan judul (emoji, nomor ganda)
    toc, used = [], set()
    for h in body.find_all(["h2", "h3"]):
        t = EMOJI.sub("", h.get_text(" ", strip=True)).strip(" :")
        h.string = t
        hid = slugify(t)[:60] or "bagian"
        while hid in used:
            hid += "-2"
        used.add(hid); h["id"] = hid
        if h.name == "h2":
            toc.append((hid, t))
    for t in body.find_all(string=EMOJI):
        t.replace_with(EMOJI.sub("", t))
    # tautan internal
    for link in body.find_all("a", href=True):
        hr = link["href"]
        m = re.match(r"^https?://(www\.)?braveheart\.co\.id/([^?#]*)", hr)
        if m:
            path = m.group(2).strip("/")
            if path in ART_BY_OLD:
                link["href"] = R + "artikel/%s/" % ART_BY_OLD[path]["new_slug"]
            elif path.startswith("layanan/") and path.split("/")[1] in C.SERVICES:
                link["href"] = R + "layanan/%s/" % path.split("/")[1]
            elif path.startswith("doctor/"):
                ds = path.split("/")[1]
                if ds in C.DOCTOR_META:
                    link["href"] = R + "dokter/%s/" % C.DOCTOR_META[ds][0]
            elif path == "":
                link["href"] = R
        else:
            link["target"] = "_blank"; link["rel"] = "noopener"
    # gambar di dalam isi
    for im in body.find_all("img"):
        src = (im.get("src") or "").split("?")[0]
        if "wp-content/uploads/" in src:
            rel = src.split("wp-content/uploads/")[1].replace("/", "__")
            out = "images/articles/inline/%s" % re.sub(r"\.(png|webp|jpeg)$", ".jpg", rel)
            if resize_from_source(rel, out, maxw=1000):
                im["src"] = R + out
            im["loading"] = "lazy"
        if not im.get("alt"):
            im["alt"] = ""
    # bungkus tabel
    for tb in body.find_all("table"):
        w = soup.new_tag("div", attrs={"class": "tbl-wrap"}); tb.wrap(w)
    out = "".join(str(c) for c in body.contents)
    out = re.sub(r"Dengan investasi Rp\s?[\d\.]+,\s*", "Dengan satu pemeriksaan singkat, ", out)
    if "calcium" in a["slug"]:
        promo = ('<aside class="callout" style="background:var(--purple-soft);border-color:#E6D5EB"><i class="ph-fill ph-tag" aria-hidden="true" style="color:var(--purple)"></i>'
                 '<div class="cb"><p class="title-2">Promo Cek Calcium Score Rp475.000</p><p class="body-6 muted">Harga normal Rp3.500.000. Termasuk konsultasi dokter umum, hasil dijelaskan dokter, dan gratis biaya administrasi. '
                 'Berlaku hingga 31 Desember 2026 di BraveHeart Center, Brawijaya Hospital Saharjo, khusus pembayaran pribadi, dan tidak untuk pasien yang sudah pasang ring atau bypass.</p>'
                 '<a class="btn btn-primary" href="%s" target="_blank" rel="noopener"><i class="ph ph-whatsapp-logo" aria-hidden="true"></i><span>Jadwalkan sekarang</span></a></div></aside>' % CALCIUM_LINK)
        out = promo + out
    return out, toc

def art_card(a, R, cls="art reveal-item"):
    text = (a["title"] + " " + a.get("desc", "")).lower()
    return '''<a class="%s" href="%s" data-cat="%s" data-text="%s">
  <div class="art-img">%s</div>
  <p class="caption-3 art-cat">%s</p>
  <h3 class="title-3">%s</h3>
  <p class="caption-5 art-meta"><span>%s</span><span aria-hidden="true">·</span><span>%d menit baca</span></p>
</a>''' % (cls, R + "artikel/%s/" % a["new_slug"], a["cluster"], E(text), img(R + a["img_local"], "", a["img_remote"], w=768, h=432),
           E(C.CLUSTER_NAME[a["cluster"]]), E(a["title"]), tgl(a["date"]), a["read"])

def faq_html(items):
    return "\n".join('''<details class="faq-item">
  <summary><span class="title-3">%s</span><i class="ph ph-plus" aria-hidden="true"></i></summary>
  <div class="faq-a"><p class="body-3 muted">%s</p></div>
</details>''' % (E(q), E(x)) for q, x in items)

def related_doctors(group, n=3, prefer=None):
    lst = [d for d in DOCS if d["group"] == group]
    if prefer:
        lst.sort(key=lambda d: 0 if d["slug"] in prefer else 1)
    return lst[:n]

CLUSTER_DOCS = {
 "koroner": ["todung-silalahi", "vienna-rossimarina", "m-harris"], "bedah": ["budi-rahmat", "ankri-hakam", "ismail-dilawar"],
 "irama": ["todung-silalahi", "kurniawan-prakoso", "laurent-yuwono"], "risiko": ["arindya-rezeki", "lira-firiana", "marulam-panggabean"],
 "periksa": ["lies-dina-liastuti", "lira-firiana", "arindya-rezeki"], "anak": ["winda-azwani", "anisa-rahmadhany", "sarah-nursyirwan"],
 "olahraga": ["lira-firiana", "kurniawan-prakoso", "arindya-rezeki"], "darurat": ["vienna-rossimarina", "anas-alatas", "todung-silalahi"],
 "vaskular": ["william-makdinata", "ankri-hakam", "markz-sinurat"], "berita": ["todung-silalahi", "budi-rahmat", "lira-firiana"],
}

def mini_doc(d, R):
    return '''<a class="byline" href="%s" style="text-decoration:none">
  <span class="av">%s</span>
  <span class="bt"><span class="title-4">%s</span><span class="caption-5 muted">%s</span></span>
</a>''' % (R + "dokter/%s/" % d["slug"], img(R + d["thumb"], "", d["remote"], w=56, h=56), E(d["name"]), E(d["title"]))

def build_article(a):
    path = "artikel/%s/index.html" % a["new_slug"]
    R = "../../"
    body, toc = process_body(a, R)
    m = a["meta"]
    cl = a["cluster"]
    cl_row = next(c for c in C.CLUSTERS if c[0] == cl)
    svc = C.SERVICES.get(cl_row[3]) if cl_row[3] else None
    keys = "".join('<li><i class="ph-fill ph-check-circle" aria-hidden="true"></i><span>%s</span></li>' % E(k) for k in m.get("k", []))
    keybox = '<section class="keybox" aria-label="Poin penting"><p class="title-3">Poin penting</p><ul>%s</ul></section>' % keys if keys else ""
    faq = m.get("q", [])
    faq_sec = '<section class="post-faq" aria-labelledby="faq-art"><h2 class="heading-5" id="faq-art">Pertanyaan seputar %s</h2>%s</section>' % (E(C.CLUSTER_NAME[cl].lower()), faq_html(faq)) if faq else ""
    if faq:
        toc.append(("faq-art", "Pertanyaan yang sering diajukan"))
    toc_html = "".join('<a href="#%s">%s</a>' % (i, E(t)) for i, t in toc)
    rel = [x for x in ARTS if x["cluster"] == cl and x is not a][:3]
    if len(rel) < 3:
        rel += [x for x in ARTS if x is not a and x not in rel][: 3 - len(rel)]
    docs = [DOC_BY[s] for s in CLUSTER_DOCS.get(cl, []) if s in DOC_BY]
    watext = "Halo BraveHeart Care, saya membaca artikel \"%s\" dan ingin berkonsultasi dengan dokter jantung." % a["title"]
    share_url = BASE + "artikel/%s/" % a["new_slug"]
    credit = '<p class="caption-5 post-cap">%s</p>' % E(a["img_credit"]) if a["img_credit"] else ""
    updated = '<span><i class="ph ph-arrows-clockwise" aria-hidden="true"></i>Diperbarui %s</span>' % tgl(a["modified"]) if a.get("modified") and a["modified"] != a["date"] else ""
    main = f'''<main id="main">
<section class="page-head" style="padding-bottom:var(--s300)">
  <div class="wrap">
    {crumbs_html(R, [("Beranda", ""), ("Artikel", "artikel/"), (C.CLUSTER_NAME[cl], "artikel/?kategori=" + cl), (a["title"], None)])}
    <h1 class="page-title">{E(a["title"])}</h1>
    <div class="updated caption-1"><span><i class="ph ph-pen-nib" aria-hidden="true"></i>{E(a["author_txt"])}</span><span><i class="ph ph-calendar-blank" aria-hidden="true"></i>Diterbitkan {tgl(a["date"])}</span>{updated}<span><i class="ph ph-clock" aria-hidden="true"></i>{a["read"]} menit baca</span></div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap post">
    <nav class="toc" aria-label="Daftar isi"><p class="caption-3 eyebrow">Daftar isi</p>{toc_html}</nav>
    <article class="post-main">
      <div class="post-hero">{img(R + a["img_local"], a.get("image_alt") or a["title"], a["img_remote"], w=1200, h=675, lazy=False)}</div>
      {credit}
      {keybox}
      <div class="prose">{body}</div>
      <aside class="callout"><i class="ph-fill ph-first-aid-kit" aria-hidden="true"></i><div class="cb"><p class="title-2">Kapan harus ke dokter jantung?</p><p class="body-6 muted">Periksakan diri bila keluhan tidak membaik, berulang, atau mengganggu aktivitas. Bila nyeri dada hebat, sesak mendadak, atau pingsan, segera ke IGD terdekat atau hubungi Call Center 24/7 150160.</p>{btn("Konsultasi via WhatsApp", watext=watext, cls="btn btn-primary")}</div></aside>
      {faq_sec}
      <section class="dp-block" aria-labelledby="doc-art"><h2 id="doc-art">Dokter terkait</h2><div style="display:flex;flex-direction:column;gap:var(--s100)">{"".join(mini_doc(d, R) for d in docs)}</div></section>
      <div class="share"><a href="https://api.whatsapp.com/send?text={E(a["title"])}%20{E(share_url)}" target="_blank" rel="noopener"><i class="ph ph-whatsapp-logo" aria-hidden="true"></i>Bagikan</a><button type="button" id="copy-link"><i class="ph ph-link" aria-hidden="true"></i><span>Salin tautan</span></button></div>
      <p class="caption-5 muted">Artikel ini bersifat edukasi dan tidak menggantikan konsultasi langsung dengan dokter.</p>
    </article>
    <aside class="post-side">
      <div class="side-card accent"><p class="title-1">Butuh penjelasan dokter?</p><p class="body-6 muted">Tim BraveHeart Care membantu memilih dokter dan jadwal, 24 jam setiap hari.</p>{btn("Buat janji temu", lc="bravehear-homepage", cls="btn btn-white")}</div>
      {('<div class="side-card"><p class="caption-3 eyebrow">Layanan terkait</p><a class="title-2" style="text-decoration:none" href="%slayanan/%s/">%s</a><p class="body-6 muted">%s</p></div>' % (R, cl_row[3], E(svc["title"]), E(svc["short"]))) if svc else ""}
      <div class="side-card"><p class="caption-3 eyebrow">Topik {E(C.CLUSTER_NAME[cl].lower())}</p><div class="side-links">{"".join('<a href="%sartikel/%s/"><i class="ph ph-article" aria-hidden="true"></i><span>%s</span></a>' % (R, x["new_slug"], E(x["title"])) for x in [y for y in ARTS if y["cluster"] == cl and y is not a][:5])}</div></div>
    </aside>
  </div>
</section>
<section class="section section-cream" aria-labelledby="rel-h">
  <div class="wrap">
    <div class="sec-head-row"><div class="sec-head"><h2 class="sec-title" id="rel-h">Artikel terkait</h2></div><a class="link-arrow body-2" href="{R}artikel/">Semua artikel<i class="ph ph-arrow-right" aria-hidden="true"></i></a></div>
    <div class="rel-grid">{"".join(art_card(x, R, "art") for x in rel)}</div>
  </div>
</section>
</main>'''
    img_abs = BASE + a["img_local"]
    schema = [{"@type": "MedicalWebPage" if a["kind"] == "artikel" else "NewsArticle", "headline": a["title"], "description": a.get("desc") or (m.get("k") or [""])[0],
               "datePublished": a["date"], "dateModified": a.get("modified") or a["date"], "image": img_abs, "inLanguage": "id",
               "author": ({"@type": "Person", "name": a["author_txt"]} if a.get("author") else {"@type": "Organization", "name": "Tim Medis BraveHeart"}),
               "publisher": {"@type": "MedicalOrganization", "name": "BraveHeart Cardiovascular Center, Brawijaya Hospital", "url": BASE},
               "mainEntityOfPage": BASE + "artikel/%s/" % a["new_slug"], "about": C.CLUSTER_NAME[cl]}]
    if faq:
        schema.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in faq]})
    desc = a.get("desc") or " ".join(m.get("k", []))[:155]
    write(path, page(path, "%s | BraveHeart" % a["title"], desc[:160], main, schema=schema, og_image=a["img_local"], current="artikel/",
                     crumbs=[("Beranda", ""), ("Artikel", "artikel/"), (a["title"], "artikel/%s/" % a["new_slug"])]))

def build_article_hub():
    path = "artikel/index.html"; R = "../"
    feat = ARTS[0]
    pills = '<button class="pill" type="button" data-cat="all" aria-pressed="true">Semua</button>' + "".join(
        '<button class="pill" type="button" data-cat="%s" aria-pressed="false">%s</button>' % (c[0], E(c[1])) for c in C.CLUSTERS if any(a["cluster"] == c[0] for a in ARTS))
    tiles = "".join('''<a class="sg-item" href="?kategori=%s" style="border:1px solid var(--line);border-radius:12px;background:#fff" onclick="var b=document.querySelector('button[data-cat=&quot;%s&quot;]');if(b){b.click();document.getElementById('art-tools').scrollIntoView({behavior:'smooth'});return false}">
  <span class="si"><i class="ph %s" aria-hidden="true"></i></span><span class="st"><span class="title-3">%s</span><span class="caption-5 muted">%d artikel</span></span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>''' % (
        c[0], c[0], c[2], E(c[1]), sum(1 for a in ARTS if a["cluster"] == c[0])) for c in C.CLUSTERS if any(a["cluster"] == c[0] for a in ARTS))
    main = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    {crumbs_html(R, [("Beranda", ""), ("Artikel", None)])}
    <h1 class="page-title">Artikel kesehatan jantung</h1>
    <p class="body-3 muted" style="max-width:680px">Penjelasan dari tim medis BraveHeart tentang penyakit jantung dan pembuluh darah, pemeriksaan, serta tindakan, ditulis agar mudah dipahami pasien dan keluarga.</p>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <a class="art-feature" href="{R}artikel/{feat["new_slug"]}/">
      <div class="art-img">{img(R + feat["img_local"], "", feat["img_remote"], w=1200, h=750, lazy=False)}</div>
      <div class="af-body"><p class="caption-3 eyebrow">Terbaru · {E(C.CLUSTER_NAME[feat["cluster"]])}</p><h2 class="heading-4">{E(feat["title"])}</h2><p class="body-3 muted">{E((feat["meta"].get("k") or [feat.get("desc", "")])[0])}</p><span class="link-arrow body-2">Baca artikel<i class="ph ph-arrow-right" aria-hidden="true"></i></span></div>
    </a>
    <div class="sec-head" style="margin-bottom:var(--s300)"><h2 class="heading-5">Jelajahi berdasarkan topik</h2></div>
    <div class="cluster-grid" style="margin-bottom:var(--s600)">{tiles}</div>
    <div class="hub-tools" id="art-tools">
      <label class="search"><i class="ph ph-magnifying-glass" aria-hidden="true"></i><input id="art-q" type="search" placeholder="Cari artikel, misalnya hipertensi atau pasang ring" aria-label="Cari artikel"></label>
      <div class="filter-row" role="group" aria-label="Filter topik">{pills}</div>
      <p class="body-6 muted" id="art-count" aria-live="polite">Menampilkan {len(ARTS)} artikel</p>
    </div>
    <div class="art-grid" id="art-list">
{"".join(art_card(a, R, "art") for a in ARTS)}
      <div class="empty" id="art-empty"><span class="ic"><i class="ph ph-magnifying-glass" aria-hidden="true"></i></span><h3 class="title-1">Artikel belum ditemukan</h3><p class="body-6 muted">Coba kata kunci lain, atau tanyakan langsung kepada tim kami.</p><button class="text-link body-5" type="button" id="art-reset" style="border:0;background:none;cursor:pointer">Tampilkan semua artikel</button></div>
    </div>
  </div>
</section>
</main>'''
    schema = {"@type": "CollectionPage", "name": "Artikel kesehatan jantung BraveHeart", "url": BASE + "artikel/",
              "hasPart": [{"@type": "Article", "headline": a["title"], "url": BASE + "artikel/%s/" % a["new_slug"]} for a in ARTS[:30]]}
    write(path, page(path, "Artikel Kesehatan Jantung | BraveHeart Cardiovascular Center", "Kumpulan artikel kesehatan jantung dari tim medis BraveHeart: penyakit jantung koroner, pasang ring, bypass, aritmia, hipertensi, jantung anak, dan pemeriksaan jantung.", main, schema=schema, current="artikel/",
                     crumbs=[("Beranda", ""), ("Artikel", "artikel/")]))

# ================================================================== DOCTOR PAGES
def build_doctor_dir():
    path = "dokter/index.html"; R = "../"
    locs = [("all", "Semua lokasi")] + list(C.LOC_NAME.items())
    grps = [("all", "Semua bidang")] + list(C.GROUP_NAME.items())
    lb = "".join('<button class="pill" type="button" data-filter-loc="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "all" else "false", E(v)) for k, v in locs)
    gb = "".join('<button class="pill" type="button" data-filter-group="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "all" else "false", E(v)) for k, v in grps)
    main = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    {crumbs_html(R, [("Beranda", ""), ("Dokter", None)])}
    <h1 class="page-title">Temukan dokter jantung BraveHeart</h1>
    <p class="body-3 muted" style="max-width:680px">Spesialis dan subspesialis dari dua rumah sakit pendidikan dan penelitian nasional, praktik di lima lokasi Brawijaya Hospital. Buka profil untuk melihat keahlian dan jadwal praktik.</p>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="filters" role="group" aria-label="Filter dokter">
      <div class="filter-row"><span class="caption-3 muted lab">Lokasi</span>{lb}</div>
      <div class="filter-row"><span class="caption-3 muted lab">Bidang</span>{gb}</div>
    </div>
    <p class="body-6 muted doc-meta" id="doc-count" aria-live="polite">Menampilkan {len(DOCS)} dokter</p>
    <div class="doc-grid" id="doc-grid">
{"".join(doc_card(d, R) for d in DOCS)}
      <div class="empty" id="doc-empty">
        <span class="ic"><i class="ph ph-stethoscope" aria-hidden="true"></i></span>
        <h3 class="title-1">Jadwal dokter di lokasi ini kami bantu carikan</h3>
        <p class="body-6 muted">Belum ada dokter yang cocok dengan filter ini di daftar kami. Tim BraveHeart Care dapat menginformasikan dokter jantung yang praktik dan jadwal terdekatnya.</p>
        <a class="btn btn-primary" href="{E(DEFAULT_WA)}" id="empty-cta" target="_blank" rel="noopener"><i class="ph ph-whatsapp-logo" aria-hidden="true"></i><span>Tanyakan jadwal dokter</span></a>
        <button class="text-link body-5" type="button" id="reset-filter" style="border:0;background:none;cursor:pointer">Tampilkan semua dokter</button>
      </div>
    </div>
    <p class="caption-2 muted" style="margin-top:var(--s300)">Jadwal praktik dapat berubah. Tim kami akan mengonfirmasi jadwal terbaru saat Anda membuat janji.</p>
  </div>
</section>
</main>'''
    schema = {"@type": "ItemList", "name": "Dokter BraveHeart", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": BASE + "dokter/%s/" % d["slug"], "name": d["name"]} for i, d in enumerate(DOCS)]}
    write(path, page(path, "Dokter Jantung BraveHeart | Brawijaya Hospital", "Daftar dokter spesialis dan subspesialis jantung BraveHeart di Brawijaya Hospital Saharjo, Antasari, Taman Mini, Depok, dan Tangerang, lengkap dengan keahlian dan jadwal praktik.", main, schema=schema, current="dokter/",
                     crumbs=[("Beranda", ""), ("Dokter", "dokter/")]))

DAY_ORDER = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

def build_doctor(d):
    path = "dokter/%s/index.html" % d["slug"]; R = "../../"
    chips = "".join('<span class="chip"><i class="ph ph-map-pin" aria-hidden="true"></i>Brawijaya Hospital %s</span>' % C.LOC_NAME[l] for l in d["locs"])
    sched = "".join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (E(day), E(t.replace(":", "."))) for day, t in sorted(d["jadwal"], key=lambda x: DAY_ORDER.index(x[0]) if x[0] in DAY_ORDER else 9))
    sched_block = ('<table class="sched"><tbody>%s</tbody></table>' % sched) if sched else '<p class="body-6 muted">Jadwal praktik dapat ditanyakan melalui WhatsApp.</p>'
    prof = "".join("<p>%s</p>" % E(p) for p in d["profil"])
    if d["profil_list"]:
        prof += "<ul>%s</ul>" % "".join("<li>%s</li>" % E(x) for x in d["profil_list"])
    kea = "".join('<span class="tag">%s</span>' % E(k.rstrip(",")) for k in d["keahlian"])
    edu = "".join('<li><span class="yr">%s</span><span class="body-6">%s</span></li>' % (E(y), E(t)) for y, t in d["edu"])
    res = "".join('<li><span class="yr">%s</span><span class="body-6">%s</span></li>' % (E(y), E(t)) for y, t in d["res"])
    others = [x for x in DOCS if x["group"] == d["group"] and x is not d][:4]
    svc_for = {"kardiologi": "clinical-cardiology-services", "bedah": "adult-cardiac-surgery", "anak": "pediatric-cardiology"}[d["group"]]
    arts = [a for a in ARTS if a["cluster"] in ({"kardiologi": ["koroner", "irama", "risiko"], "bedah": ["bedah", "vaskular"], "anak": ["anak"]}[d["group"]])][:3]
    main = f'''<main id="main">
<section class="page-head" style="padding-bottom:var(--s300)">
  <div class="wrap">{crumbs_html(R, [("Beranda", ""), ("Dokter", "dokter/"), (d["short"], None)])}</div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap dp">
    <aside class="dp-side">
      <div class="dp-photo">{img(R + d["large"], "Foto " + d["short"], d["remote"], w=600, h=750, lazy=False)}</div>
      <div class="dp-side-body">
        <p class="caption-3 eyebrow">{E(C.GROUP_NAME[d["group"]])}</p>
        <h1 class="heading-6">{E(d["name"])}</h1>
        <p class="body-6 muted">{E(d["title"])}</p>
        <div class="chips">{chips}</div>
        {btn("Buat janji via WhatsApp", lc=d["lc"], watext=doc_wa(d), cls="btn btn-primary")}
      </div>
    </aside>
    <div class="dp-main">
      <section class="dp-block" aria-labelledby="jadwal-h"><h2 id="jadwal-h">Jadwal praktik</h2>{sched_block}<p class="caption-5 muted">Jadwal dapat berubah. Tim kami mengonfirmasi jadwal terbaru saat Anda membuat janji.</p></section>
      {('<section class="dp-block" aria-labelledby="kea-h"><h2 id="kea-h">Keahlian</h2><div class="tags">%s</div></section>' % kea) if kea else ""}
      {('<section class="dp-block" aria-labelledby="prof-h"><h2 id="prof-h">Profil</h2><div class="prose">%s</div></section>' % prof) if prof else ""}
      {('<section class="dp-block" aria-labelledby="edu-h"><h2 id="edu-h">Riwayat pendidikan</h2><ul class="edu">%s</ul></section>' % edu) if edu else ""}
      {('<section class="dp-block" aria-labelledby="res-h"><h2 id="res-h">Riset, publikasi, dan pelatihan</h2><ul class="edu">%s</ul></section>' % res) if res else ""}
      <section class="dp-block" aria-labelledby="lay-h"><h2 id="lay-h">Layanan terkait</h2><a class="sg-item" href="{R}layanan/{svc_for}/" style="border:1px solid var(--line);border-radius:12px"><span class="si"><i class="ph {C.SERVICES[svc_for]["icon"]}" aria-hidden="true"></i></span><span class="st"><span class="title-3">{E(C.SERVICES[svc_for]["title"])}</span><span class="caption-5 muted">{E(C.SERVICES[svc_for]["short"])}</span></span><i class="ph ph-arrow-right" aria-hidden="true"></i></a></section>
    </div>
  </div>
</section>
<section class="section section-cream" aria-labelledby="oth-h">
  <div class="wrap">
    <div class="sec-head-row"><div class="sec-head"><h2 class="sec-title" id="oth-h">Dokter lain di bidang ini</h2></div><a class="link-arrow body-2" href="{R}dokter/?bidang={d["group"]}">Semua dokter<i class="ph ph-arrow-right" aria-hidden="true"></i></a></div>
    <div class="doc-grid">{"".join(doc_card(x, R) for x in others)}</div>
  </div>
</section>
{('<section class="section" aria-labelledby="art-d"><div class="wrap"><div class="sec-head"><h2 class="sec-title" id="art-d">Baca artikel</h2></div><div class="art-grid">%s</div></div></section>' % "".join(art_card(a, R, "art") for a in arts)) if arts else ""}
</main>'''
    schema = {"@type": "Physician", "name": d["name"], "url": BASE + "dokter/%s/" % d["slug"], "image": BASE + d["large"], "medicalSpecialty": "Cardiovascular",
              "description": d["title"], "worksFor": {"@type": "MedicalOrganization", "name": "BraveHeart Cardiovascular Center, Brawijaya Hospital"},
              "availableService": [{"@type": "MedicalProcedure", "name": k} for k in d["keahlian"][:8]]}
    desc = "%s, %s di BraveHeart Brawijaya Hospital %s. Lihat keahlian, pendidikan, dan jadwal praktik, lalu buat janji via WhatsApp." % (d["short"], d["title"], ", ".join(C.LOC_NAME[l] for l in d["locs"]))
    write(path, page(path, "%s | Dokter BraveHeart" % d["short"], desc[:160], main, schema=schema, og_image=d["large"], current="dokter/",
                     crumbs=[("Beranda", ""), ("Dokter", "dokter/"), (d["short"], "dokter/%s/" % d["slug"])]))

# ================================================================== SERVICE PAGES
def sg_html(R, big=False):
    out = []
    for icon, title, desc, slugs in C.SERVICE_GROUPS:
        items = "".join('<a class="sg-item" href="%slayanan/%s/"><span class="si"><i class="ph %s" aria-hidden="true"></i></span><span class="st"><span class="title-3">%s</span><span class="caption-4">%s</span>%s</span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>' % (
            R, s, C.SERVICES[s]["icon"], E(C.SERVICES[s]["title"]), E(C.SERVICES[s]["en"]), ('<span class="caption-5 muted">%s</span>' % E(C.SERVICES[s]["short"])) if big else "") for s in slugs)
        out.append('<div class="sg"><div class="sg-head"><span class="ic"><i class="ph %s" aria-hidden="true"></i></span><h3 class="heading-6">%s</h3><p class="body-6 muted">%s</p></div><div class="sg-list">%s</div></div>' % (icon, E(title), E(desc), items))
    return "\n".join(out)

def build_services():
    path = "layanan/index.html"; R = "../"
    main = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    {crumbs_html(R, [("Beranda", ""), ("Layanan", None)])}
    <h1 class="page-title">Layanan kardiovaskular BraveHeart</h1>
    <p class="body-3 muted" style="max-width:680px">Dari pemeriksaan, tindakan kateter, hingga bedah jantung, seluruh layanan ditangani dalam satu tim sehingga Anda tidak perlu berpindah rumah sakit.</p>
  </div>
</section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="sg-grid">{sg_html(R, big=True)}</div></div></section>
</main>'''
    write(path, page(path, "Layanan Jantung dan Pembuluh Darah | BraveHeart", "Layanan kardiovaskular BraveHeart: kardiologi klinis, pencitraan jantung, pasang ring High Quality PCI, ablasi aritmia, TAVI, bedah jantung MICS, jantung anak, dan rehabilitasi jantung.", main, current="layanan/",
                     crumbs=[("Beranda", ""), ("Layanan", "layanan/")]))
    for slug, s in C.SERVICES.items():
        path = "layanan/%s/index.html" % slug; R = "../../"
        docs = [d for d in DOCS if d["group"] == s["doctors"]][:4]
        arts = [a for a in ARTS if a["cluster"] == s["cluster"]][:3]
        conds = "".join('<span class="tag">%s</span>' % E(x) for x in s["conditions"])
        procs = "".join('<li>%s</li>' % E(x) for x in s["procedures"])
        landing = ('<a class="btn btn-outline" href="%s" target="_blank" rel="noopener"><i class="ph ph-arrow-up-right" aria-hidden="true"></i><span>Pelajari High Quality PCI</span></a>' % s["landing"]) if s.get("landing") else ""
        watext = "Halo BraveHeart Care, saya ingin bertanya tentang layanan %s. Mohon informasinya." % s["title"]
        main = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    {crumbs_html(R, [("Beranda", ""), ("Layanan", "layanan/"), (s["title"], None)])}
    <p class="caption-3 eyebrow">{E(s["en"])}</p>
    <h1 class="page-title">{E(s["title"][:1].upper() + s["title"][1:])}</h1>
    <p class="body-3 muted" style="max-width:720px">{E(s["intro"])}</p>
    <div class="hero-actions">{btn("Konsultasi via WhatsApp", watext=watext, cls="btn btn-primary btn-lg")}{landing}</div>
  </div>
</section>
<section class="section" style="padding-top:var(--s300)">
  <div class="wrap" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:var(--s200)">
    <section class="dp-block"><h2>Kondisi yang ditangani</h2><div class="tags">{conds}</div></section>
    <section class="dp-block"><h2>Pemeriksaan dan tindakan</h2><div class="prose"><ul>{procs}</ul></div></section>
  </div>
</section>
<section class="section section-cream">
  <div class="wrap">
    <div class="sec-head-row"><div class="sec-head"><p class="caption-3 eyebrow">Tim dokter</p><h2 class="sec-title">Dokter untuk layanan ini</h2></div><a class="link-arrow body-2" href="{R}dokter/?bidang={s["doctors"]}">Semua dokter<i class="ph ph-arrow-right" aria-hidden="true"></i></a></div>
    <div class="doc-grid">{"".join(doc_card(d, R) for d in docs)}</div>
  </div>
</section>
<section class="section section-soft"><div class="wrap faq-grid"><div class="faq-side"><p class="caption-3 eyebrow">Pertanyaan umum</p><h2 class="sec-title">Yang sering ditanyakan</h2>{btn("Tanya via WhatsApp", watext=watext, cls="btn btn-primary")}</div><div class="faq-list">{faq_html(s["faq"])}</div></div></section>
{('<section class="section"><div class="wrap"><div class="sec-head-row"><div class="sec-head"><h2 class="sec-title">Baca juga</h2></div><a class="link-arrow body-2" href="%sartikel/?kategori=%s">Topik terkait<i class="ph ph-arrow-right" aria-hidden="true"></i></a></div><div class="art-grid">%s</div></div></section>' % (R, s["cluster"], "".join(art_card(a, R, "art") for a in arts))) if arts else ""}
</main>'''
        schema = [{"@type": "MedicalWebPage", "name": s["title"], "url": BASE + "layanan/%s/" % slug, "about": {"@type": "MedicalSpecialty", "name": "Cardiovascular"}, "description": s["short"]},
                  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in s["faq"]]}]
        write(path, page(path, "%s (%s) | BraveHeart" % (s["title"][:1].upper() + s["title"][1:], s["en"]), s["short"], main, schema=schema, current="layanan/",
                         crumbs=[("Beranda", ""), ("Layanan", "layanan/"), (s["title"], "layanan/%s/" % slug)]))

# ================================================================== HOME
PACKAGES = [
 ("USG Screening Vascular", "Rp650.000", "braveheart-usgvascular", "pkg-usg-vascular", "Skrining"),
 ("Screening Jantung Bayi dan Anak", "Rp1.800.000", "braveheart-screening", "pkg-jantung-anak", "Skrining anak"),
 ("Pre Participation Screening", "Rp1.899.000", "braveheart-prescreening", "pkg-pre-participation", "Olahraga"),
 ("Medical Check Up Healthy Heart (Platinum dan Diamond)", "Rp4.500.000 sampai Rp6.500.000", "braveheart-mcu-healthyheart", "pkg-healthy-heart", "Medical check up"),
 ("Medical Check Up Heart dan Vascular (Silver dan Gold)", "Rp8.500.000 sampai Rp13.500.000", "braveheart-mcu-vascular", "pkg-heart-vascular", "Medical check up"),
 ("Ablasi Atrial Fibrilasi PFA dan 3D Mapping", "Rp299.000.000", "braveheart-af", "pkg-ablasi-af", "Paket tindakan"),
]

CALCIUM_LINK = "https://app.linktochat.id/lp/braveheart-calcium-score"

def packages_html():
    feat = '''<article class="pkg feat reveal-item" id="calcium-score">
  <a class="pkg-img" href="%s" target="_blank" rel="noopener" aria-label="Jadwalkan Cek Calcium Score via WhatsApp" style="display:block">%s</a>
  <div class="pkg-body">
    <span class="pkg-badge">Promo hingga 31 Desember 2026</span>
    <h3 class="heading-5">Cek Calcium Score: ketahui kondisi jantung sebelum gejala muncul</h3>
    <p class="body-6 muted">Serangan jantung bisa terjadi tanpa gejala. Pemeriksaan Calcium Score mengukur penumpukan kalsium di pembuluh koroner, sehingga risiko penyakit jantung koroner dapat dikenali lebih awal.</p>
    <p><span class="heading-4">Rp475.000</span> <span class="body-5 pkg-old">Rp3.500.000</span></p>
    <ul class="pkg-terms">
      <li><i class="ph-fill ph-check-circle" aria-hidden="true"></i>Pemeriksaan Calcium Score tanpa suntik cairan kontras</li>
      <li><i class="ph-fill ph-check-circle" aria-hidden="true"></i>Hasil langsung dibaca dan dijelaskan dokter</li>
      <li><i class="ph-fill ph-check-circle" aria-hidden="true"></i>Termasuk konsultasi dokter umum</li>
      <li><i class="ph-fill ph-check-circle" aria-hidden="true"></i>Gratis biaya administrasi</li>
    </ul>
    <p class="caption-2 muted"><i class="ph ph-map-pin" aria-hidden="true"></i> BraveHeart Center, Brawijaya Hospital Saharjo</p>
    <div class="pkg-sk caption-5 muted"><p class="caption-3">Syarat dan ketentuan</p><ul><li>Promo berlaku hingga 31 Desember 2026.</li><li>Tidak berlaku bagi pasien yang sudah menjalani pasang ring (PCI) atau bypass (CABG).</li><li>Khusus pembayaran pribadi.</li></ul></div>
    <a class="btn btn-primary" href="%s" target="_blank" rel="noopener"><i class="ph ph-whatsapp-logo" aria-hidden="true"></i><span>Jadwalkan sekarang</span></a>
  </div>
</article>''' % (CALCIUM_LINK, img("images/packages/pkg-calcium-score.jpg", "Promo Cek Calcium Score BraveHeart Rp475.000, termasuk konsultasi dokter umum", None, w=1080, h=1080, lazy=False), CALCIUM_LINK)
    out = [feat]
    for name, price, slug, key, tag in PACKAGES:
        out.append('''<article class="pkg reveal-item">
  <div class="pkg-img">%s</div>
  <div class="pkg-body">
    <p class="caption-3 pkg-tag">%s</p>
    <h3 class="title-3">%s</h3>
    <p class="heading-6 pkg-price">%s</p>
    %s
  </div>
</article>''' % (img("images/packages/%s.jpg" % key, "Paket " + name, None, w=768, h=432), E(tag), E(name), price,
                 btn("Pesan paket", lc=slug, watext="Halo BraveHeart Care, saya ingin memesan paket %s (%s). Mohon informasinya." % (name, price), cls="btn btn-outline btn-sm", label="Pesan paket " + name)))
    return "\n".join(out)

LOC_ICON = [("Kereta|KCIC", "ph-train"), ("MRT|LRT|Stasiun", "ph-train-simple"), ("Bandara", "ph-airplane-tilt"), ("Tol", "ph-road-horizon"), ("bisnis|kawasan|kota", "ph-buildings"), ("jalur|Akses", "ph-car")]
def loc_icon(label):
    for pat, ic in LOC_ICON:
        if re.search(pat, label, re.I):
            return ic
    return "ph-clock"

BRAVEHEART_MAP = "https://maps.app.goo.gl/PvQ7xBczAFbV7UMq7"
BRAVEHEART_EMBED = "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d1983.1!2d106.8479318!3d-6.2244894!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e69f364bb352a01%3A0xc7024a70f68f0376!2sBraveHeart%20Cardiovascular%20Center!5e0!3m2!1sid!2sid!4v1764720000000!5m2!1sid!2sid"

LOCATIONS = [
 ("saharjo", "Saharjo", "Jakarta Selatan", "BraveHeart di Brawijaya Hospital Saharjo",
  "Terletak di pusat Jakarta, fasilitas kami hanya berjarak 15 menit dari Stasiun Kereta Cepat KCIC dan Bandara Halim Perdanakusuma, menyediakan akses yang mudah bagi pasien dari Jakarta maupun wilayah lain di seluruh Indonesia.",
  [("15 menit", "dari Stasiun Kereta Cepat KCIC dan Stasiun MRT"), ("15 menit", "dari Bandara Internasional Halim Perdanakusuma"), ("15 menit", "dari Pintu Tol Cawang")],
  "BraveHeart Cardiovascular Center, Brawijaya Hospital Saharjo Lantai 8. Jl. Dr. Saharjo No. 199, Tebet Barat, Kec. Tebet, Jakarta Selatan 12810", BRAVEHEART_MAP, BRAVEHEART_EMBED),
 ("antasari", "Antasari", "Jakarta Selatan", "BraveHeart di Brawijaya Hospital Antasari",
  "Berlokasi strategis di kawasan Cipete, fasilitas kami mudah dijangkau masyarakat Jakarta Selatan yang mencari layanan kardiovaskular tanpa harus menempuh kemacetan panjang.",
  [("10 menit", "dari Stasiun MRT Cipete Raya"), ("15 menit", "dari kawasan bisnis Kemang"), ("15 menit", "dari Gerbang Tol Fatmawati")],
  "Jl. Taman Brawijaya No. 1, Kebayoran Baru, Jakarta Selatan", "https://maps.app.goo.gl/BysvtK6phouTSD1i9",
  "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3966.0476497129243!2d106.8049320108789!3d-6.257453693704912!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e69f178154d6131%3A0xe7b8b4d2224dd2ff!2sBrawijaya%20Hospital%20-%20Antasari!5e0!3m2!1sen!2sid!4v1781021243684!5m2!1sen!2sid"),
 ("taman-mini", "Taman Mini", "Jakarta Timur", "BraveHeart di Brawijaya Hospital Taman Mini",
  "Fasilitas kami di Jakarta Timur terletak tepat di gerbang wisata budaya Taman Mini, memudahkan pasien dari Bekasi maupun Jakarta Timur melalui integrasi transportasi modern.",
  [("5 menit", "dari Stasiun LRT Taman Mini"), ("15 menit", "dari Bandara Internasional Halim Perdanakusuma"), ("5 menit", "dari Pintu Tol Jagorawi")],
  "Jl. Taman Mini I, Pinang Ranti, Kec. Makasar, Jakarta Timur 13560", "https://maps.app.goo.gl/n35kyzAxBuP654g4A",
  "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3965.7965111980693!2d106.8802175!3d-6.2903581!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e69f31406db8a6f%3A0x36452fd0e564d58b!2sBrawijaya%20Hospital%20-%20Taman%20Mini!5e0!3m2!1sen!2sid!4v1781021278923!5m2!1sen!2sid"),
 ("depok", "Depok", "Bojongsari", "BraveHeart di Brawijaya Hospital Depok",
  "Hadir lebih dekat dengan warga Depok dan sekitarnya, fasilitas kami di Bojongsari menyediakan akses layanan jantung tanpa perlu masuk ke pusat kota Jakarta.",
  [("10 menit", "dari Gerbang Tol Pamulang (Tol JORR 2)"), ("20 menit", "dari pusat kota Depok (Margonda)"), ("Akses mudah", "di jalur utama Parung dan Ciputat")],
  "Jl. Raya Ciputat Parung, Bojongsari, Depok", "https://maps.app.goo.gl/sweAfCnfFRvEqovW7",
  "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3965.0067385318494!2d106.74046341088005!3d-6.393131193570673!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e69e8b771b6bbd7%3A0x811223612e5c10ef!2sBrawijaya%20Hospital%20-%20Depok!5e0!3m2!1sen!2sid!4v1781021314314!5m2!1sen!2sid"),
 ("tangerang", "Tangerang", "Banten", "BraveHeart di Brawijaya Hospital Tangerang",
  "Terletak di kawasan berkembang yang menghubungkan Pinang dan Kunciran, kami memastikan layanan jantung darurat maupun terencana dapat dijangkau dengan cepat oleh warga Tangerang dan Banten.",
  [("5 menit", "dari Gerbang Tol Kunciran dan Alam Sutera"), ("20 menit", "dari Bandara Internasional Soekarno Hatta"), ("10 menit", "dari kawasan bisnis Alam Sutera")],
  "Jl. KH. Mas Mansyur No. 2, Kunciran, Pinang, Tangerang", "https://maps.app.goo.gl/T6dy6F4WBjahq8sp7",
  "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3966.2779853337665!2d106.68092371087874!3d-6.227032793735041!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e69fa2d00298dcb%3A0xab0f66fdd045589c!2sBrawijaya%20Hospital%20-%20Tangerang!5e0!3m2!1sen!2sid!4v1781021332090!5m2!1sen!2sid"),
]

def location_tabs():
    tabs, panels = [], []
    for i, (k, n, area, title, desc, stats, addr, maps, embed) in enumerate(LOCATIONS):
        tabs.append('<button class="tab" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s" tabindex="%s">%s</button>' % (k, k, "true" if i == 0 else "false", "0" if i == 0 else "-1", n))
        st = "".join('<li><span class="li-ic"><i class="ph %s" aria-hidden="true"></i></span><span class="li-t"><span class="heading-6 loc-stat">%s</span><span class="body-6 muted">%s</span></span></li>' % (loc_icon(b), E(a), E(b)) for a, b in stats)
        docs_here = [d for d in DOCS if k in d["locs"]]
        doc_link = '<a class="link-arrow body-5" href="dokter/?lokasi=%s">Lihat %d dokter di %s<i class="ph ph-arrow-right" aria-hidden="true"></i></a>' % (k, len(docs_here), n) if docs_here else ""
        panels.append('''<div class="loc-panel" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s"%s>
  <div class="loc-info">
    <p class="caption-3 eyebrow">%s</p>
    <h3 class="heading-5">%s</h3>
    <p class="body-3 muted">%s</p>
    <ul class="loc-stats">%s</ul>
    <p class="body-6 loc-addr"><i class="ph ph-map-pin" aria-hidden="true"></i><span>%s</span></p>
    <div class="loc-actions"><a class="btn btn-outline" href="%s" target="_blank" rel="noopener"><i class="ph ph-navigation-arrow" aria-hidden="true"></i><span>Dapatkan petunjuk arah</span></a></div>
    %s
  </div>
  <div class="loc-map"><iframe title="Peta %s" data-src="%s" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div>''' % (k, k, "" if i == 0 else " hidden", E(area), E(title), E(desc), st, E(addr), maps, doc_link, E(title), embed))
    return "\n".join(tabs), "\n".join(panels)

PARTNERS = ["prudential", "allianz", "manulife", "sinarmas", "aia", "axa-mandiri", "sunlife", "bri-life", "astra", "mandiri-inhealth", "bni-life", "generali", "pln", "bank-indonesia"]
PARTNER_NAME = {"prudential": "Prudential", "allianz": "Allianz", "manulife": "Manulife", "sinarmas": "Sinar Mas", "aia": "AIA", "axa-mandiri": "AXA Mandiri", "sunlife": "Sun Life", "bri-life": "BRI Life", "astra": "Astra", "mandiri-inhealth": "Mandiri Inhealth", "bni-life": "BNI Life", "generali": "Generali", "pln": "PLN", "bank-indonesia": "Bank Indonesia"}
AWARDS = [
 ("award-cnbc-heartcare-2024.webp", "Outstanding Technology Driven Services for Hospital Heart Care", "CNBC Indonesia Awards 2024"),
 ("award-cnn-wellnest-2026.webp", "Special Recognition for Excellence in Cardiovascular Care", "CNN Indonesia Wellnest Curated Picks 2026"),
 ("award-most-trusted-2026.webp", "The Most Trusted Hospital Group in Indonesia", "Bloomberg Technoz Indonesia Top Companies Recognition 2026"),
 ("award-cnn-2026.webp", "Outstanding Leader in Healthcare Business Development", "CNN Indonesia Awards 2026"),
 ("award-indomedex-2026.webp", "Leadership in Service Excellence", "INDOMEDEX Awards 2026"),
]
HOME_FAQ = [
 ("Bagaimana cara membuat janji dengan dokter BraveHeart?", "Klik tombol WhatsApp di halaman ini atau pada profil dokter pilihan Anda. Tim BraveHeart Care akan membantu memilih dokter, lokasi, dan jadwal yang sesuai, lalu mengirim konfirmasi janji temu."),
 ("Saya mengalami nyeri dada hebat sekarang. Apa yang harus dilakukan?", "Jangan menunggu balasan chat. Segera hubungi Call Center 24/7 Brawijaya Hospital di 150160 atau datang ke IGD rumah sakit terdekat. Nyeri dada yang menjalar ke lengan, leher, atau rahang, disertai keringat dingin atau sesak, perlu penanganan darurat."),
 ("Kapan sebaiknya saya memeriksakan jantung?", "Periksakan jantung bila Anda mengalami nyeri dada saat beraktivitas, sesak napas, berdebar, atau mudah lelah. Pemeriksaan juga dianjurkan bila Anda memiliki faktor risiko seperti hipertensi, diabetes, kolesterol tinggi, merokok, atau riwayat penyakit jantung dalam keluarga, meski belum ada keluhan."),
 ("Apa bedanya pasang ring jantung dan bypass?", "Pasang ring (PCI) membuka pembuluh yang menyempit dari dalam melalui kateter, tanpa membuka dada. Bypass (CABG) membuat jalur aliran darah baru dengan pembedahan, kini juga dapat dilakukan dengan teknik minim sayatan (MICS). Pilihan tindakan ditentukan dokter berdasarkan jumlah, lokasi, dan tingkat keparahan sumbatan."),
 ("Bisakah saya meminta second opinion?", "Bisa. Kirim hasil pemeriksaan Anda, misalnya hasil kateterisasi (CAG), ekokardiografi, atau CT scan, melalui WhatsApp. Tim kami akan menjadwalkan konsultasi dengan dokter yang sesuai dengan kondisi Anda."),
 ("Berapa biaya tindakan dan apakah ditanggung asuransi?", "Biaya bergantung pada kondisi dan tindakan yang dibutuhkan. Tim Insurance Relation BraveHeart membantu menghitung estimasi biaya dan memeriksa manfaat asuransi atau jaminan perusahaan Anda sebelum Anda memutuskan."),
 ("Saya tinggal di luar Jakarta. Apa saja yang dibantu?", "Anda dapat berkonsultasi lebih dulu via WhatsApp dengan mengirim hasil pemeriksaan. Kami juga membantu penjemputan dari bandara atau stasiun serta mencarikan akomodasi di dekat rumah sakit. Syarat dan ketentuan berlaku."),
 ("Di mana saja layanan BraveHeart tersedia?", "Pusat BraveHeart Cardiovascular Center berada di Brawijaya Hospital Saharjo, Lantai 8. Konsultasi dengan dokter jantung juga tersedia di Brawijaya Hospital Antasari, Taman Mini, Depok, dan Tangerang."),
]

def build_home():
    tpl = open(os.path.join(ROOT, "tools", "home_tpl.html"), encoding="utf-8").read()
    tabs, panels = location_tabs()
    home_docs = [DOC_BY[s] for s in C.HOME_DOCTORS if s in DOC_BY]
    home_arts = [a for a in ARTS if a["kind"] == "artikel"][:6]
    MICS = ("images/mics-cabg.jpg", WP + "2025/06/MICS-CABG-illustration-e1749718807156-1024x663.jpg")
    REHAB = ("images/cardiac-rehab.jpg", WP + "2025/12/Cardiac-Rehab-hero.jpg")
    CATH = ("images/cathlab-saharjo.jpg", None)  # foto asli dari Drive Norman, tanpa fallback ke web lama
    rep = {
        "{{DEFAULT_WA}}": E(DEFAULT_WA),
        "{{WA_SECOND}}": E(wa("Halo BraveHeart Care, saya ingin meminta second opinion terkait rencana tindakan jantung. Saya akan mengirim hasil pemeriksaan saya.")),
        "{{WA_KELUHAN}}": E(wa("Halo BraveHeart Care, saya memiliki keluhan jantung dan ingin berkonsultasi dengan dokter. Mohon dibantu.")),
        "{{WA_BIAYA}}": E(wa("Halo BraveHeart Care, saya ingin menanyakan estimasi biaya tindakan dan penggunaan asuransi saya.")),
        "{{WA_LUARKOTA}}": E(wa("Halo BraveHeart Care, saya pasien dari luar kota dan ingin mengatur jadwal konsultasi serta perjalanan.")),
        "{{SERVICE_GROUPS}}": sg_html(""),
        "{{DOCTORS}}": "\n".join(doc_card(d, "") for d in home_docs),
        "{{DOC_COUNT}}": str(len(DOCS)),
        "{{ART_COUNT}}": str(len(ARTS)),
        "{{PACKAGES}}": packages_html(),
        "{{ARTICLES}}": "\n".join(art_card(a, "") for a in home_arts),
        "{{PARTNERS}}": "\n".join('<li>%s</li>' % img("images/partner-%s.webp" % p, PARTNER_NAME[p]) for p in PARTNERS),
        "{{AWARDS}}": "\n".join('<figure class="award reveal-item"><div class="award-img">%s</div><figcaption><span class="title-4">%s</span><span class="caption-5 muted">%s</span></figcaption></figure>' % (img("images/" + f, t + ", " + s, w=600, h=900), E(t), E(s)) for f, t, s in AWARDS),
        "{{LOC_TABS}}": tabs, "{{LOC_PANELS}}": panels,
        "{{FAQ}}": faq_html(HOME_FAQ),
        "{{IMG_CATHLAB}}": img(CATH[0], "Ruang Cathlab BraveHeart Brawijaya Hospital Saharjo dengan sistem angiografi GE Discovery", CATH[1], w=1600, h=1195),
        "{{IMG_REHAB}}": img(REHAB[0], "Pasien menjalani latihan rehabilitasi jantung didampingi terapis", REHAB[1], w=1200, h=630),
        "{{IMG_MICS}}": img(MICS[0], "Ilustrasi bedah jantung minim sayatan (MICS)", MICS[1], w=1024, h=663),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    assert "{{" not in tpl, re.findall(r"\{\{\w+\}\}", tpl)
    schema = [{"@type": "MedicalClinic", "name": "BraveHeart Cardiovascular Center, Brawijaya Hospital", "medicalSpecialty": "Cardiovascular", "url": BASE,
               "telephone": "+6287714425196", "parentOrganization": {"@type": "Hospital", "name": "Brawijaya Hospital", "url": "https://brawijayahospital.com/"},
               "hasMap": BRAVEHEART_MAP, "geo": {"@type": "GeoCoordinates", "latitude": -6.2244894, "longitude": 106.8479318},
               "address": {"@type": "PostalAddress", "streetAddress": "Jl. Dr. Saharjo No. 199, Lantai 8", "addressLocality": "Jakarta Selatan", "postalCode": "12810", "addressCountry": "ID"}},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HOME_FAQ]}]
    write("index.html", page("index.html", "BraveHeart Cardiovascular Center | Rumah Sakit Jantung di Jakarta, Brawijaya Hospital",
                             "Pusat layanan jantung dan pembuluh darah Brawijaya Hospital di Saharjo, Jakarta. Pasang ring jantung High Quality PCI, bedah jantung minim sayatan, ablasi aritmia, jantung anak, dan check up jantung. Buat janji via WhatsApp.",
                             tpl, schema=schema))

# ================================================================== SEO files + 404
def build_seo():
    urls = ["", "layanan/", "dokter/", "artikel/"] + ["layanan/%s/" % s for s in C.SERVICES] + ["dokter/%s/" % d["slug"] for d in DOCS] + ["artikel/%s/" % a["new_slug"] for a in ARTS]
    today = datetime.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, u, today))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
    # llms.txt untuk mesin jawaban (GEO)
    lines = ["# BraveHeart Cardiovascular Center, Brawijaya Hospital", "",
             "> Pusat layanan jantung dan pembuluh darah Brawijaya Hospital. Pusat tindakan di Brawijaya Hospital Saharjo Lantai 8, Jl. Dr. Saharjo No. 199, Jakarta Selatan. Konsultasi juga di Antasari, Taman Mini, Depok, dan Tangerang. Janji temu via WhatsApp +62 877 1442 5196. Gawat darurat: Call Center 24/7 150160.", "",
             "## Layanan"] + ["- [%s](%slayanan/%s/): %s" % (s["title"], BASE, k, s["short"]) for k, s in C.SERVICES.items()] + ["", "## Dokter"] + \
            ["- [%s](%sdokter/%s/): %s, %s" % (d["name"], BASE, d["slug"], d["title"], ", ".join(C.LOC_NAME[l] for l in d["locs"])) for d in DOCS] + ["", "## Artikel"] + \
            ["- [%s](%sartikel/%s/)" % (a["title"], BASE, a["new_slug"]) for a in ARTS]
    write("llms.txt", "\n".join(lines) + "\n")
    # pemetaan URL lama ke baru (untuk redirect saat pindah domain)
    rows = ["old_url,new_path"]
    rows += ["https://braveheart.co.id/%s/,artikel/%s/" % (a["slug"], a["new_slug"]) for a in ARTS if a["kind"] == "artikel"]
    rows += ["https://braveheart.co.id/news/%s/,artikel/%s/" % (a["slug"], a["new_slug"]) for a in ARTS if a["kind"] == "berita"]
    rows += ["https://braveheart.co.id/doctor/%s/,dokter/%s/" % (d["wp"], d["slug"]) for d in DOCS]
    rows += ["https://braveheart.co.id/layanan/%s/,layanan/%s/" % (s, s) for s in C.SERVICES]
    rows += ["https://braveheart.co.id/temukan-dokter/,dokter/", "https://braveheart.co.id/aritmiacenter/,layanan/arrhythmia-device-therapy/", "https://braveheart.co.id/articles/,artikel/", "https://braveheart.co.id/news/,artikel/?kategori=berita"]
    write("redirect-map.csv", "\n".join(rows) + "\n")
    # 404 dengan URL absolut agar berfungsi di kedalaman folder mana pun
    main = '''<main id="main"><section class="section"><div class="wrap" style="max-width:720px;display:flex;flex-direction:column;gap:var(--s300)">
<p class="caption-3 eyebrow">Kode 404</p><h1 class="page-title">Halaman ini tidak ditemukan</h1>
<p class="body-3 muted">Tautan yang Anda buka mungkin sudah dipindahkan. Coba mulai dari halaman berikut, atau langsung hubungi tim kami bila ingin membuat janji.</p>
<div class="sg-list" style="border:1px solid var(--line);border-radius:16px;background:#fff">
<a class="sg-item" href="./"><span class="si"><i class="ph ph-house" aria-hidden="true"></i></span><span class="st"><span class="title-3">Beranda</span></span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>
<a class="sg-item" href="dokter/"><span class="si"><i class="ph ph-users-three" aria-hidden="true"></i></span><span class="st"><span class="title-3">Cari dokter</span></span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>
<a class="sg-item" href="artikel/"><span class="si"><i class="ph ph-article" aria-hidden="true"></i></span><span class="st"><span class="title-3">Artikel kesehatan jantung</span></span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>
</div>%s</div></section></main>''' % btn("Konsultasi via WhatsApp", lc="bravehear-homepage", cls="btn btn-primary")
    html404 = page("index.html", "Halaman tidak ditemukan | BraveHeart", "Halaman tidak ditemukan.", main)
    html404 = html404.replace('<head>', '<head>\n<base href="%s">' % BASE, 1).replace('href="#top"', 'href="./"')
    write("404.html", html404)

def write_download_scripts():
    seen, rows = set(), []
    for l, u in REMOTE:
        if l not in seen and not os.path.exists(os.path.join(ROOT, l)):
            seen.add(l); rows.append((l, u))
    ps = ["# Unduh gambar yang belum ada di folder images\\ (aman dijalankan ulang).",
          "#   powershell -ExecutionPolicy Bypass -File download-images.ps1",
          "$ErrorActionPreference = 'Continue'", "$ProgressPreference = 'SilentlyContinue'",
          "New-Item -ItemType Directory -Force -Path images\\doctors, images\\packages, images\\articles | Out-Null",
          "$list = @("] + ['  @("%s", "%s")%s' % (l.replace("/", "\\"), u, "," if i < len(rows) - 1 else "") for i, (l, u) in enumerate(rows)] + [
          ")", "foreach ($i in $list) {",
          "  if ((Test-Path $i[0]) -and ((Get-Item $i[0]).Length -gt 0)) { Write-Host \"skip $($i[0])\"; continue }",
          "  try { Invoke-WebRequest -Uri $i[1] -OutFile $i[0] -UseBasicParsing; Write-Host \"ok   $($i[0])\" } catch { Write-Host \"GAGAL $($i[0])\" }",
          "}"]
    if not rows:
        ps = ["# Semua gambar sudah tersedia secara lokal.", "Write-Host 'Semua gambar sudah ada.'"]
    with open(os.path.join(ROOT, "download-images.ps1"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(ps) + "\n")
    sh = ["#!/usr/bin/env bash", "mkdir -p images/doctors images/packages images/articles"] + ['[ -s "%s" ] || curl -fsSL "%s" -o "%s"' % (l, u, l) for l, u in rows]
    with open(os.path.join(ROOT, "download-images.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sh) + "\n")
    print("gambar remote yang belum lokal:", len(rows))

if __name__ == "__main__":
    for a in ARTS:
        build_article(a)
    build_article_hub()
    build_doctor_dir()
    for d in DOCS:
        build_doctor(d)
    build_services()
    build_home()
    build_seo()
    write_download_scripts()
    print("dokter %d, artikel %d, layanan %d" % (len(DOCS), len(ARTS), len(C.SERVICES)))
