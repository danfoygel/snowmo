# Sled School

A visual, interactive guide for first-time snowmobile buyers. It covers machine types, riding conditions, rider weight and flotation, engines and CVT clutches, horsepower and altitude, brands (2027 model year), reliability, maintenance, prices, buying new vs. used, a used-sled inspection checklist, a cost-of-ownership calculator, 2-place trailer types (pros, cons, prices and brands), and a sled finder quiz.

**Live site:** https://danfoygel.github.io/snowmo/

It's a single static `index.html` with no build step. To run it locally:

```bash
python3 -m http.server 8765
```

Prices and specs are typical ranges and published 2027 starting prices as of December 2026. Confirm them with manufacturers and dealers.

## History

**Live:** https://danfoygel.github.io/snowmo/history/

`history/index.html` is an illustrated history of the snowmobile, the third tab beside the buyer's guide and the model catalog. It runs era by era from the 1901 steam log hauler, Model T conversions and motor toboggans through Bombardier's snow buses, the first one-person sleds of 1956–59, the early-1970s boom and the shakeout that followed, the suspension and horsepower race, cleaner engines and rider-forward chassis, to today's turbo, snow-bike and electric machines. Every machine is drawn as an inline SVG side view (simplified, not any one brand's exact design). It has a clickable overview timeline, a line-up of twelve machines, a chart of annual sales, a chart of which brands survived, part-by-part then-and-now diagrams, a 1959-vs-2027 comparison, and short profiles of the key people. It's self-contained and opens directly from disk.

## Inspection sheet

**Live:** https://danfoygel.github.io/snowmo/inspection/

`inspection/index.html` is a printable checklist for looking at a used sled when there's no snow to test ride on. A labeled side-view drawing links to each check. Every check says what the part is, where to find it, how to check it, what good and bad look like, and roughly what a fix costs, with good-vs-worn drawings for Hyfax and carbides. Each check has a tick box for two sleds (OK, then problem), and a numbers panel compares compression readings between cylinders. Ticks, names and notes are stored in the browser. It ends with what can't be tested without snow, walk-away signs, and closing the deal, including California registration. It's self-contained and opens directly from disk.

## Model catalog

**Live:** https://danfoygel.github.io/snowmo/models/

`models/index.html` is a sortable, filterable table of every 2027 model-year configuration from Ski-Doo, Lynx, Polaris, Arctic Cat and Taiga, plus ENVO's Moonbike electric snow bike. The Scatter button swaps the list for a scatterplot of the filtered configurations: pick any numeric spec for each axis and a category (brand, segment, power, engine…) to color the dots; hover a dot for details or click it for full specs. The globe button switches between the US (default), Canada and Europe; it shows only sleds sold there, priced in USD, CAD or EUR. An estimated ground pressure (sled, full fuel and rider over the part of the track touching the snow) is computed on the page for a 200 lb rider by default; a relative 0–100 deep-snow index (flotation, lug height and power to weight, with bands from packed trail to bottomless powder) is computed the same way. The Filters panel changes the rider weight, and sets a riding elevation: above sea level the table adds each sled's estimated horsepower at that elevation (non-turbo engines lose about 3% per 1,000 ft, turbos hold most of their power to about 9,000 ft, electric motors lose none), and the deep-snow index uses it. Top speed is shown in mph (km/h outside the US); few brands publish it, so it's usually estimated from the engine and track (method in `models/SCHEMA.md`). Overall length, width and height are the brands' published figures; they're hidden columns in the table, and the compare dialog draws the compared sleds' outlines over each other to scale in side, top and front views (schematic shapes sized from those figures, not the real bodywork). Filters, sort, region, rider weight, elevation and the compare list are stored in the URL, so a filtered view can be shared as a link. Locally it's at http://localhost:8765/models/. It has to be served over HTTP, because the page fetches its data files.

The data lives in `models/data/`, one JSON file per brand, listed in `models/data/index.json`. The fields are documented in [`models/SCHEMA.md`](models/SCHEMA.md). Every row links to the official page it was checked against. Where a brand doesn't publish a value (often horsepower or dry weight), it's estimated from independent tests, reviews or the previous year's official spec, the source is recorded in the row's `estimated` field, and the page marks it "est." Each model has a studio photo in `models/img/` (front three-quarter view, transparent background, normalized to the same 640×400 WebP) taken from the manufacturer's site; `models/img/sources.json` lists where each came from, and `python3 models/img/fetch.py` re-downloads and re-normalizes them.

After editing data, run:

```bash
python3 models/validate.py
```
