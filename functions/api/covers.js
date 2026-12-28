// Official Amazon product images for the product boxes.
// GET /api/covers?asins=ASIN1,ASIN2  ->  {"ASIN1":"https://m.media-amazon.com/...jpg", ...}
// It asks The Bookish Girl's image service, which gets them from the Amazon Creators API and
// refreshes each image address every 23 hours, as Amazon requires. Images load from Amazon's servers.
const SOURCE = "https://blog.thebookishgirl.in/api/covers";
const ASIN = /^[A-Z0-9]{10}$/;

export async function onRequestGet({ request }) {
  const url = new URL(request.url);
  const asins = [...new Set((url.searchParams.get("asins") || "").split(",").map((s) => s.trim().toUpperCase()).filter((a) => ASIN.test(a)))].slice(0, 40);
  let out = {};
  if (asins.length) {
    try {
      const r = await fetch(`${SOURCE}?asins=${asins.join(",")}`, { cf: { cacheTtl: 3600 } });
      if (r.ok) {
        const j = await r.json();
        for (const a of asins) {
          const u = j && j[a];
          if (typeof u === "string" && /^https:\/\/[a-z0-9.-]*(media-amazon|ssl-images-amazon|images-amazon)\.com\//.test(u)) out[a] = u;
        }
      }
    } catch (e) {}
  }
  return new Response(JSON.stringify(out), {
    headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=3600" },
  });
}
