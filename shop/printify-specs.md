# Mangasekai shop: Printify design specs

Checked 2026-12-04. Read this before designing any shop product.

## Rules for every product

- **Resolution:** 300 DPI at the real print size. Pixel size = print size in inches x 300.
  Typing "300" into a small file's DPI box does nothing; the pixels must really be there.
  Large soft goods (blankets) print fine at 150 DPI.
- **Format:** PNG, sRGB. Transparent background for anything that is not full-bleed
  (stickers, magnets, mug fronts, apparel).
- **Safe area:** keep text and faces inside the dashed safe line in the Printify product
  creator. Backgrounds can run to the edge (bleed).
- **You don't have to fill the print area.** A smaller design is fine as long as it is
  still 300 DPI at the size it prints.
- **Exact pixel sizes depend on the print provider.** When a product's blueprint and provider are
  picked, read the print area shown in the Printify product creator and update the table below.
- **ChatGPT images are about 1024 to 1536 px.** That is fine for stickers and magnets but far too
  small for mugs, puzzles, pillows, blankets, desk mats and posters. So:
  - Text and lettering designs (katakana names, phrases): Claude builds the print file in code
    at the exact pixel size. Personalized orders get a fresh file per name.
  - Illustrated designs: generate in ChatGPT, then upscale 4x to 6x (Upscayl, free) before upload.
    Check the upscaled file at 100% zoom for mushy text or faces.

## Product table

| # | Product | Printify blueprint (to confirm) | Print size | Design canvas (px) | Notes |
|---|---|---|---|---|---|
| 1 | Katakana Name Mug | Ceramic Mug 11oz/15oz | 11oz about 9 x 3.7 in wrap; 15oz about 9.2 x 4.5 in | 2750 x 1340 (covers both) | One-side design sits in one half of the wrap. Built in code per order |
| 2 | Katakana Name Sticker | Kiss-Cut Stickers | 3x3 or 4x4 in | 1200 x 1200 | White border is cut about 20 px (2 in) / 30 px (3 in) from the art |
| 3 | Midnight Ramen Shop puzzle | Puzzle (96-1000 pc), #596 | 1000 pc: 28 x 20 in | 8400 x 6000 | Landscape. Upscale needed. Box lid shows the same art |
| 4 | Binge Mode blanket | Velveteen/fleece blanket (to pick) | 50x60 or 60x80 in | 150 DPI: 7500 x 9000 (50x60) | Confirm size and orientation in creator |
| 5 | Sub or Dub couple mugs | Ceramic Mug 11oz/15oz | as #1 | 2750 x 1340 | Two separate products, sold as a pair |
| 6 | Anime Reaction mood magnets | Die-Cut Magnets | 3x3 or 4x4 in | 1200 x 1200 each | One face per magnet, transparent PNG |
| 7 | Speech Bubble magnets | Die-Cut Magnets | 3x3 or 4x4 in | 1200 x 1200 each | Built in code (lettering) |
| 8 | Unskippable Opening tumbler | 20oz tumbler (to pick) | wrap | 30oz example: 2790 x 2460 | Keep borders away from the seam |
| 9 | Find the Onigiri puzzle | Puzzle #596 | 500 pc: 24 x 18 in | 7200 x 5400 | Detailed scene, upscale needed |
| 10 | Manga Panel name desk mat | Desk mat (to pick) | about 31.5 x 15.5 in (confirm) | about 9450 x 4650 (confirm) | Name built in code per order |
| 11 | Ramen Chef-sama apron | Apron (to pick) | confirm | confirm | Front only |
| 12 | Final Arc pillow | Spun Polyester Square Pillow | 14 to 20 in | 6000 x 6000 (covers 20 in) | Lettering built in code |
| 13 | Chibi Snack sticker sheet | Kiss-Cut Sticker Sheet | confirm | confirm | Keep at least 75 px (0.25 in) between stickers |
| 14 | Konbini Snack socks | Sublimation socks (to pick) | confirm | confirm | Seamless pattern tile |
| 15 | Neon Tokyo poster | Matte vertical poster | 18x24 to 24x36 in | 7200 x 10800 (covers 24x36) | Upscale needed |

## Sources

- Mug wrap sizes: https://printify.com/knowledge-hub/custom-mugs-size-guide/
- Puzzle sizes: https://printify.com/app/products/596/generic-brand/puzzle-96-252-500-1000-piece
- DPI rule: https://printify.com/knowledge-hub/dpi-for-printing/
- Tumbler example: https://printify.com/knowledge-hub/print-areas-for-pod-products/
- Sticker spacing: https://help.printify.com/hc/en-us/articles/4483637274257
- Print area does not have to be filled: https://help.printify.com/hc/en-us/articles/4483601892497
