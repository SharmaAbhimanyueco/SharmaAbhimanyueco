// Builds presentation/Gujarat_Fabric_Waste_GIS_Project.pptx (17 slides)
// Run from project root:  node presentation/build_deck.js
// Requires: pptxgenjs, react, react-dom, react-icons, sharp
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const md = require("react-icons/md");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "presentation", "Gujarat_Fabric_Waste_GIS_Project.pptx");
const MAP = (f) => path.join(ROOT, "outputs", "maps", f);
const csv = (f) => {
  const [h, ...rows] = fs.readFileSync(path.join(ROOT, "outputs", "tables", f), "utf8").trim().split("\n");
  const parse = (l) => l.match(/("([^"]*)"|[^,]*)(,|$)/g).slice(0, -1).map((c) => c.replace(/,$/, "").replace(/^"|"$/g, ""));
  const keys = parse(h);
  return rows.map((r) => Object.fromEntries(parse(r).map((v, i) => [keys[i], v])));
};

const THEME = {
  name: "Indigo Madder",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B1B1B", lt1: "FFFFFF", dk2: "1F2A44", lt2: "F3F4F6",
    accent1: "1F2A44", accent2: "D1495B", accent3: "EDA93B", accent4: "00798C",
    accent5: "6B7280", accent6: "8D6A9F", hlink: "00798C", folHlink: "8D6A9F",
  },
};
const HEX = { indigo: "1F2A44", madder: "D1495B", saffron: "EDA93B", teal: "00798C", muted: "6B7280", grid: "E5E7EB" };

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "GIS-Based Fabric Waste Hotspot Identification and Optimal Waste Management Planning in Gujarat";
  pres.subject = "Project plan & preliminary analysis";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  // ---------------- Layouts
  pres.defineSlideMaster({
    title: "Title Dark",
    background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.7, w: 11.9, h: 2.2, fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 4.1, w: 11.9, h: 1.2, fontSize: 18, color: "CADCFC", valign: "top", align: "left" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Content",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 12.3, h: 0.8, fontFace: THEME.headFontFace, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: { text: "GIS Fabric Waste Planning · Gujarat", options: { x: 0.5, y: 7.05, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.33, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });

  const content = (title, section) => {
    const s = pres.addSlide({ masterName: "Content", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    return s;
  };
  const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 });
  const card = (s, x, y, w, h, fill = C.background2, name = "card") =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.08, objectName: name });
  const iconCircle = async (s, Comp, x, y, d, fill, name) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + " circle" });
    s.addImage({ data: await icon(Comp, "FFFFFF"), x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, objectName: name + " icon", altText: name });
  };
  const mapImg = (s, file, alt, x = 0.5, y = 1.2, h = 5.75, ratio = 1.161) =>
    s.addImage({ path: MAP(file), x, y, w: h * ratio, h, objectName: "map", altText: alt,
      shadow: { type: "outer", color: "000000", opacity: 0.10, blur: 8, offset: 2, angle: 90 } });
  const bulletList = (s, items, x, y, w, h, size = 15) =>
    s.addText(items.map((t, i) => {
      const parts = Array.isArray(t) ? t : [t];
      return parts.map((p, j) => ({ text: typeof p === "string" ? p : p.text,
        options: { ...(typeof p === "string" ? {} : p.options), bullet: j === 0 ? { indent: 15 } : undefined,
          breakLine: j === parts.length - 1 && i < items.length - 1, paraSpaceAfter: 8 } }));
    }).flat(), { x, y, w, h, fontSize: size, color: C.text1, valign: "top", isTextBox: true, margin: 0 });
  const axis = { catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, dataLabelColor: HEX.indigo,
    titleFontFace: "+mn-lt", titleColor: HEX.indigo, titleFontSize: 13, valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" },
    catAxisLineShow: false, valAxisLineShow: false };

  const rank = csv("t1_cluster_ranking.csv");
  const buf = csv("t3_buffer_analysis.csv");
  const pm = csv("t4_pmedian_location_allocation.csv");
  const hubs = csv("t5_proposed_recycling_hubs.csv");
  const short = (n) => n.split(" (")[0].replace(/-/g, "–");

  // ================= 1 Title
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Introduction" });
  s.addText("GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning in Gujarat", { placeholder: "title" });
  s.addText("Project plan · preliminary spatial analysis · proposed facility & route network (QGIS)", { placeholder: "body" });
  s.addText([{ text: "573 t/day", options: { bold: true, color: HEX.saffron } }, { text: "  estimated fabric waste across 15 textile clusters", options: { color: "FFFFFF" } }],
    { x: 0.7, y: 5.6, w: 11.9, h: 0.5, fontSize: 18, isTextBox: true, margin: 0 });
  s.addImage({ data: await icon(fa.FaMapMarkedAlt, "EDA93B"), x: 0.7, y: 0.7, w: 0.75, h: 0.75, objectName: "title icon", altText: "Map icon" });
  s.addNotes("Introduce the project: a GIS (QGIS) decision-support system to find where Gujarat's textile and fabric waste is generated, rank the biggest contributors, and design a collection, recycling and routing network.");

  // ================= 2 Context
  s = content("Gujarat's textile boom leaves a fabric waste problem behind", "Introduction");
  const stats = [["573", "t/day fabric waste (est.)"], ["1.72 L", "tonnes per year"], ["15", "textile clusters mapped"], ["85%", "from the top-8 hotspots"]];
  stats.forEach(([v, l], i) => {
    const x = 0.5 + i * 3.13;
    card(s, x, 1.35, 2.9, 1.75, C.background2, "stat card " + (i + 1));
    s.addText(v, { x: x + 0.25, y: 1.45, w: 2.4, h: 0.95, fontSize: 44, bold: true, color: i === 3 ? C.accent2 : C.text2, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(l, { x: x + 0.25, y: 2.4, w: 2.5, h: 0.5, fontSize: 14, color: C.accent5, margin: 0, isTextBox: true });
  });
  s.addText("Why it matters", { x: 0.5, y: 3.45, w: 6, h: 0.4, fontSize: 20, bold: true, color: C.text2, margin: 0, isTextBox: true });
  bulletList(s, [
    "Surat (synthetics) and Ahmedabad (denim/cotton) are among India's largest textile hubs – fents, rags, cutting waste and dye-house rejects pile up in open plots and drains",
    "Most pre-consumer waste is handled informally: open burning, dumping or low-value sale to rag dealers",
    "No state-level spatial inventory exists – planners cannot see where waste concentrates or where facilities should go",
  ], 0.5, 3.95, 7.4, 3.0, 15);
  const types = [["Spinning", "soft/hard waste, comber noil", HEX.teal], ["Weaving", "selvedge, yarn waste, fents", HEX.indigo], ["Processing", "misprints, rejects, cut-offs", HEX.madder], ["Garmenting", "cutting-room waste (12–15%)", HEX.saffron]];
  s.addText("Waste streams", { x: 8.4, y: 3.45, w: 4.4, h: 0.4, fontSize: 20, bold: true, color: C.text2, margin: 0, isTextBox: true });
  types.forEach(([t, d, col], i) => {
    const y = 3.95 + i * 0.75;
    s.addShape(pres.shapes.OVAL, { x: 8.4, y: y + 0.08, w: 0.42, h: 0.42, fill: { color: col }, line: { color: col }, objectName: t + " dot" });
    s.addText([{ text: t, options: { bold: true, breakLine: true } }, { text: d, options: { color: HEX.muted, fontSize: 13 } }],
      { x: 9.0, y, w: 3.8, h: 0.62, fontSize: 15, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addNotes("Figures are planning-stage estimates from activity-based waste factors (see methodology). They will be replaced with GPCB, DIC and MSME Udyam data in the final phase.");

  // ================= 3 Objectives
  s = content("Six project objectives", "Introduction");
  const objs = [
    [fa.FaFire, "Hotspot mapping", "Map every major textile & fabric waste-generating location in Gujarat"],
    [fa.FaSortAmountDown, "Top 5–8 contributors", "Rank locations by estimated waste and a composite hotspot index"],
    [fa.FaLayerGroup, "Spatial analysis", "Kernel density, Getis-Ord Gi*, buffer and proximity analysis"],
    [fa.FaRecycle, "Management solutions", "Collection points, segregation units, recycling hubs, reuse, co-processing"],
    [fa.FaRoute, "Optimal routing", "Least-distance collection and transport routes to the facilities"],
    [fa.FaMap, "Final GIS outputs", "Thematic maps, attribute tables and a QGIS project for decision-makers"],
  ];
  const ocol = [HEX.madder, HEX.saffron, HEX.indigo, HEX.teal, HEX.indigo, HEX.madder];
  for (let i = 0; i < 6; i++) {
    const [I, t, d] = objs[i];
    const x = 0.5 + (i % 3) * 4.15, y = 1.4 + Math.floor(i / 3) * 2.8;
    card(s, x, y, 3.9, 2.5, C.background2, "objective " + (i + 1));
    await iconCircle(s, I, x + 0.3, y + 0.3, 0.8, ocol[i], t);
    s.addText(`${i + 1}. ${t}`, { x: x + 0.3, y: y + 1.2, w: 3.4, h: 0.45, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true });
    s.addText(d, { x: x + 0.3, y: y + 1.65, w: 3.4, h: 0.75, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  }

  // ================= 4 Study area & data
  pres.addSection({ title: "Approach" });
  s = content("Study area and data inventory", "Approach");
  mapImg(s, "m01_waste_generating_locations.png", "Gujarat districts with textile clusters", 0.5, 1.2, 4.6);
  s.addText("Gujarat · 34 districts · 1.96 lakh km² · CRS WGS84 / UTM 43N", { x: 0.5, y: 6.0, w: 5.4, h: 0.6, fontSize: 13, color: C.accent5, margin: 0, isTextBox: true });
  const dataRows = [
    ["Layer", "Source", "Status"],
    ["District boundaries", "Census / DataMeet (GeoJSON)", "In hand"],
    ["Textile clusters & estates", "GIDC, DIC, Textile Commissioner", "Indicative"],
    ["Production by activity", "MSME Udyam, SITRA/ATIRA reports", "Indicative"],
    ["Waste factors", "Literature, field audit", "To validate"],
    ["Road network", "OpenStreetMap (NH/SH/MDR)", "Phase 2"],
    ["Recyclers & cement kilns", "GPCB, CPCB co-processing list", "Partial"],
    ["Land use / GIDC plots", "Bhuvan LULC, GIDC", "Phase 2"],
  ];
  s.addTable(dataRows.map((r, i) => r.map((c, j) => ({ text: c, options: {
    bold: i === 0, color: i === 0 ? "FFFFFF" : (j === 2 ? (c === "In hand" ? HEX.teal : c === "Indicative" || c === "Partial" ? "B7791F" : HEX.madder) : HEX.indigo),
    fill: { color: i === 0 ? HEX.indigo : (i % 2 ? "FFFFFF" : "F3F4F6") } } }))),
    { x: 6.2, y: 1.3, w: 6.6, colW: [2.3, 2.9, 1.4], fontSize: 13, fontFace: "Calibri", rowH: 0.52, border: { type: "solid", color: "E5E7EB", pt: 0.75 }, valign: "middle" });
  s.addNotes("Every analysis step reads these layers from data/raw. Swapping indicative values for verified data regenerates all maps and tables.");

  // ================= 5 Methodology
  s = content("Methodology: from industrial data to an optimised waste network", "Approach");
  const steps = [
    [fa.FaDatabase, "Data", "Clusters, estates, production, boundaries"],
    [fa.FaCalculator, "Estimate", "Waste = Σ throughput × waste factor"],
    [fa.FaChartBar, "Rank", "Composite Fabric Waste Hotspot Index"],
    [fa.FaFire, "Hotspots", "KDE + Getis-Ord Gi* + buffers"],
    [fa.FaIndustry, "Site", "p-median location-allocation of hubs"],
    [fa.FaRoute, "Route", "TSP milk-runs + trunk routes"],
    [fa.FaMap, "Outputs", "Thematic maps & QGIS project"],
  ];
  for (let i = 0; i < steps.length; i++) {
    const [I, t, d] = steps[i];
    const x = 0.5 + i * 1.78;
    await iconCircle(s, I, x + 0.37, 1.6, 0.9, i < 4 ? HEX.indigo : HEX.teal, t);
    if (i < steps.length - 1) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 1.42, y: 1.9, w: 0.42, h: 0.3, fill: { color: "C7CBD1" }, line: { color: "C7CBD1" }, objectName: "arrow " + i });
    s.addText(t, { x, y: 2.65, w: 1.65, h: 0.4, fontSize: 16, bold: true, color: C.text2, align: "center", margin: 0, isTextBox: true });
    s.addText(d, { x, y: 3.05, w: 1.65, h: 0.9, fontSize: 12, color: C.text1, align: "center", valign: "top", margin: 0, isTextBox: true });
  }
  card(s, 0.5, 4.35, 12.3, 2.4, C.background2, "tools card");
  s.addText("QGIS tools & plugins mapped to each step", { x: 0.8, y: 4.5, w: 11.7, h: 0.4, fontSize: 17, bold: true, color: C.text2, margin: 0, isTextBox: true });
  bulletList(s, [
    [{ text: "Density: ", options: { bold: true } }, "Heatmap (Kernel Density Estimation), Raster Calculator, Zonal Statistics"],
    [{ text: "Hotspots: ", options: { bold: true } }, "Hotspot Analysis plugin (Getis-Ord Gi*), Buffer, Distance Matrix, Join by Location"],
    [{ text: "Facilities & routes: ", options: { bold: true } }, "QNEAT3 / ORS Tools on OSM roads, Network Analysis – Shortest Path & Service Area, Location-allocation (p-median)"],
  ], 0.8, 5.0, 11.7, 1.7, 14);

  // ================= 6 Waste estimation
  s = content("Estimating waste: activity-based factors and a composite index", "Approach");
  s.addText("Waste (t/day) = Σ throughput(activity) × waste factor", { x: 0.5, y: 1.3, w: 6.2, h: 0.5, fontSize: 18, bold: true, color: C.accent2, margin: 0, isTextBox: true });
  s.addTable([["Activity", "Waste factor", "Typical waste"], ["Spinning", "6%", "Soft/hard waste, noil"], ["Weaving", "2%", "Selvedge, fents"], ["Processing", "3.5%", "Misprints, rejects"], ["Garmenting", "15%", "Cutting waste"]]
    .map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0, color: i === 0 ? "FFFFFF" : HEX.indigo, fill: { color: i === 0 ? HEX.indigo : (i % 2 ? "FFFFFF" : "F3F4F6") } } }))),
    { x: 0.5, y: 1.95, w: 6.2, colW: [1.8, 1.6, 2.8], fontSize: 14, fontFace: "Calibri", rowH: 0.45, border: { type: "solid", color: "E5E7EB", pt: 0.75 } });
  s.addText("Fabric Waste Hotspot Index (FWHI, 0–100)", { x: 0.5, y: 4.45, w: 6.2, h: 0.4, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true });
  const wts = [["Waste volume", 60, HEX.madder], ["No. of units (log)", 15, HEX.indigo], ["Hard-to-recycle share", 15, HEX.saffron], ["Recycling capacity gap", 10, HEX.teal]];
  let wx = 0.5;
  wts.forEach(([l, v, col]) => {
    const w = 6.2 * v / 100;
    s.addShape(pres.shapes.RECTANGLE, { x: wx, y: 5.0, w, h: 0.45, fill: { color: col }, line: { color: "FFFFFF", width: 1 }, objectName: l + " weight" });
    s.addText(`${v}%`, { x: wx, y: 5.0, w, h: 0.45, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    wx += w;
  });
  s.addText(wts.map(([l, v, col], i) => ({ text: `■ ${l}   `, options: { color: col, breakLine: i === 1 } })),
    { x: 0.5, y: 5.6, w: 6.2, h: 0.7, fontSize: 13, margin: 0, isTextBox: true });
  const top8 = rank.slice(0, 8);
  s.addChart(pres.charts.BAR, [
    { name: "Spinning", labels: top8.map((r) => short(r.cluster)), values: top8.map((r) => +r.spinning_waste_tpd) },
    { name: "Weaving", labels: top8.map((r) => short(r.cluster)), values: top8.map((r) => +r.weaving_waste_tpd) },
    { name: "Processing", labels: top8.map((r) => short(r.cluster)), values: top8.map((r) => +r.processing_waste_tpd) },
    { name: "Garmenting", labels: top8.map((r) => short(r.cluster)), values: top8.map((r) => +r.garment_waste_tpd) },
  ], { x: 7.1, y: 1.25, w: 5.7, h: 5.6, barDir: "bar", barGrouping: "stacked", catAxisOrientation: "maxMin", chartColors: [HEX.teal, HEX.indigo, HEX.madder, HEX.saffron],
    showTitle: true, title: "Top-8 clusters: estimated waste by activity (t/day)", showLegend: true, legendPos: "b", legendFontFace: "+mn-lt", legendFontSize: 11, legendColor: HEX.muted, ...axis, objectName: "waste by activity chart" });
  s.addNotes("Waste factors are pre-consumer loss rates from industry literature; they will be calibrated with a field waste audit of 20–30 units.");

  // ================= 7 Map 1
  pres.addSection({ title: "Hotspot analysis" });
  s = content("Waste is generated across 15 clusters and 41 industrial estates", "Hotspot analysis");
  mapImg(s, "m01_waste_generating_locations.png", "Map of textile waste generating locations in Gujarat");
  s.addText("What the map shows", { x: 7.8, y: 1.3, w: 5, h: 0.4, fontSize: 20, bold: true, color: C.text2, margin: 0, isTextBox: true });
  bulletList(s, [
    "Two mega-clusters dominate: Surat (176 t/day) and Ahmedabad (130 t/day) generate 53% of the state's fabric waste",
    "A dense south-Gujarat belt runs along NH48: Vapi – Navsari – Surat – Bharuch",
    "Saurashtra hotspots: Jetpur printing and Rajkot hosiery; Kutch has large integrated home-textile units",
    "North Gujarat (Kalol, Kadi, Himmatnagar) is spinning-led – smaller, easier-to-recycle waste",
  ], 7.8, 1.85, 5.0, 4.9, 15);

  // ================= 8 Map 2 KDE
  s = content("Kernel density shows two dominant waste concentration zones", "Hotspot analysis");
  mapImg(s, "m02_kernel_density_hotspots.png", "Kernel density heat map of fabric waste", 0.5, 1.2, 5.6, 1.287);
  card(s, 8.0, 1.3, 4.8, 1.5, C.background2, "kde stat");
  s.addText([{ text: "2", options: { fontSize: 44, bold: true, color: HEX.madder, fontFace: THEME.headFontFace } }, { text: "  peak density zones", options: { fontSize: 16, color: HEX.indigo } }],
    { x: 8.25, y: 1.4, w: 4.4, h: 0.8, margin: 0, isTextBox: true });
  s.addText("Surat–Sachin–Palsana and Narol–Vatva–Odhav", { x: 8.25, y: 2.2, w: 4.4, h: 0.45, fontSize: 14, color: C.accent5, margin: 0, isTextBox: true });
  bulletList(s, [
    "Gaussian kernel, 25 km bandwidth, 3 km grid, weighted by estate-level waste",
    "Secondary warm zones: Vapi, Ankleshwar, Jetpur–Rajkot and Anjar",
    "Density surface guides where collection points must be densest",
    "QGIS: Processing › Interpolation › Heatmap (KDE), weight field = waste_tpd",
  ], 8.0, 3.1, 4.8, 3.6, 15);

  // ================= 9 Gi*
  s = content("Getis-Ord Gi*: south Gujarat is a significant hot spot", "Hotspot analysis");
  mapImg(s, "m03_getis_ord_district_hotspots.png", "Getis-Ord Gi* district hotspot map");
  s.addTable([["District", "Waste t/day", "Gi* z", "Class"], ["Bharuch", "30.5", "2.22", "Hot 95%"], ["Surat", "176.0", "1.79", "Hot 90%"], ["Navsari", "17.0", "1.79", "Hot 90%"], ["Ahmedabad", "130.0", "0.59", "n.s."]]
    .map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0, color: i === 0 ? "FFFFFF" : HEX.indigo, fill: { color: i === 0 ? HEX.indigo : (i % 2 ? "FFFFFF" : "F3F4F6") } } }))),
    { x: 7.8, y: 1.3, w: 5.0, colW: [1.5, 1.3, 0.9, 1.3], fontSize: 14, fontFace: "Calibri", rowH: 0.45, border: { type: "solid", color: "E5E7EB", pt: 0.75 } });
  bulletList(s, [
    "Gi* tests whether high-waste districts sit next to other high-waste districts",
    "The Bharuch–Surat–Navsari corridor is a true regional cluster – one shared hub can serve it",
    "Ahmedabad is a large but isolated peak (neighbours are low) – it needs its own dedicated hub",
  ], 7.8, 3.85, 5.0, 3.0, 15);

  // ================= 10 Top 8
  s = content("Top 8 major contributors to fabric waste in Gujarat", "Hotspot analysis");
  mapImg(s, "m04_top8_major_contributors.png", "Map of top 8 fabric waste contributing locations", 0.5, 1.2, 5.0);
  s.addTable([["#", "Location", "t/day", "Share", "FWHI"], ...top8.map((r) => [r.rank, short(r.cluster), (+r.waste_tpd).toFixed(1), r.share_pct + "%", (+r.FWHI).toFixed(0)])]
    .map((r, i) => r.map((c, j) => ({ text: String(c), options: { bold: i === 0 || j === 1 && i <= 2, align: j === 1 ? "left" : "center",
      color: i === 0 ? "FFFFFF" : (i <= 2 && j === 0 ? HEX.madder : HEX.indigo), fill: { color: i === 0 ? HEX.indigo : (i % 2 ? "FFFFFF" : "F3F4F6") } } }))),
    { x: 6.55, y: 1.3, w: 6.25, colW: [0.45, 2.9, 0.95, 0.95, 1.0], fontSize: 14, fontFace: "Calibri", rowH: 0.5, border: { type: "solid", color: "E5E7EB", pt: 0.75 }, valign: "middle" });
  s.addText([{ text: "Top-8 = 85% ", options: { bold: true, color: HEX.madder } }, { text: "of state fabric waste. Jetpur ranks high despite lower volume: 100% dyed/printed waste and zero recycling capacity.", options: { color: HEX.indigo } }],
    { x: 6.55, y: 5.95, w: 6.25, h: 0.85, fontSize: 14, margin: 0, isTextBox: true, valign: "top" });

  // ================= 11 Buffer & proximity
  s = content("25 km around the top 8 captures 79% of all fabric waste", "Hotspot analysis");
  mapImg(s, "m05_buffer_proximity_analysis.png", "Buffer rings around top 8 hotspots");
  s.addChart(pres.charts.BAR, [{ name: "Share of state waste", labels: buf.map((b) => b.buffer_km + " km"), values: buf.map((b) => +b.pct_of_state_waste) }],
    { x: 7.8, y: 1.25, w: 5.0, h: 3.0, barDir: "col", chartColors: ["E4572E", "F9B97A", "F5D6AE"], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"',
      showTitle: true, title: "Waste captured within buffer (%)", showLegend: false, valAxisMaxVal: 100, valAxisHidden: true, ...axis, objectName: "buffer chart" });
  bulletList(s, [
    "10 km: 52% of waste in just 2,448 km² – ideal for collection-point siting",
    "25 km: 79% – recommended service radius for segregation & baling units",
    "50 km: 91% – the remainder is scattered spinning waste, served by trunk routes",
  ], 7.8, 4.5, 5.0, 2.4, 15);

  // ================= 12 Solutions
  pres.addSection({ title: "Solutions" });
  s = content("Waste management solutions follow the textile waste hierarchy", "Solutions");
  const sol = [
    [md.MdOutlineFactory, "Reduce at source", "Cutting-plan optimisation (CAD markers), right-first-time dyeing, fent-reduction targets in GIDC units", HEX.indigo],
    [fa.FaTshirt, "Reuse", "Fents & offcuts to rag markets, patchwork, MSME upcycling (bags, mats), NGO/SHG stitching units", HEX.teal],
    [fa.FaRecycle, "Recycle", "Mechanical shredding to recycled fibre/yarn (Panipat model); PET-polyester chemical recycling; cotton to paper/insulation", HEX.madder],
    [fa.FaBurn, "Co-process", "Mixed, contaminated residue as RDF in cement kilns (Ambuja Kodinar, UltraTech Kovaya, Sanghi)", HEX.saffron],
    [fa.FaTrashAlt, "Safe disposal", "Last resort: secured landfill only for chemically contaminated sludge-laden waste (GPCB TSDF)", HEX.muted],
  ];
  for (let i = 0; i < sol.length; i++) {
    const [I, t, d, col] = sol[i];
    const y = 1.3 + i * 1.1;
    await iconCircle(s, I, 0.5, y, 0.8, col, t);
    s.addText(t, { x: 1.55, y, w: 2.6, h: 0.8, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
    s.addText(d, { x: 4.2, y, w: 5.0, h: 0.85, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  card(s, 9.6, 1.3, 3.2, 5.45, C.text2, "target card");
  s.addText("Target fate of 573 t/day", { x: 9.85, y: 1.5, w: 2.8, h: 0.5, fontSize: 16, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
  [["40%", "Mechanical recycling"], ["25%", "Reuse / upcycling"], ["15%", "Chemical recycling"], ["15%", "Co-processing"], ["≤5%", "Landfill"]].forEach(([v, l], i) => {
    s.addText([{ text: v, options: { fontSize: 26, bold: true, color: HEX.saffron, fontFace: THEME.headFontFace, breakLine: true } }, { text: l, options: { fontSize: 13, color: "E5E7EB" } }],
      { x: 9.85, y: 2.1 + i * 0.9, w: 2.8, h: 0.85, margin: 0, isTextBox: true, valign: "top" });
  });

  // ================= 13 Facilities
  s = content("Proposed network: 4 hubs, 8 segregation units, 41 points", "Solutions");
  mapImg(s, "m06_proposed_facilities.png", "Proposed facilities map");
  s.addTable([["Hub", "Site", "Load t/d", "Capacity"], ...hubs.map((h) => [h.hub_no, h.site.replace(/ \(.*\)/, ""), (+h.assigned_tpd).toFixed(0), h.design_capacity_tpd + " t/d"])]
    .map((r, i) => r.map((c, j) => ({ text: String(c), options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : (j === 0 ? HEX.madder : HEX.indigo), fill: { color: i === 0 ? HEX.indigo : (i % 2 ? "FFFFFF" : "F3F4F6") } } }))),
    { x: 7.8, y: 1.3, w: 5.0, colW: [0.7, 2.1, 1.0, 1.2], fontSize: 13, fontFace: "Calibri", rowH: 0.45, border: { type: "solid", color: "E5E7EB", pt: 0.75 } });
  const pmRow = (k) => pm.find((p) => +p.k_hubs === k);
  s.addChart(pres.charts.LINE, [{ name: "Avg haul km", labels: pm.map((p) => p.k_hubs + " hubs"), values: pm.map((p) => +p.avg_haul_km) }],
    { x: 7.7, y: 3.75, w: 5.1, h: 2.4, chartColors: [HEX.indigo], lineSize: 2, lineDataSymbol: "circle", lineDataSymbolSize: 7, showValue: true, dataLabelPosition: "t",
      showTitle: true, title: "p-median: avg haul distance (km) vs hubs", showLegend: false, valAxisHidden: true, ...axis, objectName: "pmedian chart" });
  s.addText(`4 hubs is the elbow: haul falls from ${pmRow(1).avg_haul_km} km (1 hub) to ${pmRow(4).avg_haul_km} km; a 5th hub saves only ${(pmRow(4).avg_haul_km - pmRow(5).avg_haul_km).toFixed(1)} km`,
    { x: 7.8, y: 6.2, w: 5.0, h: 0.65, fontSize: 13, color: C.accent5, margin: 0, isTextBox: true, valign: "top" });

  // ================= 14 Routes
  s = content("Optimised three-tier collection and transport routes", "Solutions");
  mapImg(s, "m07_optimised_routes.png", "Optimised waste transport routes map");
  const tiers = [
    ["Tier 1 · Milk-run collection", "Estates → segregation unit; nearest-neighbour + 2-opt TSP; 10 t trucks, 57 trips/day", HEX.teal],
    ["Tier 2 · Trunk transport", "Baled waste → regional hub; 20 t trailers on NH48 / NH47 / NH27; 36 trips/day", HEX.indigo],
    ["Tier 3 · Residue to kiln", "~15% non-recyclable residue → cement kiln co-processing; ~28 trips/week", HEX.muted],
  ];
  tiers.forEach(([t, d, col], i) => {
    const y = 1.3 + i * 1.45;
    card(s, 7.8, y, 5.0, 1.25, C.background2, t);
    s.addShape(pres.shapes.OVAL, { x: 8.0, y: y + 0.42, w: 0.4, h: 0.4, fill: { color: col }, line: { color: col }, objectName: t + " dot" });
    s.addText([{ text: t, options: { bold: true, fontSize: 16, color: HEX.indigo, breakLine: true } }, { text: d, options: { fontSize: 13, color: "1B1B1B" } }],
      { x: 8.6, y: y + 0.1, w: 4.05, h: 1.05, margin: 0, isTextBox: true, valign: "middle" });
  });
  s.addText([{ text: "−78% ", options: { bold: true, color: HEX.madder, fontSize: 28, fontFace: THEME.headFontFace } }, { text: "average haul distance vs. a single central facility", options: { color: HEX.indigo, fontSize: 14 } }],
    { x: 7.8, y: 5.75, w: 5.0, h: 1.0, margin: 0, isTextBox: true, valign: "middle" });
  s.addNotes("Distances use straight-line × 1.3 road circuity at the planning stage. Phase 2 replaces this with OSM road-network routing (QNEAT3 / ORS Tools) and adds time windows and vehicle capacity (VRP).");

  // ================= 15 Roadmap
  pres.addSection({ title: "Delivery" });
  s = content("Implementation roadmap", "Delivery");
  const phases = [
    ["Phase 1", "Month 0–2", "Data & validation", ["Collect GPCB / DIC / Udyam unit data", "Field waste audit of 20–30 units", "Geocode estates in QGIS"], HEX.indigo],
    ["Phase 2", "Month 2–4", "GIS analysis", ["Re-run KDE, Gi*, buffers on verified data", "OSM road network & service areas", "Final top-8 ranking"], HEX.teal],
    ["Phase 3", "Month 4–6", "Network design", ["Location-allocation of hubs on GIDC land", "VRP routing with time windows", "Cost-benefit per facility"], HEX.saffron],
    ["Phase 4", "Month 6–12", "Pilot & scale", ["Pilot in Surat (RH1) + Ahmedabad (RH2)", "EPR / buy-back with recyclers", "Web-GIS dashboard"], HEX.madder],
  ];
  phases.forEach(([p, m, t, items, col], i) => {
    const x = 0.5 + i * 3.13;
    s.addShape(pres.shapes.OVAL, { x: x + 1.2, y: 1.35, w: 0.5, h: 0.5, fill: { color: col }, line: { color: col }, objectName: p + " node" });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + 1.75, y: 1.6, w: 2.6, h: 0, line: { color: "C7CBD1", width: 2, dashType: "dash" }, objectName: p + " connector" });
    card(s, x, 2.1, 2.9, 3.9, C.background2, p + " card");
    s.addText([{ text: p, options: { bold: true, color: col, breakLine: true } }, { text: m, options: { color: HEX.muted, fontSize: 13 } }],
      { x: x + 0.25, y: 2.25, w: 2.4, h: 0.75, fontSize: 18, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.25, y: 3.0, w: 2.4, h: 0.45, fontSize: 17, bold: true, color: C.text2, margin: 0, isTextBox: true });
    bulletList(s, items, x + 0.25, 3.6, 2.45, 3.0, 14);
  });

  // ================= 16 Outcomes
  s = content("Expected outcomes and impact", "Delivery");
  const outc = [
    [fa.FaMapMarkedAlt, "State hotspot atlas", "First spatial inventory of fabric waste in Gujarat: 7 thematic maps + attribute tables"],
    [fa.FaRecycle, "≥ 80% diversion", "Of 1.72 lakh t/yr diverted from dumping & burning to reuse, recycling and co-processing"],
    [fa.FaTruck, "−78% haul distance", "4-hub p-median network vs single facility; fewer truck-km, lower diesel & CO₂"],
    [fa.FaUsers, "Green jobs", "Sorting, baling and upcycling jobs at 8 segregation units and 4 hubs"],
    [fa.FaBalanceScale, "Policy support", "Evidence for GPCB, GIDC and Textile Dept on EPR and recycling-park siting"],
    [fa.FaCoins, "Circular value", "Recycled fibre feeds back to Surat & Ahmedabad spinning – cuts virgin-fibre demand"],
  ];
  for (let i = 0; i < outc.length; i++) {
    const [I, t, d] = outc[i];
    const x = 0.5 + (i % 2) * 6.25, y = 1.35 + Math.floor(i / 2) * 1.85;
    await iconCircle(s, I, x, y, 0.85, i % 2 ? HEX.teal : HEX.madder, t);
    s.addText(t, { x: x + 1.1, y, w: 4.9, h: 0.45, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true });
    s.addText(d, { x: x + 1.1, y: y + 0.48, w: 4.9, h: 0.9, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  }

  // ================= 17 Conclusion
  s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Delivery" });
  s.addText("Two clusters, eight hotspots, four hubs", { placeholder: "title" });
  s.addText("Surat and Ahmedabad generate over half of Gujarat's fabric waste; the top 8 generate 85%. A 4-hub, 3-tier network cuts the average haul to a recycling facility to ~40 km.", { placeholder: "body" });
  s.addText("Next steps", { x: 0.7, y: 5.45, w: 4, h: 0.4, fontSize: 18, bold: true, color: HEX.saffron, margin: 0, isTextBox: true });
  ["Replace indicative data with GPCB / DIC / Udyam records", "Field audit to calibrate waste factors", "OSM road-network routing in QGIS", "Pilot hub RH1 at Sachin–Palsana, Surat"].forEach((t, i) => {
    const x = 0.7 + i * 3.0;
    s.addText([{ text: String(i + 1), options: { fontSize: 24, bold: true, color: HEX.saffron, fontFace: THEME.headFontFace, breakLine: true } }, { text: t, options: { fontSize: 14, color: "FFFFFF" } }],
      { x, y: 5.9, w: 2.75, h: 1.1, margin: 0, isTextBox: true, valign: "top" });
  });

  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");
  await applyTheme(OUT, THEME);
  console.log("Wrote", OUT);
})();
