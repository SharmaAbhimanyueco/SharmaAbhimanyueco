# Presenter guide — GIS Fabric Waste Hotspots, Gujarat

**Length:** 17 slides, about 15–16 minutes plus questions. **Deck:** `presentation/Gujarat_Fabric_Waste_GIS_Project.pptx`.

## Before you present

1. **Fonts.** The deck uses *Instrument Serif* (headlines), *Atkinson Hyperlegible* (body — designed for low-vision readability) and *IBM Plex Mono* (labels and numbers). They are embedded in the .pptx. If a machine still shows a fallback font, install the seven files in `presentation/fonts/` (double-click → Install) and reopen. If the embedded file gives any trouble, use `presentation/fallback_no_embedded_fonts.pptx` after installing the fonts. In Google Slides all three fonts are available by name.
2. **Presenter view.** Slide Show → *Use Presenter View*. The notes below are in each slide's notes pane, with `[CLICK]` cues.
3. **Animations.** Structural elements build on their own ("after previous"). Key reveals wait for a click. The number of clicks per slide is listed below. If you click too early, PowerPoint just shows the next item — no harm.
4. **Room.** The deck is dark (indigo). It reads best with the room lights dimmed by half. Stand on the left; maps are on the left of most content slides, so point with a laser.
5. **Colour code** (explain once on slide 2): green chip = OFFICIAL (Government of India figure as printed), gold = DERIVED (arithmetic on official figures only), pink = MODELLED (our allocation — first thing to verify).

## Slide-by-slide

### 1. Where Gujarat's fabric waste is born — and where it should go
*Clicks on this slide: 0*

TIME ≈ 45 s

SAY: "Good morning. Gujarat's textile mills generate roughly nine hundred tonnes of fabric waste every single day. Our project asks two questions: where exactly is that waste born — and where should it go instead?"

The glowing surface behind the title is our kernel-density map — the two bright cores are Surat and Ahmedabad. You will see it in detail on slide 8.

BUILD: the map and the 925 tonnes figure fade in automatically after the slide appears — just wait a beat before speaking.

TIP: Stand to the left of the screen; the map sits on the right.

### 2. Recycling isn't the gap. Distance is.
*Clicks on this slide: 4*

TIME ≈ 1 min 15 s

SAY (first card appears on its own): "Using official numbers, Gujarat generates about 925 tonnes of pre-consumer textile waste per day."
[CLICK] "The Ministry of Textiles' 2026 field study puts the Surat cluster alone at 762 tonnes a day — ninety percent of it polyester."
[CLICK] "Here is the surprise: nationally, 97 percent of factory textile waste is already recycled — 58 percent upcycled, 39 percent downcycled."
[CLICK] "So the problem is not whether it gets recycled — it is where. Most of it is trucked to Panipat in Haryana: on average 1,164 kilometres by road."
[CLICK] Read the gold line. This is the thesis of the whole project.

NOTE THE CHIPS: green OFFICIAL = printed by a Government body; gold DERIVED = calculated only from official numbers. Explain this once here; the same colour code runs through the deck.

IF ASKED "Is 925 t/day exact?" — It is a derived estimate: Gujarat's ASI share of national textile output × the Ministry's national stage-wise waste. The method is on slide 6.

### 3. Six objectives, one decision-ready GIS
*Clicks on this slide: 0*

TIME ≈ 50 s

The six cards build left-to-right automatically — speak over them; no clicks needed.

SAY: "Our brief had six parts. One — map every hotspot. Two — rank the five to eight biggest contributors. Three — prove the pattern with spatial statistics. Four — propose facilities. Five — route the waste efficiently. Six — package all of it as GIS outputs a planner can open in QGIS."

TRANSITION: "Before the maps, a word on where the numbers come from."

### 4. Every number has a source
*Clicks on this slide: 0*

TIME ≈ 1 min

Rows wipe in automatically, one per line.

SAY: "We built the project on two Government of India sources. The Ministry of Textiles' 2026 waste-mapping report gives the national waste generated at each stage of the value chain, and a field measurement for Surat — 762 tonnes per day. MoSPI's Annual Survey of Industries tells us Gujarat has 3,472 textile and apparel factories employing about four lakh people, and produces a quarter of India's textile output."

"Where no official figure exists, we say so. The pink MODELLED rows — how the remaining 163 tonnes splits between smaller clusters, and the exact estate coordinates — are our modelling and are the first things to verify with GPCB data."

IF ASKED "Why not GPCB or Udyam data?" — GPCB unit-level waste returns are not public; district-level Udyam data is not split by textile NIC codes. Both are listed as Phase-1 data requests on slide 16.

### 5. Seven steps from statistics to streets
*Clicks on this slide: 1*

TIME ≈ 1 min

The seven steps build automatically along the dashed "stitch" line. Grey-gold dots = analysis, orange dots = planning.

SAY: "We collect, estimate, rank and detect hotspots — that is diagnosis. Then we buffer, locate facilities and route trucks — that is the plan."
[CLICK] "Everything here maps to standard QGIS tools, so the authority can rerun it themselves." Read out the tools strip.

IF ASKED "What is p-median?" — It picks the k facility sites that minimise total tonne-kilometres from every waste source to its nearest facility.

### 6. From national statistics to 925 tonnes a day
*Clicks on this slide: 3*

TIME ≈ 1 min 15 s

SAY: "Here is the arithmetic — nothing hidden."
(first row appears) "Nationally, spinning, yarn and fabric production waste 1,056 thousand tonnes a year. Gujarat produces 24.3 percent of India's textile output by value, per ASI."
[CLICK] "Garmenting wastes 1,850 thousand tonnes nationally; Gujarat makes 4.4 percent of India's apparel."
[CLICK] "Together: 338 thousand tonnes a year — about 925 tonnes per day."
[CLICK] "And the Ministry's own Surat measurement — 762 tonnes per day — is 82 percent of that. Surat is the story."

IF ASKED "Doesn't ASI miss small powerlooms?" — Yes. ASI covers registered factories only, so 925 is conservative; the true figure is likely higher, which strengthens the case for local capacity.

### 7. Waste is born in a coastal corridor
*Clicks on this slide: 3*

TIME ≈ 1 min

SAY (map fades in): "Each orange bubble is a cluster, sized by tonnes per day; green dots are the 41 industrial estates where waste is actually produced."
[CLICK] South Gujarat belt — point along the coast from Vapi to Bharuch.
[CLICK] Ahmedabad — the Ministry classes it as an apparel / CMT cluster.
[CLICK] Saurashtra & Kutch — many small sources; these will need consolidation rather than their own big plants.

TIP: Use a laser pointer on the map, not your hand.

### 8. Kernel density: two white-hot cores
*Clicks on this slide: 2*

TIME ≈ 50 s

SAY: "Points become a surface. The brighter the colour, the more tonnes per square kilometre."
[CLICK] "Half of Gujarat's fabric waste sits within ten kilometres of a hotspot — a very compact problem."
[CLICK] Explain the method in one sentence; then (auto) why it matters: collection points go where it glows.

IF ASKED "Why 20 km bandwidth?" — It matches the typical radius of a GIDC estate cluster; we tested 10–30 km and the two cores remain.

### 9. Getis-Ord Gi*: the south is a real cluster
*Clicks on this slide: 1*

TIME ≈ 1 min

SAY: "A heat-map can fool the eye, so we tested it. Getis-Ord Gi-star asks: is a district high AND surrounded by high neighbours more than chance would allow?"
(rows build) "Bharuch is significant at 99 percent; Surat, Navsari, Tapi and Narmada at 95."
[CLICK] "Two planning consequences: the south can share infrastructure; Ahmedabad, though large, stands alone and needs a dedicated hub."

IF ASKED "Why are Tapi and Narmada hot with zero waste?" — Gi* scores the neighbourhood; they border Surat and Bharuch. That is exactly the catchment a shared southern hub would serve.

### 10. The top 8 generate 96.3% of the waste
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s — this answers the brief's core question.

SAY: "These are the eight locations that matter most." [CLICK] — chart wipes in.
Read the list: "1 Surat — 762 tonnes a day. 2 Ahmedabad — 54. 3 Kutch, around Anjar — 22. 4 Vapi–Valsad, 5 Bharuch–Ankleshwar, 6 Rajkot, 7 Jetpur, 8 Kalol–Gandhinagar — each roughly 8 to 13 tonnes."

POINT OUT the log scale: "Surat is so large we had to use a log axis — otherwise the other seven bars would be invisible."

IF ASKED "Why is Jetpur in the list?" — It is small in tonnes but its waste is dyed/printed and the town has no recycling capacity, so it is a priority for segregation.

### 11. Within 25 km of the top 8 lies 91% of the waste
*Clicks on this slide: 2*

TIME ≈ 45 s

SAY: "Buffers turn the hotspots into service areas."
[CLICK] "Ten kilometres captures half the waste, twenty-five kilometres captures 91 percent, fifty kilometres 98."
[CLICK] "So we set 25 km as the catchment for each segregation unit."

### 12. Today the waste travels 1,164 km to Panipat
*Clicks on this slide: 2*

TIME ≈ 1 min — the turning point of the talk. Slow down.

SAY: "This is the status quo. The Ministry's report says most pre-consumer waste in India is sorted and recycled in Panipat, Haryana. We routed every Gujarat cluster there on the real road network."
"On average each tonne travels 1,164 kilometres." [CLICK] "Thirteen hours one way from Surat." [CLICK] "That is over ten lakh tonne-kilometres of trucking every day — diesel, emissions, cost — for material that could be processed at home."

PAUSE, then: "So what should Gujarat build?"

### 13. Keep the value inside Gujarat
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s

The hierarchy builds top to bottom automatically.

SAY: "Our solutions follow the waste hierarchy — prevent first, reuse second, recycle third, recover energy fourth, landfill last."
"The key recommendation for Surat is chemical polyester-to-polyester recycling: the Ministry notes polyester T2T is under-used even though the technology exists — and Surat's waste is 90% polyester."
[CLICK] "We plan to the national benchmark: 58 percent upcycled, 39 percent downcycled, and only about 3 percent residue, which goes to cement kilns as fuel."

### 14. 4 hubs, 8 segregation units, 41 collection points
*Clicks on this slide: 1*

TIME ≈ 1 min 15 s

SAY: "Three tiers of facilities. Forty-one collection points — one per industrial estate. Eight segregation-and-baling units — one per top-8 cluster. And regional recycling hubs."
(hub rows build) "The p-median model chose four hubs from ten candidate sites: Sachin-Palsana, Changodar-Bavla, Anjar-Gandhidham, Shapar-Veraval. Surat's hub is a 1,000-tonne-per-day recycling park, built in modules."
[CLICK] "Why four? Going from one to four hubs cuts average haul from 64 to 21 km; a fifth hub saves only 3 km more. That is the elbow."

IF ASKED about land — all four are existing GIDC / logistics zones; final siting needs a land-availability check.

### 15. Optimised routes on real roads
*Clicks on this slide: 3*

TIME ≈ 1 min 15 s

SAY: "Every line on this map follows real roads from OpenStreetMap."
(Tier 1 appears) "Green: small trucks run loops through each estate — the order is solved as a travelling-salesman problem."
[CLICK] "Gold: full trailers carry baled waste to the hub."
[CLICK] "Pink dashed: only the 3 percent residue goes to cement kilns."
[CLICK] "Net result: about 97 percent fewer tonne-kilometres than today's trips to Panipat. That is the headline number to remember."

IF ASKED about route accuracy — distances are from the OSRM road engine; Phase 3 adds time windows and vehicle capacities (a full VRP).

### 16. Twelve months from data to a working pilot
*Clicks on this slide: 3*

TIME ≈ 1 min

SAY: "Delivery in four phases over twelve months."
(Phase 1 appears) "Verify — replace our modelled cluster split with GPCB and Udyam data, and audit 20–30 units."
[CLICK] "Analyse — rerun every map on the verified data; it is all scripted, so this takes days, not months."
[CLICK] "Design — check land, add time windows, cost each facility."
[CLICK] "Pilot — start with module one of the Surat hub, because Surat is 82 percent of the problem."

### 17. Recycle it where it's born
*Clicks on this slide: 1*

TIME ≈ 45 s, then questions.

SAY: "Three things to remember. One — Surat alone is 82 percent of Gujarat's fabric waste: fix Surat and you fix the state. Two — India already recycles almost all of this waste; the waste is in the distance, over a thousand kilometres. Three — four hubs on Gujarat's own roads cut that haulage by 97 percent."
[CLICK] "Thank you — happy to take questions."

LIKELY QUESTIONS
• Data reliability → slide 4: green = official, gold = derived, pink = modelled; Phase 1 verifies the pink parts.
• Cost → not costed yet; Phase 3 delivers cost-benefit per facility.
• Why not just send it to Panipat? → 13 hours each way, ten lakh tonne-km a day, and the jobs and value leave Gujarat.
• Post-consumer waste? → Out of scope; this study covers factory (pre-consumer) waste, which the Ministry puts at 42% of the national total.

## Key numbers to memorise

| Number | Meaning | Status |
|---|---|---|
| 925 t/day | Gujarat pre-consumer textile waste (338 kt/yr) | Derived: MoT 2026 × ASI 2022-23 |
| 762 t/day | Surat cluster, 90% polyester | Official: MoT 2026 p.37 |
| 97% | Share of India's pre-consumer waste already recycled (58% up / 39% down) | Official: MoT 2026 p.16 |
| 1,164 km | Average road distance Gujarat → Panipat | Derived: OSRM |
| 96.3% | Share of waste from the top 8 | Derived |
| 91% | Waste within 25 km of the top 8 | Derived |
| 4 hubs | Sachin–Palsana, Changodar–Bavla, Anjar–Gandhidham, Shapar–Veraval | p-median on road network |
| −97% | Tonne-km vs trucking everything to Panipat | Derived: OSRM |
