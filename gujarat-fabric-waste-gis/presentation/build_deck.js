// Builds presentation/Gujarat_Fabric_Waste_GIS_Project.pptx (17 slides) + presentation/animations.json
// Maps are QGIS 3.34 print-layout exports from qgis/build_qgis_project.py (qgis/layouts/*.png).
// Run from project root:  node presentation/build_deck.js   then   python presentation/postprocess.py ...  (see presentation/build.sh)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const ROOT = path.resolve(__dirname, "..");
const OUT = process.env.DECK_OUT || path.join(ROOT, "presentation", "Gujarat_Fabric_Waste_GIS_Project.pptx");
const QL = (k) => path.join(ROOT, "qgis", "layouts", k + ".png");
const csvAt = (p) => {
  const [h, ...rows] = fs.readFileSync(p, "utf8").trim().split(/\r?\n/);
  const parse = (l) => l.match(/("([^"]*)"|[^,]*)(,|$)/g).slice(0, -1).map((c) => c.replace(/,$/, "").replace(/^"|"$/g, ""));
  const keys = parse(h);
  return rows.map((r) => Object.fromEntries(parse(r).map((v, i) => [keys[i], v])));
};
const csv = (f) => csvAt(path.join(ROOT, "outputs", "tables", f));
const SUM = Object.fromEntries(csv("t0_summary.csv").map((r) => [r[""], +r.value]));
const RANK = csv("t1_cluster_ranking.csv");
const BUF = csv("t3_buffer_analysis.csv");
const PM = csv("t4_pmedian_location_allocation.csv");
const HUBS = csv("t5_proposed_recycling_hubs.csv");
const VAL = csvAt(path.join(ROOT, "qgis", "processing", "network_validation_qgis_vs_osrm.csv"));
const LIVE = JSON.parse(fs.readFileSync(path.join(ROOT, "live", "air_quality_latest.geojson"), "utf8"));
const fmt = (n, d = 0) => Number(n).toLocaleString("en-IN", { maximumFractionDigits: d, minimumFractionDigits: d });

// live snapshot facts (the deck is static; the QGIS layer and live/ folder update hourly)
const liveProps = LIVE.features.map((f) => f.properties);
const liveSurat = liveProps.find((p) => p.id === "C01");
const liveWorst = liveProps.filter((p) => p.kind === "Textile cluster").sort((a, b) => b.pm2_5 - a.pm2_5)[0];
const obs = new Date(LIVE.observed_local + ":00+05:30");
const obsTxt = obs.toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false }) + " IST";
const valMeanAbs = VAL.reduce((a, r) => a + Math.abs(+r.difference_pct), 0) / VAL.length;

// ------------------------------------------------------------------ "Indigo Vat" visual system
const THEME = {
  name: "Indigo Vat",
  headFontFace: "Instrument Serif",
  bodyFontFace: "Atkinson Hyperlegible",
  colors: {
    dk1: "0B1026", lt1: "F4F1EA", dk2: "131C42", lt2: "A4ACCB",
    accent1: "FF6A3D", accent2: "F5B841", accent3: "3DDCB4", accent4: "E85D9E", accent5: "2E3F78", accent6: "5468A8",
    hlink: "3DDCB4", folHlink: "E85D9E",
  },
};
const MONO = "IBM Plex Mono";
const HX = { bg: "0B1026", surf: "131C42", edge: "2E3F78", text: "F4F1EA", muted: "A4ACCB", hot: "FF6A3D", gold: "F5B841", mint: "3DDCB4", rose: "E85D9E" };
const BAND = { "Good": "3DDCB4", "Satisfactory": "A3D977", "Moderately polluted": "F5B841", "Poor": "FF6A3D", "Very poor": "E85D9E", "Severe": "8E2C6E" };

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

(async () => {
  const QR = {}, QD = {};
  for (const f of fs.readdirSync(path.join(ROOT, "qgis", "layouts")).filter((n) => n.endsWith(".png"))) {
    const key = f.slice(0, -4);
    const m = await sharp(QL(key)).metadata();
    QR[key] = m.width / m.height;
    const buf = await sharp(QL(key)).resize({ width: key.startsWith("bare_") ? 1700 : 2000 }).jpeg({ quality: 88, chromaSubsampling: "4:4:4" }).toBuffer();
    QD[key] = "image/jpeg;base64," + buf.toString("base64");
  }
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = "GIS-Based Fabric Waste Hotspot Identification and Optimal Waste Management Planning in Gujarat";
  pres.subject = "QGIS project: hotspots, top contributors, facility network, routes and a live air-quality layer";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const INK = C.text1, PAPER = C.background1, SURF = C.text2, MUTED = C.background2;
  const HOT = C.accent1, GOLD = C.accent2, MINT = C.accent3, ROSE = C.accent4, EDGE = C.accent5;
  const ANIM = {};
  let slideNo = 0;

  // ---------------- layouts
  pres.defineSlideMaster({
    title: "Cover", background: { color: INK },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.6, w: 6.3, h: 3.4, fontFace: THEME.headFontFace, fontSize: 46, color: PAPER, valign: "bottom", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 5.15, w: 6.2, h: 1.1, fontSize: 16, color: MUTED, valign: "top", align: "left", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Content", background: { color: INK },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.88, w: 12.1, h: 0.95, fontFace: THEME.headFontFace, fontSize: 38, color: PAPER, valign: "top", align: "left", margin: 0 }, text: "" } },
      { text: { text: "FABRIC WASTE GIS · GUJARAT", options: { x: 0.6, y: 7.08, w: 5, h: 0.25, fontFace: MONO, fontSize: 9, color: MUTED, margin: 0, charSpacing: 1 } } },
    ],
    slideNumber: { x: 12.2, y: 7.08, w: 0.55, h: 0.25, fontFace: MONO, fontSize: 9, color: MUTED, align: "right" },
  });

  function newSlide(master, section, transition = "fade") {
    const s = pres.addSlide({ masterName: master, sectionTitle: section });
    slideNo += 1;
    ANIM[slideNo] = { transition, steps: [] };
    return s;
  }
  const step = (names, trigger = "after", effect = "fade") => ANIM[slideNo].steps.push({ trigger, effect, names: [].concat(names) });
  const txt = (s, text, o, name) => s.addText(text, { isTextBox: true, margin: 0, objectName: name, ...o });
  // garment swatch tag = the deck's motif (section kicker)
  function tag(s, label, x = 0.6, y = 0.38, color = GOLD) {
    const w = 0.6 + label.length * 0.108;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.34, fill: { color: INK }, line: { color, width: 1 }, rectRadius: 0.06, objectName: "tag" });
    s.addShape(pres.shapes.OVAL, { x: x + 0.12, y: y + 0.12, w: 0.1, h: 0.1, fill: { color: INK }, line: { color, width: 1 }, objectName: "tag hole" });
    txt(s, label, { x: x + 0.32, y, w: w - 0.36, h: 0.34, fontFace: MONO, fontSize: 10.5, color, valign: "middle", charSpacing: 1 }, "tag text");
  }
  const card = (s, x, y, w, h, name, fill = SURF, line = EDGE) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: line, width: 0.75 }, rectRadius: 0.1, objectName: name });
  function chip(s, x, y, status, name) {
    const col = { OFFICIAL: MINT, DERIVED: GOLD, MODELLED: ROSE, OPEN: C.accent6, LIVE: HOT }[status];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.25, h: 0.3, fill: { color: col }, line: { color: col }, rectRadius: 0.15, objectName: name + " chip" });
    txt(s, status, { x, y, w: 1.25, h: 0.3, fontFace: MONO, fontSize: 9.5, bold: true, color: INK, align: "center", valign: "middle" }, name + " chip text");
  }
  // QGIS print-layout plate (A4 landscape) or bare QGIS render
  const plate = (s, key, x, y, h, name = "map") =>
    s.addImage({ data: QD[key], x, y, w: h * QR[key], h, objectName: name, altText: `QGIS map: ${key.replace(/_/g, " ")}` });
  const MAPX = 0.45, MAPY = 1.95, MAPH = 4.72;            // plate: 6.68 in wide
  const RX = 7.45, RW = 5.28;                               // right column
  const source = (s, text) => txt(s, "SOURCE  " + text, { x: 0.6, y: 6.76, w: 12.1, h: 0.26, fontFace: MONO, fontSize: 9, color: MUTED }, "source");
  function insight(s, x, y, w, label, body, name, color = GOLD, h = 0.95) {
    txt(s, label, { x, y, w, h: 0.3, fontFace: MONO, fontSize: 10.5, color, charSpacing: 1 }, name + " label");
    txt(s, body, { x, y: y + 0.32, w, h: h - 0.3, fontSize: 16, color: PAPER, valign: "top", lineSpacingMultiple: 1.05 }, name + " body");
    return [name + " label", name + " body"];
  }
  const axis = {
    catAxisLabelColor: HX.muted, valAxisLabelColor: HX.muted, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 12, valAxisLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: HX.text,
    titleFontFace: "+mn-lt", titleColor: HX.muted, titleFontSize: 11, valGridLine: { color: HX.edge, size: 0.5 }, catGridLine: { style: "none" },
    catAxisLineShow: false, valAxisLineShow: false, legendColor: HX.muted, legendFontFace: "+mn-lt",
  };
  const top8 = RANK.slice(0, 8);
  const hubsTxt = HUBS.map((h) => h.site.replace(/ \(.*\)/, "")).join(", ");

  // =================================================================== 1 COVER
  pres.addSection({ title: "Opening" });
  let s = newSlide("Cover", "Opening");
  plate(s, "bare_surat_satellite", 7.15, 0.95, 5.0, "cover map");
  txt(s, "SURAT FROM SPACE · OSM INDUSTRIAL ZONES IN GOLD · ESTATES IN MINT · HUB RH1", { x: 7.15, y: 6.02, w: 6.0, h: 0.3, fontFace: MONO, fontSize: 8.5, color: MUTED, charSpacing: 1 }, "cover caption");
  tag(s, "QGIS · GUJARAT · 2026");
  s.addText("Where Gujarat's fabric waste is born — and where it should go", { placeholder: "title" });
  s.addText("GIS-based hotspot identification and optimal waste-management planning for the state's textile clusters", { placeholder: "body" });
  txt(s, [{ text: fmt(SUM.gujarat_waste_tpd), options: { color: HX.hot } }, { text: " tonnes a day", options: { color: HX.text } }],
    { x: 0.6, y: 6.35, w: 6.5, h: 0.6, fontFace: THEME.headFontFace, fontSize: 30 }, "cover stat");
  step(["cover map", "cover caption"], "after", "fade"); step(["cover stat"], "after", "wipe");
  s.addNotes(`TIME ≈ 45 s

SAY: "Good morning. Gujarat's textile mills generate roughly nine hundred tonnes of fabric waste every single day. Our project asks two questions: where exactly is that waste born — and where should it go instead?"

The image is a QGIS render of Surat on Esri satellite imagery: the gold outlines are industrial zones from OpenStreetMap, the green dots our collection points, the star the proposed recycling hub. "This is where 82 percent of Gujarat's fabric waste is born."

BUILD: the image and the 925-tonne figure fade in on their own — wait a beat before speaking.`);

  // =================================================================== 2 THE PROBLEM
  s = newSlide("Content", "Opening");
  tag(s, "01 · THE PROBLEM");
  s.addText("Recycling isn't the gap. Distance is.", { placeholder: "title" });
  const stats = [
    [fmt(SUM.gujarat_waste_tpd), "t/day", "Gujarat's pre-consumer textile waste", "DERIVED", HX.text],
    [fmt(SUM.surat_tpd), "t/day", "from the Surat cluster alone — 90% polyester", "OFFICIAL", HX.hot],
    ["97%", "", "of India's pre-consumer waste is already recycled", "OFFICIAL", HX.mint],
    [fmt(SUM.baseline_avg_km_to_panipat), "km", "average road trip from Gujarat to Panipat", "DERIVED", HX.gold],
  ];
  stats.forEach(([v, u, l, st, col], i) => {
    const x = 0.6 + i * 3.07;
    card(s, x, 2.15, 2.85, 3.0, `stat${i} card`);
    txt(s, [{ text: v, options: { color: col } }, { text: u ? " " + u : "", options: { color: HX.muted, fontSize: 20 } }],
      { x: x + 0.25, y: 2.35, w: 2.5, h: 1.15, fontFace: THEME.headFontFace, fontSize: 54, valign: "bottom" }, `stat${i} value`);
    txt(s, l, { x: x + 0.25, y: 3.6, w: 2.4, h: 0.95, fontSize: 16, color: PAPER, valign: "top" }, `stat${i} label`);
    chip(s, x + 0.25, 4.65, st, `stat${i}`);
    step([`stat${i} card`, `stat${i} value`, `stat${i} label`, `stat${i} chip`, `stat${i} chip text`], i === 0 ? "after" : "click", "fade");
  });
  txt(s, "Waste is collected and sold — then trucked over 1,000 km to Panipat's mills. The GIS question is where to recycle it inside Gujarat.",
    { x: 0.6, y: 5.5, w: 12.1, h: 0.75, fontSize: 18, italic: true, color: GOLD }, "problem line");
  step(["problem line"], "click", "wipe");
  source(s, "MoT 'Mapping of Textile Waste Value Chain in India' (2026) pp.16, 37 · MoSPI ASI 2022-23 · OSRM road network");
  s.addNotes(`TIME ≈ 1 min 15 s

SAY (first card appears on its own): "Using official numbers, Gujarat generates about 925 tonnes of pre-consumer textile waste per day."
[CLICK] "The Ministry of Textiles' 2026 field study puts the Surat cluster alone at 762 tonnes a day — ninety percent of it polyester."
[CLICK] "Here is the surprise: nationally, 97 percent of factory textile waste is already recycled — 58 percent upcycled, 39 percent downcycled."
[CLICK] "So the problem is not whether it gets recycled — it is where. Most of it is trucked to Panipat in Haryana: on average 1,164 kilometres by road."
[CLICK] Read the gold line. This is the thesis of the whole project.

THE CHIPS: green OFFICIAL = printed by a Government body; gold DERIVED = calculated only from official numbers. The same colour code runs through the deck.

IF ASKED "Is 925 t/day exact?" — It is a derived estimate: Gujarat's ASI share of national textile output × the Ministry's national stage-wise waste. The method is on slide 6.`);

  // =================================================================== 3 OBJECTIVES
  s = newSlide("Content", "Opening");
  tag(s, "02 · WHAT WE SET OUT TO DO");
  s.addText("Six objectives, one decision-ready GIS", { placeholder: "title" });
  const objs = [
    [fa.FaFire, "Map every hotspot", "All textile & fabric waste-generating locations: 15 clusters, 41 industrial estates"],
    [fa.FaRankingStar, "Rank the top 5–8", "Order locations by tonnes generated per day"],
    [fa.FaLayerGroup, "Spatial analysis", "QGIS kernel density, Getis-Ord Gi*, buffers and proximity"],
    [fa.FaRecycle, "Management solutions", "Collection points, segregation units, recycling hubs, co-processing"],
    [fa.FaRoute, "Optimal routes", "QGIS network analysis on 64,211 OpenStreetMap road segments"],
    [fa.FaMapLocationDot, "Final GIS outputs", "10 QGIS map layouts, a .qgz project, a PDF map book and a live data layer"],
  ];
  for (let i = 0; i < 6; i++) {
    const [I, t, d] = objs[i];
    const x = 0.6 + (i % 3) * 4.1, y = 2.1 + Math.floor(i / 3) * 2.3;
    card(s, x, y, 3.85, 2.05, `obj${i} card`);
    txt(s, String(i + 1).padStart(2, "0"), { x: x + 0.3, y: y + 0.25, w: 0.8, h: 0.4, fontFace: MONO, fontSize: 14, color: GOLD }, `obj${i} num`);
    s.addImage({ data: await icon(I, HX.mint), x: x + 3.15, y: y + 0.25, w: 0.42, h: 0.42, objectName: `obj${i} icon`, altText: t });
    txt(s, t, { x: x + 0.3, y: y + 0.72, w: 3.3, h: 0.45, fontFace: THEME.headFontFace, fontSize: 24, color: PAPER }, `obj${i} title`);
    txt(s, d, { x: x + 0.3, y: y + 1.2, w: 3.3, h: 0.75, fontSize: 14, color: MUTED, valign: "top" }, `obj${i} body`);
    step([`obj${i} card`, `obj${i} num`, `obj${i} icon`, `obj${i} title`, `obj${i} body`], "after", "fade");
  }
  s.addNotes(`TIME ≈ 50 s

The six cards build left-to-right automatically — speak over them; no clicks needed.

SAY: "Our brief had six parts. One — map every hotspot. Two — rank the five to eight biggest contributors. Three — prove the pattern with spatial statistics. Four — propose facilities. Five — route the waste on the real road network. Six — deliver it all as GIS outputs: ten QGIS map layouts, the QGIS project itself, a PDF map book, and a live data layer that refreshes every hour."

TRANSITION: "Before the maps, a word on where the numbers come from."`);

  // =================================================================== 4 DATA
  pres.addSection({ title: "Data & method" });
  s = newSlide("Content", "Data & method", "push");
  tag(s, "03 · DATA");
  s.addText("Every number has a source", { placeholder: "title" });
  const rows = [
    ["Ministry of Textiles (2026)", "Textile Waste Value Chain report: national waste by stage; Surat 762 t/day", "OFFICIAL"],
    ["MoSPI — ASI 2022-23", "Gujarat: 3,472 textile & apparel factories, 4.05 lakh workers, 24.3% of India's textile output", "OFFICIAL"],
    ["Gujarat waste total", "ASI share × national stage-wise waste = 338 kt/yr ≈ 925 t/day", "DERIVED"],
    ["OpenStreetMap, 25 Nov 2026", "Gujarat extract: 64,211 road segments and 2,622 industrial zones for QGIS network analysis", "OPEN"],
    ["OSRM + Esri basemaps", "Road distances and drive times; dark canvas, hillshade and satellite imagery", "OPEN"],
    ["Air quality, every hour", "PM2.5, PM10 and AQI at 15 clusters and 4 hubs (CAMS model via Open-Meteo)", "LIVE"],
    ["Cluster split & estate points", "How the non-Surat 163 t/day divides across 14 clusters; estate coordinates", "MODELLED"],
  ];
  rows.forEach(([a, b, st], i) => {
    const y = 2.05 + i * 0.62;
    s.addShape(pres.shapes.LINE, { x: 0.6, y: y + 0.57, w: 12.1, h: 0, line: { color: HX.edge, width: 0.75, dashType: "dash" }, objectName: `row${i} stitch` });
    txt(s, a, { x: 0.6, y, w: 3.4, h: 0.52, fontSize: 16, bold: true, color: PAPER, valign: "middle" }, `row${i} a`);
    txt(s, b, { x: 4.1, y, w: 7.1, h: 0.52, fontSize: 14, color: MUTED, valign: "middle" }, `row${i} b`);
    chip(s, 11.45, y + 0.11, st, `row${i}`);
    step([`row${i} stitch`, `row${i} a`, `row${i} b`, `row${i} chip`, `row${i} chip text`], "after", "wipe");
  });
  source(s, "Full register: data/official/sources_register.csv · page-referenced facts: data/official/official_cluster_facts.csv · live/README.md");
  s.addNotes(`TIME ≈ 1 min

Rows wipe in automatically, one per line.

SAY: "We built the project on two Government of India sources. The Ministry of Textiles' 2026 waste-mapping report gives the national waste at each stage of the value chain and a field measurement for Surat — 762 tonnes per day. MoSPI's Annual Survey of Industries tells us Gujarat has 3,472 textile and apparel factories employing about four lakh people and produces a quarter of India's textile output."
"For the maps we used OpenStreetMap — a Gujarat extract from 25 November 2026 with sixty-four thousand road segments — and Esri basemaps. And one layer is live: air quality at every cluster and hub, refreshed every hour."
"Where no official figure exists, we say so: the pink MODELLED row is our allocation and is the first thing to verify with GPCB data."

COLOUR CODE: green OFFICIAL · gold DERIVED · blue OPEN data · orange LIVE · pink MODELLED.

IF ASKED "Is the air quality from CPCB monitors?" — No. It is the European CAMS atmospheric model served by Open-Meteo, about a 40 km grid, refreshed hourly. It is an indicator, not a monitor reading; CPCB station data would be a Phase-2 upgrade.`);

  // =================================================================== 5 METHOD
  s = newSlide("Content", "Data & method");
  tag(s, "04 · METHOD");
  s.addText("Seven steps from statistics to streets", { placeholder: "title" });
  const steps7 = [
    ["Collect", "Official, OSM and live data; 41 estates geocoded"],
    ["Estimate", "Waste = national stage waste × Gujarat share"],
    ["Rank", "Top-8 by tonnes per day"],
    ["Detect", "QGIS heatmap (KDE) + Getis-Ord Gi*"],
    ["Buffer", "QGIS buffers 10 / 25 / 50 km"],
    ["Locate", "p-median + QGIS service areas"],
    ["Route", "QGIS shortest paths + OSRM milk-runs"],
  ];
  steps7.forEach(([t, d], i) => {
    const x = 0.6 + i * 1.75;
    s.addShape(pres.shapes.OVAL, { x: x + 0.45, y: 2.25, w: 0.7, h: 0.7, fill: { color: i < 4 ? SURF : HOT }, line: { color: i < 4 ? GOLD : HOT, width: 1 }, objectName: `m${i} dot` });
    txt(s, String(i + 1), { x: x + 0.45, y: 2.25, w: 0.7, h: 0.7, fontFace: MONO, fontSize: 16, color: i < 4 ? GOLD : INK, align: "center", valign: "middle", bold: true }, `m${i} n`);
    if (i < 6) s.addShape(pres.shapes.LINE, { x: x + 1.2, y: 2.6, w: 1.2, h: 0, line: { color: HX.gold, width: 1.25, dashType: "dash" }, objectName: `m${i} stitch` });
    txt(s, t, { x, y: 3.15, w: 1.6, h: 0.5, fontFace: THEME.headFontFace, fontSize: 24, color: PAPER, align: "center" }, `m${i} t`);
    txt(s, d, { x, y: 3.7, w: 1.6, h: 1.1, fontSize: 13, color: MUTED, align: "center", valign: "top" }, `m${i} d`);
    step([`m${i} dot`, `m${i} n`, `m${i} t`, `m${i} d`].concat(i < 6 ? [`m${i} stitch`] : []), "after", "fade");
  });
  card(s, 0.6, 5.05, 12.1, 1.55, "qgis card");
  txt(s, "QGIS 3.34 PROCESSING ALGORITHMS USED · ALL 10 MAPS ARE QGIS PRINT LAYOUTS", { x: 0.9, y: 5.2, w: 11.5, h: 0.3, fontFace: MONO, fontSize: 10.5, color: GOLD, charSpacing: 1 }, "qgis label");
  txt(s, "native:dissolve · qgis:heatmapkerneldensityestimation · gdal:cliprasterbymasklayer · native:buffer · native:serviceareafromlayer · native:shortestpathpointtolayer — project file qgis/Gujarat_Fabric_Waste_GIS.qgz",
    { x: 0.9, y: 5.55, w: 11.5, h: 0.95, fontSize: 15, color: PAPER, valign: "top" }, "qgis body");
  step(["qgis card", "qgis label", "qgis body"], "click", "wipe");
  s.addNotes(`TIME ≈ 1 min

The seven steps build automatically along the dashed "stitch" line. Gold-ringed dots = diagnosis, orange dots = planning.

SAY: "We collect, estimate, rank and detect hotspots — that is diagnosis. Then we buffer, locate facilities and route trucks — that is the plan."
[CLICK] "Every step runs inside QGIS 3.34. These are the actual Processing algorithms — kernel density, raster clipping, buffers, network service areas and shortest paths on the OpenStreetMap road graph — and the QGIS project file ships with the report, so the authority can open it and rerun everything."

IF ASKED "What is p-median?" — It picks the k facility sites that minimise total tonne-kilometres from every waste source to its nearest facility. We ran it on real road distances.`);

  // =================================================================== 6 ESTIMATE
  s = newSlide("Content", "Data & method");
  tag(s, "05 · HOW MUCH WASTE");
  s.addText("From national statistics to 925 tonnes a day", { placeholder: "title" });
  const eq = [
    ["1,056 kt", "national waste: spinning + yarn + fabric", "× 24.3%", "Gujarat share of textile output"],
    ["1,850 kt", "national garmenting waste", "× 4.4%", "Gujarat share of apparel output"],
  ];
  eq.forEach(([a, al, b, bl], i) => {
    const y = 2.15 + i * 1.35;
    card(s, 0.6, y, 6.3, 1.15, `eq${i} card`);
    txt(s, a, { x: 0.85, y: y + 0.12, w: 2.4, h: 0.6, fontFace: THEME.headFontFace, fontSize: 34, color: PAPER }, `eq${i} a`);
    txt(s, al, { x: 0.85, y: y + 0.72, w: 3.2, h: 0.35, fontSize: 12, color: MUTED }, `eq${i} al`);
    txt(s, b, { x: 4.1, y: y + 0.12, w: 2.6, h: 0.6, fontFace: THEME.headFontFace, fontSize: 34, color: GOLD }, `eq${i} b`);
    txt(s, bl, { x: 4.1, y: y + 0.72, w: 2.7, h: 0.35, fontSize: 12, color: MUTED }, `eq${i} bl`);
    step([`eq${i} card`, `eq${i} a`, `eq${i} al`, `eq${i} b`, `eq${i} bl`], i === 0 ? "after" : "click", "wipe");
  });
  s.addShape(pres.shapes.LINE, { x: 0.6, y: 4.95, w: 6.3, h: 0, line: { color: HX.gold, width: 1.5, dashType: "dash" }, objectName: "eq stitch" });
  txt(s, [{ text: "= 338 kt/yr ", options: { color: HX.text } }, { text: "≈ 925 t/day", options: { color: HX.hot } }],
    { x: 0.6, y: 5.1, w: 6.3, h: 0.75, fontFace: THEME.headFontFace, fontSize: 40 }, "eq total");
  txt(s, "Surat's 762 t/day is a Ministry field measurement; the remaining 163 t/day is split across 14 clusters by their activity mix.",
    { x: 0.6, y: 5.85, w: 6.3, h: 0.75, fontSize: 14, color: MUTED, valign: "top" }, "eq note");
  step(["eq stitch", "eq total"], "click", "fade"); step(["eq note"], "after", "fade");
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Share", labels: ["Surat (official)", "Rest of Gujarat"], values: [SUM.surat_tpd, SUM.gujarat_waste_tpd - SUM.surat_tpd] }],
    { x: 7.4, y: 1.95, w: 5.3, h: 4.6, holeSize: 62, chartColors: [HX.hot, HX.edge], showPercent: true, showValue: false, showLegend: true, legendPos: "b",
      legendFontSize: 13, dataLabelColor: HX.text, dataLabelFontSize: 16, dataLabelFontFace: "+mn-lt", legendColor: HX.muted, legendFontFace: "+mn-lt",
      showTitle: true, title: "Gujarat fabric waste by source (t/day)", titleColor: HX.muted, titleFontFace: "+mn-lt", titleFontSize: 12, objectName: "share chart",
      dataBorder: { pt: 1, color: HX.bg } });
  step(["share chart"], "click", "fade");
  source(s, "MoT 2026 Fig.5 (stage-wise waste, kt/yr) · MoSPI ASI 2022-23 Tables 1–2 (NIC 131, 139, 141 output) · days = 365");
  s.addNotes(`TIME ≈ 1 min 15 s

SAY: "Here is the arithmetic — nothing hidden."
(first row appears) "Nationally, spinning, yarn and fabric production waste 1,056 thousand tonnes a year. Gujarat produces 24.3 percent of India's textile output by value, per ASI."
[CLICK] "Garmenting wastes 1,850 thousand tonnes nationally; Gujarat makes 4.4 percent of India's apparel."
[CLICK] "Together: 338 thousand tonnes a year — about 925 tonnes per day."
[CLICK] "And the Ministry's own Surat measurement — 762 tonnes per day — is 82 percent of that. Surat is the story."

IF ASKED "Doesn't ASI miss small powerlooms?" — Yes. ASI covers registered factories only, so 925 is conservative; the true figure is likely higher, which strengthens the case for local capacity.`);

  // =================================================================== 7 MAP 1
  pres.addSection({ title: "Hotspots" });
  s = newSlide("Content", "Hotspots", "push");
  tag(s, "06 · HOTSPOT MAP");
  s.addText("Waste is born in a coastal corridor", { placeholder: "title" });
  plate(s, "m01_waste_generating_locations", MAPX, MAPY, MAPH);
  let n1 = insight(s, RX, 2.0, RW, "SOUTH GUJARAT BELT", "Vapi → Navsari → Surat → Bharuch along NH48 holds 86% of the state's fabric waste.", "i1", GOLD, 1.3);
  let n2 = insight(s, RX, 3.5, RW, "AHMEDABAD", "The second cluster: CMT / apparel-making, 54 t/day across Narol, Vatva, Odhav and Naroda.", "i2", GOLD, 1.3);
  let n3 = insight(s, RX, 5.0, RW, "SAURASHTRA & KUTCH", "Smaller, scattered sources — Jetpur printing, Rajkot hosiery, Anjar home textiles.", "i3", GOLD, 1.3);
  step(["map"], "after", "fade"); step(n1, "click", "fade"); step(n2, "click", "fade"); step(n3, "click", "fade");
  source(s, "QGIS layout 01 · Surat OFFICIAL (MoT 2026), other clusters DERIVED/MODELLED · roads © OpenStreetMap contributors · basemap Esri");
  s.addNotes(`TIME ≈ 1 min

SAY (map fades in): "This is QGIS map one. Each orange circle is a cluster, sized by tonnes per day; the green dots are the 41 industrial estates where waste is actually produced; the blue lines are the OpenStreetMap road network. Every plate has a legend, scale bar, north arrow, a lat-long grid and an India locator."
[CLICK] South Gujarat belt — point along the coast from Vapi to Bharuch.
[CLICK] Ahmedabad — the Ministry classes it as an apparel / CMT cluster.
[CLICK] Saurashtra & Kutch — many small sources; these need consolidation rather than their own big plants.

TIP: Use a laser pointer on the map, not your hand.`);

  // =================================================================== 8 KDE
  s = newSlide("Content", "Hotspots");
  tag(s, "07 · DENSITY");
  s.addText("Kernel density: two white-hot cores", { placeholder: "title" });
  plate(s, "m02_kernel_density_hotspots", MAPX, MAPY, MAPH);
  card(s, RX, 2.0, RW, 1.55, "kde card");
  txt(s, [{ text: "52%", options: { color: HX.hot, breakLine: true } }, { text: "of all waste lies within 10 km of a top-8 hotspot", options: { color: HX.text, fontFace: THEME.bodyFontFace, fontSize: 16 } }],
    { x: RX + 0.25, y: 2.08, w: RW - 0.45, h: 1.4, fontFace: THEME.headFontFace, fontSize: 46, valign: "middle" }, "kde stat");
  n1 = insight(s, RX, 3.85, RW, "WHAT IT IS", "QGIS Heatmap (kernel density): quartic kernel, 20 km radius, 1 km cells, weighted by estate tonnes, clipped to Gujarat.", "k1", GOLD, 1.45);
  n2 = insight(s, RX, 5.35, RW, "WHY IT MATTERS", "Collection points belong where the surface is hottest: Sachin, Pandesara, Udhna, Narol, Vatva.", "k2", GOLD, 1.3);
  step(["map"], "after", "fade"); step(["kde card", "kde stat"], "click", "fade"); step(n1, "click", "fade"); step(n2, "after", "fade");
  source(s, "QGIS layout 02 · qgis:heatmapkerneldensityestimation + gdal:cliprasterbymasklayer · qgis/processing/kde_fabric_waste_density.tif");
  s.addNotes(`TIME ≈ 50 s

SAY: "Points become a surface. QGIS's heatmap tool spreads each estate's tonnes over a 20-kilometre radius; the brighter the colour, the more waste per square kilometre."
[CLICK] "Half of Gujarat's fabric waste sits within ten kilometres of a hotspot — a very compact problem."
[CLICK] Explain the settings in one sentence; then (auto) why it matters: collection points go where it glows.

IF ASKED "Why 20 km radius?" — It matches the spread of a GIDC estate cluster; at 10–30 km the two cores remain the same.`);

  // =================================================================== 9 Gi*
  s = newSlide("Content", "Hotspots");
  tag(s, "08 · STATISTICS");
  s.addText("Getis-Ord Gi*: the south is a real cluster", { placeholder: "title" });
  plate(s, "m03_getis_ord_district_hotspots", MAPX, MAPY, MAPH);
  const gi = csv("t2_district_getis_ord.csv").slice(0, 5);
  gi.forEach((r, i) => {
    const y = 2.05 + i * 0.58;
    txt(s, r.district, { x: RX, y, w: 2.2, h: 0.5, fontSize: 17, color: PAPER, valign: "middle" }, `g${i} d`);
    txt(s, "z = " + (+r.GiZ).toFixed(2), { x: RX + 2.2, y, w: 1.45, h: 0.5, fontFace: MONO, fontSize: 14, color: GOLD, valign: "middle" }, `g${i} z`);
    txt(s, r.gi_class, { x: RX + 3.65, y, w: 1.63, h: 0.5, fontSize: 14, color: r.gi_class.includes("99") ? HOT : MUTED, valign: "middle" }, `g${i} c`);
    step([`g${i} d`, `g${i} z`, `g${i} c`], "after", "wipe");
  });
  n1 = insight(s, RX, 5.1, RW, "READING IT", "Ahmedabad is big but isolated (z = −0.43): it needs its own hub. The southern districts cluster together and can share one.", "gi1", HOT, 1.55);
  step(["map"], "with", "fade"); step(n1, "click", "fade");
  source(s, "QGIS layout 03 · queen contiguity, district totals · significance at z ≥ 1.65 / 1.96 / 2.58 · data/processed/districts_gi.geojson");
  s.addNotes(`TIME ≈ 1 min

SAY: "A heat-map can fool the eye, so we tested it. Getis-Ord Gi-star asks: is a district high AND surrounded by high neighbours more than chance would allow?"
(rows build) "Bharuch is significant at 99 percent; Surat, Navsari, Tapi and Narmada at 95."
[CLICK] "Two planning consequences: the south can share infrastructure; Ahmedabad, though large, stands alone and needs a dedicated hub."

IF ASKED "Why are Tapi and Narmada hot with zero waste?" — Gi* scores the neighbourhood; they border Surat and Bharuch. That is exactly the catchment a shared southern hub would serve.`);

  // =================================================================== 10 TOP 8
  s = newSlide("Content", "Hotspots");
  tag(s, "09 · TOP CONTRIBUTORS");
  s.addText(`The top 8 generate ${SUM.top8_share_pct}% of the waste`, { placeholder: "title" });
  plate(s, "m04_top8_major_contributors", MAPX, MAPY, MAPH);
  s.addChart(pres.charts.BAR, [{ name: "t/day", labels: top8.map((r) => `${r.rank}  ${r.short}`), values: top8.map((r) => +r.waste_tpd) }],
    { x: RX - 0.1, y: 1.95, w: RW + 0.15, h: 4.7, barDir: "bar", catAxisOrientation: "maxMin", valAxisLogScaleBase: 10, valAxisMinVal: 1, valAxisHidden: true,
      chartColors: [HX.hot, HX.gold, HX.gold, HX.gold, HX.gold, HX.gold, HX.gold, HX.gold], barGapWidthPct: 45, showValue: true, dataLabelPosition: "outEnd",
      dataLabelFormatCode: "#,##0.0", showLegend: false, showTitle: true, title: "Fabric waste, tonnes per day (log scale)", ...axis, catAxisLabelFontSize: 13,
      objectName: "top8 chart" });
  step(["map"], "after", "fade"); step(["top8 chart"], "click", "wipe");
  source(s, "QGIS layout 04 (with attribute table) · outputs/tables/t1_cluster_ranking.csv · Surat OFFICIAL; ranks 2–8 DERIVED/MODELLED split");
  s.addNotes(`TIME ≈ 1 min 15 s — this answers the brief's core question.

SAY: "These are the eight locations that matter most." Point at the QGIS attribute table on the map plate. [CLICK] — the chart wipes in.
Read the list: "1 Surat — 762 tonnes a day. 2 Ahmedabad — 54. 3 Kutch, around Anjar — 22. 4 Vapi–Valsad, 5 Bharuch–Ankleshwar, 6 Rajkot, 7 Jetpur, 8 Kalol–Gandhinagar — each roughly 8 to 13 tonnes."

POINT OUT the log scale: "Surat is so large we had to use a log axis — otherwise the other seven bars would be invisible."

IF ASKED "Why is Jetpur in the list?" — Its waste is dyed/printed and the town has no recycling capacity, so it is a priority for segregation.`);

  // =================================================================== 11 BUFFERS
  s = newSlide("Content", "Hotspots");
  tag(s, "10 · REACH");
  s.addText("Within 25 km of the top 8 lies 91% of the waste", { placeholder: "title" });
  plate(s, "m05_buffer_proximity_analysis", MAPX, MAPY, MAPH);
  s.addChart(pres.charts.BAR, [{ name: "% of state waste", labels: BUF.map((b) => b.buffer_km + " km"), values: BUF.map((b) => +b.pct_of_state_waste) }],
    { x: RX - 0.1, y: 1.95, w: RW + 0.15, h: 2.95, barDir: "col", chartColors: [HX.hot, "8E2C6E", "3B2B6B"], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"',
      valAxisMaxVal: 115, valAxisHidden: true, showLegend: false, showTitle: true, title: "Share of state waste inside each buffer", barGapWidthPct: 60, ...axis, objectName: "buffer chart" });
  n1 = insight(s, RX, 5.1, RW, "SERVICE RADIUS", "25 km becomes the design radius for segregation & baling units; the last 9% is reached by trunk routes.", "b1", GOLD, 1.45);
  step(["map"], "after", "fade"); step(["buffer chart"], "click", "fade"); step(n1, "click", "fade");
  source(s, "QGIS layout 05 · native:buffer (dissolved) + native:clip · outputs/tables/t3_buffer_analysis.csv");
  s.addNotes(`TIME ≈ 45 s

SAY: "Buffers turn the hotspots into service areas. These are QGIS dissolved buffers at ten, twenty-five and fifty kilometres."
[CLICK] "Ten kilometres captures half the waste, twenty-five kilometres captures 91 percent, fifty kilometres 98."
[CLICK] "So we set 25 km as the catchment for each segregation unit."`);

  // =================================================================== 12 STATUS QUO
  pres.addSection({ title: "Solutions" });
  s = newSlide("Content", "Solutions", "push");
  tag(s, "11 · TODAY", 0.6, 0.38, HOT);
  s.addText("Today the waste travels 1,164 km to Panipat", { placeholder: "title" });
  plate(s, "m08_baseline_to_panipat", MAPX, MAPY, MAPH);
  const sq = [
    [fmt(SUM.baseline_avg_km_to_panipat), "road-km per tonne, Gujarat → Panipat", HX.hot],
    ["~13 h", "one-way drive from Surat", HX.gold],
    [(SUM.baseline_tonne_km_day / 1e5).toFixed(1) + " lakh", "tonne-km of haulage every day", HX.text],
  ];
  sq.forEach(([v, l, col], i) => {
    const y = 2.0 + i * 1.2;
    txt(s, v, { x: RX, y, w: 2.85, h: 0.95, fontFace: THEME.headFontFace, fontSize: 44, color: col, valign: "middle" }, `sq${i} v`);
    txt(s, l, { x: RX + 2.9, y, w: RW - 2.9, h: 0.95, fontSize: 15, color: PAPER, valign: "middle" }, `sq${i} l`);
    step([`sq${i} v`, `sq${i} l`], i === 0 ? "after" : "click", "fade");
  });
  txt(s, "The Ministry notes most clusters do no on-site sorting; Vapi/Silvassa aggregators sell to larger players who route it to Panipat.",
    { x: RX, y: 5.7, w: RW, h: 0.95, fontSize: 14, italic: true, color: MUTED, valign: "top" }, "sq note");
  step(["sq note"], "after", "fade");
  source(s, "QGIS layout 08 · MoT 2026 Sec. 4.3 (p.36) · route geometry: OSRM on OpenStreetMap, cluster centroid → Panipat");
  s.addNotes(`TIME ≈ 1 min — the turning point of the talk. Slow down.

SAY: "This is the status quo. The Ministry's report says most pre-consumer waste in India is sorted and recycled in Panipat, Haryana. We routed every Gujarat cluster there on the real road network — this QGIS map shows those routes."
"On average each tonne travels 1,164 kilometres." [CLICK] "Thirteen hours one way from Surat." [CLICK] "That is over ten lakh tonne-kilometres of trucking every day — diesel, emissions, cost — for material that could be processed at home."

PAUSE, then: "So what should Gujarat build?"`);

  // =================================================================== 13 SOLUTIONS
  s = newSlide("Content", "Solutions");
  tag(s, "12 · SOLUTIONS");
  s.addText("Keep the value inside Gujarat", { placeholder: "title" });
  const sol = [
    ["REDUCE", "At source", "CAD cutting markers, right-first-time dyeing, fent targets in GIDC units", HX.mint],
    ["REUSE", "Upcycle", "Fents & offcuts to rag markets, SHG stitching, MSME products (bags, mats, quilts)", HX.mint],
    ["RECYCLE", "Mechanical + chemical", "Shred-to-fibre lines at hubs; polyester-to-polyester (T2T) chemical recycling in Surat", HX.gold],
    ["RECOVER", "Co-process", "Mixed, contaminated residue as RDF in cement kilns", HX.hot],
    ["DISPOSE", "Last resort", "Secured landfill only for sludge-laden, chemically contaminated waste", HX.muted],
  ];
  sol.forEach(([k, t, d, col], i) => {
    const y = 2.05 + i * 0.9;
    txt(s, k, { x: 0.6, y, w: 1.6, h: 0.75, fontFace: MONO, fontSize: 12, color: col, valign: "middle", charSpacing: 1 }, `s${i} k`);
    txt(s, t, { x: 1.95, y, w: 3.0, h: 0.75, fontFace: THEME.headFontFace, fontSize: 22, color: PAPER, valign: "middle" }, `s${i} t`);
    txt(s, d, { x: 5.05, y, w: 4.1, h: 0.8, fontSize: 14, color: MUTED, valign: "middle" }, `s${i} d`);
    if (i < 4) s.addShape(pres.shapes.LINE, { x: 0.6, y: y + 0.84, w: 8.5, h: 0, line: { color: HX.edge, width: 0.75, dashType: "dash" }, objectName: `s${i} stitch` });
    step([`s${i} k`, `s${i} t`, `s${i} d`].concat(i < 4 ? [`s${i} stitch`] : []), "after", "wipe");
  });
  card(s, 9.5, 2.05, 3.2, 4.45, "fact card", SURF, HX.mint);
  txt(s, "OFFICIAL BENCHMARK", { x: 9.75, y: 2.25, w: 2.8, h: 0.3, fontFace: MONO, fontSize: 10, color: MINT, charSpacing: 1 }, "f label");
  txt(s, [{ text: "58%", options: { color: HX.mint, breakLine: true } }, { text: "upcycled", options: { fontFace: THEME.bodyFontFace, fontSize: 15, color: HX.text, breakLine: true } },
    { text: "39%", options: { color: HX.gold, breakLine: true } }, { text: "downcycled", options: { fontFace: THEME.bodyFontFace, fontSize: 15, color: HX.text, breakLine: true } },
    { text: "3%", options: { color: HX.hot, breakLine: true } }, { text: "residue → co-processing", options: { fontFace: THEME.bodyFontFace, fontSize: 15, color: HX.text } }],
  { x: 9.75, y: 2.6, w: 2.8, h: 3.7, fontFace: THEME.headFontFace, fontSize: 40, valign: "top" }, "f body");
  step(["fact card", "f label", "f body"], "click", "fade");
  source(s, "MoT 2026 p.16 (97% of pre-consumer waste recycled: 58% upcycling, 39% downcycling) · p.36 (polyester T2T under-used)");
  s.addNotes(`TIME ≈ 1 min 15 s

The hierarchy builds top to bottom automatically.

SAY: "Our solutions follow the waste hierarchy — prevent first, reuse second, recycle third, recover energy fourth, landfill last."
"The key recommendation for Surat is chemical polyester-to-polyester recycling: the Ministry notes polyester T2T is under-used even though the technology exists — and Surat's waste is 90% polyester."
[CLICK] "We plan to the national benchmark: 58 percent upcycled, 39 percent downcycled, and only about 3 percent residue, which goes to cement kilns as fuel."`);

  // =================================================================== 14 FACILITIES
  s = newSlide("Content", "Solutions");
  tag(s, "13 · FACILITY NETWORK");
  s.addText(`${SUM.hubs_k} hubs, 8 segregation units, 41 collection points`, { placeholder: "title" });
  plate(s, "m06_proposed_facilities", MAPX, MAPY, MAPH);
  HUBS.forEach((h, i) => {
    const y = 1.98 + i * 0.52;
    txt(s, h.hub_no, { x: RX, y, w: 0.75, h: 0.45, fontFace: MONO, fontSize: 14, color: HOT, valign: "middle", bold: true }, `h${i} no`);
    txt(s, h.site.replace(/ \(.*\)/, ""), { x: RX + 0.75, y, w: 2.6, h: 0.45, fontSize: 16, color: PAPER, valign: "middle" }, `h${i} site`);
    txt(s, fmt(h.design_capacity_tpd) + " t/day", { x: RX + 3.3, y, w: RW - 3.3, h: 0.45, fontFace: MONO, fontSize: 14, color: GOLD, align: "right", valign: "middle" }, `h${i} cap`);
    step([`h${i} no`, `h${i} site`, `h${i} cap`], "after", "wipe");
  });
  s.addChart(pres.charts.LINE, [{ name: "km", labels: PM.map((p) => p.k_hubs), values: PM.map((p) => +p.avg_haul_km) }],
    { x: RX - 0.1, y: 4.15, w: RW + 0.15, h: 2.5, chartColors: [HX.gold], lineSize: 2, lineDataSymbol: "circle", lineDataSymbolSize: 8, showValue: true, dataLabelPosition: "t",
      dataLabelFormatCode: "0", valAxisHidden: true, showLegend: false, showTitle: true, title: "p-median: avg road-km per tonne vs number of hubs", ...axis, objectName: "pm chart" });
  step(["map"], "with", "fade"); step(["pm chart"], "click", "fade");
  source(s, "QGIS layout 06 · native:serviceareafromlayer on OSM roads (25 / 50 km) · road-distance p-median over 10 GIDC sites · t4, t5");
  s.addNotes(`TIME ≈ 1 min 15 s

SAY: "Three tiers of facilities. Forty-one collection points — one per industrial estate. Eight segregation-and-baling units — one per top-8 cluster. And regional recycling hubs."
"The coloured roads on the map are QGIS network service areas: every OpenStreetMap road you can reach within 25 kilometres (mint) and 50 kilometres (gold) of a hub."
(hub rows build) "The p-median model chose four hubs from ten candidate sites: ${hubsTxt}. Surat's hub is a 1,000-tonne-per-day recycling park, built in modules."
[CLICK] "Why four? Going from one to four hubs cuts average haul from 64 to 21 km; a fifth hub saves only 3 km more. That is the elbow."

IF ASKED about land — all four are existing GIDC / logistics zones; final siting needs a land-availability check.`);

  // =================================================================== 15 ROUTES
  s = newSlide("Content", "Solutions");
  tag(s, "14 · ROUTES");
  s.addText("Optimised routes on real roads", { placeholder: "title" });
  plate(s, "m07_optimised_routes", MAPX, MAPY, MAPH);
  const tiers = [
    ["TIER 1 · MILK-RUN", `Estates → segregation unit: TSP loops (2-opt) on OSRM; 10 t trucks, ~${SUM.t1_trips_day} trips/day`, HX.mint],
    ["TIER 2 · TRUNK", `Baled waste → hub: QGIS shortest paths on 64,211 OSM roads; 20 t trailers, ~${SUM.t2_trips_day} trips/day`, HX.gold],
    ["TIER 3 · RESIDUE", "~3% residue → cement kilns (Kovaya, Sanghipuram) for co-processing", HX.rose],
  ];
  tiers.forEach(([l, d, col], i) => {
    const y = 1.98 + i * 1.05;
    s.addShape(pres.shapes.LINE, { x: RX, y: y + 0.17, w: 0.5, h: 0, line: { color: col, width: 3, dashType: i === 2 ? "dash" : "solid" }, objectName: `r${i} swatch` });
    txt(s, l, { x: RX + 0.65, y, w: RW - 0.65, h: 0.32, fontFace: MONO, fontSize: 11, color: col, charSpacing: 1 }, `r${i} l`);
    txt(s, d, { x: RX + 0.65, y: y + 0.33, w: RW - 0.65, h: 0.68, fontSize: 14, color: PAPER, valign: "top" }, `r${i} d`);
    step([`r${i} swatch`, `r${i} l`, `r${i} d`], i === 0 ? "after" : "click", "wipe");
  });
  card(s, RX, 5.2, RW, 1.4, "save card", SURF, HX.hot);
  txt(s, [{ text: `−${Math.round(SUM.tonne_km_reduction_pct)}%`, options: { color: HX.hot, breakLine: true } },
    { text: "tonne-km of haulage vs. trucking it all to Panipat", options: { color: HX.text, fontFace: THEME.bodyFontFace, fontSize: 16 } }],
  { x: RX + 0.25, y: 5.25, w: RW - 0.45, h: 1.3, fontFace: THEME.headFontFace, fontSize: 44, valign: "middle" }, "save stat");
  step(["save card", "save stat"], "click", "fade");
  source(s, `QGIS layout 07 · native:shortestpathpointtolayer · QGIS and OSRM route lengths agree within ${valMeanAbs.toFixed(1)}% on average`);
  s.addNotes(`TIME ≈ 1 min 15 s

SAY: "Every line on this map follows real roads."
(Tier 1 appears) "Mint: small trucks run loops through each estate — the order is solved as a travelling-salesman problem."
[CLICK] "Gold: full trailers carry baled waste to the hub. These are QGIS shortest paths on the OpenStreetMap road graph — and we cross-checked them against the OSRM routing engine: the two agree within ${valMeanAbs.toFixed(1)} percent on average."
[CLICK] "Pink dashed: only the 3 percent residue goes to cement kilns."
[CLICK] "Net result: about 97 percent fewer tonne-kilometres than today's trips to Panipat. That is the headline number to remember."

IF ASKED about route accuracy — two independent engines (QGIS network analysis and OSRM) give the same distances; Phase 3 adds time windows and vehicle capacities (a full VRP).`);

  // =================================================================== 16 ROADMAP + LIVE
  pres.addSection({ title: "Delivery" });
  s = newSlide("Content", "Delivery", "push");
  tag(s, "15 · ROADMAP");
  s.addText("Twelve months from data to a working pilot", { placeholder: "title" });
  const phases = [
    ["0–2 m", "Verify", ["GPCB unit returns & Udyam NIC-13/14 extracts", "Field audit of 20–30 units", "Geocode every unit in QGIS"], HX.mint],
    ["2–4 m", "Analyse", ["Re-run the QGIS project on verified data", "Service areas by drive time", "Final top-8 ranking"], HX.gold],
    ["4–6 m", "Design", ["Hub land checks on GIDC plots", "VRP routing with time windows", "Cost-benefit per facility"], HX.hot],
    ["6–12 m", "Pilot", ["RH1 Sachin–Palsana module 1", "Buy-back contracts with recyclers", "Pickup tonnes logged to the live layer"], HX.rose],
  ];
  phases.forEach(([m, t, items, col], i) => {
    const x = 0.6 + i * 3.1;
    s.addShape(pres.shapes.OVAL, { x: x + 0.05, y: 2.05, w: 0.36, h: 0.36, fill: { color: INK }, line: { color: col, width: 2 }, objectName: `p${i} node` });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + 0.5, y: 2.23, w: 2.55, h: 0, line: { color: HX.edge, width: 1.25, dashType: "dash" }, objectName: `p${i} stitch` });
    txt(s, m, { x, y: 2.55, w: 2.8, h: 0.35, fontFace: MONO, fontSize: 12, color: col }, `p${i} m`);
    txt(s, t, { x, y: 2.88, w: 2.8, h: 0.6, fontFace: THEME.headFontFace, fontSize: 30, color: PAPER }, `p${i} t`);
    txt(s, items.map((it, j) => ({ text: it, options: { bullet: { indent: 14 }, breakLine: j < items.length - 1, paraSpaceAfter: 6 } })),
      { x, y: 3.55, w: 2.85, h: 1.85, fontSize: 14, color: MUTED, valign: "top" }, `p${i} items`);
    step([`p${i} node`, `p${i} m`, `p${i} t`, `p${i} items`].concat(i < 3 ? [`p${i} stitch`] : []), i === 0 ? "after" : "click", "fade");
  });
  card(s, 0.6, 5.55, 12.1, 1.1, "live card", SURF, HX.hot);
  s.addShape(pres.shapes.OVAL, { x: 0.88, y: 5.95, w: 0.22, h: 0.22, fill: { color: HOT }, line: { color: HOT }, objectName: "live dot" });
  txt(s, "LIVE NOW", { x: 1.22, y: 5.68, w: 1.6, h: 0.3, fontFace: MONO, fontSize: 11, color: HOT, charSpacing: 2, bold: true }, "live label");
  txt(s, `Air quality at all 15 clusters and 4 hubs refreshes every hour into the QGIS project (live/air_quality_latest.geojson). Snapshot ${obsTxt}: Surat PM2.5 ${liveSurat.pm2_5} µg/m³ (${liveSurat.naqi_pm25_band.toLowerCase()}).`,
    { x: 1.22, y: 5.98, w: 11.3, h: 0.62, fontSize: 14, color: PAPER, valign: "top" }, "live body");
  step(["live card", "live dot", "live label", "live body"], "click", "wipe");
  s.addNotes(`TIME ≈ 1 min

SAY: "Delivery in four phases over twelve months."
(Phase 1 appears) "Verify — replace our modelled cluster split with GPCB and Udyam data, and audit 20–30 units."
[CLICK] "Analyse — rerun the QGIS project on the verified data; it is fully scripted, so this takes days, not months."
[CLICK] "Design — check land, add time windows, cost each facility."
[CLICK] "Pilot — start with module one of the Surat hub, because Surat is 82 percent of the problem."
[CLICK] "And one part is already running: a live layer. Every hour a scheduled job pulls PM2.5 for every cluster and hub and pushes it into the project — open the QGIS file and that layer reloads itself. Burning of unsorted fabric waste shows up first as particulate pollution, so this is the problem's live pulse."

NOTE: the numbers in the orange band are a snapshot from when the deck was built (${obsTxt}). For the current value, open qgis/Gujarat_Fabric_Waste_GIS.qgz or live/air_quality_latest.geojson on GitHub.`);

  // =================================================================== 17 CLOSE
  s = newSlide("Cover", "Delivery", "fade");
  plate(s, "bare_live_air_quality", 7.15, 0.95, 5.0, "close map");
  const bands = ["Good", "Satisfactory", "Moderately polluted", "Poor"];
  bands.forEach((b, i) => {
    const x = 7.15 + i * 1.5;
    s.addShape(pres.shapes.OVAL, { x, y: 6.1, w: 0.16, h: 0.16, fill: { color: BAND[b] }, line: { color: BAND[b] }, objectName: `band${i} dot` });
    txt(s, b, { x: x + 0.22, y: 6.04, w: 1.28, h: 0.28, fontSize: 10, color: MUTED, valign: "middle" }, `band${i} label`);
  });
  txt(s, `LIVE · PM2.5 BANDS (CPCB NAQI) · SNAPSHOT ${obsTxt.toUpperCase()} · REFRESHES HOURLY`, { x: 7.15, y: 6.4, w: 6.0, h: 0.28, fontFace: MONO, fontSize: 8.5, color: HOT, charSpacing: 1 }, "live caption");
  tag(s, "16 · TAKEAWAYS");
  s.addText("Recycle it where it's born", { placeholder: "title" });
  s.addText("Surat makes 82% of Gujarat's fabric waste. Four hubs on real roads would cut today's 1,164-km haul to Panipat by 97% — and the project keeps a live watch on the air around every hotspot.", { placeholder: "body" });
  txt(s, "THANK YOU  ·  QUESTIONS", { x: 0.6, y: 6.45, w: 6, h: 0.4, fontFace: MONO, fontSize: 13, color: GOLD, charSpacing: 2 }, "thanks");
  step(["close map"], "after", "fade"); step(["band0 dot", "band0 label", "band1 dot", "band1 label", "band2 dot", "band2 label", "band3 dot", "band3 label", "live caption"], "after", "fade");
  step(["thanks"], "click", "fade");
  s.addNotes(`TIME ≈ 45 s, then questions.

The map on the right is the live QGIS layer: each dot is a cluster or hub coloured by its PM2.5 band at ${obsTxt} (worst cluster then: ${liveWorst.name}, ${liveWorst.pm2_5} µg/m³).

SAY: "Three things to remember. One — Surat alone is 82 percent of Gujarat's fabric waste: fix Surat and you fix the state. Two — India already recycles almost all of this waste; the waste is in the distance, over a thousand kilometres. Three — four hubs on Gujarat's own roads cut that haulage by 97 percent, and the project keeps watching the air around every hotspot, live, every hour."
[CLICK] "Thank you — happy to take questions."

LIKELY QUESTIONS
• Data reliability → slide 4: green = official, gold = derived, blue = open data, orange = live, pink = modelled; Phase 1 verifies the pink parts.
• Is the live data real? → Yes, fetched hourly from the CAMS atmospheric model via Open-Meteo; it is model data on a ~40 km grid, not a CPCB monitor.
• Can we see the GIS? → qgis/Gujarat_Fabric_Waste_GIS.qgz opens in QGIS 3.34+; the map book PDF has all 10 maps.
• Cost → not costed yet; Phase 3 delivers cost-benefit per facility.
• Post-consumer waste? → Out of scope; this study covers factory (pre-consumer) waste, 42% of the national total.`);

  // ---------------- write
  await pres.writeFile({ fileName: OUT });
  fs.writeFileSync(path.join(path.dirname(OUT), "animations.json"), JSON.stringify(ANIM, null, 1));
  const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");
  await applyTheme(OUT, THEME);
  console.log("Wrote", OUT, "slides:", slideNo);
})();
