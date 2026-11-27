# Presenter guide — GIS Fabric Waste Hotspots, Gujarat

**Length:** 17 slides, about 15–16 minutes plus questions. **Deck:** `presentation/Gujarat_Fabric_Waste_GIS_Project.pptx`.

## Before you present

1. **Fonts.** The deck uses *Instrument Serif* (headlines), *Atkinson Hyperlegible* (body — designed for readability) and *IBM Plex Mono* (labels and numbers). They are embedded in the .pptx. If a machine still shows a fallback font, install the seven files in `presentation/fonts/` and reopen, or use `presentation/fallback_no_embedded_fonts.pptx` after installing them. Google Slides has all three fonts by name.
2. **Presenter view.** Slide Show → *Use Presenter View*. Each slide's notes pane has the script with `[CLICK]` cues.
3. **Animations.** Structure builds on its own ("after previous"); key reveals wait for a click. Clicks per slide are listed below.
4. **Maps.** Slides 7–15 show QGIS 3.34 print layouts (legend, scale bar, north arrow, lat/long grid, India locator). The full-resolution plates and the PDF map book are in `qgis/layouts/`; open `qgis/Gujarat_Fabric_Waste_GIS.qgz` in QGIS if someone asks to see the GIS itself.
5. **Live layer.** Slides 16–17 show an air-quality snapshot from build time (2026-11-27 19:30 IST). The real layer refreshes hourly: open the QGIS project or `live/air_quality_latest.geojson` on GitHub just before you present to quote the current value.
6. **Room.** The deck is dark (indigo). It reads best with lights dimmed by half. Stand on the left; maps sit on the left.
7. **Colour code** (explain on slide 2 and 4): green OFFICIAL · gold DERIVED · blue OPEN data · orange LIVE · pink MODELLED.

## Slide-by-slide

### 1. 
*Clicks on this slide: 0*

TIME ≈ 45 s

SAY: "Good morning. Gujarat's textile mills generate roughly nine hundred tonnes of fabric waste every single day. Our project asks two questions: where exactly is that waste born — and where should it go instead?"

The image is a QGIS render of Surat on Esri satellite imagery: the gold outlines are industrial zones from OpenStreetMap, the green dots our collection points, the star the proposed recycling hub. "This is where 82 percent of Gujarat's fabric waste is born."

BUILD: the image and the 925-tonne figure fade in on their own — wait a beat before speaking.

### 2. 
*Clicks on this slide: 4*

TIME ≈ 1 min 15 s

SAY (first card appears on its own): "Using official numbers, Gujarat generates about 925 tonnes of pre-consumer textile waste per day."
[CLICK] "The Ministry of Textiles' 2026 field study puts the Surat cluster alone at 762 tonnes a day — ninety percent of it polyester."
[CLICK] "Here is the surprise: nationally, 97 percent of factory textile waste is already recycled — 58 percent upcycled, 39 percent downcycled."
[CLICK] "So the problem is not whether it gets recycled — it is where. Most of it is trucked to Panipat in Haryana: on average 1,164 kilometres by road."
[CLICK] Read the gold line. This is the thesis of the whole project.

THE CHIPS: green OFFICIAL = printed by a Government body; gold DERIVED = calculated only from official numbers. The same colour code runs through the deck.

IF ASKED "Is 925 t/day exact?" — It is a derived estimate: Gujarat's ASI share of national textile output × the Ministry's national stage-wise waste. The method is on slide 6.

### 3. 
*Clicks on this slide: 0*

TIME ≈ 50 s

The six cards build left-to-right automatically — speak over them; no clicks needed.

SAY: "Our brief had six parts. One — map every hotspot. Two — rank the five to eight biggest contributors. Three — prove the pattern with spatial statistics. Four — propose facilities. Five — route the waste on the real road network. Six — deliver it all as GIS outputs: ten QGIS map layouts, the QGIS project itself, a PDF map book, and a live data layer that refreshes every hour."

TRANSITION: "Before the maps, a word on where the numbers come from."

### 4. 
*Clicks on this slide: 0*

TIME ≈ 1 min

Rows wipe in automatically, one per line.

SAY: "We built the project on two Government of India sources. The Ministry of Textiles' 2026 waste-mapping report gives the national waste at each stage of the value chain and a field measurement for Surat — 762 tonnes per day. MoSPI's Annual Survey of Industries tells us Gujarat has 3,472 textile and apparel factories employing about four lakh people and produces a quarter of India's textile output."
"For the maps we used OpenStreetMap — a Gujarat extract from 25 November 2026 with sixty-four thousand road segments — and Esri basemaps. And one layer is live: air quality at every cluster and hub, refreshed every hour."
"Where no official figure exists, we say so: the pink MODELLED row is our allocation and is the first thing to verify with GPCB data."

COLOUR CODE: green OFFICIAL · gold DERIVED · blue OPEN data · orange LIVE · pink MODELLED.

IF ASKED "Is the air quality from CPCB monitors?" — No. It is the European CAMS atmospheric model served by Open-Meteo, about a 40 km grid, refreshed hourly. It is an indicator, not a monitor reading; CPCB station data would be a Phase-2 upgrade.

### 5. 
*Clicks on this slide: 1*

TIME ≈ 1 min

The seven steps build automatically along the dashed "stitch" line. Gold-ringed dots = diagnosis, orange dots = planning.

SAY: "We collect, estimate, rank and detect hotspots — that is diagnosis. Then we buffer, locate facilities and route trucks — that is the plan."
[CLICK] "Every step runs inside QGIS 3.34. These are the actual Processing algorithms — kernel density, raster clipping, buffers, network service areas and shortest paths on the OpenStreetMap road graph — and the QGIS project file ships with the report, so the authority can open it and rerun everything."

IF ASKED "What is p-median?" — It picks the k facility sites that minimise total tonne-kilometres from every waste source to its nearest facility. We ran it on real road distances.

### 6. 
*Clicks on this slide: 3*

TIME ≈ 1 min 15 s

SAY: "Here is the arithmetic — nothing hidden."
(first row appears) "Nationally, spinning, yarn and fabric production waste 1,056 thousand tonnes a year. Gujarat produces 24.3 percent of India's textile output by value, per ASI."
[CLICK] "Garmenting wastes 1,850 thousand tonnes nationally; Gujarat makes 4.4 percent of India's apparel."
[CLICK] "Together: 338 thousand tonnes a year — about 925 tonnes per day."
[CLICK] "And the Ministry's own Surat measurement — 762 tonnes per day — is 82 percent of that. Surat is the story."

IF ASKED "Doesn't ASI miss small powerlooms?" — Yes. ASI covers registered factories only, so 925 is conservative; the true figure is likely higher, which strengthens the case for local capacity.

### 7. 
*Clicks on this slide: 3*

TIME ≈ 1 min

SAY (map fades in): "This is QGIS map one. Each orange circle is a cluster, sized by tonnes per day; the green dots are the 41 industrial estates where waste is actually produced; the blue lines are the OpenStreetMap road network. Every plate has a legend, scale bar, north arrow, a lat-long grid and an India locator."
[CLICK] South Gujarat belt — point along the coast from Vapi to Bharuch.
[CLICK] Ahmedabad — the Ministry classes it as an apparel / CMT cluster.
[CLICK] Saurashtra & Kutch — many small sources; these need consolidation rather than their own big plants.

TIP: Use a laser pointer on the map, not your hand.

### 8. 
*Clicks on this slide: 2*

TIME ≈ 50 s

SAY: "Points become a surface. QGIS's heatmap tool spreads each estate's tonnes over a 20-kilometre radius; the brighter the colour, the more waste per square kilometre."
[CLICK] "Half of Gujarat's fabric waste sits within ten kilometres of a hotspot — a very compact problem."
[CLICK] Explain the settings in one sentence; then (auto) why it matters: collection points go where it glows.

IF ASKED "Why 20 km radius?" — It matches the spread of a GIDC estate cluster; at 10–30 km the two cores remain the same.

### 9. 
*Clicks on this slide: 1*

TIME ≈ 1 min

SAY: "A heat-map can fool the eye, so we tested it. Getis-Ord Gi-star asks: is a district high AND surrounded by high neighbours more than chance would allow?"
(rows build) "Bharuch is significant at 99 percent; Surat, Navsari, Tapi and Narmada at 95."
[CLICK] "Two planning consequences: the south can share infrastructure; Ahmedabad, though large, stands alone and needs a dedicated hub."

IF ASKED "Why are Tapi and Narmada hot with zero waste?" — Gi* scores the neighbourhood; they border Surat and Bharuch. That is exactly the catchment a shared southern hub would serve.

### 10. 
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s — this answers the brief's core question.

SAY: "These are the eight locations that matter most." Point at the QGIS attribute table on the map plate. [CLICK] — the chart wipes in.
Read the list: "1 Surat — 762 tonnes a day. 2 Ahmedabad — 54. 3 Kutch, around Anjar — 22. 4 Vapi–Valsad, 5 Bharuch–Ankleshwar, 6 Rajkot, 7 Jetpur, 8 Kalol–Gandhinagar — each roughly 8 to 13 tonnes."

POINT OUT the log scale: "Surat is so large we had to use a log axis — otherwise the other seven bars would be invisible."

IF ASKED "Why is Jetpur in the list?" — Its waste is dyed/printed and the town has no recycling capacity, so it is a priority for segregation.

### 11. 
*Clicks on this slide: 2*

TIME ≈ 45 s

SAY: "Buffers turn the hotspots into service areas. These are QGIS dissolved buffers at ten, twenty-five and fifty kilometres."
[CLICK] "Ten kilometres captures half the waste, twenty-five kilometres captures 91 percent, fifty kilometres 98."
[CLICK] "So we set 25 km as the catchment for each segregation unit."

### 12. 
*Clicks on this slide: 2*

TIME ≈ 1 min — the turning point of the talk. Slow down.

SAY: "This is the status quo. The Ministry's report says most pre-consumer waste in India is sorted and recycled in Panipat, Haryana. We routed every Gujarat cluster there on the real road network — this QGIS map shows those routes."
"On average each tonne travels 1,164 kilometres." [CLICK] "Thirteen hours one way from Surat." [CLICK] "That is over ten lakh tonne-kilometres of trucking every day — diesel, emissions, cost — for material that could be processed at home."

PAUSE, then: "So what should Gujarat build?"

### 13. 
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s

The hierarchy builds top to bottom automatically.

SAY: "Our solutions follow the waste hierarchy — prevent first, reuse second, recycle third, recover energy fourth, landfill last."
"The key recommendation for Surat is chemical polyester-to-polyester recycling: the Ministry notes polyester T2T is under-used even though the technology exists — and Surat's waste is 90% polyester."
[CLICK] "We plan to the national benchmark: 58 percent upcycled, 39 percent downcycled, and only about 3 percent residue, which goes to cement kilns as fuel."

### 14. 
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s

SAY: "Three tiers of facilities. Forty-one collection points — one per industrial estate. Eight segregation-and-baling units — one per top-8 cluster. And regional recycling hubs."
"The coloured roads on the map are QGIS network service areas: every OpenStreetMap road you can reach within 25 kilometres (mint) and 50 kilometres (gold) of a hub."
(hub rows build) "The p-median model chose four hubs from ten candidate sites: Sachin-Palsana, Changodar-Bavla, Anjar-Gandhidham, Shapar-Veraval. Surat's hub is a 1,000-tonne-per-day recycling park, built in modules."
[CLICK] "Why four? Going from one to four hubs cuts average haul from 64 to 21 km; a fifth hub saves only 3 km more. That is the elbow."

IF ASKED about land — all four are existing GIDC / logistics zones; final siting needs a land-availability check.

### 15. 
*Clicks on this slide: 3*

TIME ≈ 1 min 15 s

SAY: "Every line on this map follows real roads."
(Tier 1 appears) "Mint: small trucks run loops through each estate — the order is solved as a travelling-salesman problem."
[CLICK] "Gold: full trailers carry baled waste to the hub. These are QGIS shortest paths on the OpenStreetMap road graph — and we cross-checked them against the OSRM routing engine: the two agree within 6.6 percent on average."
[CLICK] "Pink dashed: only the 3 percent residue goes to cement kilns."
[CLICK] "Net result: about 97 percent fewer tonne-kilometres than today's trips to Panipat. That is the headline number to remember."

IF ASKED about route accuracy — two independent engines (QGIS network analysis and OSRM) give the same distances; Phase 3 adds time windows and vehicle capacities (a full VRP).

### 16. 
*Clicks on this slide: 4*

TIME ≈ 1 min

SAY: "Delivery in four phases over twelve months."
(Phase 1 appears) "Verify — replace our modelled cluster split with GPCB and Udyam data, and audit 20–30 units."
[CLICK] "Analyse — rerun the QGIS project on the verified data; it is fully scripted, so this takes days, not months."
[CLICK] "Design — check land, add time windows, cost each facility."
[CLICK] "Pilot — start with module one of the Surat hub, because Surat is 82 percent of the problem."
[CLICK] "And one part is already running: a live layer. Every hour a scheduled job pulls PM2.5 for every cluster and hub and pushes it into the project — open the QGIS file and that layer reloads itself. Burning of unsorted fabric waste shows up first as particulate pollution, so this is the problem's live pulse."

NOTE: the numbers in the orange band are a snapshot from when the deck was built (27 Nov 2026, 19:30 IST). For the current value, open qgis/Gujarat_Fabric_Waste_GIS.qgz or live/air_quality_latest.geojson on GitHub.

### 17. 
*Clicks on this slide: 1*

TIME ≈ 45 s, then questions.

The map on the right is the live QGIS layer: each dot is a cluster or hub coloured by its PM2.5 band at 27 Nov 2026, 19:30 IST (worst cluster then: Vadodara–Savli, 65.4 µg/m³).

SAY: "Three things to remember. One — Surat alone is 82 percent of Gujarat's fabric waste: fix Surat and you fix the state. Two — India already recycles almost all of this waste; the waste is in the distance, over a thousand kilometres. Three — four hubs on Gujarat's own roads cut that haulage by 97 percent, and the project keeps watching the air around every hotspot, live, every hour."
[CLICK] "Thank you — happy to take questions."

LIKELY QUESTIONS
• Data reliability → slide 4: green = official, gold = derived, blue = open data, orange = live, pink = modelled; Phase 1 verifies the pink parts.
• Is the live data real? → Yes, fetched hourly from the CAMS atmospheric model via Open-Meteo; it is model data on a ~40 km grid, not a CPCB monitor.
• Can we see the GIS? → qgis/Gujarat_Fabric_Waste_GIS.qgz opens in QGIS 3.34+; the map book PDF has all 10 maps.
• Cost → not costed yet; Phase 3 delivers cost-benefit per facility.
• Post-consumer waste? → Out of scope; this study covers factory (pre-consumer) waste, 42% of the national total.

## Key numbers to memorise

| Number | Meaning | Status |
|---|---|---|
| 925 t/day | Gujarat pre-consumer textile waste (338 kt/yr) | Derived: MoT 2026 × ASI 2022-23 |
| 762 t/day | Surat cluster, 90% polyester (82% of the state) | Official: MoT 2026 p.37 |
| 97% | India's pre-consumer waste already recycled (58% up / 39% down) | Official: MoT 2026 p.16 |
| 1,164 km | Average road distance Gujarat → Panipat | Derived: OSRM |
| 96.3% | Share of waste from the top 8 | Derived |
| 90.7% | Waste within 25 km of the top 8 | QGIS buffers |
| 4 hubs | Sachin–Palsana, Changodar–Bavla, Anjar–Gandhidham, Shapar–Veraval | Road-distance p-median |
| −97% | Tonne-km vs trucking everything to Panipat | Derived: OSRM + QGIS network |
| hourly | Live PM2.5 / AQI at 15 clusters + 4 hubs (CAMS via Open-Meteo) | Live |
