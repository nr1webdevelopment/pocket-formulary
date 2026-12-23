# NomadCeuticals

*Formerly Pocket Formulary. The GitHub repository and download URLs still use the `pocket-formulary` name.*

An open dataset of **HIV, ADHD and diabetes medicines** and **care providers in 10 cities** for the same three conditions. Free to download and reuse, with a source for every record and a verification status on every provider. The website is available in English, 简体中文, 繁體中文, Español, Português and ไทย.

| Dataset | Records | What's in it |
|---|---|---|
| Medicines | 124 | FDA-approved HIV (58), ADHD (25) and diabetes (41) medicines: brand and generic name, class, form, dosing, manufacturer, approval date |
| Providers | 166 | HIV (131), ADHD (19) and diabetes (19) providers. Local and English names, address, phone, hours, services, cost, sources and verification |
| Cities | 10 | Country, jurisdiction, dialling code, time zone, currency, local languages, and per-condition notes on local rules (e.g. which ADHD medicines are legal) |

| City | Code | HIV | ADHD | Diabetes | Total |
|---|---|---|---|---|---|
| Bangkok, Thailand | `bkk` | 38 | 6 | 5 | 49 |
| Shanghai, Mainland China | `sha` | 8 | 1 | 2 | 11 |
| Hong Kong SAR | `hkg` | 21 | 2 | 1 | 24 |
| Macau SAR | `mfm` | 2 | 2 | 2 | 3 |
| Taipei, Taiwan | `tpe` | 4 | 1 | 1 | 6 |
| Singapore | `sin` | 5 | 3 | 1 | 9 |
| San Francisco, USA | `sfo` | 15 | 1 | 3 | 19 |
| Los Angeles, USA | `lax` | 21 | 1 | 2 | 24 |
| Guadalajara, Mexico | `gdl` | 7 | 1 | 1 | 9 |
| Lisbon, Portugal | `lis` | 10 | 1 | 1 | 12 |

Some providers cover more than one condition, so condition counts add up to more than the total.

> **Mainland China, Hong Kong, Macau and Taiwan are four separate jurisdictions.** Each has its own laws, medicine regulator, approved and controlled medicine lists, prescription rules and health insurance. A medicine or service available in one may not be available, or legal, in another. Check the rules for the place you are in. (This note is in `data/cities.json` as `jurisdictionNotes` and shows on the website for those four cities.)

> **Provider data is not yet phone-verified.** Every provider record starts as `unverified`, meaning it comes from the provider's own website or an official government source but nobody has confirmed it directly yet. Check `verification.status` before relying on a record, and call ahead before visiting. This is not medical advice. If you need PEP, go to a clinic or hospital emergency department as soon as possible; PEP has to start within 72 hours.

## Download the latest data

Always-current files (they track the `main` branch):

| File | URL |
|---|---|
| Providers (JSON) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/providers.json |
| Providers (CSV) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/providers.csv |
| Medicines (JSON) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/medicines.json |
| Medicines (CSV) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/medicines.csv |
| Cities (JSON) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/cities.json |
| Cities (CSV) | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/cities.csv |
| Translations | `https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/i18n/ui.json` and `content.<lang>.json` |
| Manifest | https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/manifest.json |

- **Pinned versions:** each tagged release (e.g. `v1.0.0`) has a zip on the [Releases page](https://github.com/nr1webdevelopment/pocket-formulary/releases). Use these if you need data that won't change under you.
- **CDN:** the same files through jsDelivr, e.g. `https://cdn.jsdelivr.net/gh/nr1webdevelopment/pocket-formulary@main/dist/v1/providers.json`, or `@v1.0.0` for a pinned version.
- **Checking for updates:** fetch `manifest.json` and compare `version` or the `sha256` of each file.

```js
const res = await fetch("https://raw.githubusercontent.com/nr1webdevelopment/pocket-formulary/main/dist/v1/providers.json");
const { version, data } = await res.json();
const prep = data.filter(p => p.conditions.includes("hiv") && p.services.prep === true && p.verification.status !== "closed");
const adhdAdults = data.filter(p => p.conditions.includes("adhd") && p.services.adhdAssessmentAdults === true);
const hongKongHiv = data.filter(p => p.city === "hkg" && p.conditions.includes("hiv"));
```

## Medicines API

A free, read-only JSON API for the medicines data, with no key or sign-up. Every endpoint is a static file on nomadceuticals.com, served with CORS so browsers can call it from any website.

**Docs and live demo:** https://nomadceuticals.com/api/
**Base URL:** `https://nomadceuticals.com/api/v1`

| Endpoint | Returns |
|---|---|
| `GET /index.json` | API root: data version, counts, endpoint list |
| `GET /medicines.json` | Every medicine, summary fields |
| `GET /medicines/{id}.json` | One medicine, full record, plus related medicines in the same class |
| `GET /conditions.json` | `hiv`, `adhd`, `diabetes` with counts |
| `GET /conditions/{condition}.json` | Every medicine for one condition |
| `GET /classes.json` | Every drug class with its `id` |
| `GET /classes/{classId}.json` | Every medicine in one class, e.g. `diabetes-sglt2-inhibitor` |
| `GET /openapi.json` | OpenAPI 3.1 spec |

```js
const { data } = await (await fetch("https://nomadceuticals.com/api/v1/medicines/biktarvy.json")).json();
```

Responses share one wrapper: `apiVersion`, `dataVersion`, `released`, `license`, `attribution`, `disclaimer`, `links`, `count` (lists) and `data`. `/v1/` stays backwards compatible: fields can be added, never removed or renamed.

How it's built: `scripts/build_api.py` turns `dist/v1/medicines.json` into the files in `api/v1/` (plus the docs page `api/index.html`). `build_dist.py` runs it automatically, and CI fails if `api/` is out of date. The base URL comes from `apiBaseUrl` and `siteUrl` in `data/release.json`.

### Publishing the website (Hostinger)

nomadceuticals.com is hosted on Hostinger. Only the files in `public/` go online. Never upload the whole repository folder: it contains source data, scripts and private notes.

```bash
python3 scripts/build_dist.py && python3 scripts/build_site.py && python3 scripts/build_public.py
```

`public/` then holds the site, `otc-finder.html`, `api/`, `dist/`, `schema/`, the logos, a `404.html` and an `.htaccess` that turns on CORS for the API, redirects `www` and `http` to `https://nomadceuticals.com`, sets caching (HTML is revalidated on every visit, so a new deploy shows up straight away) and blocks source folders as a safety net.

- **Automatic (recommended):** on every push to `main`, `.github/workflows/deploy.yml` checks the data and publishes `public/` to the `public` branch. In Hostinger hPanel → Websites → Advanced → Git, connect this repository with branch `public` and an empty install path, turn on auto-deployment, and add the webhook URL it shows under GitHub → Settings → Webhooks.
- **By hand:** upload the *contents* of `public/` to `public_html` in Hostinger's File Manager, including the hidden `.htaccess`.

The PSY96 CBT study hub lives in its own repo (`nr1webdevelopment/psy96-cbt-study-hub`) and is also served at **nomadceuticals.com/stanfordpsy96/** (`/psy96` redirects there). The deploy workflow checks that repo out into `psy96-src/` and `scripts/build_public.py` copies only its pages (`index.html`, `es/`, `zh-hant/`, `ent/`); nothing else from that repo is published. The workflow also runs daily, so PSY96 changes go live within a day, or run it by hand (Actions → Build public site → Run workflow). Locally, the build uses the `Stanford PSY96 App/` folder if it's there.

Mental health crisis lines and emergency numbers for every country on the site are in `data/crisis-lines.json` (schema: `schema/crisis-lines.schema.json`). They appear under "If you're struggling" on the providers view and the city pages. Each line has a visitor-facing `note` and a `check` note for maintainers saying what still needs confirming. Re-check the numbers at least every 6 months.

The build also writes plain pages for search engines and sharing (`scripts/build_pages.py`): `/cities/`, one page per city, one per city and condition (e.g. `/cities/bangkok/hiv/`) and one per clinic (`/clinics/<id>/`), all listed in `sitemap.xml`. They're generated into `public/` only, not committed.

The build also copies the PHP backend from `server/`. That's `/report.php` for the "Report a problem" form, and `/admin/` for the admin dashboard: an inbox of reports and an editor for the provider listings that saves to GitHub. Setup and use: [docs/ADMIN.md](docs/ADMIN.md). Because the admin commits to `main`, and GitHub Actions commits rebuilt files after every push, **run `git pull` before you work on your Mac.**

## Medicine library (v2)

NomadCeuticals is growing into a library of all medicines, used as the single source of truth by the website, the API and other sites (the PSY96 CBT Study Hub and the ENT Study Hub). The library is **ingredient-centred**: one record per active ingredient (e.g. bupropion), with brand products in each country linked to it.

| | Records | Where |
|---|---|---|
| Ingredients | 116 | `data/library/ingredients/<id>.json` |
| Products (brands) | 182 | `data/library/products/<id>.json` |
| Conditions | 15 (HIV, hepatitis B, ADHD, depression, anxiety, postpartum depression, diabetes, and ENT conditions) | `data/library/conditions.json` |

What each ingredient records:

- **Approval status per country**, not one yes/no. US statuses: `approved`, `otc_monograph` (sold over the counter under an FDA monograph without individual approval), `not_approved` (may be approved elsewhere), `withdrawn`, `investigational`. The site and API turn this into a plain label such as "FDA approved" or "Not FDA approved · Approved in EU, Mexico".
- **Uses**, each marked `approved` (on the official label) or `off-label` (prescribed for it, but not on the label), with the products it comes from when it's only approved as part of a combination.
- **Controlled-substance schedules**, drug classes, synonyms, and official IDs: RxNorm RxCUI and FDA UNII (filled in by the "Look up official IDs" workflow).
- **Tier and review status**: `curated` records are written by a person; `basic` records (coming in phase 2) are imported automatically. Every record starts `unverified` until someone checks it against the official label.

**API v2** (`https://nomadceuticals.com/api/v2`): `/ingredients.json`, `/ingredients/{id}.json`, `/products.json`, `/products/{id}.json`, `/conditions.json`, `/conditions/{id}.json`, `/search.json` (compact index for search boxes) and `/openapi.json`. Bulk downloads in `dist/v2/` (`library.json`, `ingredients.csv`, `products.csv`). API v1 is unchanged and stays available.

Example: `GET /api/v2/ingredients/bupropion.json` returns bupropion as FDA approved for depression and used off-label for ADHD, with its brands Wellbutrin SR, Wellbutrin XL, Aplenzin, Zyban and Auvelity (with dextromethorphan).

The website searches the library too: searching "bupropion" shows it under "In the medicine library", and each ingredient has a page at `index.html#ingredient/<id>`.

## Data format

Each JSON file looks like `{ dataset, version, released, license, schema, count, data: [...] }`. Records follow the JSON Schemas in [`schema/`](schema/). The CSV files are the same records flattened (`location.district`, `services.prep`, …) for spreadsheets and the Framer CMS.

**Cities and IDs:** every provider has a `city` code (see the table above and `cities.json`). IDs are `<country>-<city>-<short-name>`, e.g. `th-bkk-pribta-clinic`, `hk-hkg-shc-chai-wan`, `us-sfo-city-clinic`. `name` and `location.address` are objects keyed by language (`en`, `th`, `zh-Hans`, `zh-Hant`, `es`, `pt`), holding the provider's own names only. We don't invent translations of official names.

**Provider conditions:** `conditions` lists what the provider is in the dataset for (`hiv`, `adhd`, `diabetes`), matching the medicines' `condition`. Which `services` keys a record has depends on it:

| Condition | Service keys |
|---|---|
| `hiv` | `hivTesting`, `prep`, `pep`, `art`, `stiTesting`, `genderAffirmingHormones` |
| `adhd` | `adhdAssessmentChildren`, `adhdAssessmentAdults`, `adhdMedication` |
| `diabetes` | `diabetesCare` (adults), `diabetesCareChildren`, `endocrinologist`, `insulinPump`, `cgm`, `diabetesEducation`, `diabeticFootCare` |

**Provider services** are `true` (offered), `false` (not offered) or `null` (not confirmed). `services.basis` says where that claim comes from:

- `site`: stated for this location
- `network`: stated for the whole network (e.g. all 31 BKK Pride Clinic sites, or every Hong Kong Social Hygiene Clinic), not for this site specifically
- `third_party`: taken from a directory or news report

**Verification status:**

| Status | Meaning |
|---|---|
| `unverified` | From an official or provider source, checked on `sourceChecked`, but not confirmed directly |
| `verified` | Confirmed with the provider by phone, email or visit on `lastVerified`. Due for re-check on `nextReviewDue` (every 90 days) |
| `needs_review` | Something may have changed; treat with caution |
| `closed` | No longer offers the listed services. Kept so IDs never get reused |

IDs (`th-bkk-…`, `us-lax-…`, medicine slugs) are stable and never reused.

## Repository layout

```
api/                      STATIC JSON API: generated by build_api.py, don't edit by hand
data/                     SOURCE DATA: edit these
  library/                v2 medicine library: conditions.json, ingredients/<id>.json, products/<id>.json
  hiv-medicines.csv  adhd-medicines.csv  diabetes-medicines.csv
  providers/<city>.json   one file per city (file names are listed in cities.json)
  cities.json             city metadata, local-rule notes, jurisdiction notes
  release.json            version + release date
i18n/
  ui.json                 website interface text, 6 languages
  content.<lang>.json     translations of notes, descriptions and other English content
schema/                   JSON Schemas for medicine, provider and city records (v2/: ingredient, product, condition)
dist/v1/                  PUBLISHED DATA: generated, don't edit by hand
assets/                   logo (SVG)
images/                   world-dots.json: the home page coverage map (land dots + city coordinates)
scripts/
  build_dist.py           data/ -> dist/v1/ (JSON, CSV, manifest), then runs build_api.py
  build_api.py            dist/v1/medicines.json -> api/v1/ (static API) + api/index.html (docs)
  build_library.py        data/library/ -> dist/v2/ + api/v2/
  validate_library.py     checks the library (schemas, references, consistency with v1)
  enrich_library.py       looks up RxNorm / openFDA IDs (runs in GitHub Actions)
  validate.py             checks sources + dist/ (CI runs this)
  mark_verified.py        record a phone/email verification
  site_data.py  build_site.py  template.html   website build (index.html, otc-finder.html, about.html, learn.html)
  learn_content.py        text and sources for the Learn page, in all six languages
  build_public.py         assembles public/ (what goes online) and runs build_pages.py
  build_pages.py          plain pages per city, condition and clinic for search engines
  otc_finder.html         OTC finder page source -> otc-finder.html (built by build_site.py)
  site_header.css/.js/.py the shared top bar, inlined into every page by the builds
server/                   PHP backend copied into the site root: report.php (report form), admin/ (inbox + listing editor)
docs/                     verification protocol notes, leads, ADMIN.md (admin dashboard setup)
index.html                the reference website (open in a browser)
otc-finder.html           OTC finder subpage (generated)
about.html, learn.html    About/Privacy and Learn pages (generated)
```

## Updating the data

```bash
python3 scripts/mark_verified.py th-bkk-swing-silom --by "Gary" --method phone --set pep=true walkIn=true
python3 scripts/build_dist.py
python3 scripts/validate.py
git commit -am "Verify SWING Silom" && git push
```

To publish a numbered release, bump `version` and `released` in `data/release.json`, add a `CHANGELOG.md` entry, rebuild, commit, then `git tag v1.1.0 && git push --tags`. GitHub Actions validates every push and attaches the files to the release.

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to verify a provider and how to add one.

## Website

`index.html` is a self-contained reference site (no server needed), in six languages: English, Simplified Chinese, Traditional Chinese, Spanish, Portuguese and Thai. The language follows the browser, can be changed from the menu at the top, and can be set in the link with `?lang=zh-Hant` (also `en`, `zh-Hans`, `es`, `pt`, `th`).

- **Medicines** (`index.html#biktarvy`): a profile for each medicine, linking to matching providers in the selected city. ADHD medicine pages flag Thai legal status when Bangkok is selected.
- **Providers** (`index.html#providers/hkg/hiv`, `#providers/lis/adhd`, `#providers/sfo/diabetes`): a city picker, condition tabs, service filters and search. Each city shows its local notes; Shanghai, Hong Kong, Macau and Taipei also show the four-jurisdictions note. HIV has a PEP shortcut. Each provider page (`index.html#provider/th-bkk-pribta-clinic`) has tap-to-call with the right country code, LINE where available, directions, a service checklist, verification status, sources and a "report a problem" link.

- **OTC finder** (`otc-finder.html`, live at https://nomadceuticals.com/otc-finder.html): pick one or more symptoms and see everyday over-the-counter medicines, each with its US brand, the active ingredient, a safety note, and common brands plus a local "ask for" name in Thailand, mainland China, Hong Kong/Macau, Mexico and Peru. In the same six languages as the main site; the language follows the picker in the top bar. Source: `scripts/otc_finder.html` (the data is inline in the page, in English); translations in `i18n/otc/<lang>.json` (English text → translation; anything missing falls back to English; brand names and "Ask for" names stay as they are in each country; Traditional Chinese was converted from Simplified, Hong Kong style). `build_site.py` fills in the logo and writes `otc-finder.html`. Linked from the top bar.

**One header on every page:** the black top bar (logo, Medicines, Providers, OTC finder, text size, language) is defined once in `scripts/site_header.css` + `scripts/site_header.js`; `scripts/site_header.py` inlines it into the home page, `otc-finder.html`, `api/index.html` and `404.html` at build time. To add or rename a menu item, edit `NAV` in `site_header.js` (label in `i18n/ui.json`) and rebuild. Text size and language choices carry across pages; on the API docs and 404 page (English only) the language choice relabels the bar.

**Logo, icons and the home page map:** the logo is in `assets/`: `logo.svg` (full lockup with tagline), `logo-mark.svg` (compass mark with N/E/S/W), `logo-icon.svg` (mark without letters, used as the favicon) and `logo-bar.svg` (icon + wordmark, used in the top bar). All are vector, with text converted to outlines. Favicons are real files in `assets/favicon/` (ICO, PNG 48–512, SVG and a 180px apple-touch-icon, made from `logo-icon.svg` on a white circle so it shows on dark backgrounds too); the build copies them to the site root, because Google Search only shows a favicon it can fetch as a PNG/ICO file at a stable URL. Interface icons come from [Lucide](https://lucide.dev) (ISC licence): the ones the site uses are copied into `scripts/icons.json`; to add one, copy its inner SVG markup from the `lucide-static` package into that file under its Lucide name and use `ic("name")` in `scripts/template.html`. The home page map (`images/world-dots.json`) is a dot grid of the world's land (Natural Earth, public domain) plus a `cities` list of `[lat, lng]` for the pins: **when you add a city, add its coordinates there** (the build prints a note for any city without them, and that city just has no pin).

Generic medicine names, brand names and providers' official names are left untranslated. All other translations were machine-produced and still need review by native speakers. Corrections to `i18n/` are welcome.

Rebuild after any data change:

```bash
python3 scripts/site_data.py     # medicines -> data/drugs.json
python3 scripts/build_dist.py    # providers + medicines -> dist/v1/
python3 scripts/build_site.py    # -> index.html
```

The medicine CSVs in `data/` can also be imported straight into the Framer CMS.

## Sources

- **HIV medicines:** [NIH HIVinfo, FDA-Approved HIV Medicines](https://hivinfo.nih.gov/understanding-hiv/fact-sheets/fda-approved-hiv-medicines)
- **ADHD and diabetes medicines:** compiled list. Check entries against [Drugs@FDA](https://www.accessdata.fda.gov/scripts/cder/daf/).
- **Providers:** each record lists its own sources: the provider's website, government health department pages (e.g. BMA, Hong Kong Department of Health, SF and LA County public health, Singapore HPB, Portugal SNS, Jalisco and Mexico health services) and, where noted, directories or news reports.
- **City notes:** each city in `data/cities.json` lists the sources for its notes in `noteSources`.

## License

Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. See [LICENSE.md](LICENSE.md).
