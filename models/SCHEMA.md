# Model catalog data format

Each brand has one file in `models/data/`: `ski-doo.json`, `lynx.json`, `polaris.json`, `arctic-cat.json`, `taiga.json`, `envo.json`. Each file is a JSON array of rows. The page loads every file listed in `models/data/index.json`.

**One row = one configuration a buyer can order**: model + trim/package + engine + track length. If a trim is offered with two engines and three track lengths, that's up to six rows (only the combinations the brand actually sells). Color-only differences are not separate rows. Option packages that change the price but not the engine/track (e.g. a "Competition Package") get their own row only when the brand prices and names them as a separate model; otherwise use the base price and mention the package in `notes`.

Run `python3 models/validate.py` after every data change.

## Estimates

The page's sorts and filters need numbers, so when a manufacturer doesn't publish a value it is estimated and listed in `estimated`. In order of preference:

1. An independent published figure for this model: a magazine or site test, dyno run, or review (SnowGoer, Snowmobile.com, SnowTech, American Snowmobiler, Supertrax, Snow Goer's buyers' guides, Dyno-tested shop results).
2. The manufacturer's own figure from a previous model year when the chassis/engine is unchanged.
3. A widely reported figure for the same engine or chassis in a sibling model.
4. A derivation from a closely related official figure (e.g. same chassis with a longer track), with the method stated.

The page marks every estimated value with "est." and shows the source on hover and in the row details. Electric sleds have no displacement, fuel or mpg: leave those null, don't estimate them.

## Fuel economy and range

Manufacturers rarely publish fuel economy (BRP's European spec books give best-case ECO-mode L/100 km for some Rotax engines; nobody else gives a number), so `mpg` is estimated the same way for every gas sled, mountain sleds included:

1. **Engine trail figure.** One mpg per engine for groomed-trail riding at a moderate pace, one rider, on a reference 129–137" × ~1.25" trail sled. Taken from season-long magazine tests (Sled Magazine, Snow Goer, SnoWest, 4Riders, Motoneiges.ca, SledNH) where they exist, then sibling or predecessor sleds with the same engine. Brand claims are treated as a ceiling, not the figure. Engines with no data at all (youth sleds, the stand-up, Arctic Cat 400, Rotax 850 Turbo R) are derived and say so.
2. **Track factor.** Longer tracks and taller lugs burn more fuel. No controlled test isolates this, so the factors are judgment, bracketed by the few comparisons that exist (Snowmobile.com's 2016 mountain shootout at 8.9–11.2 mpg against 800-class trail sleds at ~13.7 in Snow Goer's 2016 data; AmSnow's short vs long track Vector):

| Track | Factor |
|---|---|
| Up to 137" with lugs under 1.5" | 1.00 |
| 146"+ or 1.5–2" lugs | 0.92 |
| 2–2.5" lugs | 0.86 |
| 20"+ wide (utility) | 0.85 at most |
| 146–155" with 2.5"+ lugs | 0.80 |
| 163"+ with 2.5"+ lugs | 0.70 |

`mpg` is the engine figure × the factor, rounded to 0.5. `range_mi` is `fuel_gal × mpg` rounded to 5. The `estimated` entry for `mpg` gives the engine source and the factor used.

This is a trail number for comparing sleds, not a promise. Hard riding costs 20–30%, and deep-snow mountain riding is a different regime entirely: roughly 1 gal/hr and 25–60 miles a day, often 4–8 mpg. Electric ranges are the brand's figures, usually at low speed in ideal conditions; BRP warns they can fall 50% or more.

## Ground pressure

No brand publishes ground pressure, so the page computes it from the data rather than storing it: there is no field for it. It is always shown as an estimate.

```
pressure (psi) = (dry_weight_lb + fuel_gal × 6.1 + rider) × 0.70 ÷ (track_width_in × track_length_in ÷ 3)
```

- **Load:** dry weight, a full tank (gasoline ≈ 6.1 lb/gal; electric sleds have no fuel) and the viewer's rider weight with gear. The rider defaults to 200 lb; the Filters panel changes it (lb in the US, kg elsewhere), and it's kept in the URL (`rider=`, always in lb) and the browser.
- **Share on the track:** 70%. The skis carry the rest when the rider is seated; the same split is used for every sled, snow bikes included.
- **Footprint:** `track_length_in` is the whole belt loop, but only the run under the rear suspension rails touches the snow. A third of the loop (about 45" of a 137" track) approximates that flat run on firm snow; in deep powder more of it engages.
- Canada and Europe show kPa (1 psi = 6.895 kPa).

The absolute number is rough (perhaps ±25%), but every sled gets the same assumptions, so the ranking is what to read. This differs from the buyer's guide's "flotation index", which divides total weight by the full track length × width and so comes out several times lower.

## Deep-snow index

Nobody can honestly publish a "maximum fresh snow depth" for a sled. In bottomless powder a stopped sled always sinks; a moving one stays on top by planing, so speed, snow density and the rider matter as much as the machine, and what decides high-centering (belly clearance) isn't in the data. Instead the page computes a relative 0–100 deep-snow index from three things the catalog has, each scaled between fixed anchors and clamped to 0–1:

| Part | Weight | 0 at | 1 at |
|---|---|---|---|
| Flotation: ground pressure (above), with the viewer's rider | 30% | 1.0 psi | 0.5 psi |
| Grip: `lug_height_in` | 40% | 0.75" | 3" |
| Power to stay on top: `hp` per 100 lb of dry weight, full fuel and rider | 30% | 5 | 25 |

`index = round(100 × Σ weight × part)`. Like ground pressure it isn't stored, is always shown as an estimate, and follows the rider weight. It is null when a sled has no lug height, horsepower or dry weight.

Bands: **75+ bottomless powder**, **55–74 deep powder**, **40–54 light powder**, **below 40 packed trail**.

Ground pressure alone doesn't rank deep-snow ability: 20–24" utility tracks float as well as mountain sleds but lack the lugs and power, so lug height carries the most weight. The weights and anchors are judgment, like the mpg track factors. They were checked against the brands' own segments, which are not an input: with a 200 lb rider every mountain sled scores 43–96 (median 87), crossovers 33–76 (53), utility 28–73 (46), trail 20–52 (43), touring 7–40 (30) and youth sleds under 10. The low mountain scores are the learner sleds (Summit Neo, M 400); the high crossover and utility scores are the deep-snow ones (Backcountry, Brutal RE, Expedition Xtreme, 49 Ranger Pro). Read it as a ranking, not a promise.

## Horsepower at elevation

Brands rate horsepower at sea level, and an engine that breathes air makes less of it as the air thins. Nobody publishes per-elevation figures, so the page computes them rather than storing them: there is no field for it. It is always shown as an estimate, and only when the viewer sets an elevation above sea level in the Filters panel (feet in the US, metres elsewhere; kept in the URL as `alt=`, always in feet, and in the browser).

`hp at elevation = hp × (1 − loss)`, rounded to 1 hp, with the loss from the same rule of thumb as the buyer's guide's altitude calculator:

| Engine | Loss |
|---|---|
| Not turbocharged (2- or 4-stroke) | 3% per 1,000 ft |
| Turbo, up to 9,000 ft | 0.4% per 1,000 ft (the turbo adds boost to make up for thin air) |
| Turbo, above 9,000 ft | 3.6% + 2.5% per 1,000 ft above 9,000 |
| Electric | none (the motor doesn't need air; cold batteries matter more) |

The loss is capped at 60%, and the elevation at 14,000 ft. So a 165 hp non-turbo 850 makes about 120 hp at 9,000 ft, and a 180 hp turbo about 174. Above sea level the deep-snow index uses this figure instead of the rated hp for its power part. Real losses depend on the engine's tuning and clutching, fuel and temperature, and turbo systems differ in how high they hold boost, so read it as a comparison, not a dyno figure.

## Top speed

Only governed youth sleds and a few electrics have a published top speed (Polaris's 30 mph youth governor, ENVO's 42 km/h Moonbike), so `top_speed_mph` is nearly always estimated, the same way as fuel economy:

1. **Engine reference figure.** One top speed per engine for a stock 129–137" × ~1.25" trail sled on flat hardpack, rounded to 5 mph. Anchored on measured runs where they exist (Snow Goer's 1,000 ft NY Shoot-Out radar runs, Sled Magazine's 118 mph Patriot Boost test, owner GPS runs), then speedometer-based ranges (PowerSportsGuide; speedometers read 5–10% high), then horsepower class. Roughly: 60 hp ≈ 70 mph, 90 hp ≈ 85, 130 hp ≈ 95–100, 165 hp ≈ 110, 180 hp turbo ≈ 115–120.
2. **Track factor.** Tall lugs and long tracks add drag and are often geared lower; utility sleds are geared for pulling. Take the lowest that applies:

| Track | Factor |
|---|---|
| Up to 137" with lugs under 1.5" | 1.00 |
| 146"+ or 1.5–2" lugs | 0.97 |
| 2–2.5" lugs | 0.92 |
| 2.5"+ lugs | 0.85 |
| 163"+ with 2.5"+ lugs | 0.80 |
| Utility, under 20" wide | 0.85 |
| Utility, 20"+ wide | 0.75 |

`top_speed_mph` is the engine figure × the factor, rounded to 5. The `estimated` entry gives the engine figure, its source and the factor. Youth sleds use their governor setting (adult-adjustable), BRP's Rotax E-Power sleds their guide-key cap (37 mph; the standard key limits them to 25 mph), and Taiga the earlier Nomad's quoted 120 km/h, scaled for the lower-powered Pro.

This is for comparing sleds, not a promise: elevation, snow, temperature, rider weight, clutching and studs all move it 10 mph or more, and on a trail you rarely use it.

## Overall dimensions

`overall_length_in`, `overall_width_in` and `overall_height_in` are the brand's published overall length, width and height for that configuration, from its 2027 spec page or spec sheet. Millimetres are converted (÷ 25.4) and rounded to 0.1 in. Where a sheet gives both, the more precise figure is used (Lynx's North American sheets round inches to whole numbers, so their millimetres are converted), and where the two disagree by more than rounding, the millimetres win. They usually change with the track length, track width and ski stance, and sometimes with the trim (a taller windshield, riser or rack), so check each configuration rather than copying a sibling.

- **Length:** BRP's figures leave out the snow flap; other brands don't say.
- **Width:** at the stance in `ski_stance_in`. Where the stance adjusts and the brand gives one width for all settings, that width is used and the row's notes don't repeat it; where it gives a range, the narrowest.
- **Height:** as published. It's usually to the top of the windshield or the handlebar riser, whichever is higher.

When a figure isn't published for 2027, it's estimated like any other value (see "Estimates") and listed in `estimated`. Validation warns when only some of the three are given, and fails when the length is too short for the track or the width is narrower than the ski stance.

The compare dialog draws the compared sleds over each other in side, top and front views, to scale. The outlines are schematic: each is a generic sled shape for its segment, stretched to the row's overall length, width and height and placed using its track length, track width and ski stance. They show size and proportion, not the real bodywork.

## Photos

Each model has one studio photo in `models/img/`, taken from the manufacturer's own site: a front three-quarter view on a transparent background (Ski-Doo and Lynx "34F" studio shots, Polaris vehicle-card renders, Arctic Cat "3-4" shots, Taiga's 315° render). Every file is normalized to the same 640×400 transparent WebP: trimmed to the sled, scaled to fit with a 16 px margin, centered, and standing on a common ground line. Where a brand doesn't publish a three-quarter view the closest studio angle is used (Arctic Cat ZR 200 and ENVO Moonbike: side profile). Arctic Cat's three-quarter shots face front-left while the other brands face front-right; they are left as published rather than mirrored, so decals read correctly. `models/img/sources.json` records the official URL each file came from.

## Fields

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string | yes | Unique, lowercase slug: `brand-family-trim-engine-track`, e.g. `skidoo-mxz-xrs-850-137`. |
| `brand` | string | yes | One of `Ski-Doo`, `Lynx`, `Polaris`, `Arctic Cat`, `Taiga`, `ENVO` (maker of the Moonbike). |
| `family` | string | yes | Model line as the brand names it: `MXZ`, `Summit`, `INDY`, `RMK`, `Riot`, `Rave`, `Nomad`… |
| `model` | string | yes | Full model/trim name as the brand writes it, without the engine and track, e.g. `MXZ X-RS`, `Switchback Assault`, `Catalyst ZR 9000 RR`. |
| `segment` | string | yes | One of `trail`, `crossover`, `mountain`, `utility`, `touring`, `youth`, `stand-up`, `snow-bike`. Use the brand's own category where it maps; `utility` covers work/wide-track/sport-utility sleds; `touring` is two-up comfort trail sleds; `stand-up` is for sleds ridden standing (no seat; set `seats` to 1); `snow-bike` is for complete seated machines with one front ski and one track, ridden like a motorbike (not kits that convert a dirt bike or e-bike; those have no configuration to list). |
| `engine` | string | yes | Engine name as marketed: `Rotax 850 E-TEC Turbo R`, `Patriot 9R`, `C-TEC4 600`, `Electric 150 kW`. |
| `engine_type` | string | yes | `2-stroke`, `4-stroke`, or `electric`. |
| `turbo` | boolean | yes | `true` for turbocharged engines. |
| `displacement_cc` | integer or null | yes | null for electric. |
| `hp` | integer or null | yes | Horsepower. Use the manufacturer's figure if published, otherwise an estimate (see `estimated`). |
| `track_length_in` | number | yes | Inches, e.g. `137`, `146`, `154`, `165`. |
| `track_width_in` | number or null | yes | Inches, e.g. `15`, `16`, `20`, `24`. |
| `lug_height_in` | number or null | yes | Inches, e.g. `1.25`, `1.6`, `2.6`, `3`. |
| `ski_stance_in` | number or null | yes | Inches, center to center. If adjustable, the narrowest setting. |
| `overall_length_in` | number or null | yes | Overall length in inches, as the brand publishes it (see "Overall dimensions"). |
| `overall_width_in` | number or null | yes | Overall width in inches, at the stance in `ski_stance_in`. |
| `overall_height_in` | number or null | yes | Overall height in inches. |
| `dry_weight_lb` | number or null | yes | Pounds, dry. Null if the brand only publishes wet weight (put it in `notes`). |
| `fuel_gal` | number or null | yes | US gallons. Convert litres (÷ 3.785) and round to 0.1. |
| `mpg` | number or null | yes | US miles per gallon on groomed trail at a moderate pace, one rider (see "Fuel economy and range"). Brands rarely publish it, so it's nearly always estimated. Null for electric. |
| `range_mi` | integer or null | yes | Miles on a full tank or charge. Gas: `fuel_gal × mpg` rounded to the nearest 5, and listed in `estimated` whenever `mpg` is. Electric: the brand's quoted range converted to miles (km ÷ 1.609, rounded to the nearest mile); null if not published. |
| `top_speed_mph` | integer or null | yes | Top speed in mph, stock, on flat hardpack (see "Top speed"). Rarely published, so nearly always estimated. Governed youth sleds: the factory governor setting. Key-limited electrics: the highest key. |
| `seats` | integer | yes | `1` or `2`. |
| `reverse` | string or null | yes | `electronic`, `mechanical`, `none`, or null if unknown. Standard equipment only. |
| `electric_start` | boolean or null | yes | Standard equipment only (`false` if optional). |
| `display` | string or null | yes | Short description: `10.25" touchscreen`, `4.5" digital`, `analog`. |
| `msrp_usd` | integer or null | yes | US starting MSRP for this configuration, model year 2027. Null if not sold in the US or no US price published. |
| `msrp_cad` | integer or null | yes | Canadian starting MSRP, if published. |
| `msrp_eur` | integer or null | yes | European price in EUR, from the brand's Finnish site (Finland is the largest EU snowmobile market), including VAT. Prices vary by country. Null if not sold in Europe or not published. |
| `eur_from` | boolean | yes | `true` when `msrp_eur` is a "from" price shared by several configurations of a package rather than this exact configuration's price. `false` when `msrp_eur` is null. |
| `spring_only` | boolean | yes | `true` if this configuration can only be ordered during the spring pre-order window. |
| `markets` | array of strings | yes | Where it's sold new: any of `US`, `CA`, `EU`. |
| `model_year` | integer | yes | `2027`. |
| `source_url` | string | yes | The official page the row was checked against (https). |
| `image` | string or null | yes | Studio photo of this model, relative to `models/`: `img/<brand>-<model>.webp`. All rows of the same model share one image. See "Photos" below. |
| `verified` | string | yes | Date checked, `YYYY-MM-DD`. |
| `notes` | string or null | yes | Anything a buyer should know that doesn't fit a field. Keep it short. |
| `estimated` | object | yes | Which values are estimates rather than manufacturer figures. Keys are field names, values say where the estimate came from, e.g. `{"hp": "SnowGoer dyno test, Oct 2026: https://…", "dry_weight_lb": "2026 official spec (unchanged chassis)"}`. Use `{}` when everything is official. Estimable fields: `hp`, `dry_weight_lb`, `displacement_cc`, `track_width_in`, `lug_height_in`, `ski_stance_in`, `overall_length_in`, `overall_width_in`, `overall_height_in`, `fuel_gal`, `mpg`, `range_mi`, `top_speed_mph`. Never estimate prices. |
