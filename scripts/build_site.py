"""Builds index.html: injects medicines (data/drugs.json), providers and cities (dist/v1/),
release info and translations (i18n/) into scripts/template.html.

Run scripts/site_data.py and scripts/build_dist.py first if the data changed.
"""
import base64, glob, io, json, os, re, urllib.parse
import site_header  # the shared top bar (scripts/site_header.*)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))

t = open(os.path.join(ROOT, "scripts", "template.html"), encoding="utf-8").read()
drugs = load("data", "drugs.json")
providers = load("dist", "v1", "providers.json")["data"]
cities_doc = load("dist", "v1", "cities.json")
release = load("data", "release.json")
i18n = {"ui": load("i18n", "ui.json"), "content": {}}
for path in sorted(glob.glob(os.path.join(ROOT, "i18n", "content.*.json"))):
    lang = os.path.basename(path)[len("content."):-len(".json")]
    i18n["content"][lang] = json.load(open(path, encoding="utf-8"))


def encode_image(path, max_w=1400):
    import hashlib
    cache = os.path.join(ROOT, "images", ".cache")
    key = hashlib.sha256(open(path, "rb").read() + f"|{max_w}|q70|m6".encode()).hexdigest()[:20]
    cached = os.path.join(cache, key + ".webp")
    if os.path.exists(cached):
        data = open(cached, "rb").read()
        print(f"  {os.path.basename(path)} -> cached WebP, {len(data)//1024} KB")
        return 'url("data:image/webp;base64,' + base64.b64encode(data).decode() + '")'
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((max_w, max_w))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=70, method=6)
    os.makedirs(cache, exist_ok=True)
    open(cached, "wb").write(buf.getvalue())
    print(f"  {os.path.basename(path)} -> {im.size[0]}x{im.size[1]} WebP, {len(buf.getvalue())//1024} KB")
    return 'url("data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode() + '")'


def hero_slides():
    """Header slideshow. Order and focal points come from images/slides.json; without it, every image in
    images/ is used alphabetically, then assets/hero.* as a single image. Returns (css, metadata)."""
    exts = (".jpg", ".jpeg", ".png", ".webp")
    cfg_path = os.path.join(ROOT, "images", "slides.json")
    if os.path.exists(cfg_path):
        items = json.load(open(cfg_path, encoding="utf-8"))["slides"]
        items = [dict(s, path=os.path.join(ROOT, "images", s["file"])) for s in items]
    else:
        items = [{"path": p} for p in sorted(glob.glob(os.path.join(ROOT, "images", "*"))) if p.lower().endswith(exts)]
        if not items:
            items = [{"path": os.path.join(ROOT, "assets", "hero" + e)} for e in exts if os.path.exists(os.path.join(ROOT, "assets", "hero" + e))][:1]
    items = [s for s in items if os.path.exists(s["path"])]
    print(f"header slideshow: {len(items)} image(s)")
    css = "\n".join(f".slide-{i} {{ background-image: {encode_image(s['path'])}; }}" for i, s in enumerate(items))
    meta = [{"position": s.get("position", "50% 50%"), "credit": s.get("credit", ""), "text": s.get("text"), "link": s.get("link")} for s in items]
    return css, meta


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def svg_asset(name):
    svg = open(os.path.join(ROOT, "assets", name), encoding="utf-8").read().strip()
    svg = re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)  # embedded file metadata isn't needed in the page
    return re.sub(r"<title>.*?</title>", "", svg)


favicon = "data:image/svg+xml," + urllib.parse.quote(svg_asset("logo-icon.svg"), safe="")
def library_compact():
    """Compact copy of the v2 medicine library (data/library/) for site search and ingredient pages."""
    import build_library
    conditions, ingredients, products = build_library.load_library()
    prods_of = {}
    for p in products:
        for iid in p["ingredients"]:
            prods_of.setdefault(iid, []).append(p["id"])
    return {
        "areas": {c["id"]: c["area"] for c in conditions},
        "prod": {p["id"]: [p["brandName"], p["status"], p.get("form"), p["ingredients"], p["jurisdiction"]] for p in products},
        "ing": [{
            "id": i["id"], "n": i["name"], "s": i.get("synonyms", []), "c": [c["name"] for c in i["classes"]],
            "f": build_library.fda_label(i)["status"], "ae": build_library.fda_label(i)["approvedElsewhere"],
            "u": [[u["condition"], u["type"], u.get("note"), u.get("via", [])] for u in i["uses"]],
            "ctl": next((c["schedule"] for c in i.get("controlled", []) if c["jurisdiction"] == "US"), None),
            "p": prods_of.get(i["id"], []), "rev": i["review"]["status"], "uc": bool(i.get("usesComplete")),
            "src": [[s["url"], s.get("title", "")] for s in i["sources"]][:8],
        } for i in ingredients],
    }


def data_updated():
    """Newest date in the data (provider updates, library reviews) or the release date, whichever is later.
    Shown in the footer, so it moves forward every time listings or medicines change."""
    dates = [release["released"]] + [p.get("updated") or "" for p in providers]
    for path in glob.glob(os.path.join(ROOT, "data", "library", "ingredients", "*.json")):
        dates.append((json.load(open(path, encoding="utf-8")).get("review") or {}).get("checked") or "")
    return max(d for d in dates if re.match(r"\d{4}-\d{2}-\d{2}$", d))


def crisis_compact():
    """data/crisis-lines.json without the research notes: what the providers view shows."""
    doc = load("data", "crisis-lines.json")["countries"]
    keep = lambda l: {"name": l["name"], "phone": l["phone"], "intl": l.get("intl"), "hours": l.get("hours"),
                      "languages": l.get("languages") or [], "note": l["note"], "src": l["source"]["url"]}
    return {cc: {"emergency": [{"number": e["number"], "for": e["for"]} for e in v["emergency"]],
                 "lines": [keep(l) for l in v["lines"]],
                 "cityLines": {c: [keep(l) for l in ls] for c, ls in (v.get("cityLines") or {}).items()}} for cc, v in doc.items()}


slides_css, slides = hero_slides()
SITE = release.get("siteUrl", "https://nomadceuticals.com/")
gsv = release.get("googleSiteVerification")  # optional: Google Search Console meta-tag verification
# alternateName: other ways people type the name, so Google connects "Nomad Ceuticals" (two words) with the site.
NAMES = ["Nomad Ceuticals", "Nomadceuticals", "nomadceuticals.com"]
JSONLD = [
    {"@context": "https://schema.org", "@type": "WebSite", "name": "NomadCeuticals", "alternateName": NAMES, "url": SITE,
     "inLanguage": ["en", "zh-Hans", "zh-Hant", "es", "pt", "th"]},
    {"@context": "https://schema.org", "@type": "Organization", "name": "NomadCeuticals", "alternateName": NAMES, "url": SITE,
     "logo": SITE + "assets/og-image.png",
     "description": "Free, independent guide to medicines and care for people who travel or live abroad.",
     "sameAs": ["https://github.com/nr1webdevelopment/pocket-formulary"]},
]
t = (t.replace("__SITE__", SITE).replace("__JSONLD__", js(JSONLD))
      .replace("__GSV__", f'<meta name="google-site-verification" content="{gsv}">\n' if gsv else ""))
n_cities = len(cities_doc["data"])
STATIC_MAIN = (f'<main id="app"><div style="max-width:760px;margin:0 auto;padding:96px 20px 40px">'
               f'<h1>NomadCeuticals</h1><p>NomadCeuticals (Nomad Ceuticals) is a free, independent guide to medicines and care '
               f'for people who travel or live abroad: what your medicine is called in other countries, the rules for bringing '
               f'it with you, and clinics and hospitals for HIV, ADHD, diabetes and mental health in {n_cities} cities.</p>'
               f'<p><a href="/cities/">Clinics by city</a> · <a href="/learn.html">Learn</a> · <a href="/otc-finder.html">OTC finder</a>'
               f' · <a href="/about.html">About</a> · <a href="/api/">Free API</a></p></div></main>')
assert t.count('<main id="app"></main>') == 1
t = t.replace('<main id="app"></main>', STATIC_MAIN)
page = (t.replace("/*__SITE_HEADER_CSS__*/", site_header.css()).replace("/*__SITE_HEADER_JS__*/", site_header.js())
         .replace("__FAVICON__", favicon).replace("/*__SLIDES_CSS__*/", slides_css).replace("__SLIDES__", js(slides))
         .replace("__LIBRARY__", js(library_compact()))
         .replace("__DATA__", js(drugs))
         .replace("__PROVIDERS__", js(providers))
         .replace("__CRISIS__", js(crisis_compact()))
         .replace("__CITIES__", js({"cities": cities_doc["data"], "jurisdictionNotes": cities_doc.get("jurisdictionNotes", {})}))
         .replace("__RELEASE__", js({"version": release["version"], "released": data_updated()}))
         .replace("__I18N__", js(i18n)))
head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
html = head + page.replace('<header id="sitebar">', '</head>\n<body>\n<header id="sitebar">', 1) + "\n</body>\n</html>\n"
import analytics
TAG = release.get("googleTagId")
html = analytics.inject(html, TAG)
import report_form  # "Report a problem" dialog, posts to /report.php
html = report_form.inject(html)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
print(f"wrote index.html ({len(html.encode())//1024} KB): {len(drugs)} medicines, {len(providers)} providers, "
      f"{len(cities_doc['data'])} cities, languages: en + {', '.join(sorted(i18n['content']))}")

# OTC finder subpage (nomadceuticals.com/otc-finder.html): scripts/otc_finder.html -> otc-finder.html
otc = open(os.path.join(ROOT, "scripts", "otc_finder.html"), encoding="utf-8").read()
# translations: i18n/otc/<lang>.json (English text -> translation), same languages as the main site
otc_i18n = {}
for lang in sorted(i18n["content"]):
    path = os.path.join(ROOT, "i18n", "otc", lang + ".json")
    assert os.path.exists(path), f"missing OTC finder translation: i18n/otc/{lang}.json"
    otc_i18n[lang] = json.load(open(path, encoding="utf-8"))
otc = otc.replace("__OTC_I18N__", js(otc_i18n))
otc = site_header.inject(otc.replace("__FAVICON__", favicon), base="./", active="otc")
assert not re.findall(r"__[A-Z_]+__", otc), "unfilled placeholder in otc_finder.html"
otc = report_form.inject(otc)
otc = analytics.inject(otc, TAG)
open(os.path.join(ROOT, "otc-finder.html"), "w", encoding="utf-8").write(otc)
print(f"wrote otc-finder.html ({len(otc.encode())//1024} KB): languages en + {', '.join(sorted(otc_i18n))} "
      f"({min(len(d) for d in otc_i18n.values())} strings each)")

# About page (nomadceuticals.com/about.html): who runs the site, how listings are sourced and checked, privacy.
# scripts/about.html -> about.html, translations in i18n/about/<lang>.json (English text -> translation)
about = open(os.path.join(ROOT, "scripts", "about.html"), encoding="utf-8").read()
about_i18n = {}
for lang in sorted(i18n["content"]):
    path = os.path.join(ROOT, "i18n", "about", lang + ".json")
    assert os.path.exists(path), f"missing About page translation: i18n/about/{lang}.json"
    about_i18n[lang] = json.load(open(path, encoding="utf-8"))
about = (about.replace("__ABOUT_I18N__", js(about_i18n))
              .replace("__ABOUT_COUNTS__", js({"cities": len(cities_doc["data"]), "listings": len(providers)})))
about = site_header.inject(about.replace("__FAVICON__", favicon), base="./")
assert not re.findall(r"__[A-Z_]+__", about), "unfilled placeholder in about.html"
about = report_form.inject(about)
about = analytics.inject(about, TAG)
open(os.path.join(ROOT, "about.html"), "w", encoding="utf-8").write(about)
print(f"wrote about.html ({len(about.encode())//1024} KB)")

# Learn page (nomadceuticals.com/learn.html): basics and FAQs for HIV, ADHD and diabetes, all six languages.
# Text and sources live in scripts/learn_content.py.
import learn_content as LC
LL = LC.LANGS


def _lt(tup):  # (en, zh-Hans, ...) -> {lang: text} for the translation table
    return {lang: tup[i] for i, lang in enumerate(LL)}


learn_i18n = {lang: {} for lang in LL[1:]}
def _reg(tup):
    for i, lang in enumerate(LL[1:], 1):
        learn_i18n[lang][tup[0]] = tup[i]
    return f'data-t>{html_esc(tup[0])}'


def html_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


U = LC.UI
for v in U.values():
    _reg(v)
sections_html, faq_ld = [], []
for sid, head, basics, qas, links in LC.SECTIONS:
    items = []
    for q, a, srcs in qas:
        src_html = " · ".join(f'<a href="{html_esc(LC.SRC[k][1])}" rel="noopener">{html_esc(LC.SRC[k][0])}</a>' for k in srcs)
        items.append(f'<details class="qa"><summary><span {_reg(q)}</span></summary><div class="ans"><p {_reg(a)}</p>'
                     f'<p class="src"><span {_reg(U["sources"])}</span>: {src_html}</p></div></details>')
        faq_ld.append({"@type": "Question", "name": q[0], "acceptedAnswer": {"@type": "Answer", "text": a[0]}})
    link_html = "".join(f'<a class="btn" href="{href}"{" rel=\"noopener\"" if href.startswith("http") else ""} {_reg(U[k])}</a>' for k, href in links)
    crisis = f'<p class="crisis" role="note" {_reg(U["mh_crisis"])}</p>' if sid == "mental-health" else ""
    sections_html.append(f'<section id="{sid}" class="cond {sid}"><h2 {_reg(head)}</h2>{crisis}<p class="basics" {_reg(basics)}</p>'
                         f'{"".join(items)}<div class="links">{link_html}</div></section>')
jump = " · ".join(f'<a href="#{sid}" {_reg(head)}</a>' for sid, head, *_ in LC.SECTIONS)
learn = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_esc(U["doc_title"][0])} · NomadCeuticals</title>
<meta name="description" content="Plain answers about HIV (testing, PrEP, PEP, U=U), ADHD (diagnosis, treatment, travelling with medicine), diabetes (low and high blood sugar, packing insulin) and mental health on the road (CBT self-help, medicines abroad, crisis help), each linked to its official source.">
<link rel="canonical" href="{SITE}learn.html">
<meta property="og:title" content="{html_esc(U["doc_title"][0])}"><meta property="og:image" content="{SITE}assets/og-image.png">
<link rel="icon" type="image/svg+xml" href="{favicon}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600&family=Source+Sans+3:wght@400;600;700&family=IBM+Plex+Mono:wght@500&display=swap">
<script type="application/ld+json">{js({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_ld})}</script>
<style>
:root{{--ts:1;--bg:#F3F5F7;--surface:#FFFFFF;--soft:#E9EDF1;--ink:#15202B;--ink-2:#5A6774;--line:#DAE0E6;--accent:#92171A;--accent-ink:#FFFFFF;--link:#00707F;
--hiv:#C8102E;--adhd:#B45309;--diabetes:#1D5FD1;--mh:#6B3FA0;--alert:#A3122A;--alert-bg:#FDE8EB;
--display:"Source Serif 4",Georgia,serif;--body:"Source Sans 3","Helvetica Neue",Arial,"Noto Sans Thai","PingFang SC","Microsoft YaHei",sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0E141A;--surface:#151D25;--soft:#1C2630;--ink:#E5EBF0;--ink-2:#AEB9C4;--line:#27323D;--accent:#FF8086;--accent-ink:#0E141A;--link:#5CC8D8;
--hiv:#FF8A99;--adhd:#F2B36B;--diabetes:#8DB6FF;--mh:#C9A8F2;--alert:#FF8A99;--alert-bg:#3A1520;color-scheme:dark}}}}
*{{box-sizing:border-box}}html,body{{margin:0}}html{{scroll-behavior:smooth}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
body{{background:var(--bg);color:var(--ink);font:calc(17px * var(--ts))/1.6 var(--body);-webkit-font-smoothing:antialiased}}
a{{color:var(--link)}}:focus-visible{{outline:2px solid var(--link);outline-offset:2px}}
h1,h2{{font-family:var(--display);font-weight:600;line-height:1.15}}
:lang(zh-Hans),:lang(zh-Hant),:lang(th){{--display:var(--body)}}
.wrap{{max-width:860px;margin:0 auto;padding:24px 16px 64px}}
.hero{{background:var(--surface);padding:72px 40px 28px;position:relative}}
.tagline{{position:absolute;top:0;left:0;background:var(--accent);color:var(--accent-ink);padding:9px 18px;font-size:calc(13px * var(--ts));font-weight:700;letter-spacing:.1em;text-transform:uppercase}}
.hero h1{{font-size:calc(clamp(30px,5vw,44px) * var(--ts));margin:0 0 14px;padding-bottom:14px;border-bottom:1px solid var(--ink)}}
.lede{{margin:0 0 14px;max-width:68ch}}
.jump{{font-weight:600}}.jump a{{color:var(--ink)}}
.cond{{background:var(--surface);margin-top:16px;padding:26px 40px 26px;border-top:6px solid var(--c);scroll-margin-top:12px}}
.cond.hiv{{--c:var(--hiv)}}.cond.adhd{{--c:var(--adhd)}}.cond.diabetes{{--c:var(--diabetes)}}.cond.mental-health{{--c:var(--mh)}}
.crisis{{background:var(--alert-bg);border-left:6px solid var(--alert);padding:12px 16px;margin:0 0 16px;font-weight:600;max-width:none}}
.cond h2{{font-size:calc(30px * var(--ts));margin:0 0 10px}}
.basics{{margin:0 0 16px;max-width:72ch;font-size:calc(18px * var(--ts))}}
.qa{{border-top:1px solid var(--line)}}.qa:last-of-type{{border-bottom:1px solid var(--line)}}
.qa summary{{cursor:pointer;list-style:none;padding:14px 36px 14px 0;font-weight:700;position:relative;min-height:44px}}
.qa summary::-webkit-details-marker{{display:none}}
.qa summary::after{{content:"+";position:absolute;right:6px;top:10px;font:600 26px/1 var(--body);color:var(--c)}}
.qa[open] summary::after{{content:"–"}}
.ans{{padding:0 0 16px}}.ans p{{margin:0 0 10px;max-width:72ch}}
.src{{font-size:calc(14.5px * var(--ts));color:var(--ink-2)}}
.links{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}
.btn{{display:inline-block;padding:10px 16px;border:1px solid var(--ink);color:var(--ink);text-decoration:none;font-weight:600;min-height:44px}}
footer{{margin-top:28px;font-size:calc(15px * var(--ts));color:var(--ink-2)}}footer p{{margin:0 0 8px}}
@media (max-width:640px){{.hero{{padding:64px 20px 22px}}.cond{{padding:20px}}body{{font-size:calc(16px * var(--ts))}}}}
</style>
</head>
<body>
<!--__SITE_HEADER__-->
<main class="wrap">
  <header class="hero">
    <span class="tagline" {_reg(U["tag"])}</span>
    <h1 {_reg(U["h1"])}</h1>
    <p class="lede" {_reg(U["lede"])}</p>
    <p class="jump"><span {_reg(U["jump"])}</span>: {jump}</p>
  </header>
  {"".join(sections_html)}
  <footer>
    <p id="mt-note" hidden><em {_reg(U["mt"])}</em></p>
    <p {_reg(U["checked"])}</p>
    <p>NomadCeuticals · <a href="#" onclick="return ncReport({{about: 'Learn page'}})" {_reg(U["report"])}</a> · <a href="about.html">About</a></p>
  </footer>
</main>
<script>
/* Translations come from scripts/learn_content.py (English text -> translation). Missing text falls back to English. */
const LEARN_I18N = {js(learn_i18n)};
let LANG = NCHeader.pickLang();
const tr = s => (s == null || LANG === "en") ? s : ((LEARN_I18N[LANG] || {{}})[s] ?? s);
const unesc = s => {{ const d = document.createElement("textarea"); d.innerHTML = s; return d.value; }};
function applyStatic() {{
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-t]").forEach(el => {{
    if (el.dataset.en == null) el.dataset.en = el.textContent.trim();
    el.textContent = tr(el.dataset.en);
  }});
  document.title = tr({js(U["doc_title"][0])}) + " · NomadCeuticals";
  document.getElementById("mt-note").hidden = LANG === "en";
}}
function setLang(l) {{
  LANG = l; NCHeader.store.set("pf-lang", l);
  const u = new URL(location.href); u.searchParams.set("lang", l);
  history.replaceState(null, "", u.pathname + u.search + u.hash);
  renderAll();
}}
function renderAll() {{ NCHeader.render({{ lang: LANG, onLang: setLang }}); applyStatic(); }}
renderAll();
</script>
</body>
</html>
"""
learn = site_header.inject(learn, base="./", active="learn")
assert not re.findall(r"__[A-Z_]+__", learn), "unfilled placeholder in learn.html"
learn = analytics.inject(report_form.inject(learn), TAG)
open(os.path.join(ROOT, "learn.html"), "w", encoding="utf-8").write(learn)
print(f"wrote learn.html ({len(learn.encode())//1024} KB): {sum(len(s[3]) for s in LC.SECTIONS)} questions, "
      f"{len(learn_i18n['th'])} strings per language")
