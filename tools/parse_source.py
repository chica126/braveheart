# -*- coding: utf-8 -*-
"""Parse _source/ (hasil tools/fetch-source.ps1) menjadi tools/data/*.json yang bersih."""
import json, os, re, glob, html
from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_source")
OUT = os.path.join(ROOT, "tools", "data")
os.makedirs(OUT, exist_ok=True)

def load(name):
    p = os.path.join(SRC, name)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)

def txt(s):
    return re.sub(r"\s+", " ", html.unescape(s or "")).strip()

def media_local(url):
    if not url:
        return None
    clean = url.split("?")[0]
    if "wp-content/uploads/" not in clean:
        return None
    rel = clean.split("wp-content/uploads/")[1].replace("/", "__")
    p = os.path.join(SRC, "media", rel)
    return rel if os.path.exists(p) else None

# ---------------- doctors (from rendered HTML pages)
DAYS = {"monday": "Senin", "tuesday": "Selasa", "wednesday": "Rabu", "thursday": "Kamis", "friday": "Jumat", "saturday": "Sabtu", "sunday": "Minggu"}

def split_entries(s):
    """Elementor text fields arrive glued: '1987 A2003 B'. Split before years and after sentence ends."""
    s = (s or "").strip()
    if not s or s in ("[repeat]", "–", "-"):
        return []
    s = re.sub(r"(?<=[^\s\d(–-])(?=(19|20)\d\d\b(?!\)))", "\n", s)
    s = re.sub(r"(?<=[a-z\.\)])\.(?=[A-Z])", ".\n", s)
    out = [x.strip(" .") for x in s.split("\n") if x.strip(" .")]
    return out

def parse_doctor(path):
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "lxml")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    sched = []
    for r in soup.select(".day-row"):
        v = (r.get("data-value") or "").strip()
        if v and v != "-":
            sched.append([DAYS.get(r.get("data-day"), r.get("data-day")), v])
    panels = [p for p in soup.select('[role="tabpanel"], .e-n-tabs-content > div')]
    texts = []
    for p in panels:
        t = p.get_text("\n")
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n", t).strip()
        if t and t not in texts:
            texts.append(t)
    body = re.sub(r"[ \t]+", " ", soup.get_text("\n"))
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    def between(a, b):
        try:
            i = next(k for k, l in enumerate(lines) if l.startswith(a))
        except StopIteration:
            return []
        j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(b)), i + 1)
        return lines[i + 1:j]
    kea = between("Detail Keahlian", "Lokasi Praktek")
    lok = between("Lokasi Praktek", "Schedule")
    def strip_head(t, pat):
        return re.sub(pat, "", t or "", count=1).strip()
    prof = strip_head(texts[0] if len(texts) > 0 else "", r"^Profile of[^\n]*\n?")
    edu = strip_head(texts[1] if len(texts) > 1 else "", r"^Educational background of[^\n]*\n?")
    res = strip_head(texts[2] if len(texts) > 2 else "", r"^Research & Education by:[^\n]*\n?")
    og = soup.find("meta", property="og:image")
    title = soup.title.get_text().replace(" - BraveHeart", "").strip() if soup.title else ""
    prof_paras, prof_list = [], []
    for l in prof.split("\n"):
        l = l.strip()
        if not l:
            continue
        if l.startswith(("–", "-", "•")):
            prof_list.append(l.lstrip("–-• ").strip())
        else:
            prof_paras.append(l)
    return {"title": title, "keahlian": [k.replace("⁠", "").strip() for k in kea], "lokasi": lok, "jadwal": sched,
            "profil": prof_paras, "profil_list": prof_list, "pendidikan": split_entries(edu), "riset": split_entries(res),
            "foto": og["content"] if og else None}

doctors = {}
for p in sorted(glob.glob(os.path.join(SRC, "html", "doctor__*.html"))):
    slug = os.path.basename(p)[8:-5]
    try:
        doctors[slug] = parse_doctor(p)
    except Exception as e:
        print("doctor gagal", slug, e)
# full size photo from REST
for d in load("doctors.json"):
    s = d.get("slug")
    fm = (d.get("_embedded") or {}).get("wp:featuredmedia") or []
    if s in doctors and fm:
        doctors[s]["foto"] = fm[0].get("source_url") or doctors[s]["foto"]
for s, d in doctors.items():
    d["foto_local"] = media_local(d.get("foto"))
json.dump(doctors, open(os.path.join(OUT, "doctors.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("dokter:", len(doctors))

# ---------------- posts (articles)
cats = {c["id"]: {"name": txt(c["name"]), "slug": c["slug"]} for c in load("categories.json")}
ALLOWED = {"p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "b", "em", "i", "a", "table", "thead", "tbody", "tr", "th", "td", "blockquote", "figure", "img", "figcaption", "br"}

def clean_html(raw):
    soup = BeautifulSoup(raw or "", "lxml")
    for t in soup(["script", "style", "iframe", "noscript", "svg", "button", "form"]):
        t.decompose()
    # headings wrapped inside list items: <ul><li><h2>X</h2></li></ul> -> <h2>X</h2>
    for li in soup.find_all("li"):
        h = li.find(["h2", "h3", "h4"])
        if h and txt(li.get_text()) == txt(h.get_text()):
            parent = li.parent
            parent.insert_before(h.extract())
            li.decompose()
            if parent.name in ("ul", "ol") and not parent.find("li"):
                parent.decompose()
    for tag in list(soup.find_all(True)):
        if tag.name in ("html", "body"):
            continue
        if tag.name == "h1":
            tag.name = "h2"
        if tag.name == "b":
            tag.name = "strong"
        if tag.name == "i":
            tag.name = "em"
        if tag.name not in ALLOWED and tag.name not in ("html", "body", "h1"):
            tag.unwrap()
            continue
        keep = {}
        if tag.name == "a" and tag.get("href"):
            keep["href"] = tag["href"]
        if tag.name == "img":
            keep = {"src": tag.get("src"), "alt": tag.get("alt", "")}
        tag.attrs = keep
    # unwrap formatting inside headings
    for h in soup.find_all(["h2", "h3", "h4"]):
        for t in h.find_all(["strong", "em"]):
            t.unwrap()
    # drop empty paragraphs
    for p in soup.find_all(["p", "li", "h2", "h3", "h4", "strong", "em"]):
        if not txt(p.get_text()) and not p.find("img"):
            p.decompose()
    body = soup.body or soup
    return "".join(str(c) for c in body.contents).strip()

posts = []
for p in load("posts.json"):
    raw = p["content"]["rendered"]
    soup = BeautifulSoup(raw, "lxml")
    author = None
    first = soup.find(["p", "h4", "h5", "h6"])
    if first:
        m = re.match(r"^\s*(Author|Penulis|Ditulis oleh|Oleh)\s*:?\s*(.+)$", txt(first.get_text()), re.I)
        if m and len(m.group(2)) < 80:
            author = m.group(2).strip()
            first.decompose()
            raw = str(soup)
    y = p.get("yoast_head_json") or {}
    fm = (p.get("_embedded") or {}).get("wp:featuredmedia") or []
    fimg = fm[0].get("source_url") if fm else None
    posts.append({
        "id": p["id"], "slug": p["slug"], "date": p["date"][:10], "modified": p["modified"][:10],
        "title": txt(p["title"]["rendered"]),
        "desc": txt(y.get("description") or BeautifulSoup(p["excerpt"]["rendered"], "lxml").get_text())[:300],
        "cats": [cats.get(c, {}).get("slug") for c in p.get("categories", [])],
        "author": author, "image": fimg, "image_local": media_local(fimg),
        "image_alt": txt(fm[0].get("alt_text")) if fm else "",
        "html": clean_html(raw),
    })
json.dump(posts, open(os.path.join(OUT, "posts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(cats, open(os.path.join(OUT, "categories.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("artikel:", len(posts))

# ---------------- layanan, news, packages, pages (keep cleaned html)
for name in ("layanan", "news", "packages", "pages"):
    items = []
    for p in load(name + ".json"):
        fm = (p.get("_embedded") or {}).get("wp:featuredmedia") or []
        fimg = fm[0].get("source_url") if fm else None
        items.append({"id": p["id"], "slug": p["slug"], "date": p.get("date", "")[:10], "modified": p.get("modified", "")[:10],
                      "title": txt(p["title"]["rendered"]), "html": clean_html(p.get("content", {}).get("rendered", "")),
                      "image": fimg, "image_local": media_local(fimg),
                      "desc": txt(((p.get("yoast_head_json") or {}).get("description")) or "")})
    json.dump(items, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(name + ":", len(items))
