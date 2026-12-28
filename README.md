# Mangasekai

Shop-first anime and manga blog: manga buying guides, anime gifts, room, kitchen, wear and collector picks.

- Posts: `content/posts/*.md` (front matter: title, description, category, date)
- Product boxes: `[[product]] ... [[/product]]` blocks with name, why, price, link
  - `link:` can be a full SiteStripe URL or search words (turned into an Amazon search link)
  - `asin:` the 10-character Amazon product ID. The box then shows Amazon's own photo (loaded through `functions/api/covers.js`, which asks The Bookish Girl's image service). Not needed when `link:` is a full amazon.com/dp/ link. SiteStripe short links don't contain the ID, so they need it. Leave it out for generic products with no single match.
- Settings (Amazon tag, contact email): top of `build.py`
- Build: `python3 build.py` -> `dist/`

Cloudflare Pages: build command `pip install markdown && python3 build.py`, output directory `dist`.
