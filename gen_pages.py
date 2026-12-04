#!/usr/bin/env python3
"""Rocky's Classic Barbershop — page generator (v2 multi-page spec).
Writes public/*.html + sitemap.xml. Source of facts: kanban card t_0f511cdc verified-facts
body (boropulse 2026-12-03 press, GBP place card, rockyshaircare.com sister store).
No invented facts: no prices anywhere, hours only 10-7 / closed Sun, owners only as press names them.
"""
import json, os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
os.makedirs(PUB, exist_ok=True)

BUILT = "2026-12-03"
SLUG = "rockys-classic-barbershop-murfreesboro"
ORIGIN = f"https://{SLUG}-demo.up.railway.app"
NAME = "Rocky's Classic Barbershop"
TEL = "+161****8473"
PHONE = "(615) 900-8473"
ADDR_SHORT = "2962 S. Rutherford Blvd, Suite E"
ADDR_LINES = "2962 S. Rutherford Blvd, Suite E<br>Murfreesboro, TN 37130"
ADDR_ONE = "2962 S. Rutherford Blvd, Suite E, Murfreesboro, TN 37130"
Q = quote("2962 S. Rutherford Blvd Suite E, Murfreesboro, TN 37130")
MAP_EMBED = f"https://www.google.com/maps?q={Q}&output=embed"
MAP_SEARCH = f"https://www.google.com/maps/search/?api=1&query={Q}"
GEO = (35.8334277, -86.3509024)  # OSM parcel geocode for the address (nominatim, 2026-12-03)
LAT, LNG = f"{GEO[0]:.7f}", f"{GEO[1]:.7f}"

BIZ = {
    "@context": "https://schema.org",
    "@type": "HairSalon",
    "@id": "#business",
    "name": NAME,
    "url": ORIGIN + "/",
    "image": ORIGIN + "/og.png",
    "description": "Old-school barbershop in Murfreesboro, Tennessee: hot towels, straight razor shaves, and all around great haircuts. Walk-ins and appointments, open 10 a.m.–7 p.m. every day but Sunday.",
    "telephone": TEL,
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "2962 S. Rutherford Blvd, Suite E",
        "addressLocality": "Murfreesboro",
        "addressRegion": "TN",
        "postalCode": "37130",
        "addressCountry": "US",
    },
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
    "hasMap": MAP_SEARCH,
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": d, "opens": "10:00", "closes": "19:00"}
        for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
    ],
}
WEBSITE = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": NAME,
    "url": ORIGIN + "/",
    "inLanguage": "en-US",
}

def ld(*blocks):
    return "\n".join(
        '<script type="application/ld+json">\n' + json.dumps(b, ensure_ascii=False, indent=1) + "\n</script>"
        for b in blocks
    )

def crumb(items):
    return ("Home › " if items != [("Home", "")] else "") + " › ".join(
        f'<a href="{p}">{t}</a>' if p and p != "#" else t for t, p in items
    )

def breadcrumb(path_items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, "item": ORIGIN + (p or "/")}
            for i, (t, p) in enumerate(path_items)
        ],
    }

def faq(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }

def service(name, stype, area="Murfreesboro"):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "serviceType": stype,
        "areaServed": {"@type": "City", "name": area},
        "provider": {"@id": "#business"},
    }

POLE = ('<svg viewBox="0 0 64 64" aria-hidden="true"><defs><clipPath id="pc"><rect x="25" y="12" width="14" height="40" rx="7"/></clipPath></defs>'
        '<rect x="25" y="12" width="14" height="40" rx="7" fill="#F5F0E6"/>'
        '<g clip-path="url(#pc)"><path d="M22 22 42 12v8L22 30Z" fill="#B7273B"/><path d="M22 38 42 28v8L22 46Z" fill="#2C4E7E"/><path d="M22 54 42 44v8L22 62Z" fill="#B7273B"/></g>'
        '<rect x="23" y="7" width="18" height="5" rx="2.5" fill="#F5F0E6"/><rect x="23" y="52" width="18" height="5" rx="2.5" fill="#F5F0E6"/></svg>')

def head(title, desc, path, og_title, og_desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{ORIGIN}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:image" content="{ORIGIN}/og.png">
<meta property="og:site_name" content="{NAME}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="{ORIGIN}/og.png">
<link rel="icon" href="/favicon.svg">
<link rel="stylesheet" href="/style.css">
{ld(BIZ, WEBSITE)}
</head>
<body>
<!-- BUILT-{BUILT} -->
<a class="skip" href="#main">Skip to content</a>"""

def header(active):
    links = [
        ("Services", "/services", "services"),
        ("Haircuts", "/haircuts-murfreesboro", "haircuts"),
        ("Shaves", "/hot-towel-shaves-murfreesboro", "shaves"),
        ("Visit", "/visit", "visit"),
        ("Contact", "/contact", "contact"),
    ]
    nav = "\n".join(
        '<a href="{}"{}>{}</a>'.format(p, ' aria-current="page"' if k == active else "", t) for t, p, k in links
    )
    return f"""<header class="site">
  <div class="wrap">
    <div class="navrow">
      <a class="brand" href="/">
        {POLE}
        <span><span class="wordmark">Rocky's Classic Barbershop</span><small>2962 S. Rutherford Blvd · Murfreesboro, Tennessee</small></span>
      </a>
      <nav class="site-nav" aria-label="Main">{nav}
        <a class="btn chip" href="tel:{TEL}">Call {PHONE}</a>
      </nav>
    </div>
  </div>
</header>"""

FOOTER = f"""<footer class="site">
  <div class="wrap">
    <div class="footgrid">
      <div class="footbrand">
        {POLE}
        <div class="fbname">Rocky's Classic Barbershop</div>
        <p class="fbline">Old-school barbering — Murfreesboro, Tennessee.</p>
      </div>
      <div>
        <p class="addr"><a class="dlink" href="{MAP_SEARCH}">{ADDR_LINES}</a></p>
        <p class="hours-line">Monday–Saturday 10 a.m.–7 p.m.<br>Closed Sunday</p>
        <p class="phoneline"><a href="tel:{TEL}">{PHONE}</a></p>
      </div>
      <nav class="footcol" aria-label="Footer">
        <a href="/services">Services</a>
        <a href="/haircuts-murfreesboro">Haircuts</a>
        <a href="/hot-towel-shaves-murfreesboro">Hot towel shaves</a>
        <a href="/visit">Hours &amp; directions</a>
        <a href="/contact">Contact</a>
      </nav>
    </div>
    <div class="footline">
      <p><a href="/privacy">Privacy</a> · Rocky's Classic Barbershop · 2962 S. Rutherford Blvd Ste. E, Murfreesboro, TN 37130</p>
      <p class="fine">© 2026 Rocky's Classic Barbershop</p>
    </div>
  </div>
</footer>
<img class="pixel" src="/open" alt="">
</body>
</html>"""

def faq_html(items):
    return "\n".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in items)

def hourrows():
    rows = [
        ("Monday", "10 a.m. – 7 p.m."), ("Tuesday", "10 a.m. – 7 p.m."), ("Wednesday", "10 a.m. – 7 p.m."),
        ("Thursday", "10 a.m. – 7 p.m."), ("Friday", "10 a.m. – 7 p.m."), ("Saturday", "10 a.m. – 7 p.m."),
        ("Sunday", "Closed"),
    ]
    return '<div class="hourrows">\n' + "\n".join(
        f'  <div class="hourrow"><strong>{d}</strong><span>{h}</span></div>' for d, h in rows
    ) + "\n</div>"

def mapblock():
    return (f'<div class="mapwrap"><iframe src="{MAP_EMBED}" title="Map — {NAME}, '
            f'2962 S. Rutherford Blvd Suite E, Murfreesboro, TN" loading="eager"></iframe></div>')

PAGES = {}

# ---------------------------------------------------------------- home
index_body = f"""{header("home")}
<main id="main">

<section class="hero">
  <div class="wrap">
    <div class="herogrid">
      <div class="heroline">
        <div class="pole-v" aria-hidden="true"></div>
        <div class="herotext">
          <div class="kicker">Murfreesboro, Tennessee · walk-ins welcome</div>
          <h1>Old-school barbering in Murfreesboro.</h1>
          <p class="lede">Rocky's Classic Barbershop is a new chair at 2962 South Rutherford Boulevard, built for the old-school experience: hot towels, straight razor shaves, and all around great haircuts. Walk-ins welcome, appointments open — everyone is welcome.</p>
          <div class="ctarow">
            <a class="btn red" href="tel:{TEL}">Call {PHONE}</a>
            <a class="btn ghost" href="/visit">Hours &amp; directions</a>
          </div>
        </div>
      </div>
      <aside class="shopcard">
        <div class="shopstamp" aria-hidden="true"></div>
        <div class="shopcardhead">Hours &amp; address</div>
        <div class="shoprow"><strong>Monday – Saturday</strong><span>10 a.m. – 7 p.m.</span></div>
        <div class="shoprow"><strong>Sunday</strong><span>Closed</span></div>
        <hr class="shoprule">
        <p class="shopaddr"><a href="{MAP_SEARCH}">{ADDR_SHORT}<br>Murfreesboro, TN 37130</a></p>
        <p class="shopphone"><a href="tel:{TEL}">{PHONE}</a></p>
        <p class="shopnote">Just steps from Nacho's Mexican Restaurant</p>
      </aside>
    </div>
    <div class="strip">
      <span>Open daily 10 a.m.–7 p.m. · closed Sunday</span>
      <span>Hot towel straight razor shaves</span>
      <span>Walk-ins &amp; appointments</span>
    </div>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">Services</div>
      <h2>What the chair does.</h2>
      <p class="sub">Two services, done with old-school care — and a shop built so a haircut feels like a visit, not an errand.</p>
    </div>
    <div class="svcgrid">
      <article class="svc">
        <h3><a href="/haircuts-murfreesboro">Classic haircuts</a></h3>
        <p>Great haircuts for men, the old-school way — all around great service is the shop's founding promise.</p>
        <a class="svclink" href="/haircuts-murfreesboro">Haircut details</a>
      </article>
      <article class="svc">
        <h3><a href="/hot-towel-shaves-murfreesboro">Hot towel shaves</a></h3>
        <p>Straight razor shaves with hot towels — the ritual this shop was built to bring back.</p>
        <a class="svclink" href="/hot-towel-shaves-murfreesboro">Shave details</a>
      </article>
      <article class="svc">
        <h3><a href="/visit">Walk-ins &amp; appointments</a></h3>
        <p>Come by or call {PHONE} — the shop takes both, every day but Sunday.</p>
        <a class="svclink" href="/visit">Hours &amp; directions</a>
      </article>
    </div>
  </div>
</section>

<!--GPHOTOS-->
<!--GPHOTOS-->

<section class="band dark quoteband">
  <div class="wrap">
    <div class="kicker">Why the shop exists</div>
    <blockquote><span class="qmark">“</span>We believe the world needs more barbershops, a place where men can come together and talk about life, God, music, and everything in between … old-school experience, hot towels, straight razor shaves, and all around great service and great haircuts.</blockquote>
    <p class="qwho">David Manning, owner</p>
    <p class="qsrc">Founding words from the shop's opening announcement — The Murfreesboro Pulse, December 2026</p>
  </div>
</section>

<section class="band paper">
  <div class="wrap">
    <div class="peoplewrap">
      <div>
        <div class="kicker">The people</div>
        <h2>Behind the chair.</h2>
      </div>
      <div>
        <p>The shop is owned and operated by <strong>David Manning</strong> with his son <strong>Israel</strong> — a recent barber-college graduate — and <strong>John Creekmur</strong>.</p>
        <div class="rule-stripe" aria-hidden="true"></div>
        <p class="sub">Three names, one promise from the opening announcement: to help every man who sits down look and feel his best.</p>
      </div>
    </div>
  </div>
</section>

<section class="band darker">
  <div class="wrap">
    <div class="prodwrap">
      <div>
        <div class="kicker">Grooming shelf</div>
        <h2>Rocky's Classic, in a jar.</h2>
        <p class="sub">Look for Rocky's Classic pomade and beard oil over at Rocky's Haircare — the grooming shelf that shares this shop's phone line.</p>
        <div class="prodlist"><span>Rocky's Classic Pomade</span><span>Rocky's Classic Beard Oil</span></div>
      </div>
      <div class="ctarow"><a class="btn ghost" href="https://www.rockyshaircare.com/" rel="noopener">Visit Rocky's Haircare</a></div>
    </div>
  </div>
</section>

<section class="band dark">
  <div class="wrap">
    <div class="mapgrid">
      <div>
        <div class="kicker">Find the shop</div>
        <p class="findaddr">2962 S. Rutherford Blvd,<br>Suite E, Murfreesboro</p>
        <p class="findland">Just steps from Nacho's Mexican Restaurant. Open every day but Sunday, 10 a.m.–7 p.m.</p>
        <div class="ctarow" style="margin-top:22px">
          <a class="btn fill" href="{MAP_SEARCH}">Get directions</a>
          <a class="btn ghost" href="tel:{TEL}">Call {PHONE}</a>
        </div>
      </div>
      {mapblock()}
    </div>
  </div>
</section>

</main>
{FOOTER}"""

PAGES["index.html"] = head(
    "Rocky's Classic Barbershop — Murfreesboro, TN",
    "Rocky's Classic Barbershop is a new old-school barbershop at 2962 S. Rutherford Blvd, Suite E in Murfreesboro, Tennessee — hot towels, straight razor shaves, and great haircuts. Open daily 10 a.m.–7 p.m., closed Sunday.",
    "/",
    "Rocky's Classic Barbershop — Murfreesboro, Tennessee",
    "Old-school barbering on South Rutherford Boulevard: hot towels, straight razor shaves, and all around great haircuts. Open 10 a.m.–7 p.m. daily, closed Sundays. Walk-ins welcome.",
) + index_body

# ---------------------------------------------------------------- services hub
services_body = f"""{header("services")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Services", "")])}</div>
    <h1>What the chair does.</h1>
    <p class="lede">Two services, done with old-school care: great haircuts for men, and hot towel straight-razor shaves. Everything runs 10 a.m.–7 p.m. every day but Sunday — walk in, or call {PHONE} ahead.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="srules">
      <div class="srule">
        <div class="srname"><a href="/haircuts-murfreesboro">Men's haircuts</a></div>
        <div class="srnote">Great haircuts done the old-school way — the service the shop was founded on.</div>
        <a class="srlink" href="/haircuts-murfreesboro">Haircut details →</a>
      </div>
      <div class="srule">
        <div class="srname"><a href="/hot-towel-shaves-murfreesboro">Hot towel shaves</a></div>
        <div class="srnote">Straight razor shaves with hot towels — the classic ritual, brought back to Murfreesboro.</div>
        <a class="srlink" href="/hot-towel-shaves-murfreesboro">Shave details →</a>
      </div>
    </div>
  </div>
</section>

<section class="band paper">
  <div class="wrap">
    <div class="mapgrid">
      <div>
        <div class="kicker">No appointment needed</div>
        <h2>Walk in or call ahead.</h2>
        <p class="sub">The shop takes walk-ins every day, and holds appointments whenever you call {PHONE} first. Pricing for cuts and shaves? Call the shop for current rates.</p>
        <div class="ctarow" style="margin-top:22px">
          <a class="btn red" href="tel:{TEL}">Call {PHONE}</a>
          <a class="btn ghost" href="/visit">Hours &amp; directions</a>
        </div>
      </div>
      <div>
        {hourrows()}
      </div>
    </div>
  </div>
</section>

</main>
{ld(
    breadcrumb([("Home", "/"), ("Services", "/services")]),
    service("Men's haircuts", "Haircut"),
    service("Hot towel straight-razor shave", "Shave"),
)}
{FOOTER}"""

PAGES["services.html"] = head(
    "Barber Services — Rocky's Classic Barbershop, Murfreesboro TN",
    "Haircuts and hot towel straight-razor shaves at Rocky's Classic Barbershop, Murfreesboro TN — walk-ins and appointments, open 10 a.m.–7 p.m. daily, closed Sundays.",
    "/services",
    "Barber Services — Rocky's Classic Barbershop, Murfreesboro TN",
    "Haircuts and hot towel straight-razor shaves, done the old-school way. Walk-ins welcome; appointments by phone. Murfreesboro, Tennessee.",
) + services_body

# ---------------------------------------------------------------- haircuts detail
haircuts_body = f"""{header("haircuts")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Services", "/services"), ("Haircuts", "")])}</div>
    <h1>Great haircuts, the old-school way.</h1>
    <p class="lede">Rocky's Classic cuts hair for men. All around great service and great haircuts is not a slogan here — it is the founding promise, from the shop's opening announcement.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">The visit</div>
      <h2>How a haircut goes.</h2>
    </div>
    <div class="srules" style="max-width:760px">
      <div class="srule"><div class="srname">1. Sit down</div><div class="srnote">Call ahead or simply walk in — both work, every day but Sunday.</div></div>
      <div class="srule"><div class="srname">2. Talk</div><div class="srnote">The shop was founded on the idea that a barbershop is a place where men can come together and talk about life, God, music, and everything in between.</div></div>
      <div class="srule"><div class="srname">3. Walk out right</div><div class="srnote">Look and feel your best — that is the stated job, and the reason the chair exists.</div></div>
    </div>
    <p class="sub" style="margin-top:26px">Cut pricing? Call the shop for current rates: <a class="dlink" href="tel:{TEL}">{PHONE}</a>.</p>
  </div>
</section>

<section class="band dark">
  <div class="wrap">
    <div class="ctaband">
      <div class="kicker">Also at the chair</div>
      <h2>Hot towel straight-razor shaves.</h2>
      <p class="sub">The second half of what this shop was built for — see the shave page, or call {PHONE} to hold a chair.</p>
      <div class="ctarow" style="margin-top:22px">
        <a class="btn fill" href="/hot-towel-shaves-murfreesboro">Shave details</a>
        <a class="btn ghost" href="tel:{TEL}">Call {PHONE}</a>
      </div>
    </div>
  </div>
</section>

</main>
{ld(
    breadcrumb([("Home", "/"), ("Services", "/services"), ("Haircuts", "/haircuts-murfreesboro")]),
    service("Men's haircuts", "Haircut"),
)}
{FOOTER}"""

PAGES["haircuts-murfreesboro.html"] = head(
    "Haircuts — Rocky's Classic Barbershop, Murfreesboro TN",
    "Classic men's haircuts at Rocky's Classic Barbershop on South Rutherford Boulevard, Murfreesboro TN. Walk-ins and appointments, 10 a.m.–7 p.m. daily, closed Sunday.",
    "/haircuts-murfreesboro",
    "Haircuts — Rocky's Classic Barbershop, Murfreesboro TN",
    "Great haircuts for men, done the old-school way — walk-ins welcome, appointments by phone. Murfreesboro, Tennessee.",
) + haircuts_body

# ---------------------------------------------------------------- shaves detail
shaves_body = f"""{header("shaves")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Services", "/services"), ("Hot towel shaves", "")])}</div>
    <h1>Hot towels. Straight razor. The classic shave.</h1>
    <p class="lede">This is the shave the shop was opened to bring back to Murfreesboro — the old-school experience, start to finish.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">The ritual</div>
      <h2>An old-school experience.</h2>
    </div>
    <p style="max-width:760px">The opening announcement puts it plainly: an old-school experience — hot towels, straight razor shaves, and all around great service. The shave is slow on purpose: hot towels first, the straight razor after, and no reason to be anywhere else.</p>
    <div class="rule-stripe" aria-hidden="true"></div>
    <p class="sub" style="max-width:760px">Shave pricing? Call the shop for current rates: <a class="dlink" href="tel:{TEL}">{PHONE}</a>.</p>
  </div>
</section>

<section class="band dark">
  <div class="wrap">
    <div class="ctaband">
      <div class="kicker">Also at the chair</div>
      <h2>Great haircuts for men.</h2>
      <p class="sub">The other half of the shop — walk in any day but Sunday, or call {PHONE} to hold a chair.</p>
      <div class="ctarow" style="margin-top:22px">
        <a class="btn fill" href="/haircuts-murfreesboro">Haircut details</a>
        <a class="btn ghost" href="tel:{TEL}">Call {PHONE}</a>
      </div>
    </div>
  </div>
</section>

</main>
{ld(
    breadcrumb([("Home", "/"), ("Services", "/services"), ("Hot towel shaves", "/hot-towel-shaves-murfreesboro")]),
    service("Hot towel straight-razor shave", "Shave"),
)}
{FOOTER}"""

PAGES["hot-towel-shaves-murfreesboro.html"] = head(
    "Hot Towel Straight Razor Shaves — Rocky's Classic Barbershop, Murfreesboro TN",
    "Old-school hot towel straight-razor shaves at Rocky's Classic Barbershop — 2962 S. Rutherford Blvd Suite E, Murfreesboro TN 37130. Open daily 10 a.m.–7 p.m., closed Sunday.",
    "/hot-towel-shaves-murfreesboro",
    "Hot Towel Straight Razor Shaves — Rocky's Classic Barbershop, Murfreesboro TN",
    "Hot towels, straight razor, the classic shave — brought back to Murfreesboro, Tennessee.",
) + shaves_body

# ---------------------------------------------------------------- visit
VISIT_FAQ = [
    ("Do I need an appointment?", "No. The shop takes walk-ins and appointments both — call " + PHONE + " to hold a chair time, or just come by."),
    ("When are you open?", "Every day but Sunday, 10 a.m. to 7 p.m."),
    ("Where exactly is the shop?", "2962 S. Rutherford Blvd, Suite E — just steps from Nacho's Mexican Restaurant in Murfreesboro."),
    ("Do you do straight razor shaves?", "Yes — hot towel straight-razor shaves are one of the two services the shop was built around."),
]
visit_body = f"""{header("visit")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Hours & directions", "")])}</div>
    <h1>Hours &amp; directions.</h1>
    <p class="lede">Open every day but Sunday — call {PHONE} or simply walk in. Just steps from Nacho's Mexican Restaurant on South Rutherford Boulevard.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="mapgrid">
      <div>
        {hourrows()}
      </div>
      <div class="contactinfo">
        <h2>Where the shop sits</h2>
        <p class="addr"><a class="dlink" href="{MAP_SEARCH}">{ADDR_LINES}</a></p>
        <p>Just steps from Nacho's Mexican Restaurant.</p>
        <p class="info-tel"><a href="tel:{TEL}">{PHONE}</a></p>
        <div class="ctarow" style="margin-top:20px">
          <a class="btn red" href="{MAP_SEARCH}">Get directions</a>
          <a class="btn ghost" href="/contact">Send a note</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="band paper">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">Good to know</div>
      <h2>Questions worth answering first.</h2>
    </div>
    <div class="faq">
      {faq_html(VISIT_FAQ)}
    </div>
  </div>
</section>

<section class="band dark">
  <div class="wrap">
    <div class="mapgrid">
      <div>
        <div class="kicker">The map</div>
        <p class="findaddr">{ADDR_SHORT},<br>Murfreesboro, TN 37130</p>
        <p class="findland">Open Monday–Saturday 10 a.m.–7 p.m., closed Sunday.</p>
        <div class="ctarow" style="margin-top:22px"><a class="btn fill" href="tel:{TEL}">Call {PHONE}</a></div>
      </div>
      {mapblock()}
    </div>
  </div>
</section>

</main>
{ld(breadcrumb([("Home", "/"), ("Hours & directions", "/visit")]), faq(VISIT_FAQ))}
{FOOTER}"""

PAGES["visit.html"] = head(
    "Hours & Directions — Rocky's Classic Barbershop, Murfreesboro TN",
    "Hours, directions, and answers for Rocky's Classic Barbershop — 2962 S. Rutherford Blvd Suite E, Murfreesboro TN 37130. Open 10 a.m.–7 p.m. daily, closed Sunday. Walk-ins and appointments.",
    "/visit",
    "Hours & Directions — Rocky's Classic Barbershop, Murfreesboro TN",
    "Open every day but Sunday, 10 a.m.–7 p.m. Just steps from Nacho's Mexican Restaurant on South Rutherford Boulevard, Murfreesboro, Tennessee.",
) + visit_body

# ---------------------------------------------------------------- contact
CONTACT_FAQ = [
    ("What's the fastest way to reach the shop?", "Call " + PHONE + ". The shop is open 10 a.m.–7 p.m., every day but Sunday."),
    ("Does this form reach the shop directly?", "Yes — notes go straight to the shop's inbox, and the shop answers between cuts."),
    ("How do I book a chair?", "Call " + PHONE + " — the shop holds appointments and takes walk-ins, every day but Sunday."),
]
contact_body = f"""{header("contact")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Contact", "")])}</div>
    <h1>Talk to the shop.</h1>
    <p class="lede">Call, send a note, or come by — open every day but Sunday, 10 a.m.–7 p.m.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="cformwrap">
      <form class="cform" action="/contact" method="post">
        <div class="frow"><label for="cf-name">Your name</label><input id="cf-name" name="name" autocomplete="name" required></div>
        <div class="frow"><label for="cf-email">Email</label><input id="cf-email" name="email" type="email" autocomplete="email"></div>
        <div class="frow"><label for="cf-msg">Message</label><textarea id="cf-msg" name="message" required></textarea></div>
        <div><button class="btn red" type="submit">Send</button></div>
        <p class="formnote">Notes go straight to the shop's inbox. For anything urgent, call <a href="tel:{TEL}">{PHONE}</a>.</p>
      </form>
      <div class="contactinfo">
        <h2>Or just call or come by</h2>
        <p class="addr"><a class="dlink" href="{MAP_SEARCH}">{ADDR_LINES}</a></p>
        <p>Monday–Saturday 10 a.m.–7 p.m.<br>Closed Sunday</p>
        <p class="info-tel"><a href="tel:{TEL}">{PHONE}</a></p>
        {mapblock()}
      </div>
    </div>
  </div>
</section>

<section class="band paper">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">Answers</div>
      <h2>Before you write.</h2>
    </div>
    <div class="faq">
      {faq_html(CONTACT_FAQ)}
    </div>
  </div>
</section>

</main>
{ld(breadcrumb([("Home", "/"), ("Contact", "/contact")]), faq(CONTACT_FAQ))}
{FOOTER}"""

PAGES["contact.html"] = head(
    "Contact — Rocky's Classic Barbershop, Murfreesboro TN",
    "Contact Rocky's Classic Barbershop: call (615) 900-8473, send a note, or come by 2962 S. Rutherford Blvd Suite E, Murfreesboro TN 37130 — open daily 10 a.m.–7 p.m., closed Sunday.",
    "/contact",
    "Contact — Rocky's Classic Barbershop, Murfreesboro TN",
    "Call (615) 900-8473, send a note, or visit 2962 S. Rutherford Blvd Suite E, Murfreesboro TN 37130.",
) + contact_body

# ---------------------------------------------------------------- privacy
privacy_body = f"""{header("contact")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <div class="crumb">{crumb([("Home", "/"), ("Privacy", "")])}</div>
    <h1>Your information on this site.</h1>
    <p class="lede">Plain answers, no fine print.</p>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <div class="kicker">What the form collects</div>
      <h2>Name, email, message.</h2>
    </div>
    <p style="max-width:760px">The contact form on this site collects your name, your email, and your message. What you send is delivered straight to the inbox that answers for Rocky's Classic Barbershop, and it is kept only as long as it takes to answer you and keep records of the conversation.</p>
    <div class="rule-stripe" aria-hidden="true"></div>
    <p style="max-width:760px">This site loads no advertising scripts and no third-party trackers. Page views are counted on the shop's own web server. The map on the visit and contact pages loads map tiles from Google, which may log the address of the device you are browsing from.</p>
    <div class="rule-stripe" aria-hidden="true"></div>
    <p style="max-width:760px"><strong>Questions about your information?</strong> Call the shop at <a class="dlink" href="tel:{TEL}">{PHONE}</a> and ask.</p>
    <div class="ctarow" style="margin-top:24px">
      <a class="btn red" href="tel:{TEL}">Call {PHONE}</a>
      <a class="btn ghost" href="/">Back to the home page</a>
    </div>
  </div>
</section>

</main>
{ld(breadcrumb([("Home", "/"), ("Privacy", "/privacy")]))}
{FOOTER}"""

PAGES["privacy.html"] = head(
    "Privacy Policy — Rocky's Classic Barbershop, Murfreesboro TN",
    "How the Rocky's Classic Barbershop site handles your information: what the contact form collects, and the fact that the site loads no ad scripts or third-party trackers.",
    "/privacy",
    "Privacy Policy — Rocky's Classic Barbershop, Murfreesboro TN",
    "Plain answers about what this site collects: name, email, and message from the contact form — and no ad scripts or third-party trackers.",
) + privacy_body

# ---------------------------------------------------------------- thanks + 404
thanks_body = f"""{header("contact")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <h1>Note received.</h1>
    <p class="lede">Your note reached Rocky's Classic Barbershop's inbox. The shop answers between cuts.</p>
    <div class="ctarow" style="margin-top:24px">
      <a class="btn red" href="tel:{TEL}">Call {PHONE}</a>
      <a class="btn ghost" href="/">Back to the home page</a>
    </div>
  </div>
</section>
</main>
{FOOTER}"""

PAGES["thanks.html"] = head(
    "Note Received — Rocky's Classic Barbershop, Murfreesboro TN",
    "Your note reached Rocky's Classic Barbershop. Open 10 a.m.–7 p.m., every day but Sunday — call (615) 900-8473.",
    "/thanks",
    "Note Received — Rocky's Classic Barbershop, Murfreesboro TN",
    "Your note reached the shop. For anything urgent, call (615) 900-8473.",
) + thanks_body

notfound_body = f"""{header("contact")}
<main id="main">
<section class="pagehero">
  <div class="wrap">
    <h1>That page checked out early.</h1>
    <p class="lede">The page you asked for isn't here. The chair isn't going anywhere — try the home page or the services list, or call {PHONE}.</p>
    <div class="ctarow" style="margin-top:24px">
      <a class="btn red" href="/">Back to the home page</a>
      <a class="btn ghost" href="/services">Services</a>
      <a class="btn ghost" href="/contact">Contact</a>
    </div>
  </div>
</section>
</main>
{FOOTER}"""

PAGES["404.html"] = head(
    "Page Not Found — Rocky's Classic Barbershop, Murfreesboro TN",
    "Page not found at Rocky's Classic Barbershop — Murfreesboro, Tennessee. Open daily 10 a.m.–7 p.m., closed Sunday. Call (615) 900-8473.",
    "/404",
    "Page Not Found — Rocky's Classic Barbershop, Murfreesboro TN",
    "The page you asked for isn't here — but the shop is open daily 10 a.m.–7 p.m.",
) + notfound_body

# ---------------------------------------------------------------- sitemap
SITEMAP_PAGES = ["/", "/services", "/haircuts-murfreesboro", "/hot-towel-shaves-murfreesboro", "/visit", "/contact", "/privacy"]
sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"<url><loc>{ORIGIN}{p}</loc><lastmod>{BUILT}</lastmod></url>\n" for p in SITEMAP_PAGES)
           + "</urlset>\n")

for fname, content in PAGES.items():
    with open(os.path.join(PUB, fname), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", fname, len(content))
import shutil
if os.path.exists(os.path.join(ROOT, "style.css")) and not os.path.exists(os.path.join(PUB, "style.css")):
    shutil.copy(os.path.join(ROOT, "style.css"), os.path.join(PUB, "style.css"))
with open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap)
print("wrote sitemap.xml")
