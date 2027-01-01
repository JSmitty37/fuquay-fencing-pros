#!/usr/bin/env python3
"""
Fuquay Fencing Pros — static site generator.
Every page gets: its own lead form, analytics hooks, honeypot, schema, breadcrumbs.
Swap the CONFIG block and re-run to retarget the whole site.
"""
import os, shutil, html, json, re, zlib

# ============================== CONFIG — SWAP THESE ==============================
BRAND        = "Fuquay Fencing Pros"
BRAND_L1     = "Fuquay"
BRAND_L2     = "Fencing Pros"
DOMAIN       = "fuquayfencingpros.com"
BASE         = f"https://{DOMAIN}"
GA4_ID       = "G-D8RTHW2GYN"
PIXEL_ID     = "28277699775183703"       # Meta Pixel ID
WEBHOOK      = "https://fuquay-lead-relay.jacksonrsmith.workers.dev/"  # Cloudflare lead relay; it holds the Zapier hook as a secret. Never put a hooks.zapier.com URL here.
CITY         = "Fuquay-Varina"
STATE        = "NC"
OUT          = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
# Public IndexNow key (https://www.indexnow.org/documentation). The file
# /<key>.txt must contain this exact string. Already served at the site root.
INDEXNOW_KEY = "a71fcdfabfa286138f9794efd2bc1478"
# ================================================================================

BIZ_ID = f"{BASE}/#business"

SERVICES = [
    ("vinyl-fences",           "Vinyl Fences",                    "Vinyl Fence Installation Quotes"),
    ("wood-privacy-fences",    "Wood &amp; Privacy Fences",       "Wood &amp; Privacy Fence Installation Quotes"),
    ("aluminum-pool-fences",   "Aluminum &amp; Pool-Code Fences", "Aluminum &amp; Pool-Code Fence Installation Quotes"),
    ("chain-link-fences",      "Chain Link Fences",               "Chain Link Fence Installation Quotes"),
]
# Linked from the homepage and the service pages, not the site-wide footer or the area pages.
REPAIR_PAGE = ("fence-repair", "Fence Repair", "Fence Repair &amp; Replacement Quotes")
AREAS = [
    ("fuquay-varina", "Fuquay-Varina", "27526"),
    ("holly-springs", "Holly Springs", "27540"),
    ("angier",        "Angier",        "27501"),
    ("willow-spring", "Willow Spring", "27592"),
    ("garner",        "Garner",        "27529"),
]

# --------------------------------------------------------------------------- head
def head(title, desc, canon, depth, extra_ld="", og_type="website", extra_meta=""):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<link rel="canonical" href="{canon}" />
<meta name="robots" content="index, follow" />
<meta name="theme-color" content="#14281d" />
<meta property="og:type" content="{og_type}" />
<meta property="og:site_name" content="{BRAND}" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:url" content="{canon}" />
<meta property="og:image" content="{BASE}/images/og-image.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{html.escape(OG_ALT, quote=True)}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{title}" />
<meta name="twitter:description" content="{desc}" />
{extra_meta}<link rel="icon" href="{up}favicon.svg" type="image/svg+xml" />
<link rel="stylesheet" href="{up}styles.css" />
{extra_ld}
<!-- GA4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
<script>
  window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
  gtag('js',new Date());gtag('config','{GA4_ID}');
</script>
<!-- Meta Pixel -->
<script>
!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,
document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init','{PIXEL_ID}');fbq('track','PageView');
</script>
</head>
<body>
<a class="skip-link" href="#quote">Skip to free estimate form</a>
"""

MARK = ('<svg class="brand-mark" width="34" height="34" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
        '<g fill="currentColor"><path d="M3 14l3-4 3 4v15H3z"/><path d="M11 14l3-4 3 4v15h-6z"/>'
        '<path d="M19 14l3-4 3 4v15h-6z"/><rect x="1" y="18" width="30" height="2.4"/>'
        '<rect x="1" y="24" width="30" height="2.4"/></g></svg>')

def header(depth):
    up = "../" * depth
    home = "/" if depth else "#top"
    return f"""<header class="site-header" id="top">
<div class="container header-inner">
  <a class="brand" href="{home}" aria-label="{BRAND} home">{MARK}
    <span class="brand-text"><span class="brand-line1">{BRAND_L1}</span> <span class="brand-line2">{BRAND_L2}</span></span></a>
  <nav class="main-nav" aria-label="Primary">
    <a href="{up}services/vinyl-fences.html">Vinyl</a>
    <a href="{up}services/wood-privacy-fences.html">Wood</a>
    <a href="{up}services/aluminum-pool-fences.html">Pool Fences</a>
    <a href="{up}areas/fuquay-varina.html">Service Area</a>
    <a href="{up}faq.html">FAQ</a>
    <a href="{up}blog/">Blog</a>
  </nav>
  <div class="header-actions">
    <a class="btn btn-primary btn-sm" href="#quote">Free Estimate</a>
    <button class="nav-toggle" aria-label="Toggle menu" aria-expanded="false" aria-controls="mobile-nav"><span></span><span></span><span></span></button>
  </div>
</div>
<nav class="mobile-nav" id="mobile-nav" aria-label="Mobile">
  <a href="{up}services/vinyl-fences.html">Vinyl Fences</a>
  <a href="{up}services/wood-privacy-fences.html">Wood &amp; Privacy</a>
  <a href="{up}services/aluminum-pool-fences.html">Aluminum &amp; Pool-Code</a>
  <a href="{up}services/chain-link-fences.html">Chain Link</a>
  <a href="{up}areas/fuquay-varina.html">Service Area</a>
  <a href="{up}faq.html">FAQ</a>
  <a href="{up}blog/">Blog</a>
  <a class="mobile-nav-cta" href="#quote">Get a Free Estimate</a>
</nav>
</header>
"""

def crumbs(depth, trail, current_url=None):
    """trail: list of (label, href|None). Visible breadcrumbs + BreadcrumbList JSON-LD.

    Every ListItem includes name, position, and item as a URL string, including
    the current page. The last trail entry with no href is that page; its item
    is current_url (the canonical). A visible label with no page, such as
    "Service Area", stays in the nav and is left out of the JSON-LD. Fewer than
    two URL-backed crumbs emits no BreadcrumbList (the homepage omits it).
    """
    if not trail:
        return "", ""
    up = "../" * depth
    parts = [f'<a href="/">Home</a>']
    items = [{"name": "Home", "url": f"{BASE}/"}]
    last = len(trail) - 1
    for i, (label, href) in enumerate(trail):
        if href:
            parts.append(f'<a href="{up}{href}">{label}</a>')
            items.append({"name": label, "url": f"{BASE}/{href}"})
        else:
            parts.append(f'<span aria-current="page">{label}</span>')
            if i == last and current_url:
                items.append({"name": label, "url": current_url})
    nav = ('<nav class="crumbs" aria-label="Breadcrumb"><div class="container">'
           + ' <span class="sep">/</span> '.join(parts) + '</div></nav>')
    kept = [it for it in items if it.get("url")]
    if len(kept) < 2:
        return nav, ""
    li = []
    for i, it in enumerate(kept, 1):
        name = json.dumps(it["name"], ensure_ascii=False)
        url = json.dumps(it["url"], ensure_ascii=False)
        li.append(f'{{"@type":"ListItem","position":{i},"name":{name},"item":{url}}}')
    # A list-level name keeps Search Console from labeling the list "Unnamed item".
    list_name = json.dumps(f'{kept[-1]["name"]} breadcrumbs', ensure_ascii=False)
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org",'
          '"@type":"BreadcrumbList","name":' + list_name + ',"itemListElement":[' + ",".join(li) + ']}</script>')
    return nav, ld

def _form_anchor(page_source):
    """Stable heading id. Pages that already shipped keep their existing ids."""
    pinned = {
        "home": 7031,
        "faq": 1490,
        "services/vinyl-fences": 444,
        "services/wood-privacy-fences": 3930,
        "services/aluminum-pool-fences": 6018,
        "services/chain-link-fences": 5973,
        "areas/fuquay-varina": 5179,
        "areas/holly-springs": 9683,
        "areas/angier": 9328,
        "areas/willow-spring": 2443,
        "areas/garner": 8371,
    }
    if page_source in pinned:
        return pinned[page_source]
    return zlib.crc32(page_source.encode("utf-8")) % 9999

def form(page_source, heading="Get Your Free Fence Estimate", depth=0):
    up = "../" * depth
    qid = _form_anchor(page_source)
    return f"""<section class="section quote" id="quote" aria-labelledby="q-{qid}">
<div class="container quote-inner">
  <div class="quote-intro">
    <p class="eyebrow eyebrow-light">Free Estimate</p>
    <h2 id="q-{qid}">{heading}</h2>
    <p>Tell us about your project and we'll follow up about a free, no-obligation estimate.
       The form takes about a minute.</p>
    <ul class="quote-points">
      <li>Free on-site measurement</li>
      <li>No obligation, no pressure</li>
      <li>Serving {CITY} and nearby</li>
    </ul>
  </div>
  <div class="quote-form-wrap">
    <form class="lead-form" data-lead-form data-page-source="{page_source}" novalidate>
      <div class="field"><label for="n-{page_source}">Full Name</label>
        <input type="text" id="n-{page_source}" name="fullName" autocomplete="name" required /></div>
      <div class="field"><label for="p-{page_source}">Phone</label>
        <input type="tel" id="p-{page_source}" name="phone" autocomplete="tel" inputmode="tel" required /></div>
      <div class="field"><label for="e-{page_source}">Email</label>
        <input type="email" id="e-{page_source}" name="email" autocomplete="email" /></div>
      <div class="field"><label for="a-{page_source}">Street address and ZIP</label>
        <input type="text" id="a-{page_source}" name="address" autocomplete="address-line1" placeholder="Street address and ZIP where the fence would go" required />
        <span class="hint">Include the ZIP in this address. 27526 covers a lot of ground &mdash; the street and ZIP tell us if we can reach you.</span></div>
      <div class="field-row">
        <div class="field"><label for="f-{page_source}">Fence Type</label>
          <select id="f-{page_source}" name="fenceType" required>
            <option value="" disabled selected>Choose one&hellip;</option>
            <option>Vinyl</option><option>Wood</option><option>Aluminum</option>
            <option>Chain Link</option><option>Not sure yet</option></select></div>
        <div class="field"><label for="t-{page_source}">Timeline</label>
          <select id="t-{page_source}" name="timeline" required>
            <option value="" disabled selected>Choose one&hellip;</option>
            <option>ASAP</option><option>1-3 months</option><option>Just getting quotes</option></select></div>
      </div>
      <!-- honeypot: hidden from humans, irresistible to bots -->
      <div class="hp" aria-hidden="true"><label for="co-{page_source}">Company</label>
        <input type="text" id="co-{page_source}" name="company" tabindex="-1" autocomplete="off" /></div>
      <button type="submit" class="btn btn-primary btn-block btn-lg">Get My Free Estimate</button>
      <p class="consent">By submitting, you agree to be contacted by {BRAND} by call or text at the number provided about your request. Msg &amp; data rates may apply. Reply STOP to opt out. See our <a href="{up}terms.html">Terms</a> and <a href="{up}privacy.html">Privacy Policy</a>.</p>
      <div class="form-status form-success" role="status" hidden>
        <strong>Thanks! Your request was sent.</strong>
        <span>We'll follow up about your project.</span></div>
      <div class="form-status form-error" role="alert" hidden>
        Something went wrong. Please check your details and try again.</div>
    </form>
  </div>
</div></section>
"""

def footer(depth):
    up = "../" * depth
    svc = " &middot; ".join(f'<a href="{up}services/{s}.html">{n}</a>' for s, n, _ in SERVICES)
    ar  = " &middot; ".join(f'<a href="{up}areas/{s}.html">{n}</a>' for s, n, _ in AREAS)
    return f"""<footer class="site-footer">
<div class="container footer-inner">
  <div class="footer-brand">
    <span class="brand-text"><span class="brand-line1">{BRAND_L1}</span><span class="brand-line2">{BRAND_L2}</span></span>
    <p class="footer-tag">{BRAND} connects homeowners with independent local fence contractors.</p>
  </div>
  <div class="footer-col"><h2 class="footer-h">Free Estimate</h2>
    <p class="footer-hours">Tell us about your project online. It takes about a minute.</p>
    <p><a class="btn btn-primary btn-sm" href="#quote">Get a Free Estimate</a></p></div>
  <div class="footer-col"><h2 class="footer-h">Fence Services</h2><p>{svc}</p>
    <p><a href="{up}faq.html">Fence FAQ</a> &middot; <a href="{up}blog/">Blog</a></p></div>
  <div class="footer-col"><h2 class="footer-h">Service Area</h2><p>{ar}</p>
    <p class="footer-zip">27526 &middot; 27540 &middot; 27501 &middot; 27592 &middot; 27529</p></div>
</div>
<div class="footer-bottom"><div class="container footer-bottom-inner">
  <p>&copy; <span id="year">2026</span> {BRAND}. All rights reserved.</p>
  <p><a href="{up}privacy.html">Privacy Policy</a> &middot; <a href="{up}terms.html">Terms</a></p>
</div></div>
</footer>
<a class="mobile-cta-bar" href="#quote">Get a Free Estimate</a>
<script src="{up}main.js" defer></script>
</body></html>
"""

def _biz_node():
    """Typed business node for @id references. No street or postal address."""
    return {
        "@type": "HomeAndConstructionBusiness",
        "@id": BIZ_ID,
        "name": BRAND,
        "url": f"{BASE}/",
        "areaServed": [{"@type": "City", "name": f"{n}, NC"} for _, n, _ in AREAS],
    }

def biz_ld():
    # No PostalAddress: a Fuquay-Varina 27526 address would imply a public location.
    # Keep @id, name, url, and areaServed. No telephone: the site is form-only.
    areas = ",".join(f'{{"@type":"City","name":"{n}, NC"}}' for _, n, _ in AREAS)
    # Names are stored with HTML entities for the visible nav. JSON-LD needs the raw "&".
    offers = ",".join(
        f'{{"@type":"Offer","itemOffered":{{"@type":"Service","name":"{html.unescape(h)}"}}}}'
        for _, _, h in SERVICES)
    return f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"HomeAndConstructionBusiness",
"@id":"{BIZ_ID}","name":"{BRAND}","url":"{BASE}/",
"image":"{BASE}/images/og-image.jpg",
"description":"Free fence estimates in {CITY}, NC and southern Wake County, connecting homeowners with an independent local fence contractor. Vinyl, wood privacy, aluminum pool and chain link fencing.",
"areaServed":[{areas}],
"hasOfferCatalog":{{"@type":"OfferCatalog","name":"Fence Quotes from Independent Local Pros","itemListElement":[{offers}]}}}}
</script>"""

OG_ALT = "Cedar privacy fence with a matching gate in a backyard"

# On-page photos: (file stem, alt). Each stem has a 560x294 .jpg and .webp in images/.
PHOTOS = {
    "cedar": ("cedar-privacy-fence-gate-560", OG_ALT),
    "board-on-board": ("board-on-board-wood-fence-560",
                       "Board-on-board wood privacy fence with a top cap"),
    "aluminum-pool": ("black-aluminum-pool-fence-560",
                      "Black aluminum fence around a backyard lawn and pool"),
}
# Pages that get a photo other than the cedar one. None means no photo (no real vinyl photo yet).
SERVICE_PHOTO = {"wood-privacy-fences": "board-on-board", "aluminum-pool-fences": "aluminum-pool",
                 "vinyl-fences": None}

def content_img(depth, lazy, photo="cedar"):
    """Photo shown after the page body (lazy). photo=None renders nothing."""
    if photo is None:
        return ""
    up = "../" * depth
    loading = "lazy" if lazy else "eager"
    stem, alt = PHOTOS[photo]
    return (
        # Shown at most 280px wide, so serve a 560px (2x) copy of the photo. og-image.jpg stays
        # the 1200x630 social image.
        f'<figure class="content-figure"><picture>'
        f'<source type="image/webp" srcset="{up}images/{stem}.webp" />'
        f'<img class="content-img" src="{up}images/{stem}.jpg" '
        f'alt="{html.escape(alt, quote=True)}" width="560" height="294" '
        f'loading="{loading}" decoding="async" /></picture></figure>'
    )

HERO_ALT = ("Cedar privacy fence with a matching gate in a grassy residential yard, "
            "with trees behind it")
HERO_SRCSET = "images/fence-hero-1200.webp 1200w, images/fence-hero-1920.webp 1920w"
# Preload the hero photo so the browser fetches it before the CSS is parsed (it is the LCP element).
HERO_PRELOAD = (f'<link rel="preload" as="image" type="image/webp" href="images/fence-hero-1200.webp" '
                f'imagesrcset="{HERO_SRCSET}" imagesizes="100vw" fetchpriority="high" />\n')

def hero_photo():
    """Homepage hero background photo: full width, eager, high priority."""
    return (
        f'<img class="hero-bg-img" src="images/fence-hero-1200.webp" srcset="{HERO_SRCSET}" sizes="100vw" '
        f'alt="{html.escape(HERO_ALT, quote=True)}" width="1920" height="1080" '
        'loading="eager" fetchpriority="high" decoding="async" />'
    )

def related_links(depth, pairs):
    """pairs: (site-root path, label). Empty list renders nothing."""
    if not pairs:
        return ""
    up = "../" * depth
    bits = " &middot; ".join(
        f'<a href="{up}{href}">{html.escape(label, quote=False)}</a>' for href, label in pairs)
    return f'<p class="prose-cross">Related reading: {bits}</p>'

def cta_actions(extra_class=""):
    """Estimate anchor. extra_class is a button-size class such as btn-lg."""
    size = f" {extra_class}" if extra_class else ""
    return f'<a class="btn btn-primary{size}" href="#quote">Get My Free Estimate</a>'

def cta_band():
    """Mid-page conversion band. Light, no proof claims."""
    return f"""<section class="section cta-band" aria-labelledby="mid-cta-heading">
  <div class="container cta-band-inner">
    <div class="cta-copy">
      <p class="eyebrow">Free Estimate</p>
      <h2 id="mid-cta-heading">Ready for a free fence estimate?</h2>
      <p>Tell us the street address, including the ZIP, and a little about the project.
         We'll follow up and connect you with a local fence pro for a no-obligation visit.</p>
    </div>
    <div class="cta-actions">{cta_actions("btn-lg")}</div>
  </div>
</section>
"""

def inline_cta():
    """In-article estimate link. Same-page #quote form."""
    return f"""<aside class="inline-cta" aria-label="Free estimate">
  <p>Want a free estimate for your yard? Share the project in the form below. No obligation.</p>
  <div class="inline-cta-actions">{cta_actions()}</div>
</aside>"""

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

# =============================== PAGE CONTENT ===============================

SERVICE_BODY = {
"fence-repair": ("""
<h2>Should you repair your fence or replace it?</h2>
<p>It comes down to two things: how much of the fence is bad, and whether the posts are still solid. A local fence
pro has to see it to say for sure, but this table is a good place to start.</p>
<div class="table-scroll"><table class="mini-table">
  <thead><tr><th>Part</th><th>Often a repair</th><th>Often a new fence</th></tr></thead>
  <tbody>
    <tr><td>Boards or panels</td><td>A few are cracked, loose, or missing</td><td>Most are rotted, warped, or brittle</td></tr>
    <tr><td>Posts</td><td>One or two lean or wobble</td><td>Posts are soft or loose all down the line</td></tr>
    <tr><td>Gate</td><td>It sags or won't latch</td><td>The gate, its posts, and much of the fence are failing</td></tr>
  </tbody>
</table></div>
<p>If you're in the middle, ask for both prices: one to fix it and one to replace it.</p>
<h2>Why is my fence leaning?</h2>
<p>Start with the posts. Wood in the ground tends to rot worst at or just below the ground line
(<a href="https://research.fs.usda.gov/download/treesearch/25692.pdf" rel="noopener">USDA Forest Service</a>),
so a post can look fine up top and still be failing. Red clay adds to it, because a hole in clay can hold water
around the post. Our <a href="../blog/piedmont-red-clay-fence-posts/">red clay guide</a> explains why.</p>
<p>Two quick checks you can do without digging:</p>
<ul class="prose-list">
  <li><strong>Push on the post.</strong> If it moves at the ground, the post is loose or broken down there.</li>
  <li><strong>Press a screwdriver into the wood at the ground line.</strong> If it sinks in easily, the wood is
      likely rotting.</li>
</ul>
<h2>Common fence problems and what to ask about</h2>
<ul class="prose-list">
  <li><strong>A leaning post.</strong> If the wood is solid, ask about resetting it. If it's soft, ask about a new
      post rated for ground contact. The tag may say UC4A
      (<a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service</a>).</li>
  <li><strong>Broken boards, rails, or panels.</strong> Ask if the same style and size is still sold. New wood won't
      match old wood right away.</li>
  <li><strong>A sagging gate.</strong> Ask if the problem is the hinges, the gate frame, or the post that holds it.</li>
  <li><strong>Storm damage.</strong> Take photos before anything is moved. Then check if only the panels broke, or the
      posts did too.</li>
</ul>
<h2>Do today's fence rules apply to a new fence?</h2>
<p>Plan on it. The Town says you don't need a permit to install a fence inside town limits or the ETJ
(<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>), but it still has rules
for height, placement, and materials. A front yard fence can be up to 4 feet and can't be solid
(<a href="https://online.flippingbook.com/view/1031340238/220/" rel="noopener">Land Development Ordinance, Sec. 9-1303</a>).
A side or back yard fence can be up to 6 feet inside town limits, with no maximum in the ETJ
(<a href="https://online.flippingbook.com/view/1031340238/221/" rel="noopener">same section, next page</a>).</p>
<p>If your old fence breaks those rules, don't assume you can put the same one back. The Town has separate rules for
fixing and rebuilding older structures that don't meet today's code, and they depend on how much is damaged
(<a href="https://online.flippingbook.com/view/1031340238/396/" rel="noopener">Sec. 9-1503</a>). That section doesn't
mention fences by name, so ask the Town's planning staff first.</p>
<p>If you have an HOA, get its approval in writing before the new fence goes up. Our
<a href="../blog/hoa-fence-approval-fuquay-varina/">HOA approval guide</a> walks through the steps.</p>
<h2>Call 811 before new posts go in</h2>
<p>A new post means digging, even for a small repair. State law says to give at least 3 working days' notice before
you dig (<a href="https://www.fuquay-varina.org/315/Call-Before-You-Dig" rel="noopener">Town: Call Before You Dig</a>).
The call gets public utility lines marked, but not private lines you put in yourself
(<a href="https://nc811.org/" rel="noopener">NC 811</a>).
Ask the fence pro who will make that call.</p>
<h2>What happens to the old fence?</h2>
<p>Ask if the price covers pulling the old posts, digging out old concrete, and hauling it all away. Don't burn old
treated boards. From the late 1970s until 2004, most treated wood was made with a mix that contains arsenic. Used treated
wood must not be burned in open fires
(<a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service</a>).</p>
<h2>What to have ready for a quote</h2>
<ul class="prose-list">
  <li>Photos of the bad spots, plus one of the whole fence line</li>
  <li>A rough count of bad posts and sections</li>
  <li>The fence type and height, and its age if you know it</li>
  <li>Any gates that stick, sag, or won't latch</li>
</ul>
<p>Then <a href="#quote">send your address in the form below</a>. We'll check whether a local fence pro can take the job.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a></li>
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a></li>
  <li><a href="https://online.flippingbook.com/view/1031340238/396/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1503</a></li>
  <li><a href="https://research.fs.usda.gov/download/treesearch/25692.pdf" rel="noopener">USDA Forest Service, Wood Preservation</a></li>
  <li><a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service, Guidelines for selection and use of pressure-treated wood</a></li>
  <li><a href="https://www.fuquay-varina.org/315/Call-Before-You-Dig" rel="noopener">Town of Fuquay-Varina: Call Before You Dig</a></li>
  <li><a href="https://nc811.org/" rel="noopener">NC 811</a></li>
</ul>
""", "Leaning post, rotted boards, or a sagging gate in Fuquay-Varina? See when to repair or replace, then get matched with a local fence pro. Free quotes."),

"vinyl-fences": ("""
<h2>Why people pick vinyl in Fuquay-Varina</h2>
<p>Most people who pick vinyl want a fence they never have to paint or stain. The trade-off is heat and sun.
July's normal high here is about 91&deg;F, based on 1991&ndash;2020 normals for Raleigh-Durham
(<a href="https://www.weather.gov/rah/ClimateNormals1991-2020" rel="noopener">National Weather Service Raleigh</a>).
A long vinyl run that faces south or west takes the most sun, so ask the fence pro whether the vinyl has UV
protection and what the maker's warranty covers for fading and warping.</p>
<h2>White vinyl and red clay</h2>
<p>North Carolina's state soil is Cecil, a red Piedmont soil
(<a href="https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf" rel="noopener">NC state soil guide</a>).
The USDA says its red color comes from iron
(<a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA Cecil soil series</a>).
When rain splashes bare clay onto a white fence, the bottom of the fence is the first part to look orange,
most of all on a new lot or next to a mulch bed where soil is still bare.</p>
<p>Two habits help:</p>
<ul class="prose-list">
  <li><strong>Get something growing along the fence line.</strong> Grass or mulch cuts down on splash.</li>
  <li><strong>Use a cleaner made for vinyl, not a pressure washer on full blast.</strong> Check the fence maker's
      care guide first. High pressure can scar some panels.</li>
</ul>
<p>Pine pollen also coats fences in spring. Wash after it drops, not during.</p>
<h2>Vinyl styles to choose from</h2>
<ul class="prose-list">
  <li><strong>Vinyl privacy</strong> &mdash; solid panels, a common pick for backyards</li>
  <li><strong>Vinyl picket</strong> &mdash; an open style that can work in a front yard</li>
  <li><strong>Semi-privacy and lattice-top</strong> &mdash; privacy with some light through</li>
</ul>
<h2>Can a vinyl privacy fence go in my front yard?</h2>
<p>Not inside Fuquay-Varina town limits. The Town's ordinance says a front yard fence can be up to 4 feet and
can't be solid (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town ordinance, Sec. 9-1303</a>).
That makes solid vinyl privacy panels a side and rear yard choice, where the limit is 6 feet. Vinyl picket or
semi-privacy is the usual way to get the vinyl look out front. Corner lots and the ETJ are in our
<a href="../blog/fence-height-limits-fuquay-varina/">fence height limits guide</a>. An HOA can be stricter, so get
its approval in writing first.</p>
<h2>Which side of a vinyl fence faces the neighbor?</h2>
<p>The finished side. The Town's ordinance says fencing is installed with the finished surface facing out to a
public street or an adjacent property
(<a href="https://online.flippingbook.com/view/1031340238/220/" rel="noopener">Land Development Ordinance, Sec. 9-1303(a)</a>), and the Town's fence
FAQ says to keep a fence at least 3 inches from the property line
(<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>). Many vinyl panels look
the same on both sides, but rails and post caps don't always, so ask which way the panels will face.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.weather.gov/rah/ClimateNormals1991-2020" rel="noopener">National Weather Service Raleigh, 1991&ndash;2020 climate normals (Raleigh-Durham)</a></li>
  <li><a href="https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf" rel="noopener">Soil Science Society of America, North Carolina state soil booklet</a></li>
  <li><a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA NRCS, Cecil soil series description</a></li>
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a></li>
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a></li>
</ul>
""", "Vinyl fences in Fuquay-Varina, NC: privacy and picket styles, red clay stains, and sun. Get matched with an independent local fence pro. Free quotes."),

"wood-privacy-fences": ("""
<h2>Wood privacy fences in Piedmont conditions</h2>
<p>A wood privacy fence is a common backyard pick in Fuquay-Varina. Done well, it can hold up here. Done
carelessly, it fails in a few predictable places.</p>
<h2>What wears out a wood fence here</h2>
<ul class="prose-list">
  <li><strong>Rain and humidity.</strong> The area gets about 46 inches of rain a year, based on 1991&ndash;2020
      normals for Raleigh-Durham (<a href="https://www.weather.gov/rah/ClimateNormals1991-2020" rel="noopener">National Weather Service Raleigh</a>).
      A shaded side of a board fence can stay damp longer and grow mildew. Posts in the ground should be
      treated for ground contact, often labeled UC4A
      (<a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service</a>).</li>
  <li><strong>Ground contact.</strong> Inside town limits, Fuquay-Varina's ordinance calls for a <strong>2-inch
      clearance</strong> between the bottom of most fences and the ground, so stormwater can drain. In the ETJ,
      the 2-inch gap applies to privacy fences
      (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance</a>, <a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>). That gap also keeps the bottom
      board out of wet soil.</li>
  <li><strong>Freeze and thaw.</strong> January's normal low is about 32&deg;F, and the area averages about 5 inches
      of snow a year (<a href="https://www.weather.gov/rah/ClimateNormals1991-2020" rel="noopener">NWS Raleigh</a>).
      Nights near freezing mean wet clay can freeze and thaw many times in a winter, which can work a post loose.</li>
  <li><strong>Termites and rot.</strong> Untreated wood in the ground breaks down faster. Treatment for ground
      contact slows rot and insect damage, but it can't save a post that sits in a wet hole.</li>
</ul>
<h2>How tall can a wood privacy fence be?</h2>
<p>Up to 6 feet in side and rear yards inside town limits. In the ETJ, the Town's ordinance sets no side or rear
height cap (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance, Sec. 9-1303</a>).
If you want an 8-foot wood fence, check whether your lot is in town or the ETJ first. Front yards and corner
lots are different. See our <a href="../blog/fence-height-limits-fuquay-varina/">fence height limits guide</a>.</p>
<h2>Posts make or break the fence</h2>
<p>Cecil, a common soil here, has a sandy top layer about 8 inches deep. Below that is red clay, listed at
<strong>35 to 70 percent clay</strong> (<a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA Cecil soil series</a>).
Many post holes in town end up in clay. A few things to know before you compare quotes:</p>
<ul class="prose-list">
  <li><strong>Some holes hit hard ground.</strong> Cecil formed from weathered rock, so a hole on a slope or
      eroded lot can hit harder material.</li>
  <li><strong>A clay hole holds water.</strong> Gravel at the base and a concrete top crowned to shed water
      help keep the post from sitting in a puddle. Our <a href="../blog/piedmont-red-clay-fence-posts/">red clay guide</a> explains why.</li>
  <li><strong>New-construction lots are different.</strong> Builders often strip, grade, and pack the soil, so
      a new lot can be denser and less predictable than an older yard.</li>
</ul>
<p>A common practice is to bury about <strong>one third of the post</strong>, often about 24 to 36 inches for a
6-foot fence. That is common practice, not a code rule. Fuquay-Varina does not require a permit for a fence
inside town limits or the ETJ (<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>).</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a></li>
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a></li>
  <li><a href="https://www.weather.gov/rah/ClimateNormals1991-2020" rel="noopener">National Weather Service Raleigh, 1991&ndash;2020 climate normals (Raleigh-Durham)</a></li>
  <li><a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA NRCS, Cecil soil series description</a></li>
  <li><a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service, Guidelines for selection and use of pressure-treated wood</a></li>
</ul>
""", "Wood privacy fences in Fuquay-Varina, NC: board-on-board, shadowbox, and posts in red clay. Get matched with a local fence pro. Free quotes."),

"aluminum-pool-fences": ("""
<h2>Aluminum fencing for pools and open yards</h2>
<p>Powder-coated aluminum is a common pick for pool fences and for yards where you want a boundary
without blocking the view. It does not need paint, and it holds up in our humid summers.</p>
<h2>Which North Carolina pool code applies right now?</h2>
<p>The <strong>2018 North Carolina Residential Code</strong> is still the code in effect. A newer 2024 code was
set to start on January 1, 2025, but the NC Office of the State Fire Marshal (OSFM) says that start was
postponed and the 2018 code stays in effect for now (<a href="https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code" rel="noopener">OSFM: 2024 code delayed</a>,
<a href="https://www.ncosfm.gov/codes/codes-current-and-past" rel="noopener">OSFM: current codes</a>). Some websites still say the 2024 code is in force. If you are not
sure, ask your inspector which edition they use.</p>
<h2>What does the code say about a pool barrier?</h2>
<p>Pool barriers are in Appendix V, Section AV105, of the 2018 code. In a February 2025 letter, OSFM quoted
these rules from Section AV105.2 (<a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">OSFM interpretation, Feb. 14, 2025</a>):</p>
<ul class="prose-list">
  <li><strong>Height:</strong> the top of the barrier must be at least <strong>48 inches</strong> above grade,
      measured on the side away from the pool.</li>
  <li><strong>Gap at the bottom:</strong> no more than <strong>2 inches</strong> between grade and the bottom
      of the barrier. Over concrete or another solid surface, the limit is 4 inches.</li>
  <li><strong>Openings:</strong> no opening can let a <strong>4-inch sphere</strong> pass through.</li>
  <li><strong>Gates:</strong> walk-through gates must open outward, away from the pool, and must be
      <strong>self-closing and self-latching</strong>. Gates must also be able to take a lock.</li>
  <li><strong>Low latches:</strong> if the latch release is less than 54 inches from the bottom of the gate,
      it must be on the pool side, at least 3 inches below the top of the gate. The gate and barrier also
      can't have any opening larger than 1/2 inch within 18 inches of the release.</li>
</ul>
<p>The spacing between pickets also has rules, and they depend on how far apart the horizontal rails are.
Your inspector checks those details.</p>
<p>OSFM's pool barrier question page adds a few more points (<a href="https://www.ncosfm.gov/residential/av1052-pool-barriers-automated-covers-and-other-common-questions-addressed-final/open" rel="noopener">OSFM: common pool barrier questions</a>):</p>
<ul class="prose-list">
  <li>The barrier must be permanent. OSFM says that means you cannot remove, lift, or relocate it without a tool.</li>
  <li>The barrier must be placed so nearby structures, equipment, or similar objects can't be used to climb
      it. If a nearby structure has features that would let someone climb over the barrier, OSFM says that
      structure must be 3 feet away from the barrier.</li>
  <li>The code does not set a specific distance between the barrier and the edge of the pool.</li>
</ul>
<h2>Do I need a permit for a pool fence in Fuquay-Varina?</h2>
<p>A fence by itself does not need a permit inside Fuquay-Varina town limits or the ETJ, but a pool does
(<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a>). OSFM has said the barrier for a new pool is part of the
pool's permit, not a separate one (<a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">OSFM: swimming pool barrier permits</a>). Ask the office
that issues your pool permit when the barrier will be inspected.</p>
<h2>Watch the 4-foot front yard limit</h2>
<p>Inside Fuquay-Varina town limits, a front yard fence can't be taller than 4 feet, and solid fences aren't
allowed there (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance, fence section</a>). A pool barrier has to be at
least 48 inches, which is exactly 4 feet, so a front yard pool barrier has no room to spare. Most pools fit
better in the side or back yard. Our <a href="../blog/fence-height-limits-fuquay-varina/">fence height
limits guide</a> covers each yard. Before you plan a fence near the front of the house, call the Town of
Fuquay-Varina Planning Department at (919) 552-1429. That is the Town's number, not ours.</p>
<p>This page is homeowner information, not legal advice. The inspector has the final word.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code" rel="noopener">NC Office of the State Fire Marshal: North Carolina delays implementation of 2024 State Building Code (April 7, 2025)</a></li>
  <li><a href="https://www.ncosfm.gov/codes/codes-current-and-past" rel="noopener">NC Office of the State Fire Marshal: Codes, current and past</a></li>
  <li><a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">OSFM formal interpretation, 2018 NCRC AV105 barrier requirements (Feb. 14, 2025)</a></li>
  <li><a href="https://www.ncosfm.gov/residential/av1052-pool-barriers-automated-covers-and-other-common-questions-addressed-final/open" rel="noopener">OSFM: AV105.2 pool barriers, automated covers and other common questions</a></li>
  <li><a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">OSFM: Swimming pool barrier permits</a></li>
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina: fence FAQ</a></li>
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, fence section</a> (full ordinance on the Town's <a href="https://www.fuquay-varina.org/299/Document-Downloads" rel="noopener">document downloads page</a>)</li>
</ul>
""", "Request a free aluminum pool fence quote from a local fence pro serving Fuquay-Varina, NC. See sourced 2018 NC pool barrier rules on height and gates."),

"chain-link-fences": ("""
<h2>Chain link &mdash; the practical option</h2>
<p>When the job is keeping a dog in, marking a property line, or closing in a large back lot on a budget,
chain link is a common pick. It comes galvanized (silver) or with a black or green coating, and the coated
kind blends in better against trees and grass.</p>
<h2>What Fuquay-Varina's ordinance says about chain link specifically</h2>
<p>The Town's Land Development Ordinance calls chain link out by name. Inside the corporate limits,
<strong>chain link must be coated in black or green</strong>. In a nonresidential front yard it is not allowed
at all (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance, fence section</a>; full ordinance on the Town's
<a href="https://www.fuquay-varina.org/299/Document-Downloads" rel="noopener">document downloads page</a>).</p>
<p>Out in the <strong>ETJ</strong>, the rules loosen: the ordinance says no fence material is prohibited, and
there is no maximum height in side and rear yards
(<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance, Sec. 9-1303</a>).
Same mailing address, different rules. Check which one covers your lot before anyone quotes the job.</p>
<h2>Chain link in Angier and Willow Spring</h2>
<p>Chain link rules change once you leave Fuquay-Varina. Inside Angier's town limits, a fence needs a land use
permit. The Town's fence table also says which materials can go in each yard. Ask Angier Planning about chain link
before you order. Our <a href="../areas/angier.html">Angier page</a> has the details and questions to ask a fence pro.
Willow Spring has no town government. Wake County or Johnston County rules usually apply there. Our
<a href="../areas/willow-spring.html">Willow Spring page</a> shows how to check your county.</p>
<h2>Where chain link makes sense here</h2>
<ul class="prose-list">
  <li><strong>Larger lots</strong> in the ETJ and out toward the Harnett County line, where you're fencing
      real acreage and cost per foot decides the project</li>
  <li><strong>Dog runs and pet containment</strong> &mdash; fast, durable, and you can see through it</li>
  <li><strong>Back and side boundary lines</strong> where appearance from the street isn't a factor</li>
  <li><strong>Around outbuildings</strong> and equipment</li>
</ul>
<p>Dogs, bigger lots, budget, airflow, and black or green coated chain link versus
galvanized are covered in <a href="../blog/chain-link-fence-southern-wake/">when chain link still makes sense in southern Wake</a>.</p>
<p>Other Town details still apply. The ordinance says the finished side faces out, and the Town's fence FAQ
says to keep a fence at least 3 inches from the property line
(<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>). Inside town limits, the
ordinance's 2-inch ground gap does not apply to chain link
(<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Sec. 9-1303</a>).</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a></li>
  <li><a href="https://www.fuquay-varina.org/299/Document-Downloads" rel="noopener">Town of Fuquay-Varina document downloads (full ordinance)</a></li>
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a></li>
</ul>
""", "Chain link fences in Fuquay-Varina, NC: black or green coating in town limits, ETJ rules, and uses. Get matched with a local fence pro. Free quotes."),
}

AREA_BODY = {
"fuquay-varina": ("""
<h2>One zip code, two counties, two sets of rules</h2>
<p>Fuquay-Varina's zip code, <strong>27526</strong>, covers much more land than the Town itself. The Town
is in <strong>Wake County</strong>, while the southern part of the zip reaches into
<strong>Harnett County</strong>.</p>
<p>The practical consequence catches almost everyone: <strong>your mailing address does not tell you which
fence rules apply to your yard.</strong> Two neighbors with identical "Fuquay-Varina, NC 27526" addresses
can be under different height limits, different school districts and different county governments.</p>
<div class="callout">
  <h3>Fence height in Fuquay-Varina</h3>
  <div class="table-scroll"><table class="mini-table">
    <thead><tr><th></th><th>Corporate limits</th><th>ETJ</th></tr></thead>
    <tbody>
      <tr><td>Front yard</td><td>4 ft max, opaque fences prohibited</td><td>4 ft; ask the Town about solid fences</td></tr>
      <tr><td>Side / rear yard</td><td><strong>6 ft max</strong></td><td><strong>No maximum</strong></td></tr>
    </tbody>
  </table></div>
  <p class="callout-note">You may see other sites claim 8 feet for side and rear yards. The Town's own Land
  Development Ordinance says <strong>six</strong> inside town limits
  (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">fence section</a>; full ordinance on the Town's <a href="https://www.fuquay-varina.org/299/Document-Downloads" rel="noopener">document downloads page</a>).</p>
</div>
<p>Front, side, and rear yards, corner lots, and the ETJ are covered in our <a href="../blog/fence-height-limits-fuquay-varina/">fence height limits guide</a>.</p>
<h2>You probably don't need a permit &mdash; but you do need your HOA</h2>
<p>The Town's fence FAQ says a permit is not required to install a fence in Fuquay-Varina's corporate
limits or ETJ (<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>). A pool, a shed or a detached garage does need one. A fence
does not.</p>
<p>If your home is in an HOA, you also need its written approval. The same FAQ says HOA rules or deed
restrictions can be stricter, and the Town's standards still apply on top of them. We can't approve a
fence for your HOA or promise that your HOA will.</p>
<p>For how that approval usually works, see our <a href="../blog/hoa-fence-approval-fuquay-varina/">HOA fence approval guide</a>.</p>
<h2>Other Town fence rules</h2>
<p>These come from the Town's <a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">fence FAQ</a> and its <a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Land Development Ordinance</a>.</p>
<ul class="prose-list">
  <li>Finished side faces outward, toward the street or your neighbor</li>
  <li>A <strong>2-inch clearance</strong> from the bottom of most fences to grade inside town limits, for
      stormwater (masonry, hedges, chain link and split rail are exceptions)</li>
  <li>Set the fence at least <strong>3 inches inside your property line</strong> to avoid boundary disputes</li>
  <li>No fences in the public right-of-way or in utility, drainage or stormwater easements; a fence in a
      landscape buffer on a home lot sits at least 8 feet off the rear or side line</li>
  <li>Chain link inside town limits must be coated in black or green</li>
</ul>
<h2>How do I know if I'm in town limits, the ETJ, or Harnett County?</h2>
<p>Check your lot, not your mailing address. A Fuquay-Varina address can sit in three different places, and each one has its own rule-maker.</p>
<ul class="prose-list">
  <li><strong>Town limits.</strong> The Town's rules apply.</li>
  <li><strong>The ETJ.</strong> This is the area outside town limits that is still subject to the Town's zoning and development standards. ETJ owners don't pay Town taxes or vote in Town elections (<a href="https://www.fuquay-varina.org/1688/ETJ-Expansion" rel="noopener">Town: ETJ expansion</a>).</li>
  <li><strong>Outside both.</strong> Your county sets the rules, if it sets any.</li>
</ul>
<p>The ETJ is bigger than it used to be. Wake County approved 9,215 acres for the Town's ETJ on October 21, 2019, and the change took effect on December 20, 2019 (<a href="https://www.fuquay-varina.org/1688/ETJ-Expansion" rel="noopener">Town: ETJ expansion</a>). So an older map, or a neighbor's memory of the area, may be out of date. State law now stops any town from growing its Wake County ETJ past its January 1, 2025 size, through December 31, 2028 (<a href="https://ncleg.gov/EnactedLegislation/SessionLaws/HTML/2025-2026/SL2025-30.html" rel="noopener">Session Law 2025-30</a>, <a href="https://www.wake.gov/departments-government/planning/extraterritorial-jurisdiction-etj" rel="noopener">Wake County: ETJ</a>).</p>
<p>Two quick ways to check. Wake County's <a href="https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information" rel="noopener">iMAPS</a> property search shows a &quot;Jurisdiction&quot; line that names the permitting agency for an address. You can also call the Town of Fuquay-Varina Planning Department at (919) 552-1429. That is the Town's number, not ours.</p>
<h2>What if my home is on the Harnett County side of 27526?</h2>
<p>The southern part of 27526 is in Harnett County. If the county map shows your lot in Harnett County and outside any town, Harnett County's planning office says the county does not regulate fences on residential lots, and no fence permit is required (<a href="https://www.harnett.org/planning/?btid=12" rel="noopener">Harnett County Planning</a>).</p>
<p>That is not the same as &quot;anything goes.&quot; Harnett County's planning office says a fence:</p>
<ul class="prose-list">
  <li>cannot sit in an easement or right-of-way;</li>
  <li>must stay outside the NCDOT sight triangle, a 10-foot by 70-foot area;</li>
  <li>should ideally sit about a foot inside the property line, to avoid disputes with a neighbor.</li>
</ul>
<p>Fences in a required landscape buffer, a manufactured home park, or a non-residential development are regulated. Neighborhood covenants and deed restrictions are a private matter there too. The county says it does not enforce them, and its planning page links to the Register of Deeds for looking up covenants and deeds.</p>
<p>If an address falls inside a town's limits or ETJ, that town's rules apply instead.</p>
<h2>Fuquay-Varina rules FAQ</h2>
<h3>If I'm in the ETJ, am I &quot;in town&quot;?</h3>
<p>No. The ETJ is outside town limits. Town zoning and development standards apply there, but ETJ owners don't pay Town taxes.</p>
<h3>Where do I apply for a permit for a shed or addition in the ETJ?</h3>
<p>At Fuquay-Varina Town Hall, not in downtown Raleigh. (A fence itself doesn't need a Town permit, as covered above on this page.)</p>
<h3>Does Harnett County require a fence permit?</h3>
<p>For a residential lot in Harnett County's own jurisdiction, no. The county says it does not regulate fences on residential lots. A town's limits or ETJ, an HOA, and easements can still apply.</p>
<h2>The neighborhoods we work in</h2>
<p>From the established side of town &mdash; Bentwinds, Sunset Lake, High Grove, Crooked Creek, Village of
Sippihaw, Northwyck, Prescott Downs &mdash; out to the newer communities off the 401 and 55 corridors:
South Lakes, North Lakes, Serenity, Sunset Bluffs, Lakestone Village, Maggie Run, Rowland's Grant and
Brighton Ridge.</p>
<p>If you just closed on a new build and are looking at a bare graded lot, talk with your neighbors before
you pick a fence. Fencing a run of next-door yards at the same time can line up heights, styles and
finished sides, and it can save everyone a second crew trip.</p>
<p>On a bare Fuquay-Varina lot, length, height, gates, and the clay all change the job. See <a href="../blog/fence-cost-factors-fuquay-varina/">what affects fence cost in Fuquay-Varina</a> before you plan the line.</p>
<h2>A little local history</h2>
<p>The town is two towns. <strong>Fuquay Springs</strong> grew up around a mineral spring a Fuquay
descendant turned up while plowing a field around 1858 &mdash; the spring house still stands in Fuquay
Mineral Spring Park. <strong>Varina</strong> was named for a woman who signed her letters to a Civil War
soldier named Ballentine that way; he married her and named his store and post office after the signature.
The two merged in 1963, and you can still walk between the two downtowns in about fifteen minutes &mdash;
S. Main on the Fuquay side, Broad Street on the Varina side, where Aviator Brewing sits in the 1903 train
depot.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina: fence FAQ</a></li>
  <li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, fence section</a> (full ordinance on the Town's <a href="https://www.fuquay-varina.org/299/Document-Downloads" rel="noopener">document downloads page</a>)</li>
  <li><a href="https://www.fuquay-varina.org/1688/ETJ-Expansion" rel="noopener">Town of Fuquay-Varina: ETJ expansion</a></li>
  <li><a href="https://ncleg.gov/EnactedLegislation/SessionLaws/HTML/2025-2026/SL2025-30.html" rel="noopener">N.C. Session Law 2025-30</a> and <a href="https://www.wake.gov/departments-government/planning/extraterritorial-jurisdiction-etj" rel="noopener">Wake County: extraterritorial jurisdiction</a></li>
  <li><a href="https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information" rel="noopener">Wake County: iMAPS</a></li>
  <li><a href="https://www.harnett.org/planning/?btid=12" rel="noopener">Harnett County Planning Services</a></li>
</ul>
""", "In town, the ETJ, or Harnett County? See which fence rules cover your 27526 lot, with Town sources, and get a free quote from a local fence pro."),

"holly-springs": ("""
<h2>Fences in Holly Springs, NC</h2>
<p>Holly Springs sits about five miles northwest of Fuquay-Varina, and it is growing fast. The U.S. Census
Bureau counted <strong>41,239</strong> people here in 2020 and estimates about <strong>50,288</strong> in 2025
(<a href="https://www.census.gov/quickfacts/fact/table/hollyspringstownnorthcarolina/POP060210" rel="noopener">Census QuickFacts</a>). A lot of new homes means a lot of bare
backyards.</p>
<h2>What's different in Holly Springs</h2>
<p>Holly Springs has its own town rules, so Fuquay-Varina's limits don't carry over. Many homes here are also
in an HOA. The Town says it is the property owner's job to understand and follow the neighborhood's
restrictive covenants (<a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a>). So plan on two
checks before you build: the Town's rules and your HOA's rules.</p>
<h2>Do I need a fence permit in Holly Springs?</h2>
<p>Usually not. The Town says it &ldquo;does not require a permit for fences,&rdquo; but it may require a
permit for certain types of fences, decorative walls, or retaining walls
(<a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a>). The Town's page doesn't list which
types, so if your plan includes a wall or anything unusual, ask the Town's
<a href="https://www.hollyspringsnc.gov/2170/Development-Services" rel="noopener">Development Services</a> department first.</p>
<h2>How tall can a fence be in Holly Springs?</h2>
<p>The Town lists these height limits for residential lots:</p>
<div class="table-scroll"><table class="mini-table">
  <thead><tr><th>Where on the lot</th><th>Maximum height</th></tr></thead>
  <tbody>
    <tr><td>Front yard</td><td>4 feet</td></tr>
    <tr><td>Side and rear yards</td><td>6 feet</td></tr>
    <tr><td>Street edge around the outside of a subdivision</td><td>6 feet</td></tr>
  </tbody>
</table></div>
<p>Corner lots have one more rule. The Town says a fence along a side-corner lot line can't be placed closer
to the front of the lot than half the depth of the building footprint. In plain terms, on a corner lot the
side fence can't come forward past the middle of the house. For the full rule, the Town points to Section
3.4.2(H) of its Unified Development Ordinance (<a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs:
Fences</a>).</p>
<h2>Where can't a fence go in Holly Springs?</h2>
<ul class="prose-list">
  <li><strong>The right-of-way.</strong> The Town says fences and other permanent structures can't go in the
  right-of-way.</li>
  <li><strong>Public easements.</strong> That includes greenway, utility, water, sewer, and drainage
  easements.</li>
  <li><strong>Private drainage easements</strong> are different. The Town says a fence may go there at the
  discretion of the HOA, landowner, or other group the easement serves, as long as it doesn't block or
  redirect water above ground or damage anything underground.</li>
</ul>
<p>If your backyard backs up to a greenway or a drainage swale, look at your plat or survey for an easement
before you pick a fence line. Source: <a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a>.</p>
<h2>Property lines and setbacks</h2>
<p>The Town says it has no setback requirement for fences next to another lot. It still suggests placing the
fence a safe distance inside your property line so you don't build on your neighbor's land by mistake
(<a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a>). Your HOA may have its own rule, so
check that too.</p>
<h2>Call 811 before anyone digs</h2>
<p>The Town says to contact the North Carolina One-Call Center at 811 or (800) 632-4949 before work starts.
The center contacts member utility companies, and the Town says it would locate Town-maintained utilities
within 48 hours (<a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a>,
<a href="https://nc811.org/" rel="noopener">NC 811</a>). That 48 hours is the Town's own lines. State law says the person digging
must give notice at least three full working days before the dig starts
(<a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">G.S. 87-122</a>),
so call early.</p>
<h2>Who do I call about Holly Springs fence rules?</h2>
<p>Start with the Town's <a href="https://www.hollyspringsnc.gov/2170/Development-Services" rel="noopener">Development Services</a> department. The Town's 311
line is 311 from inside Town limits, or (919) 577-3111 if you are outside Town limits
(<a href="https://hollyspringsnc.gov/311/Holly-Springs-311" rel="noopener">Holly Springs 311</a>). Pull your HOA documents at the same time.</p>
<h2>A simple order of steps</h2>
<ol class="prose-list">
  <li>Find your plat or survey and mark any easements.</li>
  <li>Read your HOA's fence rules and apply if your HOA requires it. Our
  <a href="../blog/hoa-fence-approval-fuquay-varina/">HOA fence approval guide</a> explains how that process
  usually works. The decision is up to your HOA.</li>
  <li>Check the Town's height limits and the corner-lot rule above.</li>
  <li>Call 811 before anyone digs.</li>
  <li>Get a free estimate once you know your fence line.</li>
</ol>
<p>Once that line is set, see <a href="../blog/fence-cost-factors-fuquay-varina/">what affects fence cost in Fuquay-Varina</a> for how length, height, gates, and slope change the job on a Holly Springs lot.</p>
<p>Just closed on a new home? Our <a href="../blog/holly-springs-new-build-fence/">Holly Springs new
construction fence guide</a> walks through the first few weeks after closing.</p>
<h2>Holly Springs fence FAQ</h2>
<h3>Do I need a permit for a fence in Holly Springs?</h3>
<p>Usually not. The Town says it does not require a permit for fences, but it may require one for certain
types of fences, decorative walls, or retaining walls.</p>
<h3>How tall can a backyard fence be in Holly Springs?</h3>
<p>The Town lists 6 feet for side and rear yards and 4 feet for front yards.</p>
<h3>Where can a fence go on a corner lot?</h3>
<p>The Town says a fence along a side-corner lot line can't be closer to the front of the lot than half the
depth of the building footprint.</p>
<h3>Can I put a fence in a greenway or drainage easement?</h3>
<p>Not in a public easement, such as a greenway, utility, water, sewer, or drainage easement. In a private
drainage easement, the Town says it is up to the HOA, landowner, or other group the easement serves.</p>
<h2>Soil and weather</h2>
<p>Like Fuquay-Varina, Holly Springs is in North Carolina's Piedmont, where red clay subsoils such as the
<a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">Cecil series</a> are common. Clay holds water against fence posts, so drainage
at the post base matters. Our guide to <a href="../blog/piedmont-red-clay-fence-posts/">red clay and fence
posts</a> explains why. Spring pine pollen also shows up fast on white fences, which our
<a href="../services/vinyl-fences.html">vinyl fence page</a> covers.</p>
<h2>Fence types for Holly Springs homes</h2>
<p>Vinyl privacy and picket, wood privacy, powder-coated aluminum including pool-code enclosures, and chain
link. A newer house here may come with a bare backyard when the builder didn't include a fence.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.hollyspringsnc.gov/2174/Fences" rel="noopener">Town of Holly Springs: Fences</a></li>
  <li><a href="https://www.hollyspringsnc.gov/2170/Development-Services" rel="noopener">Town of Holly Springs: Development Services</a></li>
  <li><a href="https://hollyspringsnc.gov/311/Holly-Springs-311" rel="noopener">Town of Holly Springs: Holly Springs 311</a></li>
  <li><a href="https://www.census.gov/quickfacts/fact/table/hollyspringstownnorthcarolina/POP060210" rel="noopener">U.S. Census Bureau QuickFacts: Holly Springs town</a></li>
  <li><a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA NRCS: Cecil soil series</a></li>
  <li><a href="https://nc811.org/" rel="noopener">NC 811</a></li>
  <li><a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">N.C. General Statutes, Chapter 87, Article 8A (G.S. 87-122)</a></li>
</ul>
""", "Get matched with a local fence pro in Holly Springs, NC 27540. Town height limits, corner-lot and easement rules, and HOA steps, with sources."),

"angier": ("""
<h2>Fences in Angier, NC</h2>
<p>Angier is about six miles southeast of Fuquay-Varina, and it is growing fast. The U.S. Census Bureau
counted <strong>5,265</strong> people in 2020 and estimates about <strong>9,410</strong> in 2025, a jump of
nearly 80% (<a href="https://www.census.gov/quickfacts/angiertownnorthcarolina" rel="noopener">Census QuickFacts</a>). Zip code <strong>27501</strong>.</p>
<p>We connect Angier homeowners with an independent local fence pro for a free estimate.</p>
<h2>Angier is a Harnett County town</h2>
<p>The Town of Angier is based in Harnett County, not Wake. That means different town and county offices than
Fuquay-Varina or Holly Springs. It cuts the other way too: zip 27526 crosses into Harnett County, so some homes
with a <em>Fuquay-Varina</em> mailing address are in Harnett as well (see our
<a href="fuquay-varina.html">Fuquay-Varina page</a>). Check which town or county covers your lot before you
plan a fence.</p>
<h2>Does Angier require a fence permit?</h2>
<p>Yes, inside town limits. The fence section of the Town's Unified Development Ordinance (Section 7.3.5) says:
&ldquo;A land use permit shall be required for the installation of a fence within the corporate limits of the
town.&rdquo; The Town's Planning &amp; Permitting page also lists fences among the projects that need a Land
Use Permit (<a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting</a>). That is
different from Fuquay-Varina and Holly Springs, which generally don't require a fence permit. Our
<a href="../blog/fence-permit-fuquay-varina/">Fuquay-Varina permit guide</a> explains that side.</p>
<p>The Land Use Permit form is listed on the Town's Planning &amp; Permitting page. The Town's main phone line
is (919) 639-2071.</p>
<p>The permit sentence refers to the Town's corporate limits. If you live just outside town, ask the Planning
Department whether Town rules apply to your lot.</p>
<h2>How tall can a fence be in Angier?</h2>
<p>For homes, the ordinance's fence table allows:</p>
<ul class="prose-list">
  <li><strong>Front yard:</strong> up to 4 feet.</li>
  <li><strong>Side and rear yards:</strong> up to 6 feet.</li>
  <li><strong>Taller than 6 feet:</strong> may be approved on residential property only with a special use
  permit from the Board of Adjustment.</li>
</ul>
<p>The same table also lists which materials are allowed in each yard. Ask the Planning Department which
materials fit your yard before you order anything. After the Town says which material can go in that yard, see <a href="../blog/fence-cost-factors-fuquay-varina/">what affects fence cost in Fuquay-Varina</a> for how the material, the length, and the gates change the job.</p>
<h2>Easements and low ground</h2>
<p>The ordinance says fences &ldquo;shall not be installed within or across any private or public
easement.&rdquo; In wetlands or floodplain areas, a fence must have at least four inches of open space at the
bottom so water can flow through. These rules come from Section 7.3.5, as reproduced in a Town Board of
Adjustment packet (<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">Town of Angier, April 22, 2025 Board of Adjustment
agenda</a>). The full ordinance is on the <a href="https://library.municode.com/nc/angier/codes/code_of_ordinances" rel="noopener">Town's code of ordinances
site</a>.</p>
<h2>Outside town limits: unincorporated Harnett County</h2>
<p>Harnett County Planning Services says the county &ldquo;does not regulate fences on residential lots, and no
fence permits are required to erect a fence.&rdquo; It also says a fence can't be in an easement or
right-of-way, and it recommends building the fence 1 foot off the property line to avoid disputes with a
neighbor. The county does regulate fences in a few special cases, such as a required landscape buffer or a
manufactured home park (<a href="https://www.harnett.org/planning/?btid=12" rel="noopener">Harnett County Planning Services</a>). If your home
is inside a town's limits, that town's rules apply instead.</p>
<h2>A simple order of steps</h2>
<ol class="prose-list">
  <li>Find out whether your home is inside Angier's town limits.</li>
  <li>If it is, apply for a Land Use Permit with the Town.</li>
  <li>Check your plat or survey for easements and flood zones.</li>
  <li>If you have an HOA, follow its approval process. Our
  <a href="../blog/hoa-fence-approval-fuquay-varina/">HOA fence approval guide</a> explains how that usually
  works. The decision is up to your HOA.</li>
  <li>Call <a href="https://nc811.org/" rel="noopener">NC 811</a> before anyone digs.</li>
</ol>
<h2>Chain link fences in Angier: what to check first</h2>
<p>Chain link is a common pick for dogs and long property lines. In Angier, check these things before you pick
it.</p>
<ol class="prose-list">
  <li><strong>The permit, inside town limits.</strong> The Town requires a land use permit for a fence inside its
      corporate limits. The Planning &amp; Permitting page says to use the Land Use Permit Form from the Town's Forms
      and Documents page, and that payment is made at Town Hall by credit card, cash, or check. It lists the Planning
      Department at 919-331-6704 or 919-331-6702. Those are the Town's numbers, not ours
      (<a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting</a>).</li>
  <li><strong>Which yard the fence is in.</strong> The fence table in Section 7.3.5 lists which materials are allowed
      in each yard (<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">Board of Adjustment packet</a>). Ask Planning whether chain link is
      allowed in the yard you want to fence before you order. Ask about the front yard in particular.</li>
  <li><strong>Height.</strong> Up to 4 feet in the front yard and 6 feet in side and rear yards, the same limits
      listed above.</li>
  <li><strong>Low ground.</strong> In wetlands or a floodplain, the fence needs at least four inches of open space at
      the bottom so water can flow through. Ask your fence pro to leave that gap under the chain link.</li>
  <li><strong>Outside town limits.</strong> Harnett County says it does not regulate fences on residential lots, and
      it recommends building 1 foot off the property line
      (<a href="https://www.harnett.org/planning/?btid=12" rel="noopener">Harnett County Planning Services</a>).</li>
</ol>
<h3>Questions to ask a fence pro about chain link in Angier</h3>
<ul class="prose-list">
  <li>"Is my home inside Angier's town limits, and who will apply for the land use permit?"</li>
  <li>"Has Planning said chain link is allowed in this yard?"</li>
  <li>"Galvanized or coated, and why for my yard?"</li>
  <li>"How wide will the gates be?"</li>
  <li>"Does the fence line cross any easement on my plat?"</li>
  <li>"Who contacts NC 811, and when?" NC 811 says to call three working days before digging
      (<a href="https://nc811.org/" rel="noopener">NC 811</a>).</li>
</ul>
<h2>Vinyl fences in Angier</h2>
<p>Inside town limits, a vinyl fence needs the Town's Land Use Permit, the same as any fence. The Town's
Planning &amp; Permitting page lists fences, along with pools, decks and sheds, among the projects that need
one (<a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting</a>). Vinyl privacy can be up to 6 feet in
side and rear yards and 4 feet in the front yard. The ordinance's fence table names vinyl among its materials,
but it sets materials yard by yard, so ask Planning whether vinyl is allowed in the yard you want
(<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">Board of Adjustment packet, UDO 7.3.5</a>).</p>
<p>If any part of the fence line is in a floodplain or wetland area, the ordinance requires at least four inches
of open space at the base so water can flow through (<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">UDO 7.3.5</a>). A solid vinyl panel
set flush to the ground won't meet that, so ask the fence pro how they'll leave the gap. Care and style tips are
on our <a href="../services/vinyl-fences.html">vinyl fence page</a>.</p>
<h2>Wood privacy fences in Angier</h2>
<p>A wood privacy fence can be up to 6 feet tall in an Angier side or rear yard. Going taller on a residential
lot takes a special use permit from the Board of Adjustment (<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">UDO 7.3.5</a>). The
ordinance also says a fence can't be built within or across any private or public easement, so check your plat
for easements along the back line before it's staked.</p>
<p>Posts in the ground should be treated for ground contact, often labeled UC4A
(<a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service</a>). Post and board tips are on our
<a href="../services/wood-privacy-fences.html">wood privacy page</a>.</p>
<h2>Aluminum and pool fences in Angier</h2>
<p>A pool and its fence both need the Town's Land Use Permit inside town limits
(<a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting</a>). The state's pool barrier rules apply on
top of that. In a February 2025 letter, the NC Office of the State Fire Marshal quoted the 2018 code: the barrier
must be at least 48 inches tall, and walk-through gates must open away from the pool and close and latch on
their own (<a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation</a>). OSFM also says the barrier for a new pool is
part of the pool's permit (<a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">NC OSFM: pool barrier permits</a>).</p>
<p>Angier's front yard limit is 4 feet, which is exactly 48 inches, so a pool barrier in a front yard has no
room to spare (<a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">UDO 7.3.5</a>). More detail is on our
<a href="../services/aluminum-pool-fences.html">aluminum and pool fence page</a>.</p>
<h2>Gates and repairs in Angier</h2>
<p>The ordinance requires a land use permit for "the installation of a fence" inside town limits. It does not
say how it treats a repair or a new gate on an old fence, so ask Planning before you start
(<a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting</a>).
For gates, think about what needs to get through: a mower, a trailer, or a truck. A pool gate must close and
latch on its own under state rules (<a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation</a>).</p>
<h2>Angier fence FAQ</h2>
<h3>Do I need a permit to build a fence in Angier?</h3>
<p>Inside town limits, yes. The Town requires a land use permit for a fence. In unincorporated Harnett County,
the county says no fence permit is required on a residential lot.</p>
<h3>Can I build a fence taller than 6 feet in Angier?</h3>
<p>Only with a special use permit from the Board of Adjustment on a residential property.</p>
<h3>Can a fence go in an easement in Angier?</h3>
<p>No. The ordinance says fences can't be installed within or across any private or public easement.</p>
<h3>What if my yard is in a floodplain?</h3>
<p>The ordinance requires at least four inches of open space at the base of the fence so water can flow
through.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.angier.org/1244/Planning-Permitting-Information" rel="noopener">Town of Angier: Planning &amp; Permitting Information</a></li>
  <li><a href="https://www.angier.org/AgendaCenter/ViewFile/Agenda/_04222025-62" rel="noopener">Town of Angier: Board of Adjustment agenda, April 22, 2025 (reproduces UDO Section 7.3.5)</a></li>
  <li><a href="https://library.municode.com/nc/angier/codes/code_of_ordinances" rel="noopener">Town of Angier: Code of Ordinances</a></li>
  <li><a href="https://www.harnett.org/planning/?btid=12" rel="noopener">Harnett County Planning Services</a></li>
  <li><a href="https://www.census.gov/quickfacts/angiertownnorthcarolina" rel="noopener">U.S. Census Bureau QuickFacts: Angier town</a></li>
  <li><a href="https://nc811.org/" rel="noopener">NC 811</a></li>
  <li><a href="https://research.fs.usda.gov/treesearch/59612" rel="noopener">USDA Forest Service, Guidelines for selection and use of pressure-treated wood</a></li>
  <li><a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">NC Office of the State Fire Marshal, pool barrier permits</a></li>
  <li><a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation, 2018 NCRC pool barriers</a></li>
</ul>
""", "Get matched with a local fence pro in Angier, NC 27501. The Town's land use permit, 4- and 6-foot limits, easements, and Harnett County basics."),

"willow-spring": ("""
<h2>Fences in Willow Spring, NC</h2>
<p>Willow Spring is about seven miles east of Fuquay-Varina, zip code <strong>27592</strong>. It's worth getting the
name right, because locals notice: the community is <strong>Willow Spring, singular</strong>, even though
the high school out here is Willow Springs High School.</p>
<p>We connect Willow Spring homeowners with an independent local fence pro for a free
estimate. This page covers the rules to check first and the questions to ask that pro.</p>
<h2>Unincorporated &mdash; which changes the rules</h2>
<p>Willow Spring has <strong>no town government</strong>. Johnston County's town list says some parts of Willow Spring
are in Johnston County, and it does not name a Town of Willow Spring (<a href="https://www.johnstonnc.gov/happ/content.cfm?pageid=Towns" rel="noopener">Johnston County: Towns</a>).
So there is no Willow Spring town fence ordinance. County rules usually apply, and the community crosses a county line,
with the western side in <strong>Wake County</strong> and the eastern edge in <strong>Johnston County</strong>.</p>
<p>That often means fewer rules than in-town Fuquay-Varina, where side and rear fences cap at six feet. But
"fewer town rules" is not "no rules." Easements, flood areas, property lines and any HOA covenants still matter.
A local fence pro can help you check which ones apply, but the county or town has the final word.</p>
<h2>Which county office handles my Willow Spring address?</h2>
<p>Wake County Planning and Development Services only covers unincorporated land in Wake County. To see who covers
your lot, enter your address or parcel number in <a href="https://maps.raleighnc.gov/iMAPS/" rel="noopener">Wake County iMAPS</a> and read the
&quot;Jurisdiction&quot; line. Whichever agency it lists is the one to work with (<a href="https://www.wake.gov/departments-government/planning-and-development-services/about-pds" rel="noopener">Wake County: About PDS</a>).</p>
<p>An unincorporated mailing address can still sit in a town's ETJ. In the ETJ, a town's development rules apply for
most building-related matters. So the iMAPS check is worth a minute, especially if your street is close to
Fuquay-Varina or Garner.</p>
<h2>Do I need a permit for a fence on the Wake County side?</h2>
<p>Usually not for a standard yard fence. Wake County's Unified Development Ordinance exempts &quot;fences designed
primarily to enclose the perimeter, wholly or partially, of a lot&quot; from its land use permit requirement. The
exemption does not apply if the property is in an area of special flood hazard
(<a href="https://www.wake.gov/departments-government/planning-development-inspections/planning/planwake-comprehensive-plan/planwake-unified-development-ordinance" rel="noopener">Wake County UDO</a>).</p>
<p>If your lot is near a creek or low area, ask Wake County Planning before you order materials. Their number is
(919) 856-6335. That is the county's number, not ours.</p>
<h2>What about the Johnston County side?</h2>
<p>Johnston County's building permit page lists fences among the projects that do not need a building permit
(<a href="https://www.johnstonnc.gov/planning/content.cfm?pageid=58" rel="noopener">Johnston County: building permits</a>). The county's planning FAQ says it has no
setback rule for fences, but it suggests keeping the fence fully on your side of the line, 1 to 2 feet off the
property line. The county says it can't enforce that
(<a href="https://www.johnstonnc.gov/planning/faqs.cfm" rel="noopener">Johnston County planning FAQ</a>).</p>
<p>The same FAQ points owners to the county flood plain map and the NC Flood Risk Information System for flood
zones. Planning's number is (919) 989-5150. If you're unsure whether your project needs a land use permit, call
before you start.</p>
<h2>Willow Spring rules FAQ</h2>
<h3>How do I tell whether my Willow Spring address is in Wake or Johnston County?</h3>
<p>Use Wake County's iMAPS &quot;Jurisdiction&quot; lookup, or Johnston County's online GIS map.</p>
<h3>Does a Willow Spring fence need a Wake County permit?</h3>
<p>Wake County exempts fences that mainly enclose the perimeter of a lot, unless the property is in a special flood hazard area.</p>
<h3>How close to the property line can I build in Johnston County?</h3>
<p>The county has no fence setback rule, but recommends staying 1 to 2 feet inside the line.</p>
<h2>Choosing a fence company in Willow Spring: what to ask</h2>
<p>Bring these questions to any fence pro you talk to, including the one we connect you with. Good answers
show they know how Willow Spring works.</p>
<ol class="prose-list">
  <li><strong>"Which county or town covers my lot?"</strong> They should check iMAPS or the
      <a href="https://www.johnstonnc.gov/gis" rel="noopener">Johnston County GIS map</a>, not just the mailing address.</li>
  <li><strong>"Is any part of the fence line in a flood area?"</strong> On the Wake side, the permit exemption
      does not cover special flood hazard areas. On the Johnston side, the flood map is the place to check.</li>
  <li><strong>"Who calls NC 811, and when?"</strong> See the 811 section below.</li>
  <li><strong>"Where is my property line?"</strong> For a fence near a neighbor, look at your recorded plat or
      a survey before any posts go in. On the Johnston side, ask about staying 1 to 2 feet inside the line.</li>
  <li><strong>"What does the written estimate include?"</strong> Ask for the total feet of fence, the height, the
      material, the number and width of gates, removal of any old fence, and cleanup.</li>
  <li><strong>"How wide should the gates be?"</strong> On a bigger lot, think about a mower, a trailer, or a truck
      that needs to get into the yard.</li>
  <li><strong>"How will you set posts in our clay?"</strong> See <a href="../blog/piedmont-red-clay-fence-posts/">why red clay
      eats fence posts</a>.</li>
</ol>
<h2>Before anyone digs: call NC 811</h2>
<p>NC 811 says to contact 811, or 1-800-632-4949, three working days before you plan to dig. The service marks
publicly managed underground lines for free. It does not mark private lines on private property
(<a href="https://nc811.org/" rel="noopener">NC 811</a>). North Carolina's underground damage
prevention law is in <a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">G.S. Chapter 87, Article 8A</a>.</p>
<h2>HOA neighborhoods in Willow Spring</h2>
<p>Some Willow Spring streets are in planned communities with an HOA. North Carolina's Planned Community Act lists
the powers an HOA can have, including adopting rules for the community
(<a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html" rel="noopener">G.S. 47F-3-102</a>). Your covenants can limit height, style, color, or where the
fence goes. Get written approval before work starts. Our <a href="../blog/hoa-fence-approval-fuquay-varina/">HOA fence
approval guide</a> explains the usual steps. The decision is up to your HOA.</p>
<h2>Bigger lots, different projects</h2>
<p>Yards out here tend to run larger than in-town lots, which changes what makes sense. Fencing an acre is a
different conversation from fencing a quarter-acre backyard. On a long line, <a href="../blog/chain-link-fence-southern-wake/">chain link can still make sense in southern Wake</a> when cost per foot matters more than a solid wall, and a partial enclosure around the area you use is often smarter than ringing the whole property. Before you decide how much of a large Willow Spring lot to fence, see <a href="../blog/fence-cost-factors-fuquay-varina/">what affects fence cost in Fuquay-Varina</a> for how length, gates, and the ground change the job.</p>
<p>For the full county-by-county rules, including easements and drainage, read our
<a href="../blog/willow-spring-fence-rules/">Willow Spring fence rules guide</a>.</p>
<h2>Fence types for Willow Spring homes</h2>
<p>Vinyl, wood privacy, aluminum and pool-code fencing, and chain link. The same Piedmont red clay applies
out here, so the same care with post drainage does too. This page is homeowner information, not legal advice.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.johnstonnc.gov/happ/content.cfm?pageid=Towns" rel="noopener">Johnston County: Towns</a></li>
  <li><a href="https://www.wake.gov/departments-government/planning-and-development-services/about-pds" rel="noopener">Wake County: About Planning, Development and Inspections</a></li>
  <li><a href="https://maps.raleighnc.gov/iMAPS/" rel="noopener">Wake County iMAPS</a></li>
  <li><a href="https://www.wake.gov/departments-government/planning-development-inspections/planning/planwake-comprehensive-plan/planwake-unified-development-ordinance" rel="noopener">Wake County Unified Development Ordinance</a></li>
  <li><a href="https://www.johnstonnc.gov/planning/content.cfm?pageid=58" rel="noopener">Johnston County: building permits</a></li>
  <li><a href="https://www.johnstonnc.gov/planning/faqs.cfm" rel="noopener">Johnston County planning FAQ</a></li>
  <li><a href="https://www.johnstonnc.gov/gis" rel="noopener">Johnston County GIS</a></li>
  <li><a href="https://nc811.org/" rel="noopener">NC 811</a></li>
  <li><a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">N.C. G.S. Chapter 87, Article 8A</a></li>
  <li><a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html" rel="noopener">N.C. G.S. 47F-3-102</a></li>
</ul>
""", "No town government in Willow Spring, so county rules usually apply. Check your county, see permit basics, and get matched with a local fence pro."),

"garner": ("""
<h2>Fences in Garner, NC</h2>
<p>Garner sits northeast of Fuquay-Varina on the southern edge of Raleigh, in zip code
<strong>27529</strong>. It is its own town, so Fuquay-Varina's fence rules do not carry over. Here is what
the Town of Garner posts about residential fences (<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>).</p>
<p>We connect Garner homeowners with an independent local fence pro for a free estimate.</p>
<h2>Do I need a permit for a fence in Garner?</h2>
<p>Sometimes. The Town says an approved <strong>Zoning Compliance Permit</strong> is required before
building certain residential fences and walls. The page does not list which ones, so the Town asks you to
contact a member of the Planning Department before you fill out the application. That is different from
Fuquay-Varina, where the Town says a fence needs no permit.</p>
<h2>How tall can a fence be in Garner?</h2>
<p>Garner sorts fences into two kinds. A <strong>solid</strong> fence is a privacy-style fence, or any fence
that is hard to see through. An <strong>open</strong> fence is one you can see through, like chain link or
split rail. In residential districts, the Town lists these heights (<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>):</p>
<div class="table-scroll"><table class="mini-table">
  <thead><tr><th>Yard</th><th>Open fence</th><th>Solid fence</th></tr></thead>
  <tbody>
    <tr><td>Front and corner side yards</td><td>4 ft</td><td>4 ft</td></tr>
    <tr><td>Side and rear yards</td><td>Any structurally sound height</td><td>6 ft (up to 8 ft only as a special exception from the Board of Adjustment)</td></tr>
  </tbody>
</table></div>
<p>The Town adds that these heights apply only if the fence does not block the view drivers and people on
foot need on driveways and streets. On a corner or next to a driveway, ask Planning before you pick a
height.</p>
<h2>Wood and vinyl privacy fences in Garner</h2>
<p>Garner counts a privacy fence as a <strong>solid</strong> fence, whether it's wood or vinyl. A solid fence can be
up to 4 feet in a front or corner side yard and up to 6 feet in side and rear yards. A solid fence up to 8 feet
in a side or rear yard is allowed only as a special exception from the Board of Adjustment
(<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>). The Town also requires a Zoning Compliance Permit for
certain residential fences and asks you to talk with Planning before you apply. See our
<a href="../services/wood-privacy-fences.html">wood privacy</a> and <a href="../services/vinyl-fences.html">vinyl</a> pages.</p>
<h2>Chain link and split rail fences in Garner</h2>
<p>The Town names chain link and split rail as <strong>open</strong> fences. An open fence can be up to 4 feet in a
front or corner side yard. In side and rear yards, the Town allows any structurally sound height
(<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>). So an open fence has no fixed height cap in a Garner
backyard. The view rule still applies near driveways and streets. See our
<a href="../services/chain-link-fences.html">chain link page</a>.</p>
<h2>Aluminum and pool fences in Garner</h2>
<p>The Town's fence page doesn't name aluminum. A see-through aluminum fence may count as open, but ask Planning to
confirm before you plan the height. For pools, the Town says a pool must be fully separated from neighboring lots
and streets by a fence or wall at least 4 feet tall, built so small children can't pass through
(<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>). State rules call for a barrier at least 48 inches tall with
gates that close and latch on their own (<a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation</a>), and OSFM says the
barrier is part of the pool's permit (<a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">NC OSFM: pool barrier permits</a>). See our
<a href="../services/aluminum-pool-fences.html">aluminum and pool fence page</a>.</p>
<p>An HOA can be stricter than the Town on any of these.</p>
<h2>Where can a fence go on my lot?</h2>
<ul class="prose-list">
  <li><strong>Property line.</strong> The Town's ordinance has no fence setback, but the Town recommends
      putting the fence at least <strong>6 inches inside</strong> your property line (<a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner: Fences</a>).</li>
  <li><strong>Access and utility easements.</strong> A fence is not allowed in an access or utility
      easement.</li>
  <li><strong>Drainage easements.</strong> A fence may be allowed in a drainage easement under certain
      conditions. If a fence is approved in an easement, the Town requires a signed easement waiver.</li>
  <li><strong>Your application.</strong> The Town asks you to note any easements on the application,
      including their size and type.</li>
</ul>
<p>Find your plat or survey before you plan the fence line. It shows your property lines and any easements.
If you live in an HOA, get its written approval too. We can't approve a fence for your HOA or promise that
your HOA will.</p>
<h2>Choosing a fence company in Garner: what to ask</h2>
<p>Bring these questions to any fence pro you talk to, including the one we connect you with.</p>
<ol class="prose-list">
  <li><strong>"Does my fence need a Zoning Compliance Permit, and who applies?"</strong> The Town asks you to talk
      with Planning before you apply.</li>
  <li><strong>"Is this a solid or an open fence under Garner's rules?"</strong> That decides the height limit.</li>
  <li><strong>"Does the fence line cross an easement?"</strong> Access and utility easements are off limits.
      A drainage easement may need a signed easement waiver.</li>
  <li><strong>"How far inside my property line will it go?"</strong> The Town recommends at least 6 inches.</li>
  <li><strong>"What does the written estimate include?"</strong> Ask for the total feet of fence, the height, the
      material, the number and width of gates, removal of any old fence, and cleanup.</li>
  <li><strong>"Who calls NC 811, and when?"</strong> See the 811 section below.</li>
</ol>
<h2>Before anyone digs: call NC 811</h2>
<p>NC 811 says to contact 811, or 1-800-632-4949, three working days before you plan to dig. The service marks
publicly managed underground lines for free. It does not mark private lines on private property
(<a href="https://nc811.org/" rel="noopener">NC 811</a>). North Carolina's underground damage
prevention law is in <a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">G.S. Chapter 87, Article 8A</a>.</p>
<h2>Replacing an older fence</h2>
<p>If you're replacing an older fence, the old posts have to come out first, and a post set in concrete in clay
can be hard to pull. A replacement is also a chance to fix drainage at the post base. Our <a href="../blog/piedmont-red-clay-fence-posts/">red clay fence
post guide</a> explains why.</p>
<h2>Garner fence FAQ</h2>
<h3>Do I need a permit to build a fence in Garner?</h3>
<p>For certain residential fences and walls, yes. The Town requires an approved Zoning Compliance Permit first,
and it asks you to talk with Planning before you apply.</p>
<h3>How tall can a backyard privacy fence be in Garner?</h3>
<p>Up to 6 feet in side and rear yards. A solid fence up to 8 feet needs a special exception from the Board of
Adjustment.</p>
<h3>Can I put a fence in an easement in Garner?</h3>
<p>Not in an access or utility easement. A drainage easement may be allowed under certain conditions, with a
signed easement waiver.</p>
<h2>Sources</h2>
<ul class="prose-list">
  <li><a href="https://www.garnernc.gov/departments/planning/citizen-resources/fences" rel="noopener">Town of Garner Planning: Fences</a></li>
  <li><a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">NC Office of the State Fire Marshal, pool barrier permits</a></li>
  <li><a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation, 2018 NCRC pool barriers (Feb. 14, 2025)</a></li>
  <li><a href="https://nc811.org/" rel="noopener">NC 811</a></li>
  <li><a href="https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html" rel="noopener">N.C. Gen. Stat. Chapter 87, Article 8A</a></li>
</ul>
""", "Get matched with a local fence pro in Garner, NC 27529. Zoning permit, 4- and 6-foot height limits, easement rules, and pool fences, with sources."),
}

FAQS = [
 ("Do I need a permit to build a fence in Fuquay-Varina?",
  "No. The [Town of Fuquay-Varina's fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says a permit is not required to install a fence inside the corporate limits or the ETJ. Pools, sheds, detached garages and other accessory structures do require permits. A barrier around a new pool is part of the pool's permit ([NC Office of the State Fire Marshal](https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open))."),
 ("How tall can my fence be?",
  "Inside Fuquay-Varina's corporate limits, side and rear yard fences max out at 6 feet and front yard fences at 4 feet, with opaque fences prohibited in front yards. In the ETJ there is no maximum height for side and rear yards. Some websites list 8 feet for Fuquay-Varina — the Town's own [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) says six. Front yards, side and rear yards, corner lots, and the ETJ are covered in our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/)."),
 ("How do I know if I'm in the town limits or the ETJ?",
  "Your mailing address won't tell you. Zip 27526 reaches well past town limits, and its southern part is in Harnett County. Wake County's [iMAPS](https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information) shows a Jurisdiction line for an address, or you can call the Town of Fuquay-Varina Planning Department at (919) 552-1429. That is the Town's number, not ours."),
 ("Does my HOA have to approve the fence?",
  "If your home is in an HOA, get its written approval before work starts. The [Town's fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says HOA rules or deed restrictions can be stricter than the Town's, and the Town's standards still apply on top of them. We can't approve a fence for your HOA or promise that it will be approved. Our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) walks through the steps."),
 ("How deep do fence posts need to go here?",
  "There is no inspected code depth for a residential fence post in Fuquay-Varina, because fences don't need a Town permit. A common practice is to bury about one third of the post, often about 24 to 36 inches for a 6-foot fence. In Piedmont clay, drainage at the bottom of the hole matters as much as depth. Our [red clay fence post guide](/blog/piedmont-red-clay-fence-posts/) explains why."),
 ("Why does my white vinyl fence look orange at the bottom?",
  "Red clay. Cecil, North Carolina's state soil, gets its red color from iron oxides ([NC state soil guide](https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf)). When rain splashes bare clay onto a white fence, the bottom stains first. Grass or mulch along the fence line cuts down on splash. Clean with a product made for vinyl, and check the fence maker's care guide before using high pressure."),
 ("When is the best time of year to install a fence?",
  "Many people aim for spring or fall. Clay is sticky when wet and hard when dry ([NC State Extension](https://content.ces.ncsu.edu/extension-gardener-handbook/1-soils-and-plant-nutrients)), so very wet weeks and baked midsummer ground can both slow digging. Fences can go in year-round, so ask a local fence pro about their schedule."),
 ("What does North Carolina require for a pool fence?",
  "The 2018 North Carolina Residential Code is still in effect, because the 2024 code was postponed ([NC Office of the State Fire Marshal](https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code)). Its Appendix V says a pool barrier must be at least 48 inches tall, with no more than a 2-inch gap at the bottom (4 inches over a solid surface), no opening that passes a 4-inch sphere, and gates that open outward and are self-closing and self-latching ([OSFM interpretation](https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open)). Our [aluminum and pool fence page](/services/aluminum-pool-fences.html) has the details."),
]

SERVICE_TITLES = {
    "fence-repair": "Fence Repair in Fuquay-Varina, NC: Repair or Replace?",
    "vinyl-fences": "Vinyl Fences in Fuquay-Varina, NC: Care, Styles, Quotes",
    "wood-privacy-fences": "Wood Privacy Fences in Fuquay-Varina, NC",
    "aluminum-pool-fences": "Aluminum Pool Fence Quotes in Fuquay-Varina, NC",
    "chain-link-fences": "Chain Link Fences in Fuquay-Varina, NC",
}
SERVICE_RELATED = {
    "fence-repair": [
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
        ("blog/fence-cost-factors-fuquay-varina/", "What changes fence cost"),
        ("blog/fence-height-limits-fuquay-varina/", "Fence height limits"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA fence approval"),
        ("faq.html", "Fence FAQ"),
    ],
    "vinyl-fences": [
        ("areas/fuquay-varina.html", "Fuquay-Varina fences"),
        ("faq.html", "Fence FAQ"),
        ("blog/vinyl-vs-wood-privacy-fuquay-varina/", "Vinyl vs wood"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
    ],
    "wood-privacy-fences": [
        ("areas/fuquay-varina.html", "Fuquay-Varina fences"),
        ("faq.html", "Fence FAQ"),
        ("blog/vinyl-vs-wood-privacy-fuquay-varina/", "Vinyl vs wood"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
    ],
    "aluminum-pool-fences": [
        ("areas/fuquay-varina.html", "Fuquay-Varina fences"),
        ("faq.html", "Fence FAQ"),
        ("blog/fence-permit-fuquay-varina/", "Fence permits"),
        ("services/vinyl-fences.html", "Vinyl fences"),
    ],
    "chain-link-fences": [
        ("blog/chain-link-fence-southern-wake/", "Chain link in southern Wake"),
        ("blog/fences-for-dogs-fuquay-varina/", "Fences for dogs"),
        ("areas/fuquay-varina.html", "Fuquay-Varina fences"),
        ("areas/holly-springs.html", "Holly Springs fences"),
        ("areas/angier.html", "Angier fences"),
        ("faq.html", "Fence FAQ"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA fence approval"),
    ],
}
AREA_RELATED = {
    "fuquay-varina": [
        ("blog/fence-height-limits-fuquay-varina/", "Fence height limits"),
        ("blog/fences-for-dogs-fuquay-varina/", "Fences for dogs"),
        ("services/aluminum-pool-fences.html", "Pool fence rules"),
        ("faq.html", "Fence FAQ"),
        ("blog/fence-permit-fuquay-varina/", "Fence permit guide"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA approval"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
        ("services/wood-privacy-fences.html", "Wood privacy fences"),
    ],
    "holly-springs": [
        ("blog/holly-springs-new-build-fence/", "New construction fences"),
        ("services/aluminum-pool-fences.html", "Pool fence rules"),
        ("blog/fence-permit-rules-southern-wake-towns/", "Fence permits by town"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA fence approval"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
        ("services/vinyl-fences.html", "Vinyl fences"),
    ],
    "angier": [
        ("blog/fence-permit-rules-southern-wake-towns/", "Fence permits by town"),
        ("blog/fence-permit-fuquay-varina/", "How Fuquay permits differ"),
        ("blog/chain-link-fence-southern-wake/", "Chain link in southern Wake"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA fence approval"),
        ("services/chain-link-fences.html", "Chain link fences"),
    ],
    "willow-spring": [
        ("blog/willow-spring-fence-rules/", "Willow Spring fence rules"),
        ("services/chain-link-fences.html", "Chain link fences"),
        ("services/wood-privacy-fences.html", "Wood privacy fences"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
    ],
    "garner": [
        ("blog/fence-permit-rules-southern-wake-towns/", "Fence permits by town"),
        ("services/wood-privacy-fences.html", "Wood privacy fences"),
        ("services/aluminum-pool-fences.html", "Pool fence rules"),
        ("blog/piedmont-red-clay-fence-posts/", "Replacing posts in clay"),
        ("blog/hoa-fence-approval-fuquay-varina/", "HOA fence approval"),
    ],
}

# Homeowner FAQs on each service page. Mirrored in FAQPage JSON-LD. Rule answers cite the
# official source inline; the page's Sources list already carries every URL used here.
_FV_FAQ = "https://www.fuquay-varina.org/Faq.aspx?QID=218"
_FV_LDO = "https://online.flippingbook.com/view/1031340238/219/"
_FV_LDO_A = "https://online.flippingbook.com/view/1031340238/220/"
_OSFM_AV105 = "https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open"
_OSFM_DELAY = "https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code"
_OSFM_PERMIT = "https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open"
_USFS_PT = "https://research.fs.usda.gov/treesearch/59612"
SERVICE_FAQS = {
    "fence-repair": [
        ("Can one leaning fence post be fixed without a new fence?",
         "Often, yes, if the rest of the fence is solid. If the post is soft at the ground, the post itself usually has to be replaced. If many posts are soft, ask for a price on a new fence too."),
        ("Do I need a permit to replace a fence in Fuquay-Varina?",
         f"The Town says no permit is needed to install a fence inside town limits or the ETJ ([Town fence FAQ]({_FV_FAQ})). The Town's height and placement rules still apply, and your HOA may need to approve the new fence."),
        ("Can I burn old fence boards?",
         f"Not treated wood. The USDA Forest Service says used treated wood must not be burned in open fires, because it may give off toxic gases ([USDA Forest Service]({_USFS_PT}))."),
        ("What do I pick in the form for a repair?",
         "Pick the type of fence you have now, or \"Not sure yet.\" The form has no repair choice, so tell us it's a repair when we follow up."),
    ],
    "vinyl-fences": [
        ("Do I need a permit for a vinyl fence in Fuquay-Varina?",
         f"No. The Town says no permit is needed for a fence inside town limits or the ETJ ([Town fence FAQ]({_FV_FAQ})). If you have an HOA, get its approval in writing first. The Town says its own rules still apply too."),
        ("How tall can a vinyl fence be?",
         f"Inside town limits, up to 6 feet in the side and back yards. In the front yard, the limit is 4 feet, and the fence can't be solid ([Town ordinance, Sec. 9-1303]({_FV_LDO})). That is why vinyl picket is the usual pick out front."),
        ("How close to the property line can a vinyl fence go?",
         f"The Town says to set a fence at least 3 inches inside your property line ([Town fence FAQ]({_FV_FAQ})). The ordinance also says the finished side faces out, toward the street or your neighbor ([Sec. 9-1303(a)]({_FV_LDO_A}))."),
        ("How do I get red clay stains off white vinyl?",
         "Use a cleaner made for vinyl and a soft brush. Check the fence maker's care guide first. A pressure washer on full blast can scar some panels. Grass or mulch along the fence line cuts down on new splash."),
    ],
    "wood-privacy-fences": [
        ("Do I need a permit for a wood fence in Fuquay-Varina?",
         f"No. The Town says no permit is needed for a fence inside town limits or the ETJ ([Town fence FAQ]({_FV_FAQ})). An HOA may still need to approve it in writing."),
        ("Can I build an 8-foot wood fence?",
         f"Not inside town limits, where side and back yard fences top out at 6 feet. In the ETJ, the ordinance sets no height limit for side and back yards ([Town ordinance, Sec. 9-1303]({_FV_LDO})). Check which one covers your lot first."),
        ("Does a wood fence need a gap at the bottom?",
         f"Yes, for a privacy fence. The Town says privacy fences should have a 2-inch gap at the bottom so stormwater can drain ([Town fence FAQ]({_FV_FAQ})). The gap also keeps the bottom board out of wet soil."),
        ("How deep do wood fence posts go?",
         f"A common practice is to bury about one third of the post, often 24 to 36 inches for a 6-foot fence. That is common practice, not a Town rule. Ask for posts treated for ground contact, often labeled UC4A ([USDA Forest Service]({_USFS_PT}))."),
    ],
    "aluminum-pool-fences": [
        ("Which pool fence code applies in North Carolina right now?",
         f"The 2018 North Carolina Residential Code. The 2024 code was delayed, so the 2018 code stays in effect for now ([NC Office of the State Fire Marshal]({_OSFM_DELAY})). Ask your inspector which edition they use."),
        ("How tall does a pool fence have to be?",
         f"At least 48 inches, measured on the side away from the pool. The gap at the bottom can be no more than 2 inches, and no opening can let a 4-inch ball pass through ([OSFM, 2018 NCRC Sec. AV105.2]({_OSFM_AV105}))."),
        ("What kind of gate does a pool fence need?",
         f"A walk-through gate must open outward, away from the pool. It must close and latch by itself, and it must be able to take a lock ([OSFM, 2018 NCRC Sec. AV105.2]({_OSFM_AV105}))."),
        ("Is the pool fence part of the pool permit?",
         f"In Fuquay-Varina, a fence alone doesn't need a permit, but a pool does ([Town fence FAQ]({_FV_FAQ})). The state fire marshal's office says the barrier for a new pool is part of the pool's permit ([OSFM: pool barrier permits]({_OSFM_PERMIT}))."),
        ("Can a pool fence go in the front yard?",
         f"It's tight. Inside town limits, a front yard fence can be no taller than 4 feet and can't be solid ([Town ordinance, Sec. 9-1303]({_FV_LDO})). A pool fence must be at least 48 inches, which is exactly 4 feet. Most pools fit better in the side or back yard."),
    ],
    "chain-link-fences": [
        ("Can I use plain silver chain link in Fuquay-Varina?",
         f"Not inside town limits. The Town's ordinance says chain link there must be coated in black or green. In the ETJ, the ordinance doesn't ban any fence material ([Town ordinance, Sec. 9-1303]({_FV_LDO}))."),
        ("Do I need a permit for a chain link fence?",
         f"Not in Fuquay-Varina. The Town says no permit is needed for a fence inside town limits or the ETJ ([Town fence FAQ]({_FV_FAQ}))."),
        ("Does chain link need a gap at the bottom?",
         f"No. Inside town limits, the ordinance's 2-inch ground gap does not apply to chain link ([Town ordinance, Sec. 9-1303]({_FV_LDO}))."),
        ("How tall can a chain link fence be?",
         f"Inside town limits, up to 6 feet in the side and back yards and 4 feet in the front yard. In the ETJ, there is no height limit for side and back yards ([Town ordinance, Sec. 9-1303]({_FV_LDO}))."),
    ],
}

def _faq_visible(text):
    """Visible FAQ answer: markdown links become inline source links."""
    return _MD_LINK.sub(lambda m: f'<a href="{m.group(2)}" rel="noopener">{m.group(1)}</a>', text)

def service_faq_html(slug, label):
    pairs = SERVICE_FAQS.get(slug) or []
    if not pairs:
        return ""
    out = f"<h2>{html.escape(label, quote=False)} FAQ</h2>"
    for q, a in pairs:
        out += f'<h3>{html.escape(q, quote=False)}</h3><p>{_faq_visible(a)}</p>'
    return out

def service_page(slug, nav_name, head_name):
    body, desc = SERVICE_BODY[slug]
    plain_name = html.unescape(head_name)
    title = SERVICE_TITLES[slug]
    canon = f"{BASE}/services/{slug}.html"
    svc_ld = _ld({
        "@context": "https://schema.org",
        "@type": "Service",
        "name": plain_name,
        "serviceType": "Fence contractor matching",
        "provider": _biz_node(),
        "areaServed": {"@type": "City", "name": f"{CITY}, {STATE}"},
        "description": desc,
    })
    faqs = SERVICE_FAQS.get(slug) or []
    faq_ld = _faqpage_ld(faqs) if faqs else ""
    # FAQ sits right before the page's Sources list, so every cited URL is listed below it.
    faq_label = html.unescape(nav_name).replace(" Fences", " Fence")
    if faqs:
        body = body.replace("<h2>Sources</h2>", service_faq_html(slug, faq_label) + "\n<h2>Sources</h2>", 1)
    nav, bc_ld = crumbs(1, [("Services", None), (nav_name.replace("&amp;", "&"), None)], canon)
    return (head(title, desc, canon, 1, svc_ld + faq_ld + bc_ld) + header(1) + nav +
            f'<main><section class="hero hero-inner"><div class="container hero-content">'
            f'<p class="hero-eyebrow">{CITY}, {STATE}</p><h1>{head_name} in {CITY}</h1>'
            f'<p class="hero-sub">Serving {CITY} and nearby. We connect you with an independent local fence pro, and we link this town\'s rules so you know what applies.</p>'
            f'<div class="hero-cta"><a class="btn btn-primary btn-lg" href="#quote">Get My Free Estimate</a></div>'
            f'</div></section><section class="section"><div class="container prose">{body}'
            f'<p class="prose-cross">Other services: ' +
            " &middot; ".join(f'<a href="{s}.html">{n}</a>' for s, n, _ in SERVICES + [REPAIR_PAGE] if s != slug) +
            f'</p>' + related_links(1, SERVICE_RELATED[slug]) +
            f'</div></section>' + content_img(1, lazy=True, photo=SERVICE_PHOTO.get(slug, "cedar")) + form(f"services/{slug}", depth=1) + '</main>' + footer(1))

AREA_FAQS = {
    "fuquay-varina": [
        ("If I'm in the ETJ, am I \"in town\"?",
         "No. The ETJ is outside town limits. Town zoning and development standards apply there, but ETJ owners don't pay Town taxes."),
        ("Where do I apply for a permit for a shed or addition in the ETJ?",
         "At Fuquay-Varina Town Hall, not in downtown Raleigh. (A fence itself doesn't need a Town permit, as covered above on this page.)"),
        ("Does Harnett County require a fence permit?",
         "For a residential lot in Harnett County's own jurisdiction, no. The county says it does not regulate fences on residential lots. A town's limits or ETJ, an HOA, and easements can still apply."),
    ],
    "holly-springs": [
        ("Do I need a permit for a fence in Holly Springs?",
         "Usually not. The Town says it does not require a permit for fences, but it may require one for certain types of fences, decorative walls, or retaining walls."),
        ("How tall can a backyard fence be in Holly Springs?",
         "The Town lists 6 feet for side and rear yards and 4 feet for front yards."),
        ("Where can a fence go on a corner lot?",
         "The Town says a fence along a side-corner lot line can't be closer to the front of the lot than half the depth of the building footprint."),
        ("Can I put a fence in a greenway or drainage easement?",
         "Not in a public easement, such as a greenway, utility, water, sewer, or drainage easement. In a private drainage easement, the Town says it is up to the HOA, landowner, or other group the easement serves."),
    ],
    "angier": [
        ("Do I need a permit to build a fence in Angier?",
         "Inside town limits, yes. The Town requires a land use permit for a fence. In unincorporated Harnett County, the county says no fence permit is required on a residential lot."),
        ("Can I build a fence taller than 6 feet in Angier?",
         "Only with a special use permit from the Board of Adjustment on a residential property."),
        ("Can a fence go in an easement in Angier?",
         "No. The ordinance says fences can't be installed within or across any private or public easement."),
        ("What if my yard is in a floodplain?",
         "The ordinance requires at least four inches of open space at the base of the fence so water can flow through."),
    ],
    "willow-spring": [
        ("How do I tell whether my Willow Spring address is in Wake or Johnston County?",
         "Use Wake County's iMAPS \"Jurisdiction\" lookup, or Johnston County's online GIS map."),
        ("Does a Willow Spring fence need a Wake County permit?",
         "Wake County exempts fences that mainly enclose the perimeter of a lot, unless the property is in a special flood hazard area."),
        ("How close to the property line can I build in Johnston County?",
         "The county has no fence setback rule, but recommends staying 1 to 2 feet inside the line."),
    ],
    "garner": [
        ("Do I need a permit to build a fence in Garner?",
         "For certain residential fences and walls, yes. The Town requires an approved Zoning Compliance Permit first, and it asks you to talk with Planning before you apply."),
        ("How tall can a backyard privacy fence be in Garner?",
         "Up to 6 feet in side and rear yards. A solid fence up to 8 feet needs a special exception from the Board of Adjustment."),
        ("Can I put a fence in an easement in Garner?",
         "Not in an access or utility easement. A drainage easement may be allowed under certain conditions, with a signed easement waiver."),
    ],
}

def web_page_ld(name, url, description):
    """Typed page node. The business sits inside it, so no untyped @id stub is needed."""
    return _ld({
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": name,
        "url": url,
        "description": description,
        "publisher": _biz_node(),
    })

def _faq_plain(text):
    """FAQ JSON-LD text. Visible answers may use markdown links; schema stays plain."""
    return _MD_LINK.sub(lambda m: m.group(1), text)

def _faqpage_ld(pairs):
    """FAQPage JSON-LD. The business is the publisher, inside this typed node."""
    return _ld({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "publisher": _biz_node(),
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": _faq_plain(a)}}
            for q, a in pairs
        ],
    })

# Per-area title overrides. Areas not listed here use the default "Find a Fence Company in ..." title.
# Fuquay-Varina leads with its fence rules so it doesn't compete with the homepage title.
AREA_TITLES = {
    "fuquay-varina": "Fuquay-Varina Fence Rules: Town, ETJ, and Harnett County",
    "willow-spring": "Find a Willow Spring, NC Fence Company: Rules + Free Quotes",
}

def area_page(slug, name, zipc):
    body, desc = AREA_BODY[slug]
    title = AREA_TITLES.get(slug, f"Find a Fence Company in {name}, {STATE} | Free Quotes")
    canon = f"{BASE}/areas/{slug}.html"
    nav, bc_ld = crumbs(1, [("Service Area", None), (name, None)], canon)
    faqs = AREA_FAQS.get(slug) or []
    page_ld = _faqpage_ld(faqs) if faqs else web_page_ld(title, canon, desc)
    return (head(title, desc, canon, 1, page_ld + bc_ld) + header(1) + nav +
            f'<main><section class="hero hero-inner"><div class="container hero-content">'
            f'<p class="hero-eyebrow">{name}, {STATE} &middot; {zipc}</p>'
            f'<h1>Fence Installation Quotes in {name}, {STATE}</h1>'
            f'<p class="hero-sub">Wood, vinyl, aluminum, or chain link. We connect you with an independent local fence pro who serves {name}.</p>'
            f'<div class="hero-cta"><a class="btn btn-primary btn-lg" href="#quote">Get My Free Estimate</a></div>'
            f'</div></section><section class="section"><div class="container prose">{body}'
            f'<h2>Fence services in {name}</h2><ul class="prose-list">' +
            "".join(f'<li><a href="../services/{s}.html">{n}</a></li>' for s, n, _ in SERVICES) +
            f'</ul><p class="prose-cross">Nearby: ' +
            " &middot; ".join(f'<a href="{s}.html">{n}</a>' for s, n, _ in AREAS if s != slug) +
            f'</p>' + related_links(1, AREA_RELATED[slug]) +
            f'</div></section>' + content_img(1, lazy=True) +
            form(f"areas/{slug}", f"Free Fence Estimate in {name}", depth=1) +
            '</main>' + footer(1))

def home():
    title = f"{CITY} Fence Installation Quotes from Local Pros"
    desc = (f"Get matched with an independent local fence pro in {CITY}, NC and southern Wake County. "
            f"Vinyl, wood, aluminum, and chain link. Town rules linked.")
    cards = ""
    for s, n, h in SERVICES:
        blurb = {"vinyl-fences":"Privacy and picket vinyl. No painting or staining, though white vinyl near red clay needs washing.",
                 "wood-privacy-fences":"Board-on-board and shadowbox privacy. Ask how posts will drain in red clay.",
                 "aluminum-pool-fences":"Powder-coated aluminum, including pool barriers. See the NC pool barrier basics first.",
                 "chain-link-fences":"Affordable and durable for pets, property lines and larger lots. Black or green coated in town limits."}[s]
        cards += (f'<article class="service-card"><div class="service-body"><h3>{n}</h3><p>{blurb}</p>'
                  f'<p class="card-link"><a href="services/{s}.html">{n} details &rarr;</a></p></div></article>')
    zips = "".join(f'<li><strong><a href="areas/{s}.html">{n}</a></strong> <span>{z}</span></li>'
                   for s, n, z in AREAS)
    return (head(title, desc, f"{BASE}/", 0, biz_ld(), extra_meta=HERO_PRELOAD) + header(0) +
f"""<main>
<section class="hero-full" aria-labelledby="hero-heading">
  {hero_photo()}
  <div class="container hero-full-content">
    <p class="hero-eyebrow">{CITY} &amp; Southern Wake County, {STATE}</p>
    <h1 id="hero-heading">Find a Fence Company in {CITY}, {STATE}</h1>
    <p class="hero-sub">Get a free quote from an independent local fence pro for vinyl, wood privacy,
       aluminum or chain link.</p>
    <div class="hero-cta">
      <a class="btn btn-primary btn-xl" href="#quote">Get My Free Estimate</a>
    </div>
    <ul class="hero-badges"><li>Free, no-obligation quotes</li><li>Serving {CITY} and nearby</li><li>Town fence rules covered in every guide</li></ul>
  </div>
</section>

<section class="section services" id="services">
  <div class="container">
    <div class="section-head"><p class="eyebrow">Fence Types</p>
      <h2>Fence Quotes for {CITY} Homeowners</h2>
      <p class="section-lead">Pick a style that fits your yard, your HOA, and the ground under it.</p></div>
    <div class="card-grid">{cards}</div>
    <p class="prose-cross">Already have a fence that's leaning or rotting? See <a href="services/fence-repair.html">fence repair or replacement</a>.</p>
  </div>
</section>

<section class="section why" id="why">
  <div class="container">
    <div class="section-head"><p class="eyebrow">Why {BRAND}</p>
      <h2>We Know the Local Rules</h2></div>
    <div class="why-grid">
      <div class="why-item"><h3>Which rules apply to your lot</h3>
        <p>Inside town limits, side and rear fences can be up to 6 feet. In the ETJ, the Town sets no maximum
           for side and rear yards (<a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town ordinance, Sec. 9-1303</a>).
           Same 27526 address, different rules, so check which one covers your lot before anyone quotes the job.
           Front, side, rear, corner lots, and the ETJ are in our <a href="blog/fence-height-limits-fuquay-varina/">fence height limits guide</a>.</p></div>
      <div class="why-item"><h3>No permit needed &mdash; but your HOA matters</h3>
        <p>The Town says a fence needs no permit in town limits or the ETJ
           (<a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town fence FAQ</a>). If you're in an HOA, plan on
           getting its written approval first. Our <a href="blog/fence-permit-fuquay-varina/">fence permit
           guide</a> links the Town's own rules.</p></div>
      <div class="why-item"><h3>Red clay under the yard</h3>
        <p>Cecil, a common soil here, has a sandy top layer about 8 inches deep over red clay
           (<a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA soil series</a>).
           A post hole in clay can hold water, so ask any fence pro how the posts will drain.
           <a href="blog/piedmont-red-clay-fence-posts/">Why red clay loosens fence posts</a>.</p></div>
      <div class="why-item"><h3>Every fence style</h3>
        <p>Vinyl, wood, aluminum, and chain link. Tell us what the property needs, and we'll connect you with a local pro.</p></div>
    </div>
    <p class="prose-cross">Sources: <a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a> &middot;
       <a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a> &middot;
       <a href="https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html" rel="noopener">USDA Cecil soil series</a></p>
  </div>
</section>

<section class="section area" id="area">
  <div class="container area-inner"><div class="area-copy">
    <p class="eyebrow">Service Area</p>
    <h2>Serving {CITY} &amp; Southern Wake County</h2>
    <p>From downtown Fuquay-Varina out to Holly Springs, Angier, Willow Spring and Garner. Zip 27526 reaches
       well past town limits and into Harnett County, so tell us your street address and we'll check whether a
       local fence pro serves your street.</p>
    <ul class="zip-list">{zips}</ul>
    <p class="area-note">Not sure if you're in our area?
      <a href="#quote">Send your street address and ZIP</a> and we'll let you know.</p>
  </div></div>
</section>
""" + cta_band() + form("home", depth=0) + "</main>" + footer(0))

def faq_page():
    title = f"Fence FAQ &mdash; {CITY}, {STATE} | {BRAND}"
    desc = ("Permits, height limits, HOA approval, post depth, red clay staining and NC pool barrier code "
            f"— answered for {CITY} homeowners.")
    nav, bc_ld = crumbs(0, [("FAQ", None)], f"{BASE}/faq.html")
    body = "".join(f'<div class="faq-item"><h2>{html.escape(q)}</h2><p>{_inline(a, 0)}</p></div>'
                   for q, a in FAQS)
    body += (
        '<h2>Sources</h2><ul class="prose-list">'
        '<li><a href="https://www.fuquay-varina.org/Faq.aspx?QID=218" rel="noopener">Town of Fuquay-Varina fence FAQ</a></li>'
        '<li><a href="https://online.flippingbook.com/view/1031340238/219/" rel="noopener">Town of Fuquay-Varina Land Development Ordinance, Sec. 9-1303</a></li>'
        '<li><a href="https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information" rel="noopener">Wake County iMAPS</a></li>'
        '<li><a href="https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open" rel="noopener">NC Office of the State Fire Marshal, pool barrier permits</a></li>'
        '<li><a href="https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code" rel="noopener">NC Office of the State Fire Marshal, 2024 code delay</a></li>'
        '<li><a href="https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open" rel="noopener">NC OSFM interpretation, 2018 NCRC pool barriers</a></li>'
        '<li><a href="https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf" rel="noopener">North Carolina state soil booklet</a></li>'
        '<li><a href="https://content.ces.ncsu.edu/extension-gardener-handbook/1-soils-and-plant-nutrients" rel="noopener">NC State Extension Gardener Handbook, soils chapter</a></li>'
        '</ul>')
    more = related_links(0, [
        ("services/wood-privacy-fences.html", "Wood privacy fences"),
        ("services/vinyl-fences.html", "Vinyl fences"),
        ("areas/fuquay-varina.html", "Fuquay-Varina"),
        ("blog/piedmont-red-clay-fence-posts/", "Red clay fence posts"),
        ("blog/fence-permit-fuquay-varina/", "Fence permits"),
    ])
    return (head(title, desc, f"{BASE}/faq.html", 0, _faqpage_ld(FAQS) + bc_ld) + header(0) + nav +
            f'<main><section class="hero hero-inner"><div class="container hero-content">'
            f'<p class="hero-eyebrow">Fence FAQ</p><h1>Fence Questions, Answered for {CITY}</h1>'
            f'<p class="hero-sub">Permits, heights, HOAs, clay and pool code &mdash; the questions we get most.</p>'
            f'</div></section><section class="section"><div class="container prose faq-list">{body}{more}</div></section>'
            + content_img(0, lazy=True) + form("faq", depth=0) + '</main>' + footer(0))

def _json(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

def privacy_page():
    title = f"Privacy Policy | {BRAND}"
    desc = (f"Privacy policy for {BRAND}. What the estimate form collects, how we use it, "
            "and how to ask us to delete it.")
    nav, bc_ld = crumbs(0, [("Privacy Policy", None)], f"{BASE}/privacy.html")
    return (head(title, desc, f"{BASE}/privacy.html", 0, web_page_ld(title, f"{BASE}/privacy.html", desc) + bc_ld)
            + header(0) + nav + f"""<main><section class="section"><div class="container prose">
<h1>Privacy Policy</h1>
<p><em>Last updated: December 2026</em></p>
<h2>What we collect</h2>
<p>When you submit our estimate form we collect the name, phone number, email address, and property
address you provide, along with your selected fence type and timeline. ZIP is not a separate field.
If the address includes a ZIP code, we read that ZIP from the address so we know which part of the
service area the property is in. We also collect standard analytics
data such as pages visited and referring source.</p>
<h2>How we use it</h2>
<p>We use your information to contact you about your fence estimate and to connect you with a local
fence contractor. That contractor may pay us a fee for connecting you.</p>
<h2>Who we share it with</h2>
<p>We share your project details with the independent local fence contractor serving your area so they can
prepare your estimate. We also use service providers &mdash; including analytics and automation tools
&mdash; that process data on our behalf.</p>
<h2>Advertising</h2>
<p>We advertise on Facebook and Instagram and use the Meta Pixel and Google Analytics to measure performance.
These services may set cookies. You can opt out of personalized advertising through your Meta and Google
account settings.</p>
<h2>Your choices</h2>
<p>You can ask us to delete your information at any time. If you no longer wish to be contacted, reply STOP
to any text from us, or tell us when we follow up, and we will stop.</p>
<h2>Text Messaging (SMS)</h2>
<p>If you submit an estimate request, we may text you at the number you provide about that request &mdash;
follow-up on your fence estimate, scheduling, and related project updates. Reply STOP to opt out. Program details, including message frequency and help instructions, are in our
<a href="terms.html">Terms and Conditions</a>.</p>
<p>No mobile information will be shared with third parties or affiliates for marketing or promotional
purposes. Text-messaging originator opt-in data and consent will not be shared with any third parties.</p>
<h2>Contact</h2>
<p>Questions about this policy? Send them through the estimate form on this page and we'll follow up.</p>
</div></section>""" + content_img(0, lazy=True) + form("privacy", depth=0) + "</main>" + footer(0))

def terms_page():
    title = f"Terms and Conditions | {BRAND}"
    nav, bc_ld = crumbs(0, [("Terms and Conditions", None)], f"{BASE}/terms.html")
    desc = f"Terms and conditions for {BRAND}, including SMS text messaging terms."
    return (head(title, desc, f"{BASE}/terms.html", 0, web_page_ld("Terms and Conditions", f"{BASE}/terms.html", desc) + bc_ld)
            + header(0) + nav + f"""<main><section class="section"><div class="container prose">
<h1>Terms and Conditions</h1>
<p><em>Last updated: October 2026</em></p>
<h2>Who operates this site</h2>
<p>This website is operated by {BRAND} (the operator of this website) (&ldquo;we&rdquo; or
&ldquo;us&rdquo;). {BRAND} is a referral and lead service for homeowners in {CITY}, North Carolina and
nearby communities. The only public contact for this site is the estimate request form.</p>
<h2>We are not the fence contractor</h2>
<p>We connect you with an independent local fence contractor. We are not that contractor, and we
do not install the fence ourselves. If you decide to hire the contractor, your agreement for the work is
with the contractor. The contractor is responsible for its own estimates, scheduling, materials, and the
quality of its work.</p>
<h2>No guarantee of pricing, availability, or work</h2>
<p>Requesting an estimate does not guarantee a price, a start date, or that a contractor is available for
your project. We do not guarantee the contractor&rsquo;s pricing, availability, or the quality of any work
the contractor performs.</p>
<h2>Acceptable use</h2>
<p>You may use this site to learn about fence options in our service area and to request an estimate. Do not
misuse the site &mdash; for example by submitting information you know is false, interfering with the site,
or using it for anything unlawful.</p>
<h2>Estimates</h2>
<p>Estimate requests are free and do not require you to purchase anything. Please give accurate project
details so we can tell whether a local contractor can help.</p>
<h2>Limitation of liability</h2>
<p>This site is provided as-is. To the fullest extent allowed by law, {BRAND} (the operator of this website) is not liable
for indirect, incidental, or consequential damages arising from your use of the site, or for the
contractor&rsquo;s acts, omissions, pricing, scheduling, or workmanship.</p>
<h2>SMS / Text Messaging Terms</h2>
<p><strong>Program name:</strong> {BRAND}.</p>
<p>If you submit a fence estimate request and give us a mobile number &mdash; on this website or on a
Facebook or Instagram form we use for estimate requests &mdash; we may text you about that request.
Messages are follow-up about your fence estimate, scheduling, and related project updates. They are not
marketing blasts.</p>
<p>Message frequency varies. Message and data rates may apply.</p>
<p>Reply <strong>STOP</strong> to opt out of further texts. Reply <strong>HELP</strong> for help.</p>
<p>Carriers are not liable for delayed or undelivered messages.</p>
<p>Consent to receive texts is not a condition of purchase. You can opt out at any time by replying STOP.</p>
<p>How we handle your information, including mobile numbers and text-message consent, is described in our
<a href="privacy.html">Privacy Policy</a>.</p>
<h2>North Carolina law</h2>
<p>These terms are governed by the laws of the State of North Carolina.</p>
<h2>Contact</h2>
<p>Questions about these terms? Send them through the estimate form on this page and we'll follow up.</p>
</div></section>""" + content_img(0, lazy=True) + form("terms", depth=0) + "</main>" + footer(0))

# ================================= ASSETS =================================
CSS = """:root{--ink:#14281d;--ink-2:#243a2c;--paper:#fff;--mute:#5d6b62;--line:#dfe6e1;
--accent:#2f7d54;--accent-d:#245f41;--warm:#f6f8f6;--rad:10px}
*{box-sizing:border-box}html{scroll-behavior:smooth;overflow-x:clip}
body{margin:0;font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}
img{max-width:100%;height:auto;display:block}
a{color:var(--accent-d)}
.container{width:min(1120px,92%);margin-inline:auto}
.skip-link{position:absolute;left:-9999px;top:0;background:var(--ink);color:#fff;padding:.7rem 1rem;z-index:99}
.skip-link:focus{left:0}
.btn{display:inline-flex;align-items:center;gap:.5rem;justify-content:center;border:0;border-radius:var(--rad);
font-weight:650;text-decoration:none;cursor:pointer;padding:.7rem 1.15rem;font-size:.95rem;transition:.15s}
.btn-primary{background:var(--accent);color:#fff}.btn-primary:hover{background:var(--accent-d)}
.btn-ghost{background:rgba(255,255,255,.12);color:#fff;border:1.5px solid rgba(255,255,255,.55)}
.btn-ghost:hover{background:rgba(255,255,255,.2)}
.btn-lg{padding:.95rem 1.5rem;font-size:1.02rem}.btn-sm{padding:.55rem .9rem;font-size:.88rem}
.btn-block{width:100%}
.site-header{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.97);border-bottom:1px solid var(--line);
backdrop-filter:saturate(180%) blur(8px)}
.header-inner{display:flex;align-items:center;gap:1.2rem;padding:.7rem 0}
.brand{display:flex;align-items:center;gap:.55rem;text-decoration:none;color:var(--ink)}
.brand-mark{color:var(--accent);flex:none}
.brand-text{display:flex;flex-direction:column;line-height:1.04}
.brand-line1{font-weight:800;font-size:1.06rem;letter-spacing:-.02em}
.brand-line2{font-size:.74rem;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
.main-nav{display:flex;gap:1.25rem;margin-left:auto}
.main-nav a{color:var(--ink-2);text-decoration:none;font-size:.93rem;font-weight:550}
.main-nav a:hover{color:var(--accent)}
.header-actions{display:flex;align-items:center;gap:.7rem}
.nav-toggle{display:none;flex-direction:column;gap:4px;background:0;border:0;padding:.45rem;cursor:pointer}
.nav-toggle span{width:21px;height:2px;background:var(--ink);border-radius:2px}
.mobile-nav{display:none;flex-direction:column;padding:.4rem 4% 1rem;border-top:1px solid var(--line)}
.mobile-nav.open{display:flex}
.mobile-nav a{padding:.6rem 0;text-decoration:none;color:var(--ink-2);border-bottom:1px solid var(--line)}
.crumbs{background:var(--warm);border-bottom:1px solid var(--line);font-size:.83rem;color:var(--mute)}
.crumbs .container{padding:.55rem 0}
.crumbs a{color:var(--mute)}.crumbs .sep{opacity:.5;margin:0 .1rem}
.hero{position:relative;background:linear-gradient(160deg,#1c3626,#0f2017);color:#fff;padding:4.5rem 0 4rem}
.hero-inner{padding:3rem 0 2.6rem}
.hero-content{position:relative;max-width:760px}
.hero-eyebrow{text-transform:uppercase;letter-spacing:.14em;font-size:.76rem;font-weight:700;
color:#9ed3b4;margin:0 0 .6rem}
.hero h1{font-size:clamp(1.85rem,4.4vw,2.9rem);line-height:1.13;margin:0 0 .9rem;letter-spacing:-.022em}
.hero-sub{font-size:1.08rem;color:#d7e6dd;margin:0 0 1.5rem;max-width:58ch}
.hero-cta{display:flex;flex-wrap:wrap;gap:.7rem}
.hero-badges{display:flex;flex-wrap:wrap;gap:1.2rem;list-style:none;padding:0;margin:1.8rem 0 0;
font-size:.87rem;color:#a9cbb8}
.hero-badges li::before{content:"✓ ";color:#6fc191;font-weight:700}
.hero-full{position:relative;display:flex;align-items:center;min-height:max(560px,76vh);
background:#16241b;color:#fff;overflow:hidden}
.hero-bg-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:60% 50%}
.hero-full::before{content:"";position:absolute;inset:0;z-index:1;
/* Dark behind the 600px text column wherever the container sits, then fade out. */
background:linear-gradient(90deg,rgba(8,18,12,.88) 0,rgba(8,18,12,.8) max(calc(4% + 620px),calc(50% + 60px)),
rgba(8,18,12,0) max(calc(4% + 980px),calc(50% + 440px)))}
.hero-full-content{position:relative;z-index:2;padding:3.5rem 0}
.hero-full-content>*{max-width:600px}
.hero-full .hero-eyebrow{color:#cfe9d9}
.hero-full h1{font-size:clamp(2rem,4.6vw,3.2rem);line-height:1.1;margin:0 0 1rem;color:#fff}
.hero-full .hero-sub{font-size:clamp(1.125rem,1.6vw,1.25rem);line-height:1.5;color:#f4f7f5;max-width:34em;margin:0 0 1.7rem}
.hero-full .hero-badges{color:#fff;font-size:.95rem;font-weight:500;gap:.6rem 1.4rem}
.hero-full .hero-badges li::before{color:#8fe0b0}
.btn-xl{padding:1.15rem 2rem;font-size:1.15rem;font-weight:700}
.hero-full .btn-primary{background:#f2b633;color:#14281d;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.hero-full .btn-primary:hover{background:#ffc94d}
.hero-full .btn-ghost{background:rgba(0,0,0,.25);border-color:rgba(255,255,255,.85)}
@media(max-width:900px){.hero-full{min-height:max(480px,60vh);align-items:flex-end}
.hero-full::before{background:linear-gradient(180deg,rgba(8,18,12,.74) 0%,rgba(8,18,12,.84) 45%,rgba(8,18,12,.93) 100%)}
.hero-full-content{padding:2.2rem 0 2rem}
.hero-full .hero-cta .btn{width:100%}}
@media(max-width:380px){.hero-full h1{font-size:1.75rem}}
.section{padding:3.6rem 0}
.services{background:var(--warm)}
.section-head{max-width:640px;margin-bottom:2rem}
.eyebrow{text-transform:uppercase;letter-spacing:.14em;font-size:.76rem;font-weight:700;color:var(--accent);margin:0 0 .5rem}
.eyebrow-light{color:#9ed3b4}
.section-head h2,.why h2,.area h2{font-size:clamp(1.45rem,3vw,2rem);margin:0 0 .6rem;letter-spacing:-.02em}
.section-lead{color:var(--mute);margin:0}
.card-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:1.1rem}
.service-card{background:#fff;border:1px solid var(--line);border-radius:var(--rad);overflow:hidden}
.service-body{padding:1.15rem}
.service-body h3{margin:0 0 .45rem;font-size:1.08rem}
.service-body p{margin:0 0 .7rem;color:var(--mute);font-size:.93rem}
.card-link a{font-weight:650;font-size:.9rem;text-decoration:none}
.why-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:1.6rem}
.why-item h3{margin:0 0 .4rem;font-size:1.02rem}
.why-item p{margin:0;color:var(--mute);font-size:.93rem}
.area{background:var(--warm)}
.zip-list{list-style:none;padding:0;margin:1.2rem 0;display:grid;
grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:.55rem}
.zip-list li{display:flex;justify-content:space-between;gap:1rem;padding:.6rem .85rem;background:#fff;
border:1px solid var(--line);border-radius:8px;font-size:.92rem}
.zip-list span{color:var(--mute)}
.zip-list a{text-decoration:none;font-weight:650}
.area-note{color:var(--mute);font-size:.92rem}
.btn-outline{background:#fff;color:var(--accent-d);border:1.5px solid var(--accent-d)}
.btn-outline:hover{background:var(--warm)}
.cta-band{padding:2.2rem 0;background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.cta-band-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:1.25rem 2rem}
.cta-copy{max-width:40rem}
.cta-copy h2{font-size:clamp(1.35rem,2.6vw,1.8rem);margin:0 0 .35rem;letter-spacing:-.02em}
.cta-copy p:last-child{margin:0;color:var(--mute)}
.cta-actions,.inline-cta-actions{display:flex;flex-wrap:wrap;gap:.7rem}
.inline-cta{background:var(--warm);border:1px solid var(--line);border-left:4px solid var(--accent);
border-radius:var(--rad);padding:1rem 1.15rem;margin:1.4rem 0}
.inline-cta p{margin:0 0 .8rem}
.prose{max-width:74ch;overflow-wrap:break-word}
.content-figure{margin:0 0 1.2rem}
.hero .content-figure{margin:0 0 1rem}
.content-img{width:min(100%,280px);height:auto;border-radius:8px}
.prose h2{font-size:1.28rem;margin:2rem 0 .6rem;letter-spacing:-.015em}
.prose h2:first-child{margin-top:0}
.prose p{margin:0 0 1rem}
.prose-list{margin:0 0 1.1rem;padding-left:1.15rem}
.prose-list li{margin-bottom:.45rem}
.prose-cross{font-size:.9rem;color:var(--mute);border-top:1px solid var(--line);padding-top:1rem;margin-top:1.8rem}
.callout{background:var(--warm);border:1px solid var(--line);border-left:4px solid var(--accent);
border-radius:var(--rad);padding:1.1rem 1.2rem;margin:1.4rem 0}
.callout h3{margin:0 0 .7rem;font-size:1rem}
.callout-note{font-size:.87rem;color:var(--mute);margin:.7rem 0 0}
.short-answer{background:var(--warm);border:1px solid var(--line);border-left:4px solid var(--accent);
border-radius:var(--rad);padding:1rem 1.1rem;margin:0 0 1.4rem}
.prose .short-answer .short-answer-label{margin:0 0 .35rem;font-size:.76rem;font-weight:700;
letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
.prose .short-answer p:last-child{margin:0}
@media(max-width:760px){.short-answer{padding:.9rem 1rem;margin:0 0 1.15rem}}
.table-scroll{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch}
.mini-table{width:100%;border-collapse:collapse;font-size:.9rem}
.mini-table th,.mini-table td{text-align:left;padding:.45rem .5rem;border-bottom:1px solid var(--line)}
.mini-table th{font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.faq-list{max-width:74ch}
.faq-item{border-bottom:1px solid var(--line);padding:1.1rem 0}
.faq-item h2{font-size:1.05rem;margin:0 0 .45rem}
.faq-item p{margin:0;color:var(--ink-2)}
.quote{background:var(--ink);color:#fff}
.quote-inner{display:grid;grid-template-columns:1fr 1fr;gap:2.6rem;align-items:start}
.quote-intro h2{font-size:clamp(1.45rem,3vw,2rem);margin:0 0 .7rem;letter-spacing:-.02em}
.quote-intro p{color:#cfe0d6;margin:0 0 1rem}
.quote-points{list-style:none;padding:0;margin:0;font-size:.92rem;color:#a9cbb8}
.quote-points li{padding:.28rem 0}
.quote-points li::before{content:"✓ ";color:#6fc191;font-weight:700}
.quote-form-wrap{background:#fff;color:var(--ink);border-radius:12px;padding:1.5rem}
.field{margin-bottom:.85rem;display:flex;flex-direction:column}
.field-row{display:grid;grid-template-columns:1fr 1fr;gap:.75rem}
.field label{font-size:.83rem;font-weight:650;margin-bottom:.3rem}
.field input,.field select{width:100%;min-width:0;max-width:100%;padding:.65rem .7rem;border:1.5px solid var(--line);border-radius:8px;
font-size:.95rem;font-family:inherit;background:#fff;color:var(--ink)}
.field input:focus,.field select:focus{outline:2px solid var(--accent);outline-offset:1px;border-color:var(--accent)}
.hint{font-size:.78rem;color:var(--mute);margin-top:.25rem}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.consent{font-size:.78rem;color:var(--mute);margin:.7rem 0 0;text-align:center}
.form-status{margin-top:.9rem;padding:.85rem;border-radius:8px;font-size:.92rem}
.form-success{background:#e8f5ee;border:1px solid #b9dfc9}
.form-success strong{display:block;margin-bottom:.2rem}
.form-error{background:#fdecec;border:1px solid #f3c2c2}
.site-footer{background:#0f2017;color:#b7cbc0;font-size:.9rem}
.footer-inner{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:1.8rem;padding:2.6rem 0 2rem}
.footer-brand .brand-text{color:#fff}
.footer-brand .brand-line2{color:#7f9c8c}
.footer-tag{margin:.7rem 0 0;max-width:34ch}
.footer-h{font-size:.78rem;text-transform:uppercase;letter-spacing:.11em;color:#fff;margin:0 0 .7rem}
.footer-col p{margin:0 0 .45rem}
.site-footer a{color:#b7cbc0;text-decoration:none}
.site-footer a:hover{color:#fff;text-decoration:underline}
.site-footer a.btn-primary{color:#ffffff}
.footer-zip{font-size:.8rem;color:#7f9c8c}
.footer-bottom{border-top:1px solid #1d3527}
.footer-bottom-inner{display:flex;justify-content:space-between;gap:1rem;padding:1rem 0;font-size:.82rem}
.footer-bottom p{margin:0}
.mobile-nav a.mobile-nav-cta{color:var(--accent);font-weight:700}
.mobile-cta-bar{display:none;position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--accent);
color:#fff;text-align:center;padding:.85rem;font-weight:700;text-decoration:none;align-items:center;
justify-content:center;gap:.5rem}
@media(max-width:900px){.quote-inner{grid-template-columns:1fr;gap:1.6rem}
.footer-inner{grid-template-columns:1fr 1fr}}
@media(max-width:760px){.main-nav{display:none}.nav-toggle{display:flex}
.hero{padding:3rem 0 2.8rem}
.mobile-cta-bar{display:flex}body{padding-bottom:3.4rem}
.footer-inner{grid-template-columns:1fr}.footer-bottom-inner{flex-direction:column}}
@media(max-width:420px){.field-row{grid-template-columns:1fr}
.header-inner{gap:.4rem}
.brand-line1{font-size:.92rem}
.btn-sm{padding:.5rem .65rem}
.cta-band-inner{align-items:stretch}
.cta-actions,.inline-cta-actions{flex-direction:column}
.cta-actions .btn,.inline-cta-actions .btn{width:100%}}
@media(max-width:1100px){.main-nav{gap:.7rem}.main-nav a{font-size:.86rem}.header-inner{gap:.65rem}}
.blog-post h3{font-size:1.05rem;margin:1.35rem 0 .4rem}
.blog-post .mini-table{margin:0 0 1.1rem}
.blog-card h2{font-size:1.08rem;margin:0 0 .45rem;letter-spacing:-.015em}
.blog-card .post-date{margin:0 0 .35rem;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--accent)}
"""

JS = """/* Fuquay Fencing Pros — nav, lead forms, analytics events */
const LEAD_WEBHOOK_URL = "%WEBHOOK%"; // Cloudflare lead relay (forwards to Zapier). Blank = demo mode (logs, no send).

/* ---------- mobile nav ---------- */
(function(){
  const t=document.querySelector(".nav-toggle"), m=document.getElementById("mobile-nav");
  if(!t||!m) return;
  t.addEventListener("click",()=>{const o=m.classList.toggle("open");t.setAttribute("aria-expanded",String(o));});
  m.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{
    m.classList.remove("open");t.setAttribute("aria-expanded","false");}));
})();

/* ---------- footer year ---------- */
(function(){const y=document.getElementById("year");if(y)y.textContent=new Date().getFullYear();})();

/* ---------- call-click tracking (calls often outnumber form fills) ---------- */
(function(){
  document.querySelectorAll("a[data-call]").forEach(function(a){
    a.addEventListener("click",function(){
      try{ if(window.gtag) gtag("event","click_to_call",{event_category:"lead",
             event_label:location.pathname}); }catch(e){}
      try{ if(window.fbq) fbq("track","Contact",{content_name:"click_to_call",
             page:location.pathname}); }catch(e){}
    });
  });
})();

/* ---------- lead forms (one per page) ---------- */
(function(){
  document.querySelectorAll("form[data-lead-form]").forEach(function(form){
    const btn = form.querySelector('button[type="submit"]');
    const okBox = form.querySelector(".form-success");
    const errBox = form.querySelector(".form-error");
    /* No dwell timer. Autofill fires input on every field and the visitor
       often clicks Submit within a second. Drop only a submit that never had
       a field focus/input/change or a click, touch, or keydown in the form. */
    let interacted = false;
    function markField(ev){
      if(interacted) return;
      const t = ev.target;
      if(!t || !t.matches || !t.matches("input, select, textarea")) return;
      interacted = true;
    }
    function markGesture(){ interacted = true; }
    form.addEventListener("focusin", markField);
    form.addEventListener("input", markField);
    form.addEventListener("change", markField);
    form.addEventListener("click", markGesture);
    form.addEventListener("touchstart", markGesture, {passive:true});
    form.addEventListener("keydown", markGesture);

    function dropSubmit(reason){
      console.warn("Lead submit dropped:", reason);
      try{ if(window.gtag) gtag("event","form_submit_dropped",{event_category:"lead",
             event_label: form.dataset.pageSource || location.pathname,
             drop_reason: reason}); }catch(err){}
      okBox.hidden = false;
    }

    function zipFromAddress(address){
      const text = String(address || "");
      const zipRe = /\\b(\\d{5})(?:-\\d{4})?\\b/g;
      const stateRe = /\\b(?:NC|North Carolina)\\b/gi;
      let stateMatch, followed = "";
      while((stateMatch = stateRe.exec(text))){
        const after = text.slice(stateMatch.index + stateMatch[0].length);
        const z = after.match(/\\b(\\d{5})(?:-\\d{4})?\\b/);
        if(z) followed = z[1];
      }
      if(followed) return followed;
      const all = [];
      let m;
      while((m = zipRe.exec(text))) all.push(m[1]);
      for(let i = all.length - 1; i >= 0; i--) if(all[i].indexOf("27") === 0) return all[i];
      return all.length ? all[all.length - 1] : "";
    }

    form.addEventListener("submit", async function(e){
      e.preventDefault();
      errBox.hidden = true;
      if(!form.checkValidity()){ form.reportValidity(); return; }

      /* spam gates: honeypot stays a silent drop; no-interaction drops are logged */
      if(form.company && form.company.value){ okBox.hidden=false; return; }
      if(!interacted){
        dropSubmit("no_user_interaction");
        return;
      }

      if(btn.getAttribute("aria-busy")==="true") return;
      btn.setAttribute("aria-busy","true");
      const label = btn.textContent; btn.textContent = "Sending…";

      const address = form.address.value.trim();
      const payload = {
        fullName: form.fullName.value.trim(),
        phone:    form.phone.value.trim(),
        email:    (form.email && form.email.value ? form.email.value : "").trim(),
        address:  address,
        zip:      zipFromAddress(address),
        fenceType:form.fenceType.value,
        timeline: form.timeline.value,
        source:   "Website",
        pageSource: form.dataset.pageSource || location.pathname,
        submittedAt: new Date().toISOString(),
        pageUrl:  location.href
      };

      try{
        if(LEAD_WEBHOOK_URL){
          /* Form-urlencoded is CORS-safelisted, so the browser POSTs without a
             preflight. The lead relay forwards the same fields to Zapier, so
             existing Zap maps still match. */
          const r = await fetch(LEAD_WEBHOOK_URL,{method:"POST",
            body: new URLSearchParams(payload)});
          if(!r.ok) throw new Error("HTTP "+r.status);
        } else {
          console.warn("No LEAD_WEBHOOK_URL set — demo mode.", payload);
          await new Promise(r=>setTimeout(r,400));
        }

        /* conversion events */
        try{ if(window.fbq) fbq("track","Lead",{content_name: payload.pageSource,
               content_category: payload.fenceType}); }catch(e){}

        form.querySelectorAll(".field,.field-row,button[type=submit],.consent")
            .forEach(el=>el.style.display="none");
        okBox.hidden = false;
        okBox.scrollIntoView({behavior:"smooth",block:"center"});
        /* One generate_lead after the webhook is OK and the success state is shown.
           The typeof guard keeps a missing gtag from changing that success path. */
        if (typeof gtag === "function") {
          try {
            gtag("event", "generate_lead", {form_id: form.id || "quote_form", page_path: location.pathname});
          } catch (e) {}
        }
      }catch(err){
        console.error("Lead submit failed:",err);
        errBox.hidden = false;
        btn.removeAttribute("aria-busy"); btn.textContent = label;
      }
    });
  });
})();
""".replace("%WEBHOOK%", WEBHOOK)

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" '
           'fill="#2f7d54"/><g fill="#fff"><path d="M5 14l3-4 3 4v13H5z"/><path d="M13 14l3-4 3 4v13h-6z"/>'
           '<path d="M21 14l3-4 3 4v13h-6z"/><rect x="3" y="18" width="26" height="2.2"/>'
           '<rect x="3" y="23" width="26" height="2.2"/></g></svg>')

README = f"""# {BRAND} — site

Static site. No build step, no runtime. Deploys to GitHub Pages.

## ⚠️ Before this goes live — replace these

Open `build.py`, edit the CONFIG block, re-run `python3 build.py`:

| Constant | Current placeholder | Replace with |
|---|---|---|
| `GA4_ID` | `{GA4_ID}` | real GA4 measurement ID |
| `PIXEL_ID` | `{PIXEL_ID}` | real Meta Pixel ID |
| `WEBHOOK` | `{WEBHOOK or "*(blank — demo mode)*"}` | Lead relay URL (Cloudflare Worker), never the Zapier hook |
| `DOMAIN` | `{DOMAIN}` | final domain if different |

The site is form-only: there is no public phone number, and the quote form is the only contact. `GA4_ID` is set (`{GA4_ID}`); every page loads gtag with that measurement ID. `WEBHOOK` is set to the lead relay. Lead forms POST `application/x-www-form-urlencoded` fields to it (fullName, phone, email, address, zip, fenceType, timeline, source, pageSource, submittedAt, pageUrl), and the relay forwards them to the Zapier Catch Hook it keeps as a secret (see "Lead relay" below). Turn the Zap **On** so submissions are received. If `WEBHOOK` is blank, forms run in demo mode (success state + console log, no send). `PIXEL_ID` is set (`{PIXEL_ID}`); every page loads fbq with that Pixel ID.

## What's in here

- `index.html` — home
- `services/` — 4 fence type pages plus fence repair (vinyl first: it's the validated 70/mo term)
- `areas/` — 5 city pages, each with genuinely distinct local content
- `faq.html` — 8 Q&As with FAQPage schema
- `blog/` — guides index and articles (`blog/index.html`, `blog/{{slug}}/index.html`)
- `privacy.html` — required for Meta lead forms and business verification
- `terms.html` — terms and conditions, including SMS / text messaging terms
- `styles.css`, `main.js`, `sitemap.xml`, `robots.txt`, `CNAME`, `favicon.svg`
- `images/` — add `og-image.jpg` here (1200×630); pages already reference it

## What's different from the Summerville build

1. **A lead form on every page**, not just the home page. Each posts a `pageSource` so you know which page
   produced the lead.
2. **Analytics wired in** — GA4 + Meta Pixel, with `generate_lead` and `Lead` events on submit and
   a dormant `click_to_call` / `Contact` hook for `a[data-call]` links (none are on the site now).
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

`build.py` also writes `{INDEXNOW_KEY}.txt` at the site root. The file body is the IndexNow key and nothing else. There is no `.nojekyll` file. GitHub Pages still runs Jekyll for a branch deploy, and Jekyll already copies that root `.txt` through, which is why `https://{DOMAIN}/{INDEXNOW_KEY}.txt` is a public file. After `pages-build-deployment` succeeds on `main`, `.github/workflows/indexnow.yml` POSTs to IndexNow. It sends the HTML pages that changed in that commit, or every URL in `sitemap.xml` when the diff has no page URLs. A failed ping does not fail the Pages deploy. The key is public by design. No secret is required.

**GitHub Pages (admin click — API cannot enable this):** Settings → Pages →
Build and deployment → Source: **Deploy from a branch** → Branch **main** / folder **/ (root)** → Save.
Custom domain: `{DOMAIN}` → Save. After DNS is green, enable **Enforce HTTPS**.

Default Pages URL after enable: `https://jsmitty37.github.io/fuquay-fencing-pros/`
Custom domain URL: `https://{DOMAIN}/`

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
"""


# =============================== BLOG =====================================
# Public article bodies only. SEO header blocks and fact-check footers from
# the drafts are not copied into the generated HTML.

_MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_MD_BOLD = re.compile(r"\*\*([^*]+)\*\*")

def _ld(obj):
    """JSON-LD script. json.dumps so '&' stays '&' (never '&amp;') inside JSON."""
    payload = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + payload + "</script>"

def _rewrite_href(url, depth):
    if url.startswith(("http://", "https://", "mailto:", "tel:")):
        return url
    up = "../" * depth
    if url.startswith("/#"):
        return url
    if url.startswith("/"):
        return up + url.lstrip("/")
    return url

def _inline(text, depth):
    """Escape text, then restore markdown links and bold."""
    def link_sub(m):
        label = html.escape(m.group(1), quote=False)
        href = html.escape(_rewrite_href(m.group(2), depth), quote=True)
        return f'<a href="{href}">{label}</a>'
    def bold_sub(m):
        return "<strong>" + html.escape(m.group(1), quote=False) + "</strong>"
    # Links first so a bold marker cannot swallow a URL. Labels in these posts
    # do not themselves contain bold or nested links.
    escaped_links = []
    def hold_link(m):
        escaped_links.append(link_sub(m))
        return f"\x00LINK{len(escaped_links)-1}\x00"
    held = _MD_LINK.sub(hold_link, text)
    held = _MD_BOLD.sub(bold_sub, held)
    # Escape the remaining plain text without touching the tags we just added
    # or the link placeholders.
    parts = re.split(r"(<strong>.*?</strong>|\x00LINK\d+\x00)", held)
    out = []
    for part in parts:
        if part.startswith("<strong>") or part.startswith("\x00LINK"):
            out.append(part)
        else:
            out.append(html.escape(part, quote=False))
    joined = "".join(out)
    for i, tag in enumerate(escaped_links):
        joined = joined.replace(f"\x00LINK{i}\x00", tag)
    return joined

def _md_blocks(md):
    lines = md.strip().splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            yield ("table", rows)
            continue
        if line.startswith("- "):
            items = []
            while i < n and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            yield ("ul", items)
            continue
        if re.match(r"\d+\. ", line):
            items = []
            while i < n and re.match(r"\d+\. ", lines[i]):
                items.append(re.sub(r"^\d+\. ", "", lines[i]))
                i += 1
            yield ("ol", items)
            continue
        if line.startswith("### "):
            yield ("h3", line[4:])
            i += 1
            continue
        if line.startswith("## "):
            yield ("h2", line[3:])
            i += 1
            continue
        yield ("p", line)
        i += 1

def _cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]

def _block_words(kind, data):
    if kind in ("ul", "ol"):
        text = " ".join(data)
    elif kind == "table":
        text = " ".join(cell for row in data for cell in _cells(row))
    else:
        text = data
    return len(re.findall(r"[A-Za-z0-9']+", text))

def _render_block(kind, data, depth):
    if kind == "h2":
        return f"<h2>{_inline(data, depth)}</h2>"
    if kind == "h3":
        return f"<h3>{_inline(data, depth)}</h3>"
    if kind == "p":
        return f"<p>{_inline(data, depth)}</p>"
    if kind == "ul":
        items = "".join(f"<li>{_inline(item, depth)}</li>" for item in data)
        return f'<ul class="prose-list">{items}</ul>'
    if kind == "ol":
        items = "".join(f"<li>{_inline(item, depth)}</li>" for item in data)
        return f'<ol class="prose-list">{items}</ol>'
    if kind == "table":
        header, body_rows = data[0], data[2:]
        thead = "<thead><tr>" + "".join(f"<th>{_inline(c, depth)}</th>" for c in _cells(header)) + "</tr></thead>"
        tbody = "<tbody>"
        for row in body_rows:
            tbody += "<tr>" + "".join(f"<td>{_inline(c, depth)}</td>" for c in _cells(row)) + "</tr>"
        tbody += "</tbody>"
        return f'<div class="table-scroll"><table class="mini-table">{thead}{tbody}</table></div>'
    return ""

def _mid_cta_index(blocks):
    """Index of the pre-FAQ block after which a mid-article CTA should sit.

    Lands on a section boundary (the block just before the next h2) whose
    running word count is closest to halfway, and not on the opening answer.
    """
    qa_idx = next((i for i, (kind, data) in enumerate(blocks)
                   if kind == "p" and data.startswith("**Quick answer:**")), None)
    faq_idx = next((i for i, (kind, data) in enumerate(blocks)
                    if kind == "h2" and "FAQ" in data), None)
    end = faq_idx if faq_idx is not None else len(blocks)
    if qa_idx is None:
        return None
    weights = [_block_words(kind, data) for kind, data in blocks[:end]]
    total = sum(weights)
    if total == 0:
        return None
    running = 0
    prefix = []
    for w in weights:
        running += w
        prefix.append(running)
    boundaries = [i for i in range(qa_idx + 1, end)
                  if i + 1 < end and blocks[i + 1][0] == "h2"]
    if not boundaries:
        return None
    target = total * 0.5
    return min(boundaries, key=lambda i: abs(prefix[i] - target))

def md_to_html(md, depth, insert_ctas=False):
    blocks = list(_md_blocks(md))
    qa_idx = None
    mid_after = None
    if insert_ctas:
        qa_idx = next((i for i, (kind, data) in enumerate(blocks)
                       if kind == "p" and data.startswith("**Quick answer:**")), None)
        mid_after = _mid_cta_index(blocks)
        if mid_after == qa_idx:
            mid_after = None
    cta = inline_cta() if insert_ctas else ""
    chunks = []
    for i, (kind, data) in enumerate(blocks):
        # The Short answer callout replaces this lede. The source line stays
        # so the opening and mid-article CTAs still land on the same blocks.
        if not (kind == "p" and data.startswith("**Quick answer:**")):
            chunks.append(_render_block(kind, data, depth))
        if insert_ctas and i == qa_idx:
            chunks.append(cta)
        if insert_ctas and i == mid_after:
            chunks.append(cta)
    return "\n".join(chunks)

def extract_faqs(md):
    """Q&A pairs under the post's FAQ heading, for FAQPage JSON-LD."""
    faqs, in_faq, question, buf = [], False, None, []
    for line in md.splitlines():
        if line.startswith("## ") and "FAQ" in line:
            in_faq = True
            continue
        if not in_faq:
            continue
        if line.startswith("## "):
            break  # the FAQ ends at the next section, such as Sources
        if line.startswith("### "):
            if question:
                faqs.append((question, " ".join(buf).strip()))
            question, buf = line[4:].strip(), []
        elif line.strip() and question:
            buf.append(line.strip())
    if question:
        faqs.append((question, " ".join(buf).strip()))
    return faqs

_SRC_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")

_PUBLISHERS = [
    ("online.flippingbook.com/view/1031340238", "Town of Fuquay-Varina"), ("fuquay-varina.org", "Town of Fuquay-Varina"),
    ("hollyspringsnc.gov", "Town of Holly Springs"), ("angier.org", "Town of Angier"),
    ("municode.com/nc/angier", "Town of Angier"), ("municode.com/nc/wake_county", "Wake County"),
    ("garnernc.gov", "Town of Garner"), ("wake.gov", "Wake County"), ("maps.raleighnc.gov", "Wake County and City of Raleigh"),
    ("harnett.org", "Harnett County"), ("johnstonnc.gov", "Johnston County"), ("ncleg.gov", "NC General Assembly"),
    ("nc811.org", "NC 811"), ("ncosfm.gov", "NC Office of the State Fire Marshal"), ("ncdot.gov", "NCDOT"),
    ("ces.ncsu.edu", "NC State Extension"), ("usda.gov", "USDA"), ("soils4teachers.org", "Soil Science Society of America"),
    ("iccsafe.org", "International Code Council"), ("census.gov", "U.S. Census Bureau"),
    ("weather.gov", "National Weather Service"), ("akc.org", "American Kennel Club"),
]

def _publisher(url):
    return next((name for key, name in _PUBLISHERS if key in url), "")

def with_sources(md):
    """Append a Sources list built from the post's own external links, unless it has one."""
    if re.search(r"^## Sources\s*$", md, re.M):
        return md
    seen, rows = set(), []
    for text, url in _SRC_LINK.findall(md):
        if DOMAIN in url or url in seen:
            continue
        seen.add(url)
        who = _publisher(url)
        rows.append(f"- {who}: [{text}]({url})" if who else f"- [{text}]({url})")
    if not rows:
        return md
    return md.rstrip() + "\n\n## Sources\n\n" + "\n".join(rows) + "\n"

POSTS = [
    {
        "slug": "fence-cost-factors-fuquay-varina",
        "meta_title": "What Changes Fence Cost in Fuquay-Varina, NC",
        "meta_desc": "What changes fence cost in Fuquay-Varina and southern Wake? Length, height, gates, clay, old fences, permits, and HOA rules. No made-up prices.",
        "h1": "What Changes the Cost of a Fence in Fuquay-Varina?",
        "date": "2026-11-16",
        "short_answer": "Fence cost in Fuquay-Varina changes with the material, the length, the height, the gates, the ground, and the rules on your lot. A long solid fence on a slope is a bigger job than a short open fence on flat ground, and this page does not list prices. We connect homeowners with a local fence pro who has to see the yard.",
        "body": """# What Changes the Cost of a Fence in Fuquay-Varina?

**Quick answer:** Fence cost in Fuquay-Varina changes with the material, the length, the height, the gates, the ground, and the rules on your lot. A long solid fence on a slope is a bigger job than a short open fence on flat ground. This page does not list prices. A local fence pro has to see the yard. We connect homeowners with that pro.

## What should I look at before I ask about price?

| What changes the job | What to notice in your yard |
| --- | --- |
| Material | Vinyl, wood, chain link, or aluminum |
| Length | How many feet the fence will run |
| Height | How tall you want it, and the town limit |
| Gates | How many gates, and how wide they are |
| Ground | Slope, red clay, rock, or an old fence |
| Rules | Permit, HOA, property line, and the 811 call |

Use the rows above as a checklist. The sections below explain each one in plain words. When you want a look at your own line, [request a free estimate](/#quote).

## How does the fence material change the job?

The material is the first big choice. Wood, vinyl, chain link, and aluminum are different products. They use different posts and different panels. One material is not right for every yard.

Around Fuquay-Varina, red clay, humid summers, and your HOA should shape that choice. Our [vinyl versus wood guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/) compares privacy fences. Our [chain link guide](/blog/chain-link-fence-southern-wake/) covers long runs and dogs. The service pages go one step further: [vinyl](/services/vinyl-fences.html), [wood privacy](/services/wood-privacy-fences.html), [chain link](/services/chain-link-fences.html), and [aluminum and pool fences](/services/aluminum-pool-fences.html).

A pool fence is a different project from a backyard privacy fence. If a pool is part of the plan, start with the aluminum and pool fence page linked above.

Ask to hear about the same line in more than one material. That is how you compare them on your yard.

## How does fence length change the cost?

People measure a fence in linear feet. That means the distance along the fence line, not the size of the whole yard. More feet means more posts, more panels, and more holes.

A fence around the whole boundary is a bigger job than a fence around the part you use. A dog run or a garden is often the smaller plan. On a longer lot, including lots in [Willow Spring](/areas/willow-spring.html), that choice matters even more. Our [Willow Spring fence rules guide](/blog/willow-spring-fence-rules/) shows which county rules apply before you draw a long line.

Walk the line if you do not know the footage. A rough number is enough for a first talk. The real measure happens at the yard.

## How does fence height change the cost?

A taller fence uses more material than a short one. It can also catch more wind. Town rules may cap the height, so you may not get every height you want.

In Fuquay-Varina, height depends on the yard and on where the lot sits. Our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/) quotes the Town ordinance. The Town's [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) is the short list of local standards. Your HOA can set a stricter rule than the Town. That same FAQ says to check for private rules, and Town standards still apply.

Holly Springs is its own town. See our [Holly Springs area page](/areas/holly-springs.html) and our [permits by town guide](/blog/fence-permit-rules-southern-wake-towns/). Apex and Cary are their own towns too, so use each town's fence rules there.

## How do gates change the cost?

Every gate needs extra posts, hinges, and a latch. A wide gate is more work than a narrow walk gate. A gate on a slope has to swing without hitting the ground.

Think about where you walk, where a mower needs to pass, and where a truck might need to enter. One well-placed gate can matter more than a second gate you rarely use. Mark the spots on a sketch before you ask for an estimate.

## How do slope, red clay, and rock change the cost?

Flat ground is the simple case. On a slope, the fence may step down the hill. Posts on the low side may need to be taller so the top line stays even. A steep yard takes more planning than a level one.

The soil matters too. [NC State Extension](https://content.ces.ncsu.edu/extension-gardener-handbook/1-soils-and-plant-nutrients) says clay holds water. Clay soils are often too sticky when wet and too hard when dry to work. In well-drained Piedmont soils, the layer under the topsoil is often red, brown, or yellow. A post hole in that clay can hold water. Our guide on [why red clay eats fence posts](/blog/piedmont-red-clay-fence-posts/) explains drainage and ground-contact wood.

Rock is a different problem. If a hole hits rock, a stump, or old concrete, that hole takes longer. This page does not claim rock is under every Fuquay-Varina yard. It is a fact of that hole when it shows up. The same can happen in Holly Springs and the rest of southern Wake County.

## What if an old fence has to come out?

Taking out an old fence is part of the job. It is not a free extra. Posts set in concrete do not pull easily. Hard clay makes that harder. The old wood, metal, or vinyl has to leave the yard.

Say if the old fence is still standing, if it is falling down, or if only a few posts remain. Photos help. A replacement is also a chance to move a line that sat in an easement or too close to a neighbor.

## How do permits, an HOA, and the property line change the plan?

Rules do not set one price for every fence. They can change the height, the material, where the fence sits, and when work can start.

The Town of Fuquay-Varina says a permit is not required for a fence in the corporate limits or the ETJ. Corporate limits means inside the town. The ETJ is the area just outside town limits that still follows Town rules. Our [Fuquay-Varina permit guide](/blog/fence-permit-fuquay-varina/) explains how to tell which area your lot is in. Nearby towns publish their own answers. Compare them in our [permits by town guide](/blog/fence-permit-rules-southern-wake-towns/).

If you have an HOA, its rules are separate from the Town's. [North Carolina law](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html) says an owners' association may adopt rules, unless its own papers say otherwise. The Town's fence FAQ says to check your HOA or your deed. Town standards still apply on top of those private rules. We are not your HOA. We cannot approve the fence or promise that your HOA will. Our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) shows how to get a written yes before anyone digs.

The property line is the other limit. The Town says a fence should sit at least 3 inches from the property line, so you avoid a property line dispute. The Town also says it cannot hand you a survey or survey your lot. Recorded surveys are kept at the county. If you need a new survey, the Town says to hire a registered land surveyor. Find the metal pins if you can, and bring the plat. A plat is the map of your lot.

The same [Town FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says fences are not allowed in utility, drainage, or stormwater easements. They are also not allowed in the public right-of-way along the street. If the line has to move, the length can change.

To confirm which office covers your lot, call the Town of Fuquay-Varina Planning Department at (919) 552-1429. That is the Town's number, not ours. Our [Fuquay-Varina area page](/areas/fuquay-varina.html) explains why two homes in the same zip can follow different rules.

## Why does the 811 call change the schedule?

North Carolina law says the person who will dig must give notice first. For a normal yard, that notice has to be at least three full working days before the start date. The law is [G.S. 87-122](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html). [G.S. 87-119](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html) says the notification center may not charge you for giving that notice.

You reach that center through [NC 811](https://nc811.org/). Dial 811, or 1-800-632-4949. NC 811 says it marks primary utility lines. Private lines on private property are not marked. The Town's [Call Before You Dig page](https://www.fuquay-varina.org/315/Call-Before-You-Dig) says to give that notice at least 3 working days ahead, and that the call is free. The call is a safety step. It is not a fence permit, and it does not replace your HOA.

## How do privacy and style change the job?

A solid privacy fence blocks the view. It uses more board or panel than a fence you can see through. Open styles include picket and chain link. Solid styles include wood and vinyl privacy panels. Some yards use privacy on the back and an open fence on the side.

Your HOA may allow one style and not another. Front yard rules can also differ from backyard rules. Our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/) quotes the Fuquay-Varina ordinance before you choose a solid panel out front.

## How do access and timing change the job?

Access is how people and materials get into the yard. A wide open side yard is simpler than a locked gate, a steep path, or a deck in the way. If panels have to be carried in by hand, the work takes longer.

Timing is the calendar. It is not a sale price. Clay is sticky when it is soaked and hard when it is dry, which is the Extension note above. An HOA review runs on the HOA's own schedule. The 811 notice needs those three full working days before digging starts. These steps can change when the work can start. They are not a price.

## What should I bring to an estimate?

A few notes make the visit clearer:

- A rough length, or a sketch of the line
- The spots where you want gates
- Photos of the slope and of any old fence
- Your HOA rules, if you have them
- The town or county you think covers the lot

When you want someone to see the yard, [request a free estimate](/#quote). We connect you with a local fence pro who can price the real line.

## Fence cost FAQ

### What changes fence cost the most?

Length, material, height, and the ground usually change the job the most. Gates, an old fence, access, and the rules on the lot matter too. No single item sets a price for every yard in Fuquay-Varina.

### Does Fuquay-Varina charge a fence permit fee?

The Town says a permit is not required for a fence in town limits or the ETJ. This page does not list fees. Other towns nearby can differ, so check your own lot.

### Does red clay always raise the cost?

No. Clay can slow the holes because it is sticky when wet and hard when dry. Rock or old concrete can slow a hole too. A flat yard with easier digging is a simpler job. Someone still has to see your soil.

### Do I have to call 811 before I ask for an estimate?

No. You can ask for an estimate before any marks are on the ground. The person who digs still has to give notice at least three full working days before the start. That call is not a fence permit.

## Sources

- [Town of Fuquay-Varina Planning FAQ: fences, surveys, and easements](https://www.fuquay-varina.org/Faq.aspx?QID=218)
- [Town of Fuquay-Varina: Call Before You Dig](https://www.fuquay-varina.org/315/Call-Before-You-Dig)
- [NC 811](https://nc811.org/)
- [North Carolina G.S. 87-122 and G.S. 87-119, Underground Utility Safety and Damage Prevention Act](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html)
- [North Carolina G.S. 47F-3-102, powers of an owners' association](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html)
- [NC State Extension Gardener Handbook: Soils and Plant Nutrients](https://content.ces.ncsu.edu/extension-gardener-handbook/1-soils-and-plant-nutrients)""",
    },
    {
        "slug": "fence-permit-rules-southern-wake-towns",
        "meta_title": "Need a Fence Permit? Fuquay, Holly Springs, Angier, Garner",
        "meta_desc": "Town by town: no permit in Fuquay-Varina or Holly Springs. Angier needs a land use permit in town limits. Garner may need a zoning compliance permit.",
        "h1": "Do You Need a Fence Permit? Rules by Town Near Fuquay-Varina",
        "date": "2026-11-03",
        "updated": "2026-12-07",
        "short_answer": "It depends on the town or county that covers your lot, not your mailing address. Fuquay-Varina and Holly Springs say a fence does not need a permit, Angier requires a land use permit inside town limits, and Garner requires a zoning compliance permit for certain home fences. Harnett County does not regulate fences on home lots outside its towns, but height limits, easement rules, and maybe an HOA can still apply, so check your own lot before you build.",
        "body": """# Do You Need a Fence Permit? Rules by Town Near Fuquay-Varina

**Quick answer:** It depends on the town or county that covers your lot, not your mailing address. Fuquay-Varina and Holly Springs say a fence does not need a permit. Angier requires a land use permit inside town limits. Garner requires a zoning compliance permit for certain home fences. Harnett County does not regulate fences on home lots outside its towns. Every place still has height limits, easement rules, and maybe an HOA. This is homeowner information, not legal advice, so check your own lot before you build.

## Fence permit rules at a glance

| Where your lot is | Fence permit? | Front yard height | Side and back yard height |
| --- | --- | --- | --- |
| Fuquay-Varina town limits | No | 4 ft, no solid fences | 6 ft |
| Fuquay-Varina ETJ | No | 4 ft | No Town maximum |
| Holly Springs | No | 4 ft | 6 ft |
| Angier town limits | Yes, a land use permit | 4 ft | 6 ft (taller only with a special use permit) |
| Garner | Yes, for certain home fences | 4 ft | 6 ft solid; open fences any sound height |
| Unincorporated Harnett County | No, home lots are not regulated | Not set by the county | Not set by the county |

Each row comes from the town or county page linked in its section below. Rules can change, so open the source before you order materials.

## How do I know which rules cover my lot?

Your mailing address can fool you. Fuquay-Varina's zip code, 27526, reaches well past town limits, and part of it is in Harnett County. A "Willow Spring" address can be in Wake County or Johnston County, as our [Willow Spring area page](/areas/willow-spring.html) explains.

Start with the parcel. In Wake County, the [iMAPS](https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information) property search shows a "Jurisdiction" line that names the office in charge. Your tax bill and your plat help too. A plat is the recorded map of your lot, and it shows property lines and easements.

## Fuquay-Varina

The Town's [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says a permit is not required for a fence in the corporate limits or the ETJ. The ETJ is the area just outside town limits that still follows Town zoning. Pools, sheds, and detached garages do need permits.

The Town's [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) caps a front yard fence at 4 feet and bans solid fences there. Inside town limits, side and back yard fences can be up to 6 feet. In the ETJ, the Town sets no maximum for side and back yards. Our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/) and [Fuquay-Varina permit guide](/blog/fence-permit-fuquay-varina/) go deeper.

## Holly Springs

The [Town of Holly Springs fence page](https://www.hollyspringsnc.gov/2174/Fences) says the Town does not require a permit for fences. A front yard fence can be up to 4 feet, and side and rear yard fences can be up to 6 feet. Fences can't go in the street right-of-way or in public easements, such as greenway, utility, water, sewer, or drainage easements. Our [Holly Springs area page](/areas/holly-springs.html) covers corner lots and who to call.

## Angier

Angier is different. The fence section of the Town's ordinance says a land use permit is required to install a fence within the corporate limits. The Town's [Planning and Permitting page](https://www.angier.org/1244/Planning-Permitting-Information) lists fences among the projects that need a Land Use Permit. Front yard fences can be up to 4 feet and side and rear yard fences up to 6 feet. A taller fence on a home lot needs a special use permit from the Board of Adjustment. Our [Angier area page](/areas/angier.html) has the easement and floodplain rules, with sources.

## Garner

The [Town of Garner fence page](https://www.garnernc.gov/departments/planning/citizen-resources/fences) says an approved Zoning Compliance Permit is required before building certain residential fences and walls. The Town asks you to contact Planning before you apply. In home districts, open and solid fences can be up to 4 feet in front and corner side yards. Solid fences can be up to 6 feet in side and rear yards, and open fences can be any structurally sound height there. Our [Garner area page](/areas/garner.html) covers easements and pools.

## Unincorporated Harnett County

If your lot is in Harnett County and outside any town, [Harnett County Planning](https://www.harnett.org/planning/?btid=12) says the county does not regulate fences on residential lots, and no fence permit is required. A fence still cannot sit in an easement or right-of-way, and it must stay outside the NCDOT 10-foot by 70-foot sight triangle. The county recommends building about 1 foot inside your property line.

## Willow Spring and unincorporated Wake or Johnston County

Willow Spring is not its own town, so the county rules decide. Johnston County's [building permit page](https://www.johnstonnc.gov/planning/content.cfm?pageid=58) lists fences among projects that do not need a building permit. In unincorporated Wake County, check the county's ordinance or call Wake County Planning. Our [Willow Spring fence rules guide](/blog/willow-spring-fence-rules/) walks through both counties.

## What applies everywhere?

- **Call 811 first.** North Carolina law says the person digging must give notice at least three full working days before the dig ([G.S. 87-122](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html)). Call 811 or use [NC 811](https://nc811.org/).
- **Check for an HOA.** HOA rules can be stricter than the town's. Get written approval before anyone digs. We can't approve a fence for your HOA or promise that your HOA will. Our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) shows the steps.
- **Pools are separate.** A pool barrier follows North Carolina's pool code, not these yard heights. See our [aluminum and pool fence page](/services/aluminum-pool-fences.html).

When you know which rules cover your lot, [request a free estimate](/#quote).

## Fence permit FAQ

### Does Fuquay-Varina require a fence permit?

No. The Town says a fence needs no permit in its corporate limits or ETJ. Its height limits and easement rules still apply.

### Does Holly Springs require a fence permit?

No. The Town of Holly Springs says it does not require a permit for fences. Front yard fences can be up to 4 feet and side and rear fences up to 6 feet.

### Does Angier require a fence permit?

Yes, inside town limits. The Town requires a land use permit for a fence within its corporate limits.

### Does Garner require a fence permit?

For certain residential fences and walls, yes. The Town requires an approved Zoning Compliance Permit and asks you to talk with Planning first.

### Do I need a fence permit in unincorporated Harnett County?

No. Harnett County says it does not regulate fences on residential lots and does not require a fence permit. Easements, right-of-way, and the sight triangle rule still apply.
""",
    },
    {
        "slug": "willow-spring-fence-rules",
        "meta_title": "Fence Rules in Willow Spring, NC",
        "meta_desc": "Willow Spring fence rules: which county covers your lot, Wake and Johnston setbacks, easements, NC 811, and HOA approval.",
        "h1": "Fence Rules in Willow Spring, NC",
        "date": "2026-11-02",
        "short_answer": "Willow Spring fence rules depend on the lot, not the name on the mail. Johnston County's town list includes some parts of Willow Spring and does not name a Town of Willow Spring. A lot can also sit in Wake County or in a nearby town's planning area, so check the parcel before you build.",
        "body": """# Fence Rules in Willow Spring, NC

**Quick answer:** Willow Spring fence rules depend on the lot, not the name on the mail. [Johnston County's town list](https://www.johnstonnc.gov/happ/content.cfm?pageid=Towns) includes some parts of Willow Spring and does not name a Town of Willow Spring. A lot can also sit in Wake County, or in a nearby town's planning area. Check the parcel before you build. This is homeowner information, not legal advice. See our [Willow Spring area page](/areas/willow-spring.html).

## Which county covers a Willow Spring fence?

Johnston County's town list says some parts of Willow Spring are in Johnston County. Wake County's [Southern Regional Center](https://www.wake.gov/departments-government/health-human-services/health-human-services-locations/southern-regional-center) names Willow Spring as a community it serves. Wake County also gives a Willow Spring address, 3321 NC Hwy 42, Willow Spring, NC 27592, for a [county park](https://www.wake.gov/departments-government/facilities-design-construction/facilities-design-construction-projects/completed-projects/beech-bluff-county-park-project) in the southeast corner of the county.

Your mailing address does not pick the office. Two homes can both say Willow Spring and still answer to different counties.

On the Wake County side, use [iMAPS](https://maps.raleighnc.gov/iMAPS/). Wake County Planning says to enter the address or parcel number and read the "Jurisdiction" line. The agency named there is the one to follow. Planning only covers unincorporated Wake County. If the line names a town, that town's rules apply. Those steps are on the county's [About PDS page](https://www.wake.gov/departments-government/planning-and-development-services/about-pds).

That town area can be an ETJ, which means extraterritorial jurisdiction. Wake County says an ETJ lets a town apply its development rules outside the town limits. You do not pay that town's taxes just for being in the ETJ. For a fence, the town's development rules can still be the ones that count.

On the Johnston County side, [Planning and Zoning](https://www.johnstonnc.gov/planning/content.cfm?pageid=33) handles zoning in the unincorporated part of the county. The [planning FAQ](https://www.johnstonnc.gov/planning/faqs.cfm) says you can look up zoning in [GIS MapClick](https://www.johnstonnc.gov/gis), or stop by the Planning Office.

## What fence rules does Wake County publish?

Wake County says setbacks and other design rules are in its Unified Development Ordinance. The county links that book on [Municode](https://library.municode.com/nc/wake_county/codes/unified_development_ordinance) from its [UDO page](https://www.wake.gov/departments-government/planning-development-inspections/planning/planwake-comprehensive-plan/planwake-unified-development-ordinance).

Those plain-language county pages do not print a front-yard or backyard fence height for unincorporated lots. If the Jurisdiction line says Wake County, open the ordinance or call Wake County Planning before you order panels. Their number is 919-856-6335. That number is the county planning office's, from its About PDS page, and it is not our business line.

If the Jurisdiction line names Fuquay-Varina, use the town's height rules instead. Those are in our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/).

## What does Johnston County say about a fence?

Johnston County's [building-permit page](https://www.johnstonnc.gov/planning/content.cfm?pageid=58) lists fences with the projects that do not need a building permit. That is not a promise about every other approval. The planning FAQ says a land use permit is how the county looks at setbacks, flood plain, zoning, the proposed use, and the 911 address.

On the fence line, the county is direct. It does not have a setback requirement for fences. It asks you to keep the fence completely on your side of the property line. It also says there are no setbacks for fences or trees. It advises you not to build right on the line, in case the line is not where you think. It recommends 1 to 2 feet off the property line, and it says the county cannot enforce that recommendation.

If the lot may be in a flood plain, the county asks you to point the property out on its flood plain map at the Planning Office, or to check the North Carolina Flood Risk Information System. Planning's number is (919) 989-5150. That number is Johnston County Planning's, from the same FAQ page, and it is not our business line.

## What about drainage easements and utility lines?

An easement is a strip of your land that someone else has a right to use. Look at your plat, the recorded map of the lot. Johnston County's stormwater guide says a plat can show easements, setbacks, stream buffers, and wetlands. Wake County's [iMAPS page](https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information) says the maps are for information and are not surveys, so do not treat the screen as your property corners.

On the Johnston County side, the county's [homeowner drainage guide](https://www.johnstonnc.gov/utilities/content.cfm?pageid=379) says a drainage easement is where runoff is expected, such as a swale, ditch, or pipe. It says you generally cannot put improvements there, including fences. Do not place a fence across or in the easement if it blocks drainage. The county's guide says water can back up and the bottom of the fence can rot faster. The county does not maintain those easements. A property owner or an HOA does.

The Wake County pages used here do not print that same no-fence sentence for every unincorporated lot. Still read the plat. If a drainage or utility easement is drawn on it, ask before you build on that strip.

## Why call 811 before anyone digs?

North Carolina law says the person who will dig must give notice first. For a normal yard, that notice has to be at least three full working days before the start date. The law is [G.S. 87-122](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html). [G.S. 87-119](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_87/Article_8A.html) says the notification center may not charge you for giving that notice.

You reach the center through [NC 811](https://nc811.org/). Dial 811, or 1-800-632-4949. NC 811 says it marks primary utility lines. Private lines on private property are not marked. The call is a safety step. It is not a fence permit, and it does not replace your HOA. When you want a look at the line, [request a free estimate](/#quote).

## What if an HOA has its own fence rules?

County rules and HOA rules are separate. North Carolina law says an owners' association may adopt and amend rules, unless its own documents say otherwise. That is [G.S. 47F-3-102](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html). Your covenants, sometimes called CC&Rs, and any design guidelines are the papers that count.

Read the current rules. Send the fence type, height, color, and a sketch on your plat. Wait for a written yes before anyone digs. We are not your HOA, so we cannot approve the fence or promise that your HOA will. Our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) walks through that process.

## Should you fence the whole lot or only part of it?

If the lot is large, fencing every foot of the boundary is a different job from fencing the part you use. The county pages above do not say you must fence the whole lot, and they do not ban a fence around only part of the yard. That choice is practical homeowner planning, not a county height rule.

A full line means more posts, more gates, and a better chance of crossing a ditch, woods, or an easement. A partial fence around the yard you use, a dog area, or a garden is often the simpler plan. On a long run, our guide to [chain link in southern Wake](/blog/chain-link-fence-southern-wake/) covers dogs, budget, and how coat rules differ once you are inside a town. For a solid section, see our [wood privacy fence page](/services/wood-privacy-fences.html).

Bring the plat, the map result, and any HOA rules to the estimate. [Request a free estimate](/#quote).

## Willow Spring fence FAQ

### How do I tell if my Willow Spring lot is in Wake County or Johnston County?

Use Wake County iMAPS and read the Jurisdiction line, or use Johnston County GIS MapClick. The city on your mail is not the test.

### Does Johnston County set a fence setback?

No. The county says it has no fence setback. It recommends 1 to 2 feet inside your line, and it says it cannot enforce that tip.

### Do I need a building permit for a fence in Johnston County?

The county's permits page lists fences with projects that do not need a building permit. If the lot may be in a flood plain, call Johnston County Planning at (919) 989-5150 before you start.

### Does an HOA approval replace the county rules?

No. Get the HOA answer in writing, and still follow the county or town that the map names for your lot.
""",
    },
    {
        "slug": "fence-height-limits-fuquay-varina",
        "meta_title": "Fuquay-Varina Fence Height Limits: 4 ft Front, 6 ft Back",
        "meta_desc": "How tall can a fence be in Fuquay-Varina? In town: 4 ft in front (not solid), 6 ft on the side and back. ETJ rules differ. Town sources linked.",
        "h1": "Fence Height Limits in Fuquay-Varina",
        "date": "2026-10-26",
        "updated": "2026-11-16",
        "short_answer": "Fence height in Fuquay-Varina depends on the yard and on where the lot sits. Inside town limits, a front yard fence can be up to 4 feet and cannot be solid, and a side or back yard fence can be up to 6 feet. In the ETJ, the side and back yard have no Town height cap, and the front yard rule is still 4 feet, so check with the Town of Fuquay-Varina Planning department before you build.",
        "body": """# Fence Height Limits in Fuquay-Varina

**Quick answer:** Fence height in Fuquay-Varina depends on the yard and on where the lot sits. Inside town limits, a front yard fence can be up to 4 feet, and it cannot be solid. A side or back yard fence can be up to 6 feet. In the Fuquay-Varina ETJ, the side and back yard have no Town height cap, while the front yard rule is still written as 4 feet. This is homeowner information, not legal advice. Confirm your lot with the Town of Fuquay-Varina Planning Department at (919) 552-1429 before you build.

A Fuquay-Varina mailing address does not tell you which rules cover the yard. Our [area page](/areas/fuquay-varina.html) explains why two homes in the same zip can differ, and our [fence permit guide](/blog/fence-permit-fuquay-varina/) plus our [fence FAQ](/faq.html) cover the Town's no-permit rule for town limits and the ETJ. If the mail says Willow Spring, the county line is the next check. Our [Willow Spring fence rules guide](/blog/willow-spring-fence-rules/) walks through Wake County and Johnston County.

## What is the front yard fence height in Fuquay-Varina, NC?

The Town's Land Development Ordinance is the rule book for fences, and section 9-1303 says a front yard fence cannot be taller than 4 feet. That limit runs along the front property line, or the right-of-way, and along the side lines up to the front wall of the house. The Town posts the current book, amended December 7, 2026, on its [document downloads page](https://www.fuquay-varina.org/299/Document-Downloads), and the fence wording is on [this page](https://online.flippingbook.com/view/1031340238/219/).

The same sentence bans opaque fences in the front yard. Opaque means you cannot see through the fence, so a solid panel stays behind the front wall of the house, while a low open fence can sit out front if it is 4 feet or under. That front yard sentence is not split between town limits and the ETJ the way the side and back sentence is, so ask Planning how it applies if you are in the ETJ.

## How tall can a side or back yard fence be?

Inside town limits, a side or back yard fence can be up to 6 feet. That part of the yard starts at the front wall of the house and runs to the back property line. In the ETJ, the same section says there is no maximum fence height in the side or back yard.

| Yard | Inside town limits | In the ETJ |
| --- | --- | --- |
| Front yard | 4 ft max; no solid fences | 4 ft; ask the Town about solid fences |
| Side and back yard | 6 ft max | No Town maximum |

Other websites sometimes say 8 feet is allowed in town. The Town's rule book says 6 feet inside town limits. No Town maximum in the ETJ still leaves the front yard limit, easements, the right-of-way, and your HOA in place.

## What is the Fuquay-Varina ETJ, and why do people get it wrong?

ETJ means extraterritorial jurisdiction. It is land outside town limits where the Town still applies its zoning rules, so the fence rules can cover the lot even though you are not inside the town.

A Fuquay-Varina street address is not proof you are inside town limits, because zip code 27526 includes town limits, the ETJ, and land outside both. "No maximum" does not mean any height is fine, and the county has not taken over a lot that sits in the ETJ. If the lot is outside both, the Town's answer may not apply.

The Town's [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says a permit is not required in the corporate limits or the ETJ, while Town standards stay mandatory even when a neighborhood has its own rules. Pools, sheds, and detached garages do need permits. To see which office covers your lot, use the jurisdiction line on Wake County iMAPS, as our [area page](/areas/fuquay-varina.html) explains, or call the Town of Fuquay-Varina Planning Department at (919) 552-1429. That number is the Town's, from the same FAQ page and from its [site plan checklist](https://www.fuquay-varina.org/DocumentCenter/View/9927/Site-Plan-Submittal-Checklist-PDF), and it is not our business line.

## What about corner lots and sight triangles?

The fence section does not print a separate corner-lot height. The 4-foot front yard limit still follows the side lines up to the front wall of the house, and a corner lot also has a side along a second street, where a tall solid fence can block a driver's view.

[Section 9-1617](https://online.flippingbook.com/view/1031340238/479/) points sight distance to the Town's street specs instead of listing one fence height. [Page 61](https://online.flippingbook.com/view/1031340238/61/) says a hedge, tree, or shrub between the building setback and the street cannot block the site triangle at a street intersection. The [street specs](https://www.fuquay-varina.org/DocumentCenter/View/18292/SECTION-060-Streets) say a sight triangle applies at street intersections, and that shrubs and ground cover less than 42 inches tall may be allowed there. That 42-inch figure is about plants, not a fence height. The specs also say the Town can notify an owner to remove a sight-distance block on private property, so call Planning at (919) 552-1429 before you choose a height near a corner. If the road belongs to the state, ask which office sets the sight rule.

## Can an HOA require a shorter fence?

Yes. The Town's fence FAQ says to check your homeowners' association or your deed, because those private rules can be stricter than the Town's, and the Town's rules still apply on top of them. We are not your HOA, so we cannot approve the fence or promise that your HOA will. Our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) shows how to get a written answer before any work starts.

## What else does the Town require besides height?

Section 9-1303 and the Town's fence FAQ also cover these points.

- **Finished side out.** The finished surface faces the street or the neighbor, in town limits and in the ETJ.
- **A gap at the ground.** Inside town limits, many fences need at least 2 inches of clearance so rainwater can pass. That gap does not apply to masonry, hedges, chain link, split rail, or the like. In the ETJ, the 2-inch gap is written for privacy fences only.
- **Easements and the street.** Fences are not allowed in utility, drainage, stormwater, or similar easements, or in the public right-of-way. The right-of-way typically ends 2 feet behind the sidewalk, or 5 feet behind the curb where there is no sidewalk.
- **Landscape buffers.** On a residential lot, a fence in a perimeter buffer must sit at least 8 feet from the rear or side property line.
- **Inside your line.** The Town's FAQ says a fence should sit at least 3 inches inside the property line, so you avoid a boundary dispute.
- **Materials.** Inside town limits, chain link must be plastic coated or powder coated in black or green. In the ETJ, no fence material is prohibited. Chain link is prohibited in a nonresidential front yard.

For a backyard fence inside town limits, compare our [wood privacy page](/services/wood-privacy-fences.html), our [vinyl fence page](/services/vinyl-fences.html), and our [chain link page](/services/chain-link-fences.html). A pool fence follows separate safety rules, so use our [aluminum and pool-code page](/services/aluminum-pool-fences.html) instead of these yard heights.

## Why should you call NC 811 before anyone digs?

The Town's [Call Before You Dig page](https://www.fuquay-varina.org/315/Call-Before-You-Dig) says North Carolina law requires notice to the utilities at least 3 working days before you dig. Call 811. North Carolina 811 alerts the utilities at no charge, and they mark their lines. Skipping the call can damage property or injure someone. The call is not a fence permit, and it does not replace your HOA. When you want a look at the line, [request a free estimate](/#quote).

## Fence height FAQ

### What is the front yard fence height in Fuquay-Varina?

It is 4 feet, up to the front wall of the house, and a solid fence is not allowed there. Confirm the lot with the Town Planning Department at (919) 552-1429.

### How tall can a backyard fence be in Fuquay-Varina?

Inside town limits, side and back yard fences can be up to 6 feet, starting at the front wall of the house. In the ETJ the Town sets no maximum for those yards, and your HOA may still set a lower one.

### Do corner lots have a separate fence height?

The fence section does not print one. The 4-foot front rule still runs to the front wall of the house, and sight distance is in the Town's street specs, so ask Planning before you build near a corner.

### Can my HOA make the fence shorter than the Town allows?

Yes. HOA rules can be stricter, the Town's rules still apply, and you need the HOA answer in writing before work begins.
""",
    },
    {
        "slug": "chain-link-fence-southern-wake",
        "meta_title": "When Chain Link Still Makes Sense in Southern Wake",
        "meta_desc": "Chain link fence in Fuquay-Varina for dogs, bigger lots, and budget. Coated versus galvanized in Holly Springs and Southern Wake.",
        "h1": "When Chain Link Still Makes Sense in Southern Wake",
        "date": "2026-10-19",
        "updated": "2026-12-07",
        "short_answer": "A chain link fence in Fuquay-Varina still makes sense for a dog, a long property line, or a big back lot, and it is usually less per foot than wood or vinyl. You can see through the mesh, and air can move through it, but it will not give you a private yard. Inside Fuquay-Varina town limits, the Town's Land Development Ordinance says chain link must be black or green coated, and your HOA may still say no.",
        "body": """# When Chain Link Still Makes Sense in Southern Wake

**Quick answer:** A chain link fence in Fuquay-Varina still makes sense for a dog, a long property line, or a big back lot. Choose it when you want to spend less per foot than wood or vinyl. You can see through the mesh, and air can move through it. Inside Fuquay-Varina town limits, chain link must be black or green coated. It will not give you a private yard, and your HOA may still say no.

Homeowners around Southern Wake still pick this fence for pets, property lines, and lots bigger than a standard backyard. Holly Springs, about five miles northwest in zip code 27540, faces the same choice and uses its own town rules.

## A chain link fence for dogs

A chain link fence for dogs lets you watch the pet from a porch or a window. The dog can see the yard instead of a blank wall. A climber may still get over the mesh, and a digger may still go under it, so describe the dog when you ask for an estimate.

Inside town limits, the Town's 2-inch ground gap rule does not apply to chain link, according to the [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/), so the fabric can sit closer to the ground than a wood or vinyl fence. If the dog digs, ask how the pro will keep the bottom tight while water still drains, and remember that a gate that does not latch is an open door. This is not a pool barrier. Pool rules are separate, and our [aluminum and pool-code fence page](/services/aluminum-pool-fences.html) plus our [fence FAQ](/faq.html) cover them.

## Bigger lots, where the length adds up

On a small backyard, the price gap may not decide the material. On a bigger lot it often does, because fencing an acre is a different conversation from fencing a quarter-acre backyard, and cost per foot starts to decide the plan. You see that on larger lots in the ETJ, the area just outside Fuquay-Varina town limits that still follows town zoning, and out toward the Harnett County line. A fence around just the area you use is often smarter than ringing the whole property. On a big lot in Willow Spring, county rules usually apply instead of a town's, and our [Willow Spring area page](/areas/willow-spring.html) explains how to check.

In Holly Springs, coated chain link can be a practical first fence for pets while the landscaping fills in, and HOA rules decide whether it can stay long term. See our [Holly Springs area page](/areas/holly-springs.html) and, for a bare new yard, our [new-build fence guide](/blog/holly-springs-new-build-fence/). Our [chain link fence page](/services/chain-link-fences.html) covers the Town's chain link rules, and our [Fuquay-Varina area page](/areas/fuquay-varina.html) shows why two homes with the same address can follow different rules. Zip code 27526 spreads across Wake County and Harnett County, so check the lot rather than the city on the mail.

## Usually less per foot than wood or vinyl

Chain link is usually less per foot than wood or vinyl, which is why people still use it when the boundary is long. Length, gates, soil, and coating change the bill, so there is no dollar figure here. Our [fence cost factors guide](/blog/fence-cost-factors-fuquay-varina/) explains those same factors for a yard in Fuquay-Varina or southern Wake.

Around Fuquay-Varina the soil under the grass is often dense red clay, and a post hole can hold water. Wood can rot there, and steel can rust on that same wet line. Gravel at the bottom, and a top that slopes off the post, give the water a way out. Our guide on [why red clay eats fence posts](/blog/piedmont-red-clay-fence-posts/) covers that step. For a look at your line, [request a free estimate](/#quote).

## How chain link holds up in our weather

Chain link does not rot or need stain the way wood does. The area gets about 46 inches of rain a year, based on 1991-2020 normals for Raleigh-Durham ([National Weather Service Raleigh](https://www.weather.gov/rah/ClimateNormals1991-2020)), and that wet weather is hard on wood. A zinc coat on galvanized wire slows rust, and a black or green vinyl coat covers the metal. Rust can still start at scrapes, cut ends, gates, or where a post sits in a wet clay hole. Spring pine pollen sticks to fences and can show more on dark mesh than on silver wire.

## You can see through it, and air can move

Pet owners often want this fence because they can see the dog and whoever is at the gate, while neighbors can see in as well. The open mesh lets air move, so wind has less of a wall to push, the yard feels less closed in, and light still reaches the grass.

Privacy slats are strips, often plastic, woven into the mesh to block most of the view. They add some privacy and cut some of the breeze, but they are not a wood or vinyl wall. For that solid look, compare our [wood privacy page](/services/wood-privacy-fences.html), our [vinyl fence page](/services/vinyl-fences.html), and our [vinyl versus wood guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/). Inside Fuquay-Varina town limits, the Town does not allow solid fences in the front yard, so check those rules and your HOA before adding slats out front.

## Black or green coated versus galvanized

Galvanized chain link is the silver-gray fence. The zinc layer slows rust, and black or green coating adds vinyl over the metal. The coated version disappears against a treeline far better than most people expect, while silver wire stands out against pines and grass.

Inside Fuquay-Varina town limits, color is a rule. The Town's [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) calls chain link out by name. Inside the corporate limits, **chain link must be black or green coated** — bare galvanized is not an approved material. In nonresidential zones it is prohibited in front yards entirely.

Out in the ETJ, the rules loosen considerably: the ordinance states that no fence material is prohibited and there is no maximum height in side and rear yards. Same mailing address, different rules. Our [fence permit guide](/blog/fence-permit-fuquay-varina/) explains town limits, the ETJ, and the Harnett County side of 27526.

Holly Springs uses its own material list, posted on the [Town's fence page](https://www.hollyspringsnc.gov/2174/Fences). In front yards, side-corner yards, and the outer street edge of a subdivision, the Town lists wood or vinyl picket, brick wall, or ornamental fence only. In side-interior and rear yards, it lists wood, vinyl, ornamental fence, brick wall, or chain link. Chain link there belongs on the side or the back, not the front. Confirm the town rules, because an HOA can be stricter, and our [HOA approval guide](/blog/hoa-fence-approval-fuquay-varina/) walks through the written step.

## Looks, privacy, and what you give up

If looks and privacy come first, wood or vinyl may be worth more per foot where people see the fence. Keep chain link on the long run that stays out of sight. Some HOAs allow chain link only in the back, and some do not allow it at all, so get that answer in writing before materials arrive.

Other Fuquay-Varina details still apply: the ordinance says the finished side faces outward, and the [Town fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says to keep a fence at least 3 inches from the property line. Find the survey pins and call 811 before anyone digs, because that call marks utility lines and is not a fence permit. Then [request a free estimate](/#quote) with the street and ZIP.

## Chain link fence FAQ

### Is a chain link fence allowed in Fuquay-Varina?

Inside the corporate limits, chain link must be black or green coated, and bare galvanized is not an approved material. In the ETJ, the ordinance states that no fence material is prohibited. An HOA can still say no.

### Is chain link a good fence for dogs?

It fits when you want to see the dog without a solid wall, but it will not stop every climber or digger and it will not give privacy. A gate that latches matters as much as the mesh.

### Is a chain link fence cheaper than wood or vinyl?

It is usually less per foot than wood or vinyl. A long line, extra gates, or hard clay can still raise the job, and no single price fits every yard.

### Does Holly Springs use the same chain link rule as Fuquay-Varina?

Holly Springs is its own town, with chain link on the side and rear list but not on the front-yard list. The black or green coat rule is for Fuquay-Varina town limits, so confirm Holly Springs with the Town and your HOA.
""",
    },
    {
        "slug": "piedmont-red-clay-fence-posts",
        "meta_title": "Why Piedmont Red Clay Eats Fence Posts",
        "meta_desc": "Why red clay around Fuquay-Varina holds water against fence posts, and the usual fixes: gravel, a crowned collar, and ground-contact wood.",
        "h1": "Why Piedmont Red Clay Eats Fence Posts (And How to Set Them Right)",
        "date": "2026-10-12",
        "updated": "2026-11-03",
        "short_answer": "Red clay holds water, turns sticky when wet, and bakes hard when dry, and some clays also swell and shrink. Soils mapped around Fuquay-Varina swell less than that reputation suggests, but a post hole can still trap water, rot the wood, and let freeze and thaw work the post loose. Common practice is gravel for drainage, concrete crowned above the soil, and a ground-contact post when the post is wood.",
        "body": """# Why Piedmont Red Clay Eats Fence Posts (And How to Set Them Right)

**Quick answer:** Red clay holds water, turns sticky when wet, and bakes hard when dry, and some clays also swell and shrink. Soils mapped around Fuquay-Varina swell less than that reputation suggests, but a post hole can still trap water, rot the wood, and let freeze and thaw work the post loose. Common practice is gravel for drainage, concrete crowned above the soil, and a ground-contact post when the post is wood.

Fence post installation in Fuquay-Varina starts with the dirt under the panels.

## What red clay soil in NC actually does

Clay particles are tiny, so they hold more water than sand, feel sticky when wet, and turn hard when dry. NC State Extension notes that some fine soils swell and shrink enough to affect yard work. The plain-language source is the [NC State Extension Gardener Handbook chapter on soils](https://content.ces.ncsu.edu/extension-gardener-handbook/1-soils-and-plant-nutrients).

North Carolina's official state soil is Cecil, a deep red Piedmont soil that does not match the heaving-clay story. A [state soil guide](https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf) says Cecil is dominated by kaolinite, a clay mineral that does not shrink and swell the way some other clays do. The [USDA series description](https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html) calls Cecil well drained, with red clay under a thinner top layer, so it can be sticky and hard to dig without being a high-swell soil.

Wake County is not all Cecil. The USDA also maps Fuquay, a sandier soil whose sandy surface is often about 20 to 40 inches thick, with low shrink-swell potential. Details are in the [Fuquay series description](https://soilseries.sc.egov.usda.gov/OSD_Docs/F/FUQUAY.html). Fuquay-Varina takes part of its name from that soil, which is a clue that a map is not a promise about your hole. Check the address in the USDA [Web Soil Survey](https://websoilsurvey.nrcs.usda.gov/), and see our [Fuquay-Varina area page](/areas/fuquay-varina.html) for how fence rules change from lot to lot.

## Why a post hole in clay still holds water

A soil survey can call the ground well drained and still leave a wet post hole, because digging smears clay along the sides and that smear slows water down. Rain, a downspout, or a low spot then fills the hole so the water sits against the post, and the hole acts like a cup.

Wood that stays wet can rot at the soil line, where the damage hides until the fence leans, and steel can rust on that same line. Vinyl panels do not rot, but they still need a post that stays straight.

Piedmont frost is shallow, but it still matters if the hole is wet. The newer 2024 North Carolina Residential Code lists a minimum frost line depth of 12 inches in Table R301.2, with a note to check that figure with the local jurisdiction. This [code sample](https://shop.iccsafe.org/media/wysiwyg/material/5711L24-Sample.pdf) shows the table. That code has been published but has not taken effect yet, and the [NC Office of the State Fire Marshal](https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code) says the 2018 code is still in effect. Either way, the table is about buildings, not a backyard fence-post law. Even so, water in a hole can freeze, expand, and thaw, and a loose post can creep through the winter.

We are not quoting an ordinance depth, a permit fee, or an inspection rule for an ordinary yard fence. Our [fence FAQ](/faq.html) and our [fence permit guide](/blog/fence-permit-fuquay-varina/) cover the permit question, and the depths below should be read as common practice.

## Common practice for fence post installation in Fuquay-Varina

A common practice is to bury about one third of the post. For a 6-foot fence, that often means about 24 to 36 inches, deeper than the frost figure used for many house footings. If an inspector or your HOA writes a depth down, follow that paper. Otherwise, ask why that depth fits your yard.

New lots need a second look, because builders often strip, grade, and pack the soil until the fill is denser than an older yard. Our [Holly Springs new-build fence guide](/blog/holly-springs-new-build-fence/) covers packed fill next door, and the same lots show up on new streets in Fuquay-Varina. Call 811 before anyone digs so utility lines can be marked. That call is a safety step, not a fence permit.

## Gravel, a crown above grade, and ground-contact posts

A layer of gravel at the bottom gives water a place to sit away from the wood, but gravel will not dry a yard that stays soggy for days. If puddles linger, fix the grade or move the line before you set posts.

When a post goes in concrete, crown the top above the surrounding soil and slope it away from the wood, so rain runs off instead of back down the hole. North Carolina road specs say to smooth fence-post concrete and slope it away from the post, and that wording is in [NCDOT Section 866](https://connect.ncdot.gov/projects/construction/ConstManRefDocs/866,%202012%20Standard%20Specifications.pdf). That spec is not your fence law. Do not leave a bowl around the post.

Bury ground-contact wood, not lumber labeled only for use above ground. The USDA Forest Service notes that fence posts are treated to Use Category UC4A, which means general ground contact, in [Guidelines for selection and use of pressure-treated wood](https://research.fs.usda.gov/treesearch/59612). Read the end tag for the words ground contact, not just the word treated, and coat any fresh cut so the untreated core is not left open. Termites are a known concern in North Carolina. Treatment slows rot and insect damage, but it cannot save a post that stands in a wet hole.

## Wood fences and vinyl fences share the hole problem

On a wood privacy fence, the post is the structure and the piece most likely to rot, so board-on-board and shadowbox styles still depend on that post work. Our [wood privacy fence page](/services/wood-privacy-fences.html) covers styles people ask about in town. Vinyl panels do not rot the way wood does, but a leaning post still ruins the line, and clay splash can stain white vinyl near the ground. Our [vinyl fence page](/services/vinyl-fences.html) covers stains, pollen, and styles, and our [vinyl versus wood guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/) compares the two for a local yard. If an HOA must approve color, height, or which side faces out, start with our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/).

## What to notice before you ask for quotes

After a hard rain, see if water stands on the fence line and if orange clay shows up in the first foot. Note whether the lot is fresh fill or an older yard, and mark the gates, because those posts carry more load. Bring those notes and any HOA rules to the estimate, and ask about the gravel, the concrete crown, and the tag on a wood post. When you want that visit, [request a free estimate](/#quote).

## Red clay fence post FAQ

### Does Piedmont red clay always swell and crack fence posts?

No. Clay holds water, and many clays swell and shrink, but Cecil and Fuquay are both described as low shrink-swell soils. The usual damage is a wet hole that rots wood or lets freeze and thaw loosen the post, and your lot may be sandier than the yard next door.

### How deep should posts be for fence post installation in Fuquay-Varina?

There is no single ordinance depth for an ordinary home fence post. Common practice is about one third of the post below grade, often about 24 to 36 inches for a 6-foot fence, with drainage at the bottom of the hole. Follow any depth an inspector or your HOA puts in writing.

### Should fence posts in red clay be set in concrete?

Many installers use concrete because it helps hold the post steady, but drainage decides whether that helps. Gravel underneath, and a top crowned above the soil, keeps the concrete from turning into a cup. Some crews skip concrete and tamp the soil in firm layers, so ask which plan fits your yard.

### What kind of wood post holds up in North Carolina ground?

Choose a pressure-treated post rated for ground contact, often labeled UC4A, and keep the fence boards off the soil. Above-ground treated lumber is a different product. Treatment slows rot and insect damage, but it cannot fix a hole that stays full of water.
""",
    },
    {
        "slug": "hoa-fence-approval-fuquay-varina",
        "meta_title": "HOA Fence Approval in Fuquay-Varina, NC: Step by Step",
        "meta_desc": "HOA fence approval in Fuquay-Varina: how to read your covenants, what to submit, and what to keep, so your fence plan gets a clear, written answer.",
        "h1": "HOA Fence Approval in Fuquay-Varina: How the Process Works",
        "date": "2026-10-02",
        "updated": "2026-12-07",
        "short_answer": "If your neighborhood has an HOA, you almost always need its written OK before you build a fence. Read your covenants, send in an architectural review request that describes your fence plan, and wait for written approval before any work begins. Every HOA does this a little differently, so confirm the details with your HOA or management company.",
        "body": """# HOA Fence Approval in Fuquay-Varina: How the Process Works

**Quick answer:** If your neighborhood has an HOA, you almost always need its written OK before you build a fence. The steps are simple: read your covenants, send in an architectural review request that describes your fence plan, wait for written approval before any work begins, and keep copies of everything. Every HOA runs this a little differently, so confirm the details with your HOA or management company.

This guide explains the general process for HOA fence approval in Fuquay-Varina and nearby towns, and it's meant as homeowner info rather than legal advice. We are not your HOA, so we can't approve your fence or promise that your HOA will.

## Do I need HOA approval to build a fence in Fuquay-Varina?

If you live in an HOA, very likely yes. Many Fuquay-Varina neighborhoods have an HOA, and the HOA is often the real gatekeeper, because the Town doesn't require a fence permit inside town limits or the ETJ, and that doesn't cancel your HOA's rules. Our [fence permit guide](/blog/fence-permit-fuquay-varina/) covers the Town side.

HOA rules and Town rules are separate, so both can apply to the same fence. The [Town fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says HOA or deed rules still must be followed alongside Town standards, and [G.S. 47F-3-102](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html) is the state law that gives planned-community HOAs their powers. Our [Fuquay-Varina area page](/areas/fuquay-varina.html) has more on how the two fit together.

## Where do I find my HOA's fence rules?

Start with the paperwork you got at closing, since the rules usually live in one of these places:

- **The covenants.** These are the neighborhood's written rules. They may be called the declaration or the "CC&Rs."
- **The design guidelines.** Some HOAs have a separate document just for fences, sheds, and paint colors.
- **The HOA website or management company.** Many post current forms and fence rules online, and a call or email can get you the latest version if they don't.
- **The county Register of Deeds.** Covenants are recorded there. Harnett County's planning office, for example, points homeowners to its Register of Deeds to look up restrictive covenants.

Why start with these documents? North Carolina's Planned Community Act says an owners' association may adopt and amend rules, unless its own governing documents say otherwise ([G.S. 47F-3-102(1)](https://www.ncleg.gov/EnactedLegislation/Statutes/PDF/BySection/Chapter_47F/GS_47F-3-102.pdf)). In plain terms, your HOA's own documents are what count, and since rules can change, ask the HOA or management company for the current version.

## What do I send in with my fence request?

Most HOAs call this an architectural review request. It goes to the architectural review committee, the group that approves outside changes to homes. Ask for their form first, because most committees want details like these:

- **Fence type and material.** Vinyl, wood, aluminum, or chain link.
- **Height.** Say how tall the fence will be in each part of the yard.
- **Color or stain.** Some HOAs name approved colors.
- **Style.** For example, solid privacy panels or open pickets.
- **Location.** Show where the fence will run, plus the gate spots.
- **A site plan.** This is your plat or survey with the fence line drawn on it. A plat is a map of your lot that shows property lines and easements.
- **Which side faces out.** Many HOAs want the finished side facing the street or your neighbor.

A product photo or a drawing of the fence helps too, and your fence installer can help you understand what details usually go into an application.

## What is the step-by-step approval process?

Here is the process in general terms:

1. **Read the rules first.** Check what your HOA allows for height, material, color, and where the fence can go.
2. **Pick a plan that fits.** It's usually easier to choose a fence that matches the rules than to ask the committee for an exception.
3. **Fill out the request.** Use the HOA's form and attach your site plan and fence details.
4. **Send it in.** Follow the HOA's instructions for where and how to submit it.
5. **Wait for written approval.** A phone call or a friendly chat with a board member doesn't replace a written answer from the HOA.
6. **Read the approval carefully.** Look for any conditions that come with it, such as a required color or a gate location.
7. **Then build.** Keep the approval in your files, and don't start digging before it arrives in writing.

## How long does HOA fence approval take?

It varies, and it runs on the HOA's schedule, not yours. Some HOAs have a committee that meets on a set schedule, while others use a management company, so the HOA's documents or the management company can tell you how it works for your neighborhood.

Because of that, it pays to apply early. If you're also picking materials, our [vinyl vs wood privacy fence guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/) can help while you wait.

## Does HOA approval cover everything?

No. HOA approval is only one part of the picture, because your fence also has to follow the rules of your town or county, and those depend on where your lot sits. In Holly Springs, for instance, the Town's own fence page tells homeowners to follow their neighborhood covenants as well as the Town's rules. Our [Holly Springs new construction fence guide](/blog/holly-springs-new-build-fence/) walks through that after-closing sequence.

An HOA's approval also won't make it okay to build on a utility or drainage easement. An easement is a strip of your land that others, like utility companies, have the right to use. Check your survey for easements before you draw your fence line on the site plan.

## What slows down an HOA fence request?

A few common mistakes cause most of the delays:

- **Missing details.** A request with no height, color, or site plan may get sent back.
- **No survey or plat.** Without one, the committee can't tell exactly where the fence will sit on your lot.
- **Starting early.** Buying materials or digging before you have written approval can put you at risk of having to change or even remove the work.
- **A plan that breaks a rule.** Check height and material limits before you apply.
- **No copy kept.** Save your request, your plan, and the written approval.

## What should I do next?

Pull your covenants and design guidelines, check what your HOA says about fences, and then sketch where the fence would go on your survey. If you want a second set of eyes on your plan, [request a free estimate](/#quote). We'll talk through fence types, heights, and what details usually go into an HOA request, with no pressure. If you're deciding on a material, see our [vinyl fence page](/services/vinyl-fences.html).

## HOA Fence Approval FAQ

### Do I need HOA approval for a fence in Fuquay-Varina?

If you live in an HOA, usually yes. Check your covenants and design guidelines, and confirm with your HOA or management company before you build.

### Is HOA approval the same as a town permit?

No. They are separate. The HOA enforces its own neighborhood rules, and your town or county has its own rules. Both can apply, so check with both.

### What do I need to include in an HOA fence request?

HOAs often ask for the fence type, height, color, style, and location, plus a plat or survey with the fence line drawn on it. Your HOA's form lists what it needs.

### How long does HOA fence approval take?

It varies by HOA. Ask your HOA or management company how their review works, and apply before you buy materials or schedule installation.

### Can a fence company get my HOA approval for me?

No. Only your HOA can approve your fence. A fence company can help you understand what details usually go into the request, but the approval comes from the HOA.
""",
    },
    {
        "slug": 'fence-permit-fuquay-varina',
        "meta_title": "Fence Permit in Fuquay-Varina, NC? Usually Not. Here's Why",
        "meta_desc": "The Town says a fence needs no permit in town limits or the ETJ. Height rules, HOA approval, and the Harnett County side of 27526 still matter.",
        "h1": 'Do You Need a Fence Permit in Fuquay-Varina, NC?',
        "date": "2026-09-26",
        "updated": "2026-11-16",
        "short_answer": "Usually not. The Town of Fuquay-Varina fence FAQ says a permit is not required inside town limits or the ETJ, the area just outside town limits that still follows town zoning rules. You still have to follow the Town's height rules, your HOA will likely need to approve the fence first, and a home on the Harnett County side of zip code 27526 should check with Harnett County instead.",
        "body": """# Do You Need a Fence Permit in Fuquay-Varina, NC?

**Quick answer:** Usually not. You don't need a fence permit in Fuquay-Varina if your home is inside town limits or the Town's ETJ, which is the area just outside town limits that still follows town zoning rules. You still have to follow the Town's height rules, and your HOA will likely need to approve your fence first. If your home is on the Harnett County side of zip code 27526, check with Harnett County instead.

This guide covers what does matter: which rules cover your lot, how tall you can build, and how HOA approval works. It's general homeowner info, not legal advice, and rules can change, so confirm the details for your own lot before you build.

## Do I need a fence permit in Fuquay-Varina?

The Town's own answer is no. Its [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says a permit is not required to install a fence inside Fuquay-Varina's town limits or its ETJ. We summarize this on our [fence FAQ page](/faq.html).

Other projects are different, because pools, sheds, detached garages, and other outbuildings all need permits. If your fence goes around a new pool, the barrier is part of the pool's permit, according to the [NC Office of the State Fire Marshal](https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open).

So a normal backyard privacy fence in town usually needs no Town permit. For unusual cases, like corner lots, fences near easements, or commercial property, check with the Town's Planning Department first.

## What is the ETJ, and how do I know if I'm in it?

ETJ is short for "extraterritorial jurisdiction." The Town describes it as the area outside town limits that is still subject to Town zoning and development standards ([Town: ETJ expansion](https://www.fuquay-varina.org/1688/ETJ-Expansion)). So the Town's fence rules can apply there even though you're not technically in town.

Here's the catch: your mailing address won't tell you if you're in town, in the ETJ, or neither. Fuquay-Varina's zip code, 27526, covers much more land than the Town. The Town is in Wake County, and the southern part of the zip reaches into Harnett County. A Willow Spring address just east of town can sit in Wake County or Johnston County. Our [Willow Spring fence rules guide](/blog/willow-spring-fence-rules/) shows how to check that parcel.

That means two neighbors with the same "Fuquay-Varina, NC 27526" address can fall under different rules. To find out where you stand:

- Look up your lot on [Wake County iMAPS](https://www.wake.gov/departments-government/geographic-information-services-gis/maps-apps-data/imaps-information). Its property search shows a "Jurisdiction" line for the address. If you are in Harnett County, use the county's own map.
- Check your property tax bill.
- Call the Town of Fuquay-Varina Planning Department at (919) 552-1429 to confirm. That is the Town's number, not ours.

## How tall can a fence be in Fuquay-Varina?

It depends on whether you're inside town limits or in the ETJ, as summarized on our [Fuquay-Varina area page](/areas/fuquay-varina.html):

| Yard | Inside town limits | In the ETJ |
| --- | --- | --- |
| Front yard | 4 ft max; no solid fences | 4 ft; ask the Town about solid fences |
| Side and back yard | 6 ft max | No Town maximum |

You may see other websites say 8 feet is allowed. The Town's [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) says 6 feet inside town limits. Front, side, and rear yards, corner lots, and the ETJ are covered in our [fence height limits guide](/blog/fence-height-limits-fuquay-varina/).

"No Town maximum" in the ETJ does not mean "no rules." Your HOA rules, easements, and setbacks still apply. A setback is the distance a structure has to stay back from a property line or buffer.

## What if I'm on the Harnett County side of 27526?

If your home is in the southern part of 27526, you may be outside both the town limits and the ETJ. In that case, the Town of Fuquay-Varina's "no permit" answer may not apply to you, and Harnett County sets the rules.

[Harnett County Planning](https://www.harnett.org/planning/?btid=12) says the county does not regulate fences on residential lots, and no fence permit is required. It still says a fence:

- cannot sit in an easement or right-of-way;
- must stay outside the NCDOT 10-foot by 70-foot sight triangle;
- is best built about 1 foot inside the property line, to avoid a dispute with a neighbor.

Fences in a required landscape buffer, a manufactured home park, or a non-residential development are regulated. The county also says it does not enforce restrictive covenants or deed restrictions, so your HOA rules are a private matter. If a town's limits or ETJ cover your lot, that town's rules apply instead.

## Does my HOA have to approve my fence?

If you live in an HOA, plan on it. The Town doesn't require a fence permit, but your HOA can still require approval. The Town's [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) says HOA rules or deed restrictions can be stricter than the Town's, and Town rules still apply on top of them. We are not your HOA, so we can't approve your fence or promise that your HOA will.

Here's how the approval process usually works:

1. Ask your HOA or its architectural review committee (the group that approves outside changes to homes) for its current fence rules and application.
2. Gather what they ask for. That often includes a plat or survey, plus the fence height, material, color, gate locations, and which side faces out. A plat is a map of your lot that shows property lines and easements.
3. Submit it before any work starts. Approval runs on the HOA's schedule, not yours.
4. Wait for written approval before you buy materials.

We can help you understand what details usually go into an application. If your home is not in an HOA, the Town rules still apply.

## What should I check before anyone starts digging?

A few details cause most of the costly mistakes:

These come from the Town's [fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218) and its [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/):

- **Property lines.** Find your survey pins, the metal markers buried at the corners of your lot. The Town's FAQ says to set a fence at least 3 inches inside the line to avoid disputes with neighbors.
- **Easements.** An easement is a strip of your land that others, like utility companies, have the right to use. Fences are not allowed in utility, drainage, or stormwater easements, or in the public right-of-way along the street.
- **Finished side.** The finished side of the fence faces out, toward the street or your neighbor.
- **Ground gap.** Inside town limits, most fences need at least 2 inches between the bottom of the fence and the ground so rainwater can drain. Chain link, split rail, and masonry are exceptions.
- **Chain link color.** Inside town limits, chain link must be coated in black or green.

## Do pool fences follow different rules?

Yes. A pool fence is a safety barrier, not just a privacy fence. The 2018 North Carolina Residential Code is still in effect, because the 2024 code was postponed ([NC Office of the State Fire Marshal](https://ncosfm.gov/news/press-releases/2025/04/07/north-carolina-delays-implementation-2024-state-building-code)). Under its Appendix V, a pool barrier must be at least 48 inches tall, with self-closing, self-latching gates and limits on gaps and openings ([OSFM interpretation](https://ncosfm.gov/formal-interpretations/2025-0214-orange-county-inspections-division-2018-ncrc-av105-barrier-requirements/open)).

The barrier for a new pool is part of the pool's permit. Our [aluminum and pool-code fence page](/services/aluminum-pool-fences.html) has more detail. The inspector and the code book have the final word.

## What should I do next?

First, confirm whether you're in town limits, the ETJ, or somewhere else, and then pull your HOA guidelines. Picking a material comes next, and our [vinyl vs wood privacy fence guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/) can help. If you live in Holly Springs, the Town rules are different, so see our [Holly Springs new construction fence guide](/blog/holly-springs-new-build-fence/). To compare nearby towns side by side, see our [fence permits by town guide](/blog/fence-permit-rules-southern-wake-towns/). For the HOA step, see our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/).

When you're ready, [request a free estimate](/#quote). We'll check your address and connect you with a local fence pro who can look at your yard, with no pressure.

## Fence Permit FAQ

### Do I need a permit to build a fence in Fuquay-Varina?

Not inside town limits or the ETJ, where the Town of Fuquay-Varina doesn't require a fence permit. Pools, sheds, and detached garages do need permits.

### Does the "no permit" answer cover all of zip code 27526?

No. The zip covers parts of both Wake and Harnett counties, and much of it is outside town limits and the ETJ, so if you're outside both, check with your county.

### How tall can my backyard fence be in Fuquay-Varina?

Inside town limits, side and back yard fences can be up to 6 feet. In the ETJ, the Town has no maximum for side and back yards. Your HOA may still set its own limit.

### Do I still need HOA approval if the Town doesn't require a permit?

Usually, yes. HOA rules are separate from Town rules, so get written approval from your HOA before any work begins.""",
    },
    {
        "slug": 'vinyl-vs-wood-privacy-fuquay-varina',
        "meta_title": 'Vinyl vs Wood Privacy Fence in Fuquay-Varina, NC',
        "meta_desc": 'Vinyl vs wood privacy fence for a Fuquay-Varina yard: compare upkeep, looks, red clay stains, and HOA rules so you can choose with confidence.',
        "h1": 'Vinyl vs Wood Privacy Fence: Which Is Right for Your Fuquay-Varina Yard?',
        "date": "2026-09-26",
        "updated": "2026-12-07",
        "short_answer": "Both vinyl and wood make a good privacy fence in Fuquay-Varina. Choose vinyl if you want less upkeep and a clean, uniform look, and choose wood if you like a classic look and do not mind staining and sealing it on a regular schedule. Red clay, humid summers, and your HOA rules should shape the choice as much as the material itself.",
        "body": """# Vinyl vs Wood Privacy Fence: Which Is Right for Your Fuquay-Varina Yard?

**Quick answer:** Both vinyl and wood make a good privacy fence in Fuquay-Varina. Choose vinyl if you want less upkeep and a clean, uniform look. Choose wood if you like a classic look and don't mind staining and sealing it on a regular schedule. Either way, our red clay, humid summers, and your HOA rules should shape the choice as much as the material itself.

Below, we compare the two in plain terms. You won't find made-up popularity stats or warranty promises here, just the real tradeoffs.

## Vinyl vs wood privacy fence: how do they compare?

Here's the short version:

| | Vinyl privacy fence | Wood privacy fence |
| --- | --- | --- |
| Routine upkeep | No staining or painting; occasional washing | Stain and seal on a regular schedule |
| Look | Clean, uniform color and panels | Classic wood grain; board-on-board or shadowbox styles |
| Local weak spots | Red clay splash stains on white vinyl; pollen; UV on sunny runs | Moisture, mildew, ground contact, termites |
| Repairs | Panel-based | Single boards can often be swapped |
| HOA fit | Works where the HOA wants a clean, consistent look | Many HOAs already have rules written for it |

Neither one is the "winner." The right pick depends on your yard, your HOA, and how much upkeep you want to take on.

## Is a vinyl privacy fence worth it in Fuquay-Varina?

For many homeowners, yes, mainly because it skips the stain-and-seal routine. The area gets about 46 inches of rain a year, based on 1991-2020 normals for Raleigh-Durham ([National Weather Service Raleigh](https://www.weather.gov/rah/ClimateNormals1991-2020)), and wet weather is hard on wood, while vinyl doesn't need painting or staining.

Vinyl also gives you a clean, even look that many HOAs like. If solid privacy isn't wanted or allowed in part of your yard, it also comes in picket, semi-privacy, and lattice-top styles.

Vinyl does have a few local downsides to plan for:

- **Red clay stains.** Cecil, North Carolina's state soil, is red because of iron oxides, according to the [NC state soil guide](https://www.soils4teachers.org/files/s4t/k12outreach/nc-state-soil-booklet.pdf). When rain splashes bare clay onto white vinyl, the bottom of the fence stains first.
- **Sun exposure.** Fence runs that face south or west get more sun, so ask about UV-resistant vinyl for those sides.
- **Pine pollen.** Spring pollen can make a white fence look dirty for a while, so wash it after the pollen drops, not during.
- **Pressure washing.** Don't blast clay stains with a high-pressure washer, because that can scar the panels. Use a cleaner made for the job instead.

The best fix for clay stains is prevention: get grass or mulch growing along the fence line so rain can't splash bare dirt onto it. Our [vinyl fence page](/services/vinyl-fences.html) has more tips.

## Is a wood privacy fence a good choice here?

Yes, if it's built for our conditions and you keep up with it. Wood privacy fences are still a common backyard request around Fuquay-Varina, and popular styles include board-on-board and shadowbox. Board-on-board overlaps the boards so you can't see through, while shadowbox staggers them on both sides of the rails.

Wood has real strengths. It has a warm, familiar look, blends in well with trees and older streets, and can be dressed up with decorative caps and trim. If one board gets damaged, it can often be replaced on its own.

Here's what shortens a wood fence's life in our area:

- **Moisture.** A shaded side of a board fence can stay damp longer and grow mildew.
- **Ground contact.** Wood that touches the dirt breaks down faster. Inside town limits, the Town's [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) asks for a 2-inch gap under most fences so water can drain, which also keeps the bottom board dry.
- **Termites and rot.** Wood in the ground should be treated for ground contact, often labeled UC4A, according to the [USDA Forest Service](https://research.fs.usda.gov/treesearch/59612).
- **Upkeep.** Staining and sealing are part of owning a wood fence, not an optional extra.

See our [wood privacy fence page](/services/wood-privacy-fences.html) for style options.

## How does our red clay affect fence posts?

This matters for both materials. Cecil, a common soil here, has a sandy top layer about 8 inches deep over red clay ([USDA Cecil soil series](https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html)). As a common practice, about one-third of each post goes below ground, which is roughly 24 to 36 inches deep for a 6-foot fence.

Depth isn't the whole story. Gravel at the bottom of the hole and a sloped collar at the top that sheds water help keep posts from working loose as the ground freezes and thaws. New-build lots are often packed with dense, uneven fill dirt, which makes good post work even more important. Our guide on [why Piedmont red clay eats fence posts](/blog/piedmont-red-clay-fence-posts/) explains drainage, a crowned collar, and ground-contact wood.

## Do height limits or HOA rules affect which material I can use?

They can. Inside Fuquay-Varina town limits, back and side yard fences generally max out at 6 feet, and front yard fences at 4 feet with no solid fences ([Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/)). In the ETJ, which is the area just outside town limits that still follows town zoning rules, the Town sets no maximum for side and back yards. Our [fence FAQ](/faq.html) and our [Fuquay-Varina fence permit guide](/blog/fence-permit-fuquay-varina/) explain these rules.

Many newer neighborhoods also need written HOA approval before any fence goes in. HOAs often care about color, height, how see-through the fence is, gate placement, and which side faces out, not just vinyl versus wood. We don't claim most HOAs require vinyl or ban wood, so check your own guidelines.

We are not your HOA, and we can't approve a fence or promise your HOA will, but we can help you understand the details that usually go into an application.

## How do I decide?

Vinyl is often the better fit if you:

- Want as little upkeep as possible
- Like a clean, uniform look
- Are willing to keep grass or mulch along the fence line to stop clay stains

Wood is often the better fit if you:

- Love the look of real wood, and your HOA allows it
- Will stain and seal it on a regular schedule
- Want to be able to replace single boards later

If several neighbors are fencing at the same time, matching height and finished side can prevent disputes down the road. The only wrong choice is picking a material from a brochure and finding out about clay, pollen, or HOA rules after the posts are set.

Just bought a new home in Holly Springs? Our [Holly Springs new construction fence guide](/blog/holly-springs-new-build-fence/) covers what's different there. If an HOA has to approve the fence, our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/) walks through that process. What changes the price is the length, the height, the gates, and the ground. Our [fence cost factors guide](/blog/fence-cost-factors-fuquay-varina/) walks through those for a Fuquay-Varina yard.

## Get a free estimate

Want a second opinion on your yard? [Request a free estimate](/#quote). We'll connect you with a local fence pro who can measure, look at your sun and soil, and talk through vinyl and wood with no pressure.

## Vinyl vs Wood FAQ

### Which lasts longer in North Carolina, vinyl or wood?

It depends on the product, how it's installed, and how well it's cared for. Vinyl avoids the stain-and-seal routine, while wood can hold up well if it's treated, kept off the ground, and sealed on schedule.

### Why is the bottom of my white vinyl fence turning orange?

It's red clay: rain splashes iron-rich soil onto the fence, and the bottom stains first. Grass or mulch along the fence line helps prevent it, and a cleaner made for vinyl works better than a pressure washer.

### Does my HOA have to approve a vinyl or wood fence?

In many Fuquay-Varina neighborhoods, yes, so check your HOA's guidelines and get written approval before work begins.

### How tall can a privacy fence be in Fuquay-Varina?

Inside town limits, side and back yard fences can be up to 6 feet. In the ETJ, the Town has no maximum for side and back yards, but your HOA may set its own limit. The Town's [Land Development Ordinance](https://online.flippingbook.com/view/1031340238/219/) has the details.""",
    },
    {
        "slug": 'holly-springs-new-build-fence',
        "meta_title": 'Holly Springs New Construction Fence: What to Know First',
        "meta_desc": 'Just closed on a new build? Our Holly Springs new construction fence guide covers Town rules, HOA approval, builder fill dirt, and choosing a material.',
        "h1": 'Holly Springs New Construction Fence Guide: What to Do After You Close',
        "date": "2026-09-26",
        "updated": "2026-12-07",
        "short_answer": "For a new Holly Springs backyard, do not start with the fence material. Start by checking the Town of Holly Springs fence rules and getting your HOA's approval going, because that step often takes the longest. Then pick a material that suits red clay and humid weather, and make sure the posts are set for packed builder fill dirt.",
        "body": """# Holly Springs New Construction Fence Guide: What to Do After You Close

**Quick answer:** Planning a Holly Springs new construction fence for a bare backyard? Don't start with the fence material. Start by checking the Town of Holly Springs fence rules and getting your HOA's approval process going, since that step often takes the longest. Then pick a material that suits our red clay and humid weather, and make sure the posts are set for packed builder fill dirt.

Holly Springs is about five miles northwest of Fuquay-Varina and has its own zip code, 27540. It's right next door and in our service area, but it's a separate town with its own rules. This guide walks you through the steps in order.

## Why do so many new homes in Holly Springs come without a fence?

Holly Springs is growing fast. The U.S. Census Bureau counted 41,239 people in 2020 and estimates about 50,288 in 2025 ([Census QuickFacts](https://www.census.gov/quickfacts/fact/table/hollyspringstownnorthcarolina/POP060210)). Lots of new homes means lots of bare backyards, and many owners are fencing a yard for the first time.

A new-build yard usually has a few things in common. The back and sides are wide open to the neighbors, and the sod is fresh or the dirt is still settling. The HOA's review process may still be active while you're unpacking boxes.

## Do Fuquay-Varina fence rules apply in Holly Springs?

No. Holly Springs is its own town, so the Town of Holly Springs sets its own fence standards, height limits, and any permit requirements. Fuquay-Varina's "no Town fence permit" answer is a Fuquay-Varina rule only. Our [Fuquay-Varina fence permit guide](/blog/fence-permit-fuquay-varina/) explains that rule, but don't assume it carries over.

Here is what the [Town of Holly Springs fence page](https://www.hollyspringsnc.gov/2174/Fences) says. The Town does not require a permit for fences. A front yard fence can be up to 4 feet, and side and rear yard fences can be up to 6 feet. Fences can't go in the street right-of-way or in public easements, like greenway, utility, water, sewer, or drainage easements. Our [Holly Springs area page](/areas/holly-springs.html) covers corner lots and who to call. Rules can change, so confirm them with the Town of Holly Springs before you settle on height, style, or timing. We also confirm local requirements before we quote, not after, as noted on our [Holly Springs area page](/areas/holly-springs.html).

A simple way to start is to read the [Town of Holly Springs fence page](https://www.hollyspringsnc.gov/2174/Fences). At the same time, pull your HOA guidelines, and bring both to your estimate.

## How long does HOA fence approval take on a new street?

It varies, and it runs on the HOA's schedule, not yours. On a new street, HOA review is often the slowest part of the whole project, so it pays to apply early. HOA rules can be stricter than the Town's, and both apply.

We are not your HOA, and we can't approve your fence or promise that your HOA will. Here's how the process usually works:

1. Ask the HOA's architectural review committee (the group that approves outside changes to homes) what its fence application needs.
2. Gather the details, which often include a plat or survey, the fence height, material, color, gate locations, and which side faces out. A plat is a map of your lot showing property lines and easements.
3. Submit before any digging. Digging first and asking forgiveness later rarely goes well in a new neighborhood.
4. Wait for written approval before buying materials.

If the lots next to you are still open, talk with your neighbors about height and timing. Matching fence lines now can prevent awkward mismatches later. We can help you understand what questions to ask and what details usually go into an application.

## Why does builder fill dirt matter for fence posts?

Holly Springs sits on similar ground to Fuquay-Varina. Cecil, a common soil in the area, has a sandy top layer about 8 inches deep over red clay ([USDA Cecil soil series](https://soilseries.sc.egov.usda.gov/OSD_Docs/C/Cecil.html)), and the area gets about 46 inches of rain a year ([National Weather Service Raleigh](https://www.weather.gov/rah/ClimateNormals1991-2020)). On a new-build lot, the builder often stripped, graded, and packed down the soil. That packed fill is denser and less predictable than the soil in an older yard that has had years to settle.

Here's what that means for your fence:

- **Harder digging.** Hitting dense material is common on new lots. It's not a sign of a "bad" lot.
- **Drainage.** Gravel at the bottom of each post hole and a sloped collar at the top that sheds water matter as much as depth. Water sitting around a post can loosen it as the ground freezes and thaws.
- **Post depth.** A common industry practice is to set about one-third of the post below ground, which is roughly 24 to 36 inches for a 6-foot fence.
- **Groundcover.** Get grass or mulch established along the fence line early, especially with white vinyl, since rain splashing bare clay leaves orange stains.

## What fence material works best for a new-build backyard?

It depends on your goals and your HOA's rules. Here are the common choices:

- **Vinyl privacy.** This is a popular new-build choice for a finished look without staining. Protect it from clay splash, and don't pressure-wash stains, since high pressure can scar the panels.
- **Wood privacy.** Board-on-board or shadowbox wood is a strong look if your HOA allows it. Plan for a gap above the ground, solid post work in clay and fill, and regular sealing.
- **Aluminum (if a pool is coming).** If you plan to add a pool, don't build a privacy fence that fights pool barrier rules later. Our [aluminum and pool-code fence page](/services/aluminum-pool-fences.html) covers pool-code fencing. Confirm Holly Springs and inspector requirements separately, and keep in mind this isn't legal advice.
- **Chain link.** On larger lots, coated chain link can be a practical first fence for pets while your landscaping fills in. Your HOA rules decide whether it can stay long term.

For a side-by-side look at the two most common choices, see our [vinyl vs wood privacy fence guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/). For the approval steps, see our [HOA fence approval guide](/blog/hoa-fence-approval-fuquay-varina/).

## When is the best time to install a fence in Holly Springs?

The weather here is the same as in Fuquay-Varina. Spring and fall are usually the easiest times to dig. Clay turns sticky when it's soaked and gets hard as a brick in midsummer, though fences can go in year-round.

Spring pine pollen also coats white fences for a while. If you want your new fence looking its best for photos, plan around that.

## What's the best order of steps after closing?

1. Confirm the Town of Holly Springs fence rules for your lot.
2. Get your HOA guidelines and start the application early.
3. Find your survey pins, the metal markers buried at your lot corners, and note any easements. An easement is a strip of your land that others, like utility companies, have the right to use, and fences often can't go there.
4. Decide what you need, such as full backyard privacy, a pet area, or room for a future pool.
5. Book an on-site estimate so the material and post plan match your actual soil and slope.

When you're ready, [request a free estimate](/#quote). We connect homeowners in Holly Springs and Fuquay-Varina with independent local fence pros, and there's no obligation.

## Holly Springs New Construction Fence FAQ

### Do I need a fence permit in Holly Springs?

The [Town of Holly Springs](https://www.hollyspringsnc.gov/2174/Fences) says it does not require a permit for fences. Its height limits, easement rules, and your HOA rules still apply.

### Do I need HOA approval for a fence on my new build?

In many Holly Springs neighborhoods, yes. Get your HOA's written approval before any digging starts.

### Why is digging harder on a new-build lot?

Builders often strip, grade, and pack down the soil. That fill is denser and less predictable than soil in an older yard, so post setting and drainage need extra care.

### Should I plan my fence around a future pool?

Yes. Pool barriers have their own North Carolina rules, according to the [NC Office of the State Fire Marshal](https://ncosfm.gov/residential/av105-swimming-pool-barrier-permits/open), so plan ahead to avoid replacing part of your fence later.""",
    },
    {
        "slug": "fences-for-dogs-fuquay-varina",
        "meta_title": "Dog Fence Tips for Fuquay-Varina: Height, Digging, Rules",
        "meta_desc": "Picking a fence for your dog in Fuquay-Varina? Height, dig guards, gates, and the Town rules that limit what you can build. Sources linked.",
        "h1": "Fences for Dogs in Fuquay-Varina: Height, Digging, and Town Rules",
        "date": "2026-12-07",
        "short_answer": "Inside Fuquay-Varina town limits, a fence can be up to 6 feet tall on the side and back, and up to 4 feet in the front, where it can't be solid. Pick a height and style that fit how your dog gets out. Use strong gates, leave no gaps, and check with your HOA first.",
        "body": """# Fences for Dogs in Fuquay-Varina: Height, Digging, and Town Rules

**Quick answer:** Inside Fuquay-Varina town limits, a fence can be up to 6 feet tall on the side and back, and up to 4 feet in the front, where it can't be solid. Pick a height and style that fit how your dog gets out. Use strong gates, leave no gaps, and check with your HOA first.

## How tall should a dog fence be?

Start with your dog. A small, calm dog may be fine with 4 feet. A big dog or a jumper usually needs more.

The Town limits how tall you can go. Inside town limits, its [Land Development Ordinance (Sec. 9-1303)](https://online.flippingbook.com/view/1031340238/219/) allows up to 4 feet in the front yard, and a front fence can't be solid. On the side and back, the limit is 6 feet. In the ETJ, the Town sets no height cap for side and back yards, but your HOA might. Our [fence height guide](/blog/fence-height-limits-fuquay-varina/) covers front yards, corner lots, and the ETJ.

If your dog can clear the tallest fence you're allowed, height alone won't fix it. Use the tips below.

## Match the fence to how your dog gets out

**Diggers.** The [American Kennel Club](https://www.akc.org/expert-advice/home-living/types-dog-fences/) suggests burying metal, concrete, or large rocks 1 to 2 feet down along the fence line. Inside town limits, the ordinance asks for a 2-inch gap under most fences so rainwater can drain, but that gap does not apply to chain link, split rail, masonry, or hedges. In the ETJ, the 2-inch gap applies to privacy fences. Ask Town Planning how a dig guard fits your fence type before you add one.

**Climbers.** Rails and mesh can work like a ladder. The AKC says to move chairs, woodpiles, and bins away from the fence so your dog can't use them to climb.

**Squeezers.** Small dogs can slip through wide gaps. The AKC notes this with metal picket fences. Ask about spacing before you pick a style.

**Barkers.** A solid wood or vinyl fence blocks the view, which can calm some dogs. Keep in mind that a front fence in town can't be solid. Our [vinyl vs. wood guide](/blog/vinyl-vs-wood-privacy-fuquay-varina/) compares the two.

## Gates are a weak spot

The AKC stresses strong, secure gates. A few things to ask about:

- Hinges that swing the gate shut on their own
- A latch your dog can't nose open
- A small gap under the gate, so your dog can't crawl out
- A lock, if lawn crews or guests use the gate

## Town rules to check first

- **Permit:** The Town says you don't need a fence permit in town limits or the ETJ ([Town fence FAQ](https://www.fuquay-varina.org/Faq.aspx?QID=218)). See our [permit guide](/blog/fence-permit-fuquay-varina/).
- **Placement:** The same FAQ says to keep a fence at least 3 inches from the property line, and out of the street right-of-way and utility or drainage easements. The ordinance says the finished side faces out.
- **Chain link:** Inside town limits, chain link must be black or green coated, per the ordinance. See our [chain link guide](/blog/chain-link-fence-southern-wake/).
- **HOA:** Your HOA can have its own rules, and NC law gives HOAs power to enforce them ([G.S. 47F-3-102](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_47F/GS_47F-3-102.html)). Get approval in writing before work starts. Our [HOA approval guide](/blog/hoa-fence-approval-fuquay-varina/) walks through it.
- **Holly Springs:** Different rules apply. See the [Town of Holly Springs fence page](https://www.hollyspringsnc.gov/2174/Fences) and our [Holly Springs page](/areas/holly-springs.html).
- **Harnett County side of 27526:** County rules apply, not the Town's. Our [permit guide](/blog/fence-permit-fuquay-varina/) explains the split.

## Before anyone digs: call NC 811

[NC 811](https://nc811.org/) is free. It marks public utility lines. It does not mark private lines you put in yourself, like a buried pet-fence wire. Mark those yourself before posts go in.

## Questions to ask a fence pro

- What spacing will you use? Will my dog fit through?
- How will the gates close and latch?
- How will you handle the bottom gap rule and digging?
- Will the finished side face out?
- Who calls 811, and when?

## Get matched with a local fence pro

We connect you with an independent local fence pro who can look at your yard and your dog's habits. [Request a free estimate](/#quote).

## Dog fence FAQ

### How tall can a dog fence be in Fuquay-Varina?

Inside town limits, up to 6 feet on the side and back and up to 4 feet in the front, where it can't be solid. In the ETJ, the Town sets no side or back height cap. Your HOA may set lower limits.

### Can a dog fence sit right on the ground?

It depends on the fence type. Inside town limits, the Town asks for a 2-inch gap under most fences, but not under chain link, split rail, masonry, or hedges. In the ETJ, the gap applies to privacy fences. Ask Town Planning before you add a dig guard.

### Does NC 811 mark my buried pet fence wire?

No. NC 811 marks public utility lines, not private lines you put in yourself. Mark the wire before anyone digs.
""",
    },
]

def _post_date_label(iso):
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    year, month, day = (int(part) for part in iso.split("-"))
    return f"{months[month - 1]} {day}, {year}"

def blog_index():
    title = f"Fence Guides for {CITY} Homeowners"
    desc = ("Fence guides for Fuquay-Varina and southern Wake: height limits, permits, "
            "HOA approval, chain link, and red clay.")
    canon = f"{BASE}/blog/"
    posts_ld = []
    cards = []
    for p in POSTS:
        url = f"{BASE}/blog/{p['slug']}/"
        posts_ld.append({
            "@type": "BlogPosting",
            "headline": p["h1"],
            "url": url,
            "datePublished": p["date"],
            "image": f"{BASE}/images/og-image.jpg",
        })
        cards.append(
            '<article class="service-card blog-card"><div class="service-body">'
            f'<p class="post-date">{html.escape(_post_date_label(p["date"]))}</p>'
            f'<h2>{html.escape(p["h1"], quote=False)}</h2>'
            f'<p>{html.escape(p["meta_desc"], quote=False)}</p>'
            f'<p class="card-link"><a href="{html.escape(p["slug"])}/">Read the guide &rarr;</a></p>'
            "</div></article>"
        )
    blog_ld = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "Fence Guides for Fuquay-Varina & Southern Wake",
        "url": canon,
        "publisher": _biz_node(),
        "blogPost": posts_ld,
    }
    nav, bc_ld = crumbs(1, [("Blog", None)], canon)
    more = related_links(1, [
        ("services/vinyl-fences.html", "Vinyl fences"),
        ("services/wood-privacy-fences.html", "Wood privacy fences"),
        ("services/aluminum-pool-fences.html", "Aluminum and pool fences"),
        ("services/chain-link-fences.html", "Chain link"),
        ("areas/fuquay-varina.html", "Fuquay-Varina"),
        ("areas/holly-springs.html", "Holly Springs"),
        ("faq.html", "Fence FAQ"),
    ])
    return (head(title, desc, canon, 1, _ld(blog_ld) + bc_ld) + header(1) + nav +
            f'<main><section class="hero hero-inner"><div class="container hero-content">'
            f'<p class="hero-eyebrow">Fence guides</p>'
            f'<h1>Fence Guides for {CITY} &amp; Southern Wake</h1>'
            f'<p class="hero-sub">Height limits, permits, HOA approval, chain link, and clay &mdash; written for homeowners around {CITY}.</p>'
            f'<div class="hero-cta"><a class="btn btn-primary btn-lg" href="#quote">Get My Free Estimate</a></div>'
            f'</div></section><section class="section"><div class="container">'
            f'<div class="card-grid">{"".join(cards)}</div>{more}'
            f'</div></section>' + content_img(1, lazy=True) + cta_band() + form("blog", depth=1) + "</main>" + footer(1))

def short_answer_html(text):
    """Answer-first callout. A label paragraph, not a heading, so the post keeps one H1 and the next heading stays an H2."""
    safe = html.escape(text, quote=False)
    return (
        '<aside class="short-answer" aria-label="Short answer">'
        '<p class="short-answer-label">Short answer</p>'
        f"<p>{safe}</p></aside>"
    )

def blog_post(post):
    slug, depth = post["slug"], 2
    canon = f"{BASE}/blog/{slug}/"
    h1, desc = post["h1"], post["meta_desc"]
    faqs = extract_faqs(post["body"])
    modified = post.get("updated", post["date"])
    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1,
        "description": desc,
        "datePublished": post["date"],
        "dateModified": modified,
        "image": f"{BASE}/images/og-image.jpg",
        "mainEntityOfPage": {"@type": "WebPage", "@id": canon},
        "author": {"@id": BIZ_ID},
        "publisher": _biz_node(),
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }
    extra_meta = (
        f'<meta property="article:published_time" content="{post["date"]}" />\n'
        f'<meta property="article:modified_time" content="{modified}" />\n'
    )
    nav, bc_ld = crumbs(depth, [("Blog", "blog/"), (h1, None)], canon)
    blocks = _ld(article) + (_ld(faq_ld) if faqs else "") + bc_ld
    body = md_to_html(with_sources(post["body"]), depth, insert_ctas=True)
    answer = short_answer_html(post["short_answer"])
    return (head(post["meta_title"], desc, canon, depth, blocks,
                 og_type="article", extra_meta=extra_meta) + header(depth) + nav +
            f'<main><section class="hero hero-inner"><div class="container hero-content">'
            f'<p class="hero-eyebrow">Fence guide</p><h1>{html.escape(h1, quote=False)}</h1>'
            f'<div class="hero-cta"><a class="btn btn-primary btn-lg" href="#quote">Get My Free Estimate</a></div>'
            f'</div></section><section class="section"><div class="container prose blog-post">{answer}{body}'
            f'</div></section>' + content_img(depth, lazy=True) + form(f"blog/{slug}", depth=depth) + "</main>" + footer(depth))

# ================================== BUILD ==================================
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(OUT, exist_ok=True)

write("index.html", home())
for s, n, h in SERVICES + [REPAIR_PAGE]: write(f"services/{s}.html", service_page(s, n, h))
for s, n, z in AREAS:    write(f"areas/{s}.html", area_page(s, n, z))
write("faq.html", faq_page())
write("privacy.html", privacy_page())
write("terms.html", terms_page())
write("blog/index.html", blog_index())
for _post in POSTS:
    write(f"blog/{_post['slug']}/index.html", blog_post(_post))
write("styles.css", CSS)
write("main.js", JS)
write("favicon.svg", FAVICON)
write("CNAME", DOMAIN + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
# Key file only. No trailing text. Mirrored to the repo root, which is what
# GitHub Pages serves. Jekyll publishes this .txt without a .nojekyll file.
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
write("README.md", README)
os.makedirs(os.path.join(OUT, "images"), exist_ok=True)
write("images/README.md", """# Images

`og-image.jpg` (1200×630) is the image every page uses for `og:image` (cedar privacy fence with gate).

`fence-hero-1920.webp` and `fence-hero-1200.webp` are the homepage hero background (srcset, preloaded).

The `-560` files (560×294, .jpg and .webp) are the on-page photos, shown at most 280px wide. `build.py`
maps pages to them in `PHOTOS` and `SERVICE_PHOTO`. Width and height attributes match those pixels.
""")

# Article datePublished stays on each post; sitemap lastmod follows the built HTML (see below).
urls = [("", "1.0"), ("faq.html", "0.6"), ("privacy.html", "0.3"), ("terms.html", "0.3")]
urls += [(f"services/{s}.html", "0.9") for s, _, _ in SERVICES + [REPAIR_PAGE]]
urls += [(f"areas/{s}.html", "0.9" if s == "fuquay-varina" else "0.7") for s, _, _ in AREAS]
urls += [("blog/", "0.7")]
urls += [(f"blog/{p['slug']}/", "0.6") for p in POSTS]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
# Sitemap lastmod = the day each page's built HTML last changed.
# _lastmod.json (repo root) stores a hash and a date per URL. The leading underscore keeps
# Jekyll from publishing it. A page whose HTML changed since the last build gets today's
# date (America/New_York). A URL with no entry yet gets the date of the last git commit
# that touched its HTML, or today if the new build differs from that committed file.
import hashlib, subprocess, datetime
try:
    from zoneinfo import ZoneInfo
    _today = datetime.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
except Exception:
    _today = datetime.date.today().isoformat()
_repo = os.path.dirname(os.path.abspath(__file__))
_manifest_path = os.path.join(_repo, "_lastmod.json")
try:
    with open(_manifest_path, encoding="utf-8") as _f:
        _manifest = json.load(_f)
except (OSError, ValueError):
    _manifest = {}

def _page_file(u):
    if u == "" or u.endswith("/"):
        return u + "index.html"
    return u

def _git(*args):
    try:
        return subprocess.run(["git", "-C", _repo, *args], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None

def _lastmod_for(u):
    rel = _page_file(u)
    with open(os.path.join(OUT, rel), "rb") as _f:
        built = _f.read()
    digest = hashlib.sha256(built).hexdigest()
    entry = _manifest.get(u)
    if entry and entry.get("sha256") == digest:
        return entry["date"]
    if entry:
        date = _today
    else:
        committed = _git("show", f"HEAD:{rel}")
        stamp = (_git("log", "-1", "--format=%cs", "--", rel) or b"").decode().strip()
        date = stamp if (committed == built and stamp) else _today
    _manifest[u] = {"sha256": digest, "date": date}
    return date

for u, p in urls:
    lastmod = _lastmod_for(u)
    sm += f'  <url><loc>{BASE}/{u}</loc><lastmod>{lastmod}</lastmod><priority>{p}</priority></url>\n'
write("sitemap.xml", sm + "</urlset>\n")
with open(_manifest_path, "w", encoding="utf-8") as _f:
    json.dump({u: _manifest[u] for u, _ in urls}, _f, indent=1, sort_keys=True)
    _f.write("\n")

# GitHub Pages serves the repo root. OUT stays site/ so a build can never rmtree
# the repo (and .git). Mirror the generated files up, without deleting files the
# generator does not own — images/og-image.jpg in particular.
_root = os.path.dirname(os.path.abspath(__file__))
if os.path.abspath(OUT) != os.path.abspath(_root):
    for dirpath, _, files in os.walk(OUT):
        rel = os.path.relpath(dirpath, OUT)
        dest_dir = _root if rel == "." else os.path.join(_root, rel)
        os.makedirs(dest_dir, exist_ok=True)
        for fn in files:
            shutil.copy2(os.path.join(dirpath, fn), os.path.join(dest_dir, fn))

print("built", len([f for _, _, fs in os.walk(OUT) for f in fs]), "files ->", OUT)
