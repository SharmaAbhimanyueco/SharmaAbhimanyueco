# Abhimanyu Sharma

**AI and data engineer. I work where AI usually fails: runaway cost, slow responses, hallucinations and repetitive manual work.**

Final-year BSc Economics & Analytics, CHRIST University, Pune Lavasa (graduating 2027) · Pune, India
[work.abhimanyu.sharma@gmail.com](mailto:work.abhimanyu.sharma@gmail.com) · Live work: [navigatehr.in](https://navigatehr.in) · [loanswithppfs.com](https://loanswithppfs.com)

Open to AI engineer, data engineer and data analyst roles.

## In numbers

| Result | Where |
|---|---|
| **INR 1.5 lakh → INR 2,500 a month** in AI running cost (98% lower) | Needle, a live LLM recruitment platform (internship) |
| **20–40 s → under 1 s** per AI call | Needle |
| **2,612** neighbourhoods ranked in **1.5 s** (32 ms cached), **180** automated tests | Flatitude |
| **+88.5%** built-up land in ten years, from **3.6M** Landsat pixels, accuracy-checked | Mohali urban growth |
| **925 t/day** of textile waste mapped; **4** recycling hubs cut haulage by **97%** | Gujarat fabric-waste GIS |

## Experience

**Navigate Human Resources Consultants** · Software Engineering Intern, AI & Full-Stack · Jun–Nov 2026, remote

I owned Needle, the firm's LLM-powered recruitment platform, from a Streamlit prototype to a production web app in 2 weeks, then through a 3-month live pilot.
- Cut AI running cost by 98%. Hybrid retrieval (BM25 + vector search) ranks the whole candidate pool cheaply, so the LLM only re-ranks a short list.
- Cut latency per AI call from 20–40 s to under 1 s.
- Grounded the LLM in retrieved records, and gated every change and a model upgrade on a ground-truth evaluation set.
- Resolved 50+ bug tickets during the pilot.

I also launched [navigatehr.in](https://navigatehr.in) and [loanswithppfs.com](https://loanswithppfs.com).

**Central Pollution Control Board (CPCB)** · MLOps & Full-Stack Intern · Jun–Aug 2025

Built and deployed a meeting-booking system (SQL, FastAPI/Django) with Docker, CI/CD, Kubernetes and MLflow.

## Projects

### Flatitude: the home that's fair on every commute

Two people, two offices, one home: where should it be? Flatitude ranks every lived-in neighbourhood in Pune and Bengaluru on three things:
- each person's peak-hour commute;
- how evenly the travel is split between them;
- everyday livability: transit, shops and clinics, and flood-safe ground.

I built it with a classmate for our Geospatial Analytics course.

- Nine Python pipelines load OpenStreetMap (18.6K places), a 30 m elevation model and Wikidata names into PostgreSQL/PostGIS, over 2,612 Uber H3 hexagons.
- A FastAPI backend gets the travel time from every hexagon to every office from OSRM, on road graphs of 1.3M nodes. It then scores each area with a transparent weighted model, whose default weights come from published research.
- It answers in 1.5 s for Pune (32 ms when cached) and 4.7 s for Bengaluru.
- It has 180 automated tests. Lighthouse on phones scores 95–100 for performance and 100 for accessibility.
- Workplaces are never stored, and there are no cookies or analytics.

`Python` `FastAPI` `PostgreSQL/PostGIS` `OSRM` `Uber H3` `QGIS` `GRASS`

### Urban growth mapping: Mohali, Kharar, Zirakpur and Dera Bassi (Punjab)

[Live map](https://abhimanyu04.codeberg.page/mohali-urban-growth/) · [Code](https://codeberg.org/Abhimanyu04/mohali-urban-growth)

Land-cover maps for 2015, 2020 and 2025 from Landsat 8, built for two classmates' semester project.
- Cloud-masked median composites, then K-means clustering on 3.6M pixels, checked for stability across random seeds.
- Built-up land grew 88.5%, from 7,844 to 14,786 ha. 68% of the new built-up land had been farmland.
- The map was checked against 158 stratified points labelled from photos (87% correct on built-up vs not) and against ESA WorldCover (92.8% agreement). Two LLM raters labelled the photos blind, and a third look settled disagreements.
- An interactive Leaflet dashboard offers a compare swipe, a guided tour and downloads.

`Python` `rasterio` `scikit-learn` `STAC` `Leaflet`

### Gujarat fabric-waste GIS

[Code and maps](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/claude/gujarat-fabric-waste-gis-0orz1e/gujarat-fabric-waste-gis)

A headless PyQGIS pipeline that estimates 925 t/day of textile waste from government data, and tags every figure as official, derived or modelled.
- Maps hotspots with kernel density and Getis-Ord Gi*.
- Sites 4 recycling hubs by p-median on the road network, cutting haulage by about 97%.
- An hourly job appended live air quality for 19 sites to the maps.

`QGIS` `PyQGIS` `GeoPandas` `OSRM` `OpenStreetMap`

### Cloud cost models

- [IoT and MySQL cost workbooks](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/cloud-cost-assignment): 12-month costs on AWS, Azure and Google Cloud for a smart-farming IoT pipeline (5,000 and 50,000 sensors), with prices from the AWS Price List API.
- [Managed vs self-managed MySQL report](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/cia3-cloud-cost-report): the same database on all three clouds, with a recommendation.

### Tools I built for myself

- **Narrated study-video generator** ([code](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/claude/exciting-cori-qfs09i/aws-cloud-practitioner/videos/tools)): turns a JSON lesson script into a narrated, captioned 1080p video. It is free and runs offline (Kokoro TTS, Playwright, ffmpeg). I used it for my [5-day AWS Cloud Practitioner plan](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/aws-cloud-practitioner).
- **Beat-synced Reel editor** ([code](https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/calisthenics-reel)):
  - MediaPipe pose tracking finds reps and highlights in raw clips;
  - a JSON edit plan cuts them to the beat;
  - an MCP client runs video quality checks;
  - two hook variants are made for A/B tests.
- **Report-formatting Claude Code skill**: rebuilds a Word report to its template, recomputes the contents page from the rendered PDF, and proves that no text was changed.

## How I build

- **Choose the problem with evidence.** Before my GIS course project, I screened 28 candidate problems on a written six-test rubric.
- **AI writes, I decide.** Claude Code does much of the typing. I set the problem, make the design calls and keep a decision log.
- **One source of truth.** Every reported number lives in one results file. Slides, charts and maps are generated from it, never typed by hand. That is how I caught an AI slide tool inventing chart data.
- **Gate on evidence.** Before anything ships, it passes ground-truth evaluation sets, accuracy assessments, automated tests or performance audits.
- **Say what is uncertain.** I tag every figure as official, derived or modelled, document superseded numbers, and list limitations.
- **Reproducible by default.** Pipelines are numbered, scripts rebuild every output, and project notes record how to run them again.

## Skills

- **AI:** LLM APIs, RAG, hybrid retrieval (BM25 + vector), LLM re-ranking, evaluation sets, AI agents, MCP, Claude Code, n8n
- **Data:** Python (pandas, NumPy, scikit-learn), SQL, PostgreSQL/PostGIS, MongoDB, R, Excel, Power BI, Tableau
- **GIS and remote sensing:** QGIS, PyQGIS, GRASS, GeoPandas, OSRM, Uber H3, Landsat, Leaflet
- **Engineering:** FastAPI, Flask, Django, React, Next.js, Docker, Kubernetes, CI/CD, MLflow, Git
- **Cloud:** AWS, Google Cloud, Azure (architecture and cost modelling). AWS Certified Cloud Practitioner in progress.
