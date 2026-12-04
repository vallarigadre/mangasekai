# Mangasekai

Shop-first anime and manga blog: manga buying guides, anime gifts, room, kitchen, wear and collector picks.

- Posts: `content/posts/*.md` (front matter: title, description, category, date)
- Product boxes: `[[product]] ... [[/product]]` blocks with name, why, price, link
  - `link:` can be a full SiteStripe URL or search words (turned into an Amazon search link)
- Settings (Amazon tag, contact email): top of `build.py`
- Build: `python3 build.py` -> `dist/`

Cloudflare Pages: build command `pip install markdown && python3 build.py`, output directory `dist`.
