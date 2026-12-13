# Fuquay Fencing Pros — site

Static site. No build step, no runtime. Deploys to GitHub Pages.

## ⚠️ Before this goes live — replace these

Open `build.py`, edit the CONFIG block, re-run `python3 build.py`:

| Constant | Current placeholder | Replace with |
|---|---|---|
| `PHONE_TEXT` / `PHONE_TEL` | `(919) 276-8406` / `+19192768406` | CallRail NC tracking number |
| `GA4_ID` | `G-D8RTHW2GYN` | real GA4 measurement ID |
| `PIXEL_ID` | `28277699775183703` | real Meta Pixel ID |
| `WEBHOOK` | `https://fuquay-lead-relay.jacksonrsmith.workers.dev/` | Lead relay URL (Cloudflare Worker), never the Zapier hook |
| `DOMAIN` | `fuquayfencingpros.com` | final domain if different |

`PHONE_TEXT` / `PHONE_TEL` are set to the CallRail tracking number `(919) 276-8406` (`tel:+19192768406`). `GA4_ID` is set (`G-D8RTHW2GYN`); every page loads gtag with that measurement ID. `WEBHOOK` is set to the lead relay. Lead forms POST `application/x-www-form-urlencoded` fields to it (fullName, phone, email, address, zip, fenceType, timeline, source, pageSource, submittedAt, pageUrl), and the relay forwards them to the Zapier Catch Hook it keeps as a secret (see "Lead relay" below). Turn the Zap **On** so submissions are received. If `WEBHOOK` is blank, forms run in demo mode (success state + console log, no send). `PIXEL_ID` is set (`28277699775183703`); every page loads fbq with that Pixel ID.

## What's in here

- `index.html` — home
- `services/` — 4 service pages (vinyl first: it's the validated 70/mo term)
- `areas/` — 5 city pages, each with genuinely distinct local content
- `faq.html` — 8 Q&As with FAQPage schema
- `blog/` — guides index and articles (`blog/index.html`, `blog/{slug}/index.html`)
- `privacy.html` — required for Meta lead forms and business verification
- `terms.html` — terms and conditions, including SMS / text messaging terms
- `styles.css`, `main.js`, `sitemap.xml`, `robots.txt`, `CNAME`, `favicon.svg`
- `images/` — add `og-image.jpg` here (1200×630); pages already reference it

## What's different from the Summerville build

1. **A lead form on every page**, not just the home page. Each posts a `pageSource` so you know which page
   produced the lead.
2. **Analytics wired in** — GA4 + Meta Pixel, with `generate_lead` and `Lead` events on submit and
   `click_to_call` / `Contact` events on every phone link.
3. **Spam gates** — honeypot field, plus a drop when a submit never had a focus, input, or change on a
   form field and never had a click, touch, or keydown inside the form. Those drops log a
   `form_submit_dropped` GA4 event and `console.warn`. There is no time delay, so autofill-then-click
   still sends. Bot leads reaching your contractor is how you lose a contractor.
4. **Property address is a required field.** There is no separate zip input. The webhook `zip` is a ZIP
   after `NC` or `North Carolina` when one is there, otherwise the last 5-digit group starting with 27,
   otherwise the last 5-digit group, or `""`. Email is optional. Zip 27526 spans ~98 sq mi across two
   counties, so zip alone cannot qualify a lead here.
5. **Schema** — one shared business `@id` across all pages. Inner pages put that typed
   business inside Service, FAQPage, Article, or WebPage nodes. Every JSON-LD block has
   an `@type`. BreadcrumbList is on every page except the homepage. Every
   ListItem includes name, position, and an item URL.
6. **Real local content** per area page — ordinance specifics, the Wake/Harnett split, Cecil clay,
   red-clay staining, pollen timing.

## Deploy

Site files live at the repository root (`index.html`, `CNAME`, etc.). Repo:
https://github.com/JSmitty37/fuquay-fencing-pros

`python3 build.py` writes `site/`, then mirrors those files onto the repo root. Pages serves the root, not `site/`.

## Lead relay

The forms post to a Cloudflare Worker (`lead-relay/`), not to Zapier. The worker keeps the Zapier
Catch Hook URL as the secret `ZAPIER_HOOK_URL`, checks the request comes from this site
(`ALLOWED_ORIGINS`), drops posts with no phone or email, and forwards the same fields to Zapier.
Never commit a `hooks.zapier.com` URL: anything in this repo is public. The `secret-scan` workflow
(gitleaks, `.gitleaks.toml`) fails a push that contains one.

To deploy the worker: Cloudflare dashboard > Workers > `fuquay-lead-relay` > edit code (paste
`lead-relay/worker.js`), then Settings > Variables: `ZAPIER_HOOK_URL` as a **Secret**, plus
`ALLOWED_ORIGINS`. Or `npx wrangler deploy` inside `lead-relay/` and
`npx wrangler secret put ZAPIER_HOOK_URL`.

`build.py` also writes `a71fcdfabfa286138f9794efd2bc1478.txt` at the site root. The file body is the IndexNow key and nothing else. There is no `.nojekyll` file. GitHub Pages still runs Jekyll for a branch deploy, and Jekyll already copies that root `.txt` through, which is why `https://fuquayfencingpros.com/a71fcdfabfa286138f9794efd2bc1478.txt` is a public file. After `pages-build-deployment` succeeds on `main`, `.github/workflows/indexnow.yml` POSTs to IndexNow. It sends the HTML pages that changed in that commit, or every URL in `sitemap.xml` when the diff has no page URLs. A failed ping does not fail the Pages deploy. The key is public by design. No secret is required.

**GitHub Pages (admin click — API cannot enable this):** Settings → Pages →
Build and deployment → Source: **Deploy from a branch** → Branch **main** / folder **/ (root)** → Save.
Custom domain: `fuquayfencingpros.com` → Save. After DNS is green, enable **Enforce HTTPS**.

Default Pages URL after enable: `https://jsmitty37.github.io/fuquay-fencing-pros/`
Custom domain URL: `https://fuquayfencingpros.com/`

### Namecheap Advanced DNS (what GitHub Pages displays)

Remove any parking / default URL Redirect / conflicting `@` or `www` records first.

| Type | Host | Value | TTL |
|---|---|---|---|
| A Record | `@` | `185.199.108.153` | Automatic |
| A Record | `@` | `185.199.109.153` | Automatic |
| A Record | `@` | `185.199.110.153` | Automatic |
| A Record | `@` | `185.199.111.153` | Automatic |
| AAAA Record | `@` | `2606:50c0:8000::153` | Automatic |
| AAAA Record | `@` | `2606:50c0:8001::153` | Automatic |
| AAAA Record | `@` | `2606:50c0:8002::153` | Automatic |
| AAAA Record | `@` | `2606:50c0:8003::153` | Automatic |
| CNAME Record | `www` | `jsmitty37.github.io.` | Automatic |

## Content accuracy note

The ordinance figures on these pages (6 ft side/rear in corporate limits, 4 ft front, no maximum in the
ETJ, no permit required, 2-inch ground clearance) come from the Town of Fuquay-Varina's own Land
Development Ordinance and FAQ. Third-party fence-law aggregator sites list 8 ft for side/rear — **that is
wrong**. Pool barrier figures come from the 2018 NC Residential Code, Appendix V (AV105.2), as quoted by the
NC Office of the State Fire Marshal. The 2024 NC code was postponed, so the 2018 code is still in effect.
Re-verify before each content change; codes change.

**No invented reviews, ratings, years in business or job counts appear anywhere on this site.** Keep it
that way — add real ones when you have them.
