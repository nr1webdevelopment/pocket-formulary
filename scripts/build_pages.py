"""Real, crawlable pages for search engines and quick sharing, built from the same data as the app.

    python3 scripts/build_pages.py [OUT]        (default OUT: public/, called by build_public.py)

Writes, under OUT:
    cities/index.html                       every city, by region
    cities/<city>/index.html                one city: notes for HIV, ADHD and diabetes, links to each list
    cities/<city>/<condition>/index.html    the clinics for one condition in one city
    clinics/<id>/index.html                 one clinic, with schema.org data (MedicalClinic / Hospital)
and returns the list of (url, lastmod) for the sitemap.

<city> is the provider file name without .json (bangkok, mexico-city), <condition> is hiv, adhd or diabetes.
English only for now; the interactive app (/#providers/...) stays the multilingual version, and every page
links to it. Labels come from i18n/ui.json so wording matches the app.
"""
import html
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import analytics  # noqa: E402
import report_form  # noqa: E402
import site_header  # noqa: E402

load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
UI = load("i18n", "ui.json")
RELEASE = load("data", "release.json")
SITE = RELEASE.get("siteUrl", "https://nomadceuticals.com/").rstrip("/") + "/"
TAG = RELEASE.get("googleTagId")
CITYDOC = load("data", "cities.json")
CITIES = {c["code"]: c for c in CITYDOC["cities"]}
PROVIDERS = load("dist", "v1", "providers.json")["data"]
CRISIS = load("data", "crisis-lines.json")["countries"]
LANG_NAME = {"en": "English", "es": "Spanish", "pt": "Portuguese", "fr": "French", "it": "Italian", "cs": "Czech", "zh": "Chinese",
             "th": "Thai", "ja": "Japanese", "id": "Indonesian", "ms": "Malay", "ta": "Tamil", "hi": "Hindi", "vi": "Vietnamese",
             "tr": "Turkish", "ku": "Kurdish", "ar": "Arabic", "fa": "Persian", "ur": "Urdu", "ne": "Nepali", "pa": "Punjabi",
             "tl": "Tagalog", "bn": "Bengali"}
COND_ORDER = ["hiv", "adhd", "diabetes"]
COND_NAME = {"hiv": "HIV", "adhd": "ADHD", "diabetes": "Diabetes"}
SVC_OF = {
    "hiv": ["hivTesting", "prep", "pep", "art", "stiTesting", "genderAffirmingHormones"],
    "adhd": ["adhdAssessmentChildren", "adhdAssessmentAdults", "adhdMedication"],
    "diabetes": ["diabetesCare", "diabetesCareChildren", "endocrinologist", "insulinPump", "cgm", "diabetesEducation", "diabeticFootCare"],
}
REGION_OF = {  # same as the app (scripts/template.html)
    "regionAsia": "TH HK MO MY SG IN CN JP TW KR VN ID PH LK KH LA MM NP",
    "regionMiddleEast": "AE SA IL PS LB JO IR EG QA BH OM KW",
    "regionEurope": "GB FR IT CZ NL ES AT DE GR RU IE BE HU PT DK PL SE CH RO BG TR NO FI",
    "regionAmericas": "US MX CA AR PE BR DO CO UY EC CL CR CU",
    "regionAfrica": "ZA MA GH NG KE TZ", "regionOceania": "AU NZ FJ",
}
TITLES = {  # what people search for
    "hiv": ("HIV testing, PrEP and PEP in {city}", "{n} places in {city} for HIV testing, PrEP, PEP and HIV treatment"),
    "adhd": ("ADHD assessment and medication in {city}", "{n} places in {city} for ADHD assessment and prescriptions"),
    "diabetes": ("Diabetes care in {city}", "{n} clinics and hospitals in {city} for diabetes care, endocrinologists and insulin"),
}
esc = lambda s: html.escape(str(s or ""), quote=True)


def t(key, **kw):
    s = (UI.get(key) or {}).get("en") or key
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def slug(code):
    return CITIES[code]["file"][:-5]


def cname(code):
    return CITIES[code]["name"]["en"]


def pname(p):
    return p["name"]["en"].replace(" — BKK Pride Clinic", "") if p.get("network") else p["name"]["en"]


def pname2(p):
    for lang in CITIES[p["city"]]["localLanguages"] + ["en"]:
        v = (p["name"].get(lang) or "").replace(" (BKK Pride Clinic)", "")
        if v and v != pname(p):
            return v
    return ""


def fmt_date(d):
    if not d:
        return ""
    y, m, dd = d.split("-")
    return f"{int(dd)} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(m)-1]} {y}"


def tel(ph, code):
    n = re.split(r"\s*ext|,", ph, flags=re.I)[0].strip()
    if re.match(r"^1800", n.replace(" ", "")):
        return re.sub(r"\D", "", n)
    n = re.sub(r"-\d+$", "", n)
    d = re.sub(r"\D", "", n)
    if n.startswith("+"):
        return "+" + d
    if len(d) <= 5:
        return d
    return CITIES[code]["dialCode"] + re.sub(r"^0", "", d)


def address(p):
    a = p["location"].get("address") or {}
    seen = []
    for v in [a.get("en")] + [a.get(lang) for lang in CITIES[p["city"]]["localLanguages"]] + list(a.values()):
        if v and v not in seen:
            seen.append(v)
    return seen


def maps_link(p):
    a = address(p)
    q = ", ".join(x for x in [pname(p), a[0] if a else "", cname(p["city"])] if x)
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def vpill(p):
    st = p["verification"]["status"]
    return f'<span class="vstat {st}">{esc(t("vstat_" + st))}</span>'


def offered(p, cond):
    return [k for k in SVC_OF[cond] if p["services"].get(k) is True]


def jnote(code):
    for j in (CITYDOC.get("jurisdictionNotes") or {}).values():
        if code in j["cities"]:
            return j["text"]
    return None


def note_src(city, key):
    s = (city.get("noteSources") or {}).get(key)
    if not s:
        return ""
    urls = s if isinstance(s, list) else [s]
    return " ".join(f'<a href="{esc(u)}" rel="noopener">Source</a>' for u in urls)


def crisis_html(code, collapsed):
    """Emergency number and mental health crisis lines for a city (data/crisis-lines.json)."""
    d = CRISIS.get(CITIES[code]["country"])
    if not d:
        return ""
    lines = (d.get("cityLines") or {}).get(code, []) + d["lines"]
    dial = lambda l: re.sub(r"[^\d+]", "", re.sub(r"ext.*$", "", l.get("intl") or l["phone"], flags=re.I))
    em = " · ".join(f'<a href="tel:{esc(e["number"])}">{esc(e["number"])}</a> ({esc(e["for"])})' for e in d["emergency"])
    items = "".join(
        f'<li><b>{esc(l["name"])}</b> · <a href="tel:{esc(dial(l))}">{esc(l["phone"])}</a>'
        + (f' · {esc(l["hours"])}' if l.get("hours") else "")
        + (f' · {esc(", ".join(LANG_NAME.get(x, x) for x in l["languages"]))}' if l.get("languages") else "")
        + f'<br><small>{esc(l["note"])} <a href="{esc(l["source"]["url"])}" rel="noopener">Source</a></small></li>' for l in lines)
    title = f"If you're struggling: crisis support in {cname(code)}"
    inner = (f'<p><strong>Emergency:</strong> {em}</p>' + (f'<ul class="crisislist">{items}</ul>' if items else "")
             + '<p><a href="/learn.html#mental-health">Mental health basics and self-help</a></p>')
    if collapsed:
        return f'<details class="crisis"><summary>{esc(title)}</summary>{inner}</details>'
    return f'<section class="box crisis" id="crisis"><h2>{esc(title)}</h2>{inner}</section>'


def region_of(country):
    for rk, cc in REGION_OF.items():
        if country in cc.split():
            return rk
    return "regionOther"


CSS = """
:root{--ts:1;--bg:#F5F3EE;--surface:#FFFFFF;--soft:#E9EDF1;--ink:#15202B;--ink-2:#5A6774;--line:#DAE0E6;--accent:#92171A;--accent-ink:#FFFFFF;--link:#00707F;
--ok:#1F7A35;--ok-bg:#E2F3E6;--warn:#8A5A00;--warn-bg:#FFF2D6;--alert:#A3122A;--alert-bg:#FDE8EB;
--display:"Source Serif 4",Georgia,serif;--body:"Source Sans 3","Helvetica Neue",Arial,"Noto Sans Thai","PingFang SC","Microsoft YaHei",sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0E141A;--surface:#151D25;--soft:#1C2630;--ink:#E5EBF0;--ink-2:#AEB9C4;--line:#27323D;--accent:#FF8086;--accent-ink:#0E141A;--link:#5CC8D8;
--ok:#7FD69A;--ok-bg:#16301F;--warn:#F2C46B;--warn-bg:#3A2C10;--alert:#FF8A99;--alert-bg:#3A1520;color-scheme:dark}}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:calc(17px * var(--ts))/1.55 var(--body);-webkit-font-smoothing:antialiased}
a{color:var(--link)}:focus-visible{outline:2px solid var(--link);outline-offset:2px}
h1,h2,h3{font-family:var(--display);font-weight:600;line-height:1.15}
.wrap{max-width:960px;margin:0 auto;padding:20px 16px 64px}
.crumbs{font-size:calc(14.5px * var(--ts));color:var(--ink-2);margin:0 0 14px}.crumbs a{color:var(--ink-2)}
.head{background:var(--surface);padding:28px 32px 24px;border-top:6px solid var(--accent)}
.eyebrow{font-family:var(--mono);font-size:calc(12.5px * var(--ts));letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2)}
.head h1{font-size:calc(clamp(28px,4.5vw,42px) * var(--ts));margin:8px 0 8px}
.sub{color:var(--ink-2);margin:0 0 10px}.lede{margin:0;max-width:70ch}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip,.vstat{font-size:calc(13px * var(--ts));padding:3px 8px;background:var(--soft);font-weight:600}
.vstat.unverified{background:var(--warn-bg);color:var(--warn)}.vstat.verified{background:var(--ok-bg);color:var(--ok)}
.vstat.needs_review{background:var(--warn-bg);color:var(--warn)}.vstat.closed{background:var(--alert-bg);color:var(--alert)}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.btn{display:inline-block;padding:10px 16px;border:1px solid var(--ink);color:var(--ink);text-decoration:none;font-weight:600;background:var(--surface);min-height:44px}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.box{background:var(--surface);margin-top:16px;padding:22px 32px}
.box h2{font-size:calc(24px * var(--ts));margin:0 0 10px}
.box p{margin:0 0 10px;max-width:72ch}
.note{background:var(--soft);padding:14px 18px;margin-top:16px}.note strong{display:block;margin-bottom:4px}
.alert{background:var(--alert-bg);border-left:6px solid var(--alert);padding:14px 18px;margin-top:16px}.alert strong{color:var(--alert)}
.svc{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px 20px}
.svc li{display:flex;gap:10px;align-items:flex-start}
.ic{flex:0 0 26px;height:26px;display:grid;place-items:center;font-weight:700}
.ic.yes{background:var(--ok-bg);color:var(--ok)}.ic.no{background:var(--alert-bg);color:var(--alert)}.ic.unk{background:var(--soft);color:var(--ink-2)}
.svc small{display:block;color:var(--ink-2);font-size:calc(14px * var(--ts))}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px 24px;margin:0}
.facts dt{font-family:var(--mono);font-size:calc(12.5px * var(--ts));text-transform:uppercase;letter-spacing:.06em;color:var(--ink-2)}
.facts dd{margin:2px 0 0;white-space:pre-line}
.cards{list-style:none;padding:0;margin:16px 0 0;display:grid;gap:10px}
.card{background:var(--surface);padding:18px 22px}
.card h3{margin:0 0 4px;font-size:calc(21px * var(--ts))}.card h3 a{color:var(--ink);text-decoration:none}.card h3 a:hover{text-decoration:underline}
.card .meta{color:var(--ink-2);margin:0 0 6px;font-size:calc(15.5px * var(--ts))}
.card .svcs{margin:6px 0 0;font-size:calc(15.5px * var(--ts))}
.card .row{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;margin-top:8px;font-size:calc(15.5px * var(--ts))}
.grid3{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin-top:16px}
.grid3 a.tile{display:block;background:var(--surface);padding:18px 20px;color:var(--ink);text-decoration:none;border-top:4px solid var(--accent)}
.grid3 a.tile b{display:block;font-family:var(--display);font-size:calc(21px * var(--ts))}.grid3 a.tile span{color:var(--ink-2)}
.region h2{font-size:calc(22px * var(--ts));margin:24px 0 8px}
.citylist{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}
.citylist a{display:inline-block;background:var(--surface);border:1px solid var(--line);padding:9px 14px;color:var(--ink);text-decoration:none;font-weight:600}
.citylist a span{font-family:var(--mono);font-weight:500;color:var(--ink-2);margin-left:6px;font-size:calc(13px * var(--ts))}
.srcs{padding-left:20px;margin:0}.srcs li{margin-bottom:6px}
.crisis{border-left:6px solid #6B3FA0}details.crisis{background:var(--surface);padding:0 18px;margin-top:16px}
details.crisis>summary{cursor:pointer;padding:12px 0;font-weight:600;min-height:44px}
.crisislist{padding-left:18px;margin:0 0 10px}.crisislist li{margin-bottom:8px}.crisislist small{color:var(--ink-2)}
footer{margin-top:28px;font-size:calc(15px * var(--ts));color:var(--ink-2);max-width:80ch}footer p{margin:0 0 8px}
@media (max-width:640px){.head,.box{padding:20px}body{font-size:calc(16px * var(--ts))}}
"""


def favicon():
    import urllib.parse as up
    svg = re.sub(r"<title>.*?</title>", "", open(os.path.join(ROOT, "assets", "logo-icon.svg"), encoding="utf-8").read().strip())
    svg = re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)  # keep the per-page favicon small
    return "data:image/svg+xml," + up.quote(svg, safe="")


FAVICON = favicon()
# Shared files, cached by the browser across all these pages (written by main() into OUT/assets/)
ASSET_V = "1"


def shared_assets():
    """CSS and JS every page uses: the site header, the page styles and the "Report a problem" dialog."""
    block = report_form.inject("<body></body>")
    rf_css = re.search(r"<style>(.*?)</style>", block, re.S).group(1)
    rf_js = re.search(r"<script>(.*?)</script>", block, re.S).group(1)
    return {"pages.css": site_header.css() + "\n" + CSS + "\n" + rf_css, "pages.js": site_header.js() + "\n" + rf_js}


HEADER = ('<header id="sitebar"></header>\n<script src="/assets/pages.js?v=' + ASSET_V + '"></script>\n'
          '<script>NCHeader.render({ base: "/", active: "prov", lang: NCHeader.pickLang() });</script>')


def page(path, title, desc, crumbs, body, jsonld=None, report=None):
    """One complete HTML page. path is the URL path, e.g. 'cities/bangkok/hiv/'."""
    url = SITE + path
    crumb_html = " › ".join(f'<a href="{esc(u)}">{esc(n)}</a>' if u else esc(n) for n, u in crumbs)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": SITE + u.lstrip("/")} if u else {"item": url})}
        for i, (n, u) in enumerate(crumbs)]}] + (jsonld or [])
    rep = json.dumps(report or {"about": title}, ensure_ascii=False).replace('"', "&quot;")
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · NomadCeuticals</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="NomadCeuticals">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}"><meta property="og:image" content="{SITE}assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap">
<link rel="stylesheet" href="/assets/pages.css?v={ASSET_V}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
</head>
<body>
{HEADER}
<main class="wrap">
<nav class="crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
{body}
<footer>
<p>General information to help you find care, not medical advice. Clinic details change often: call before you go. In an emergency, call the local emergency number.</p>
<p><a href="/cities/">All cities</a> · <a href="/">Home</a> · <a href="/#medicines">Medicines</a> · <a href="/#help">Help now</a> · <a href="/about.html">About and how we check listings</a> · <a href="/about.html#privacy">Privacy</a> · <a href="#" onclick="return ncReport({rep})">Report a problem</a></p>
</footer>
</main>
</body>
</html>
"""
    return analytics.inject(doc, TAG)


# ---------- pages ----------

def clinic_page(p):
    code, city = p["city"], CITIES[p["city"]]
    s, L, C, A = p["services"], p["location"], p["contact"], p["access"]
    conds = [c for c in COND_ORDER if c in p["conditions"]]
    basis = {"site": t("svcSite"), "network": t("svcNetwork")}.get(s.get("basis"), t("svcThird"))

    def svc_item(k):
        v = s.get(k)
        cls, ic, txt = ("yes", "✓", basis) if v is True else ("no", "✕", t("svcNo")) if v is False else ("unk", "?", t("svcUnknown"))
        return f'<li><span class="ic {cls}" aria-hidden="true">{ic}</span><span><b>{esc(t("svc_" + k))}</b><small>{esc(txt)}</small></span></li>'

    yn = lambda v: t("yes") if v is True else t("no") if v is False else t("notConfirmed")
    addrs = address(p)
    facts = [
        (t("factAddress"), "\n".join(addrs) or t("addrUnknown")),
        (t("factWhere"), L.get("locationNote")), (t("factTransit"), L.get("nearestTransit")),
        (t("factHours"), p.get("hours") or t("hoursUnknown")),
        (t("factCost"), t("cost_" + A["cost"]) if A.get("cost") else t("notConfirmed")),
        (t("factFor"), ", ".join(t("focus_" + f) for f in p.get("populationFocus") or [])),
        (t("factWalkIn"), t("apptNeeded") if A.get("walkIn") is False else yn(A.get("walkIn"))),
        (t("factForeigners"), yn(A.get("foreignersAccepted"))),
        (t("factLanguages"), ", ".join(A.get("languages") or []) or t("notConfirmed")),
        (t("factRunBy"), t("runByNetwork", org=p["organization"], network=p["network"]) if p.get("network") else p["organization"]),
        (t("factType"), t("type_" + p["type"])),
    ]
    facts = [(k, v) for k, v in facts if v]
    actions = [f'<a class="btn primary" href="tel:{esc(tel(ph, code))}">{esc(t("call", phone=ph))}</a>' for ph in C.get("phone") or []]
    if C.get("line"):
        actions.append(f'<a class="btn" href="https://line.me/R/ti/p/{urllib.parse.quote(C["line"])}" rel="noopener">{esc(t("lineBtn", id=C["line"]))}</a>')
    if C.get("booking"):
        actions.append(f'<a class="btn" href="{esc(C["booking"])}" rel="noopener">{esc(t("book"))}</a>')
    if C.get("website"):
        actions.append(f'<a class="btn" href="{esc(C["website"])}" rel="noopener">{esc(t("website"))}</a>')
    if C.get("email"):
        actions.append(f'<a class="btn" href="mailto:{esc(C["email"])}">{esc(t("emailBtn"))}</a>')
    actions.append(f'<a class="btn" href="{esc(maps_link(p))}" rel="noopener">{esc(t("directions"))}</a>')
    V = p["verification"]
    srcs = "".join(f'<li><a href="{esc(x["url"])}" rel="noopener">{esc(x.get("title") or x["url"])}</a>'
                   f'{", " + esc(x["publisher"]) if x.get("publisher") else ""} (checked {esc(fmt_date(x.get("accessed")))})</li>' for x in p["sources"])
    name, n2 = pname(p), pname2(p)
    where = L.get("district") or L.get("area") or cname(code)
    body = f"""
<article>
<header class="head">
  <span class="eyebrow">{esc(" · ".join(COND_NAME[c] for c in conds))} · {esc(t("type_" + p["type"]))} · {esc(cname(code))}</span>
  <h1>{esc(name)}</h1>
  {f'<p class="sub">{esc(n2)}</p>' if n2 else ""}
  <div class="chips">{vpill(p)}{f'<span class="chip">{esc(p["network"])}</span>' if p.get("network") else ""}{f'<span class="chip">{esc(t("cost_" + A["cost"]))}</span>' if A.get("cost") else ""}</div>
  <div class="actions">{"".join(actions)}</div>
</header>
<section class="box"><h2>Services</h2>
  {"".join(f'<h3>{esc(COND_NAME[c])}</h3><ul class="svc">' + "".join(svc_item(k) for k in SVC_OF[c] if k in s) + "</ul>" for c in conds)}
  {f'<div class="note"><strong>{esc(t("aboutServices"))}</strong>{esc(s["note"])}</div>' if s.get("note") else ""}
  {f'<p style="margin-top:12px">{esc(p["notes"])}</p>' if p.get("notes") else ""}
</section>
<section class="box"><h2>Details</h2>
  <dl class="facts">{"".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in facts)}</dl>
</section>
{f'<div class="note"><strong>{esc(t("jurisdictionTitle"))}</strong>{esc(jnote(code))}</div>' if jnote(code) else ""}
<section class="box"><h2>{esc(t("verification"))}</h2>
  <p>{vpill(p)} Source checked {esc(fmt_date(V.get("sourceChecked")))}. {esc(t("confirmedWith"))}: {esc(t("verifiedOn", date=fmt_date(V["lastVerified"]), method=t("method_" + V["method"])) if V.get("lastVerified") and V.get("method") else t("notYet"))}.{f' {esc(t("nextCheck"))}: {esc(fmt_date(V["nextReviewDue"]))}.' if V.get("nextReviewDue") else ""}</p>
  <p>Not yet confirmed means the details come from the sources below, but nobody has checked them directly with this place yet. <a href="/about.html#methodology">How we check listings</a>.</p>
  <h3>Sources</h3><ul class="srcs">{srcs}</ul>
</section>
<p class="actions"><a class="btn" href="/cities/{slug(code)}/{conds[0]}/">More {esc(COND_NAME[conds[0]])} care in {esc(cname(code))}</a>
<a class="btn" href="/#provider/{esc(p["id"])}">Open in the interactive finder</a></p>
</article>"""
    a0 = addrs[0] if addrs else ""
    org = {"@context": "https://schema.org", "@type": "Hospital" if p["type"].endswith("hospital") else "MedicalClinic",
           "@id": SITE + f"clinics/{p['id']}/#place", "name": name, "url": C.get("website") or SITE + f"clinics/{p['id']}/",
           "address": {"@type": "PostalAddress", **({"streetAddress": a0} if a0 else {}), "addressLocality": L.get("city") or cname(code),
                       **({"addressRegion": L["province"]} if L.get("province") else {}), **({"postalCode": L["postcode"]} if L.get("postcode") else {}),
                       "addressCountry": L["country"]},
           "medicalSpecialty": [{"hiv": "InfectiousDisease", "adhd": "Psychiatric", "diabetes": "Endocrine"}[c] for c in conds]}
    if C.get("phone"):
        org["telephone"] = tel(C["phone"][0], code)
    if L.get("lat") is not None and L.get("lng") is not None:
        org["geo"] = {"@type": "GeoCoordinates", "latitude": L["lat"], "longitude": L["lng"]}
    if A.get("cost") == "free":
        org["isAccessibleForFree"] = True
    if n2:
        org["alternateName"] = n2
    offer = ", ".join(t("svc_" + k).lower() for c in conds for k in offered(p, c)[:3])
    desc = f"{name} in {where}, {cname(code)}: " + (f"{offer}. " if offer else f"{' and '.join(COND_NAME[c] for c in conds)} care. ") \
        + (f"Address, phone, hours and sources." if addrs or C.get("phone") else "Services, sources and how to check before you go.")
    crumbs = [("Home", "/"), ("Cities", "/cities/"), (cname(code), f"/cities/{slug(code)}/"),
              (COND_NAME[conds[0]], f"/cities/{slug(code)}/{conds[0]}/"), (name, None)]
    title = f"{name}, {cname(code)}"
    return page(f"clinics/{p['id']}/", title, desc, crumbs, body, [org], {"about": name, "id": p["id"]})


def card(p, cond):
    code = p["city"]
    addrs = address(p)
    where = ", ".join(x for x in [p["location"].get("district") or p["location"].get("area")] if x)
    svcs = [t("svc_" + k) for k in offered(p, cond)]
    phones = p["contact"].get("phone") or []
    n2 = pname2(p)
    return f"""<li class="card">
  <h3><a href="/clinics/{esc(p['id'])}/">{esc(pname(p))}</a></h3>
  <p class="meta">{esc(n2 + " · " if n2 else "")}{esc(t("type_" + p["type"]))}{esc(" · " + where if where else "")}</p>
  {f'<p class="meta">{esc(addrs[0])}</p>' if addrs else ""}
  <p class="svcs">{("<b>Lists:</b> " + esc(", ".join(svcs))) if svcs else "Services not confirmed yet: ask when you call."}</p>
  <div class="row">{vpill(p)}{f'<span class="chip">{esc(t("cost_" + p["access"]["cost"]))}</span>' if p["access"].get("cost") else ""}
    {f'<a href="tel:{esc(tel(phones[0], code))}">{esc(phones[0])}</a>' if phones else ""}
    {f'<a href="{esc(p["contact"]["website"])}" rel="noopener">Website</a>' if p["contact"].get("website") else ""}
    <a href="/clinics/{esc(p['id'])}/">Details and sources</a></div>
</li>"""


def city_cond_page(code, cond, plist):
    city = CITIES[code]
    head, sub = (x.format(city=cname(code), n=len(plist)) for x in TITLES[cond])
    note = city.get("notes", {}).get(cond)
    others = [c for c in COND_ORDER if c != cond and any(c in p["conditions"] for p in PROVIDERS if p["city"] == code)]
    plist = sorted(plist, key=lambda p: (p["verification"]["status"] != "verified", -len(offered(p, cond)), pname(p).lower()))
    body = f"""
<header class="head">
  <span class="eyebrow">{esc(COND_NAME[cond])} · {esc(cname(code))} · {esc(city["countryName"])}</span>
  <h1>{esc(head)}</h1>
  <p class="lede">{esc(sub)}, with addresses, phone numbers, hours and the sources for every detail.</p>
  <div class="actions"><a class="btn primary" href="/#providers/{code}/{cond}">Filter and search in the interactive finder</a></div>
</header>
{f'<div class="alert" role="note"><strong>{esc(t("pepTitle"))}</strong><p style="margin:4px 0 0">{esc(t("pepBody"))}</p></div>' if cond == "hiv" else ""}
{f'<div class="note"><strong>Good to know in {esc(cname(code))}</strong>{esc(note)} {note_src(city, cond)}</div>' if note else ""}
{f'<div class="note"><strong>{esc(t("jurisdictionTitle"))}</strong>{esc(jnote(code))}</div>' if jnote(code) else ""}
<div class="note"><strong>{esc(t("noneVerified", n=len(plist)) if not any(p["verification"]["status"] == "verified" for p in plist) else "Check before you go")}</strong>{esc(t("noneVerifiedBody"))}</div>
{crisis_html(code, True)}
<ul class="cards">{"".join(card(p, cond) for p in plist)}</ul>
{f'<section class="box"><h2>Other care in {esc(cname(code))}</h2><p>' + " · ".join(f'<a href="/cities/{slug(code)}/{c}/">{esc(TITLES[c][0].format(city=cname(code)))}</a>' for c in others) + "</p></section>" if others else ""}
"""
    desc = (f"{sub}. " + (note.split(". ")[0].rstrip(".") + "." if note else "")).strip()
    crumbs = [("Home", "/"), ("Cities", "/cities/"), (cname(code), f"/cities/{slug(code)}/"), (COND_NAME[cond], None)]
    items = [{"@type": "ListItem", "position": i + 1, "url": SITE + f"clinics/{p['id']}/", "name": pname(p)} for i, p in enumerate(plist)]
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": head, "numberOfItems": len(plist), "itemListElement": items}]
    return page(f"cities/{slug(code)}/{cond}/", head, desc[:300], crumbs, body, ld)


def city_page(code, by_cond):
    city = CITIES[code]
    tiles = "".join(f'<a class="tile" href="/cities/{slug(code)}/{c}/"><b>{esc(COND_NAME[c])}</b><span>{len(by_cond[c])} places · '
                    f'{esc(TITLES[c][0].format(city=cname(code)))}</span></a>' for c in COND_ORDER if by_cond.get(c))
    notes = "".join(f'<section class="box"><h2>{esc(COND_NAME[c])}</h2><p>{esc(city["notes"][c])} {note_src(city, c)}</p>'
                    + (f'<p><a href="/cities/{slug(code)}/{c}/">See the {len(by_cond[c])} places for {esc(COND_NAME[c])} care</a></p>' if by_cond.get(c)
                       else f'<p>No {esc(COND_NAME[c])} places listed in {esc(cname(code))} yet.</p>') + '</section>'
                    for c in COND_ORDER if (city.get("notes") or {}).get(c))
    gen = (city.get("notes") or {}).get("general")
    n = sum(len(v) for v in by_cond.values())
    total = len({p["id"] for v in by_cond.values() for p in v})
    head = f"Medicines and care in {cname(code)} for travellers"
    body = f"""
<header class="head">
  <span class="eyebrow">{esc(city["countryName"])}</span>
  <h1>{esc(head)}</h1>
  <p class="lede">{total} clinics and hospitals for HIV, ADHD and diabetes care in {esc(cname(code))}, plus the rules for bringing your medicines into {esc(city["countryName"])}.</p>
</header>
<div class="grid3">{tiles}</div>
{f'<div class="note"><strong>Before you go</strong>{esc(gen)} {note_src(city, "general")}</div>' if gen else ""}
{f'<div class="note"><strong>{esc(t("jurisdictionTitle"))}</strong>{esc(jnote(code))}</div>' if jnote(code) else ""}
{notes}
{crisis_html(code, False)}
<p class="actions"><a class="btn" href="/#city/{code}">Open the {esc(cname(code))} city guide (6 languages)</a></p>
"""
    desc = f"HIV, ADHD and diabetes care in {cname(code)}: {total} clinics and hospitals, plus rules for bringing medicines into {city['countryName']}."
    crumbs = [("Home", "/"), ("Cities", "/cities/"), (cname(code), None)]
    return page(f"cities/{slug(code)}/", head, desc, crumbs, body)


def cities_index(counts):
    regions = {}
    for code, c in CITIES.items():
        regions.setdefault(region_of(c["country"]), []).append(code)
    order = list(REGION_OF) + ["regionOther"]
    secs = "".join(f'<section class="region"><h2>{esc(t(rk))}</h2><ul class="citylist">' + "".join(
        f'<li><a href="/cities/{slug(x)}/">{esc(cname(x))}<span>{counts[x]}</span></a></li>' for x in sorted(regions[rk], key=cname)) + "</ul></section>"
        for rk in order if regions.get(rk))
    body = f"""
<header class="head">
  <span class="eyebrow">{len(CITIES)} cities · {len(PROVIDERS)} places</span>
  <h1>Care for travellers, city by city</h1>
  <p class="lede">Clinics and hospitals for HIV, ADHD and diabetes care, with the rules for bringing your medicines into each country. Every detail links to its source.</p>
</header>
{secs}"""
    desc = f"HIV, ADHD and diabetes clinics for travellers in {len(CITIES)} cities, with addresses, phone numbers and the rules for bringing medicines in."
    return page("cities/", "Care for travellers in " + str(len(CITIES)) + " cities", desc, [("Home", "/"), ("Cities", None)], body)


def main(out=None):
    out = out or os.path.join(ROOT, "public")
    urls = []

    def write(path, doc, lastmod):
        d = os.path.join(out, path)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)
        urls.append((SITE + path, lastmod))

    import hashlib
    global ASSET_V
    assets = shared_assets()
    ASSET_V = hashlib.sha1("".join(assets.values()).encode()).hexdigest()[:10]  # new URL whenever they change
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    for name, text in assets.items():
        open(os.path.join(out, "assets", name), "w", encoding="utf-8").write(text)
    globals()["HEADER"] = HEADER.replace("?v=1", "?v=" + ASSET_V)
    counts = {code: sum(1 for p in PROVIDERS if p["city"] == code) for code in CITIES}
    newest = lambda ps: max([p.get("updated") or "" for p in ps] + [RELEASE["released"]])
    write("cities/", cities_index(counts), newest(PROVIDERS))
    for code in CITIES:
        mine = [p for p in PROVIDERS if p["city"] == code]
        by_cond = {c: [p for p in mine if c in p["conditions"]] for c in COND_ORDER}
        write(f"cities/{slug(code)}/", city_page(code, by_cond), newest(mine))
        for c, plist in by_cond.items():
            if plist:
                write(f"cities/{slug(code)}/{c}/", city_cond_page(code, c, plist), newest(plist))
    for p in PROVIDERS:
        write(f"clinics/{p['id']}/", clinic_page(p), p.get("updated") or RELEASE["released"])
    print(f"pages: {len(urls)} ({len(CITIES)} cities, {sum(1 for u, _ in urls if '/clinics/' in u)} clinics)")
    return urls


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
