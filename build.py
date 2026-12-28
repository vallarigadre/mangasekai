#!/usr/bin/env python3
"""Mangasekai static site builder.

Content lives in content/posts/*.md with a small front-matter block.
Run:  python3 build.py   -> writes the finished site to dist/
"""
import html
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

import markdown

# ---------------- site settings ----------------
SITE = {
    "name": "Mangasekai",
    "tagline": "Manga, merch and gifts for anime fans",
    "url": "https://mangasekai.blog",
    "amazon_tag": "creativedi03c-20",          # put your Amazon.com Associates tag here, e.g. "mangasekai-20"
    "contact_email": "",         # put the blog's email here
    "youtube": "https://www.youtube.com/@mangasekaifan",
    "ga_id": "G-H0C0JFRWM4",     # Google Analytics 4 measurement ID (property "Mangasekai")
}


def ga_tag():
    if not SITE.get("ga_id"):
        return ""
    gid = SITE["ga_id"]
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            f"gtag('js',new Date());gtag('config','{gid}');</script>")

CATEGORIES = [
    ("manga", "Manga to Buy", "Where to start a series and which volumes and box sets to get.", "漫"),
    ("gifts", "Anime Gifts", "Gift guides for every budget and every kind of fan.", "贈"),
    ("room", "Room and Desk", "Posters, lamps, shelves and desk setups with anime style.", "部"),
    ("kitchen", "Anime Kitchen", "Ramen bowls, bento boxes and food straight out of anime.", "食"),
    ("wear", "Wear It", "Hoodies, jewelry, bags and everyday anime style.", "着"),
    ("collect", "Collector Corner", "Figures, display cases and how to show them off.", "集"),
]
CAT = {c[0]: c for c in CATEGORIES}

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
DIST = ROOT / "dist"


def esc(s):
    return html.escape(s, quote=True)


def amazon_link(url_or_query):
    """A full URL is used as is (SiteStripe links). Anything else becomes an Amazon search link."""
    if url_or_query.startswith("http"):
        return url_or_query
    link = "https://www.amazon.com/s?k=" + quote_plus(url_or_query)
    if SITE["amazon_tag"]:
        link += "&tag=" + SITE["amazon_tag"]
    return link


def has_img(url):
    return bool(url) and (STATIC / url.lstrip("/")).exists()


def cover_of(p):
    url = p.get("cover") or f"/images/{p['slug']}.jpg"
    return url if has_img(url) else ""


IMG_LINE = re.compile(r"^!\[([^\]]*)\]\((/images/[^)]+)\)\s*$", re.M)


def drop_missing_images(md):
    return IMG_LINE.sub(lambda m: m.group(0) if has_img(m.group(2)) else "", md)


# ---------------- content parsing ----------------
def parse_post(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta, body = {}, raw
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    meta["slug"] = path.stem
    meta["body_md"] = body
    return meta


ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")


def asin_of(f, link):
    """The Amazon product ID: the `asin:` line, or taken from a full /dp/ link. Empty if there is none."""
    a = f.get("asin", "").upper()
    if not a:
        m = re.search(r"amazon\.com/(?:[^?#]*/)?(?:dp|gp/product)/([A-Z0-9]{10})(?![A-Z0-9])", link)
        a = m.group(1) if m else ""
    return a if ASIN_RE.match(a) else ""


PRODUCT_RE = re.compile(r"^\[\[product\]\]\n(.*?)\n\[\[/product\]\]", re.S | re.M)


def render_product(block, counter):
    f = {}
    for line in block.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            f[k.strip()] = v.strip()
    n = counter[0] = counter[0] + 1
    store = f.get("store", "Amazon")
    link = amazon_link(f.get("link", f.get("name", ""))) if store == "Amazon" else f.get("link", "#")
    price = f'<span class="p-price">{esc(f["price"])}</span>' if f.get("price") else ""
    asin = asin_of(f, link) if store == "Amazon" else ""
    # A search link would open a list, so the photo opens the product it shows.
    photo_link = f"https://www.amazon.com/dp/{asin}?tag={SITE['amazon_tag']}" if "amazon.com/s?" in link else link
    photo = (f'<a class="p-img" data-asin="{asin}" href="{esc(photo_link)}" target="_blank" rel="sponsored nofollow noopener" aria-hidden="true" tabindex="-1"></a>'
             if asin else "")
    return (
        f'<div class="product">'
        f'<div class="p-num">{n:02d}</div>'
        f'{photo}<div class="p-body"><h3>{esc(f.get("name",""))}</h3>'
        f'<p>{esc(f.get("why",""))}</p>'
        f'<div class="p-foot">{price}'
        f'<a class="btn" href="{esc(link)}" target="_blank" rel="sponsored nofollow noopener">Check price on {esc(store)}</a>'
        f"</div></div></div>"
    )


def md_to_html(text):
    counter = [0]
    placeholders = {}

    def sub(m):
        key = f"PRODUCTBLOCK{len(placeholders)}X"
        placeholders[key] = render_product(m.group(1), counter)
        return "\n\n" + key + "\n\n"

    text = PRODUCT_RE.sub(sub, text)
    text = drop_missing_images(text)
    out = markdown.markdown(text, extensions=["extra", "toc", "sane_lists"])
    out = re.sub(r'<p>(<img [^>]+>)</p>', lambda m: '<figure class="photo">' + m.group(1).replace('<img ', '<img loading="lazy" ') + '</figure>', out)
    for k, v in placeholders.items():
        out = out.replace(f"<p>{k}</p>", v).replace(k, v)
    return out


# Fills each product box with Amazon's own photo. A box with no photo keeps its normal look.
AMAZON_IMAGES_JS = """<script>
(function(){
  var boxes=document.querySelectorAll(".p-img[data-asin]"),ids=[];
  if(!boxes.length||!window.fetch)return;
  boxes.forEach(function(e){if(ids.indexOf(e.dataset.asin)<0)ids.push(e.dataset.asin)});
  for(var k=0;k<ids.length;k+=10)fetch("/api/covers?asins="+ids.slice(k,k+10).join(",")).then(function(r){return r.ok?r.json():{}}).then(function(m){
    boxes.forEach(function(e){
      var u=m[e.dataset.asin];if(!u||e.firstChild)return;
      var i=new Image();i.alt="";i.onload=function(){e.appendChild(i);e.closest(".product").classList.add("has-img")};i.src=u;
    });
  }).catch(function(){});
})();
</script>
"""


# ---------------- layout ----------------
def nav():
    links = "".join(f'<a href="/category/{c[0]}/">{esc(c[1])}</a>' for c in CATEGORIES)
    return links


def page(title, body, description="", path="/", og_type="website", image=""):
    full_title = f"{title} | {SITE['name']}" if title != SITE["name"] else f"{SITE['name']}: {SITE['tagline']}"
    desc = description or SITE["tagline"]
    canonical = SITE["url"] + path
    year = date.today().year
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{ga_tag()}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{esc(canonical)}">
{f'<meta property="og:image" content="{esc(SITE["url"] + image)}">' if image else ''}
<meta name="theme-color" content="#14110f">
<meta name="p:domain_verify" content="7823fb114eaf88e8566142376d200f6a"/>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="logo" href="/"><span class="logo-mark">世</span><span class="logo-word">MANGA<b>SEKAI</b></span></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="site-nav">Menu</button>
  </div>
  <nav id="site-nav" class="site-nav"><div class="wrap">{nav()}</div></nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div>
      <a class="logo logo-foot" href="/"><span class="logo-mark">世</span><span class="logo-word">MANGA<b>SEKAI</b></span></a>
      <p class="foot-tag">{esc(SITE['tagline'])}.</p>
    </div>
    <div class="foot-links">
      <a href="/about/">About</a>
      <a href="/contact/">Contact</a>
      <a href="/affiliate-disclosure/">Affiliate Disclosure</a>
      <a href="/privacy-policy/">Privacy Policy</a>
      <a href="{SITE['youtube']}" target="_blank" rel="noopener">YouTube Shorts</a>
    </div>
  </div>
  <div class="wrap foot-note">
    <p>As an Amazon Associate, Mangasekai earns from qualifying purchases. Some links on this site are affiliate links, which means we may earn a small commission at no extra cost to you.</p>
    <p>&copy; {year} Mangasekai. All series names and trademarks belong to their owners.</p>
  </div>
</footer>
<script>
const b=document.querySelector('.menu-btn'),n=document.getElementById('site-nav');
b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
</script>
{AMAZON_IMAGES_JS if 'data-asin="' in body else ''}<script defer src="https://blog.thebookishgirl.in/t.js" data-site="ms" data-endpoint="https://blog.thebookishgirl.in/api/t"></script>
</body>
</html>"""


def post_card(p):
    c = CAT.get(p.get("category", "gifts"))
    return f"""<a class="card" href="/posts/{p['slug']}/">
  {f'<div class="card-art card-photo"><img src="{cover_of(p)}" alt="" loading="lazy"></div>' if cover_of(p) else f'<div class="card-art art-{c[0]}"><span>{c[3]}</span></div>'}
  <div class="card-body">
    <span class="tag">{esc(c[1])}</span>
    <h3>{esc(p['title'])}</h3>
    <p>{esc(p.get('description',''))}</p>
  </div>
</a>"""


def write(rel, content):
    out = DIST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


# ---------------- build ----------------
def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for f in STATIC.iterdir():
        if f.is_dir():
            shutil.copytree(f, DIST / f.name)
        else:
            shutil.copy(f, DIST / f.name)

    posts = [parse_post(p) for p in sorted((CONTENT / "posts").glob("*.md"))]
    posts = [p for p in posts if p.get("draft", "no") != "yes"]
    posts.sort(key=lambda p: p.get("date", ""), reverse=True)

    # posts
    for p in posts:
        c = CAT.get(p.get("category", "gifts"))
        body_html = md_to_html(p["body_md"])
        d = p.get("date", "")
        pretty = date.fromisoformat(d).strftime("%B %d, %Y").replace(" 0", " ") if d else ""
        related = [q for q in posts if q["slug"] != p["slug"]][:3]
        rel_html = ""
        if related:
            rel_html = '<section class="related"><h2 class="sec-title">Keep browsing</h2><div class="cards">' + "".join(post_card(q) for q in related) + "</div></section>"
        body = f"""<article class="post">
  <header class="post-head art-{c[0]}">
    <div class="wrap narrow">
      <a class="tag tag-light" href="/category/{c[0]}/">{esc(c[1])}</a>
      <h1>{esc(p['title'])}</h1>
      <p class="dek">{esc(p.get('description',''))}</p>
      <p class="meta">{pretty}</p>
    </div>
  </header>
  <div class="wrap narrow">
    {f'<figure class="photo cover-photo"><img src="{cover_of(p)}" alt="{esc(p.get("cover_alt", p["title"]))}"></figure>' if cover_of(p) else ''}
    <p class="disclose">This post has affiliate links. If you buy through them, Mangasekai may earn a small commission at no extra cost to you. <a href="/affiliate-disclosure/">Learn more</a>.</p>
    <div class="prose">{body_html}</div>
  </div>
</article>
<div class="wrap">{rel_html}</div>"""
        write(f"posts/{p['slug']}/index.html", page(p["title"], body, p.get("description", ""), f"/posts/{p['slug']}/", "article", cover_of(p)))

    # categories
    for slug, name, blurb, glyph in CATEGORIES:
        cp = [p for p in posts if p.get("category") == slug]
        cards = "".join(post_card(p) for p in cp) or '<p class="empty">New guides are on the way. Check back soon.</p>'
        body = f"""<section class="cat-head art-{slug}"><div class="wrap"><span class="cat-glyph">{glyph}</span><h1>{esc(name)}</h1><p>{esc(blurb)}</p></div></section>
<section class="wrap"><div class="cards">{cards}</div></section>"""
        write(f"category/{slug}/index.html", page(name, body, blurb, f"/category/{slug}/"))

    # home
    cat_tiles = "".join(
        f'<a class="tile art-{s}" href="/category/{s}/"><span class="tile-glyph">{g}</span><span class="tile-name">{esc(n)}</span><span class="tile-blurb">{esc(b)}</span></a>'
        for s, n, b, g in CATEGORIES
    )
    latest = "".join(post_card(p) for p in posts[:6])
    home = f"""<section class="hero">
  <div class="speed"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="kicker">Vol. 01 &middot; The fan's shopping guide</p>
      <h1>Find the <em>good stuff</em> for every anime fan.</h1>
      <p class="hero-sub">Manga worth owning, merch people actually use, and gift ideas for the otaku in your life. Hand-picked, budget-friendly, no filler.</p>
      <div class="hero-btns"><a class="btn btn-big" href="/category/gifts/">Shop gift guides</a><a class="btn btn-big btn-ghost" href="/category/manga/">Start a manga</a></div>
    </div>
    <div class="hero-panel" aria-hidden="true">
      <div class="panel p1"><span>漫画</span></div>
      <div class="panel p2"><span class="burst">NEW!</span></div>
      <div class="panel p3"><span>世界</span></div>
    </div>
  </div>
</section>
<section class="wrap">
  <h2 class="sec-title">Browse by shelf</h2>
  <div class="tiles">{cat_tiles}</div>
</section>
<section class="wrap">
  <h2 class="sec-title">Latest guides</h2>
  <div class="cards">{latest}</div>
</section>
<section class="wrap">
  <div class="shorts-cta">
    <div><p class="kicker">On YouTube</p><h2>Manga in 60 seconds</h2><p>We cover what happens after the anime ends, one Short at a time.</p></div>
    <a class="btn btn-big" href="{SITE['youtube']}" target="_blank" rel="noopener">Watch the Shorts</a>
  </div>
</section>"""
    write("index.html", page(SITE["name"], home, "Hand-picked manga, anime merch and gift guides for anime fans, with budget picks for every kind of fan.", "/"))

    # static pages
    for slug in ["about", "contact", "affiliate-disclosure", "privacy-policy"]:
        meta = parse_post(CONTENT / "pages" / f"{slug}.md")
        body_md = meta["body_md"].replace("{{email}}", SITE["contact_email"] or "the email address listed on our YouTube channel")
        body = f"""<section class="cat-head art-room"><div class="wrap"><h1>{esc(meta['title'])}</h1></div></section>
<div class="wrap narrow"><div class="prose">{md_to_html(body_md)}</div></div>"""
        write(f"{slug}/index.html", page(meta["title"], body, meta.get("description", ""), f"/{slug}/"))

    # 404
    write("404.html", page("Page not found", '<section class="cat-head art-collect"><div class="wrap"><span class="cat-glyph">？</span><h1>This page went off-panel.</h1><p><a class="btn" href="/">Back to the homepage</a></p></div></section>', path="/404"))

    # sitemap + robots
    urls = ["/", "/about/", "/contact/", "/affiliate-disclosure/", "/privacy-policy/"]
    urls += [f"/category/{c[0]}/" for c in CATEGORIES] + [f"/posts/{p['slug']}/" for p in posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITE['url']}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}/sitemap.xml\n")
    print(f"Built {len(posts)} posts into {DIST}")


if __name__ == "__main__":
    build()
