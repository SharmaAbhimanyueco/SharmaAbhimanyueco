/* Build the final presentation for the internship report.
 *
 * Usage:
 *   NODE_PATH=<node_modules with pptxgenjs, react, react-dom, react-icons, sharp> \
 *   PPTX_SKILL=<Claude's pptx skill directory> \
 *   node build_deck.js <out.pptx> <logo.png> <qr.png>
 *
 * logo.png is the CHRIST (Deemed to be University) Pune Lavasa logo, word/media/image9.png in
 * source/Internship_Report_Abhimanyu_Sharma_original.docx. qr.png is made by make_qr.py and
 * points to the presentation folder on GitHub. README.md in internship-report/ has the commands.
 *
 * Every fact on the slides is in the built report: its chapters, the company's letters (the
 * 28 July 2026 letter gives the Gemini API and the > 95% saving per search), and the added text
 * in content/progress_reports.json and content/sdg_alignment.json.
 */
'use strict';
const path = require('path');
const pptxgen = require('pptxgenjs');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const sharp = require('sharp');
const lu = require('react-icons/lu');

const [OUT, LOGO, QR] = process.argv.slice(2);
if (!OUT || !LOGO || !QR) {
  console.error('usage: node build_deck.js <out.pptx> <logo.png> <qr.png>');
  process.exit(2);
}
if (!process.env.PPTX_SKILL) {
  console.error('set PPTX_SKILL to the pptx skill directory');
  process.exit(2);
}
const { applyTheme } = require(path.join(process.env.PPTX_SKILL, 'scripts', 'apply_theme.js'));

// Navy, crimson, gold and warm ivory: the brand palette used for navigatehr.in.
const THEME = {
  name: 'Navigate Internship',
  headFontFace: 'Cambria',
  bodyFontFace: 'Calibri',
  colors: {
    dk1: '1C1C1C', lt1: 'FFFFFF', dk2: '14213D', lt2: 'EEF1F6',
    accent1: '1E3A6B', accent2: 'A4161A', accent3: 'C9A227', accent4: 'F3ECDD',
    accent5: '5B6576', accent6: 'C9CFDA', hlink: 'A4161A', folHlink: '7A1014',
  },
};
const HEX = THEME.colors;
// Official UN colours of the five goals (identity colours, so they stay fixed).
const SDG_HEX = { 8: 'A21942', 9: 'FD6925', 10: 'DD1367', 4: 'C5192D', 12: 'BF8B2E' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5 in
pres.author = 'Abhimanyu Sharma';
pres.title = 'AI-Assisted Recruitment Technology and Full-Stack Web Development';
pres.subject = 'Industry internship final presentation';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const SH = pres.shapes;
const HEAD = '+mj-lt'; // theme heading font (Cambria) for card headings and big numbers

// ------------------------------------------------------------------ helpers
const iconCache = new Map();
async function icon(name, hex) {
  const key = name + hex;
  if (iconCache.has(key)) return iconCache.get(key);
  const Comp = lu[name];
  if (!Comp) throw new Error('unknown icon ' + name);
  const svg = renderToStaticMarkup(React.createElement(Comp, { size: 256 }))
    .replace(/currentColor/g, '#' + hex);
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  const data = 'image/png;base64,' + png.toString('base64');
  iconCache.set(key, data);
  return data;
}

function tx(slide, text, o) {
  slide.addText(text, Object.assign(
    { isTextBox: true, margin: 0, valign: 'top', fontSize: 15, color: C.text1 }, o));
}

function card(slide, x, y, w, h, fill, name) {
  slide.addShape(SH.ROUNDED_RECTANGLE,
    { x, y, w, h, rectRadius: 0.1, fill: { color: fill }, objectName: name });
}

async function badge(slide, iconName, x, y, d, fill, iconHex, name) {
  slide.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: fill }, objectName: name + ' badge' });
  const s = d * 0.54;
  slide.addImage({
    data: await icon(iconName, iconHex), x: x + (d - s) / 2, y: y + (d - s) / 2, w: s, h: s,
    objectName: name + ' icon', altText: '',
  });
}

function numberDot(slide, label, x, y, d, fill, fontSize, name) {
  slide.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: fill }, objectName: name + ' dot' });
  tx(slide, label, {
    x, y, w: d, h: d, align: 'center', valign: 'middle', fontSize, bold: true,
    color: C.background1, objectName: name + ' number',
  });
}

function bullets(items, o) {
  return items.map((t, i) => ({
    text: t,
    options: Object.assign({ bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 6 }, o || {}),
  }));
}

function arrow(slide, x, y, w, h, name, color) {
  slide.addShape(SH.LINE, {
    x, y, w, h, line: { color: color || C.accent5, width: 2, endArrowType: 'triangle' }, objectName: name,
  });
}

function title(slide, text) {
  slide.addText(text, { placeholder: 'title' });
}

// ------------------------------------------------------------------ layouts
// The master's title style is centred, so every title placeholder sets align: 'left' to line up
// with the content below it.
pres.defineSlideMaster({
  title: 'TITLE_DARK',
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 2.68, w: 11.9, h: 1.35,
      fontSize: 36, bold: true, color: C.background1, align: 'left', valign: 'top', margin: 0 }, text: '' } },
    { placeholder: { options: { name: 'subtitle', type: 'body', x: 0.7, y: 4.12, w: 11.9, h: 0.5,
      fontSize: 22, italic: true, color: C.accent3, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'CONTENT',
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.38, w: 12.13, h: 0.82,
      fontSize: 36, bold: true, color: C.text2, align: 'left', valign: 'middle', margin: 0 }, text: '' } },
    // Top-anchored like the slide number, so the two sit on the same line.
    { text: { text: 'Abhimanyu Sharma  ·  Industry Internship at Navigate Human Resources Consultants',
      options: { x: 0.6, y: 7.0, w: 9, h: 0.28, fontSize: 10, color: C.accent5, valign: 'top', margin: 0 } } },
  ],
  slideNumber: { x: 12.13, y: 7.0, w: 0.6, h: 0.28, fontSize: 10, color: C.accent5, align: 'right', margin: 0 },
});
pres.defineSlideMaster({
  title: 'CLOSING_DARK',
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 1.9, w: 7.9, h: 1.15,
      fontSize: 60, bold: true, color: C.background1, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  ],
});

// ------------------------------------------------------------------ slides
async function build() {
  let s;

  // 1. Title ---------------------------------------------------------------
  pres.addSection({ title: 'Introduction' });
  s = pres.addSlide({ masterName: 'TITLE_DARK', sectionTitle: 'Introduction' });
  card(s, 0.7, 0.6, 3.5, 1.3, C.background1, 'Logo card');
  s.addImage({ path: LOGO, x: 0.95, y: 0.735, w: 3.0, h: 3.0 * 704 / 2048, objectName: 'University logo',
    altText: 'CHRIST (Deemed to be University), Pune Lavasa Campus logo' });
  tx(s, 'INDUSTRY INTERNSHIP  ·  FINAL PRESENTATION', {
    x: 0.7, y: 2.2, w: 11.9, h: 0.35, fontSize: 14, bold: true, charSpacing: 2, color: C.accent3,
    objectName: 'Overline' });
  s.addText('AI-Assisted Recruitment Technology and Full-Stack Web Development', { placeholder: 'title' });
  s.addText('for an Executive Search Consultancy', { placeholder: 'subtitle' });
  tx(s, [
    { text: 'Abhimanyu Sharma', options: { fontSize: 22, bold: true, color: C.background1, breakLine: true } },
    { text: 'Reg. No. 24112309  ·  5 BSc Economics & Analytics  ·  School of Sciences',
      options: { fontSize: 15, color: C.background2 } },
  ], { x: 0.7, y: 4.9, w: 11.9, h: 0.85, objectName: 'Presenter' });
  tx(s, [
    { text: 'Internal guide: Prof. Milan Chakraborty, Assistant Professor, School of Sciences',
      options: { breakLine: true } },
    { text: 'Industry mentor: Mr. Ashish Sharma, Managing Director, Navigate Human Resources Consultants, Ahmedabad' },
  ], { x: 0.7, y: 6.05, w: 11.9, h: 0.75, fontSize: 13, color: C.background2, paraSpaceAfter: 3,
    objectName: 'Guides' });
  s.addNotes('Introduce yourself and the internship: Software Engineering Intern (AI and full-stack ' +
    'development) at Navigate Human Resources Consultants, Ahmedabad, from June to November 2026, ' +
    'under the guidance of Prof. Milan Chakraborty and Mr. Ashish Sharma.');

  // 2. Company and role ----------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Introduction' });
  title(s, 'Navigate HR and my role');
  const roleCards = [
    { x: 0.6, icon: 'LuBuilding2', head: 'Navigate Human Resources Consultants', items: [
      'Executive search and HR consultancy in Ahmedabad, Gujarat',
      'Focus: executive search, people operations and intelligent HR solutions for high-growth organisations',
      'Led by Mr. Ashish Sharma, Managing Director and my industry mentor'] },
    { x: 6.83, icon: 'LuBriefcase', head: 'My role', items: [
      'Software Engineering Intern – AI & Full-Stack Development',
      'Reported directly to the Managing Director; worked from home',
      '13 July – 16 November 2026, with website work from 22 June',
      'At least 45 hours a week during the extension'] },
  ];
  for (const c of roleCards) {
    card(s, c.x, 1.5, 5.9, 3.35, C.background2, c.head + ' card');
    await badge(s, c.icon, c.x + 0.3, 1.8, 0.62, C.text2, HEX.lt1, c.head);
    tx(s, c.head, { x: c.x + 1.1, y: 1.8, w: 4.5, h: 0.62, valign: 'middle', fontSize: 20, bold: true,
      color: C.text2, fontFace: HEAD, objectName: c.head + ' heading' });
    tx(s, bullets(c.items), { x: c.x + 0.3, y: 2.62, w: 5.3, h: 2.1, fontSize: 15, objectName: c.head + ' points' });
  }
  const stats2 = [
    ['21 weeks', '22 June – 16 November 2026'],
    ['3 live systems', 'an AI platform in a pilot and two public websites'],
    ['3-month extension', 'granted by the company on the basis of the work'],
  ];
  stats2.forEach(([big, label], i) => {
    const x = 0.6 + i * 4.15;
    tx(s, big, { x, y: 5.1, w: 3.83, h: 0.65, fontSize: 32, bold: true, color: C.accent2, fontFace: HEAD,
      objectName: 'Stat ' + (i + 1) });
    tx(s, label, { x, y: 5.78, w: 3.83, h: 0.6, fontSize: 14, color: C.accent5, objectName: 'Stat label ' + (i + 1) });
  });
  s.addNotes('Navigate HR is an executive search and HR consultancy in Ahmedabad. I reported directly to ' +
    'the Managing Director and worked from home. The internship ran from 13 July, with a three-month ' +
    'extension to 16 November; the website work began earlier, on 22 June.');

  // 3. Three projects ------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Introduction' });
  title(s, 'Three projects, run side by side');
  const projects = [
    { icon: 'LuBrainCircuit', name: 'Needle', tag: 'Internal AI recruitment platform', items: [
      'Built end to end: matching logic, interface and back end',
      'From a Streamlit prototype to a production app with login',
      'Live pilot with the recruiting team from 24 July 2026'] },
    { icon: 'LuGlobe', name: 'navigatehr.in', tag: 'Corporate website and the Navigate Wisdom blog', items: [
      'Redesigned in an editorial, magazine style and built in React',
      'Launched on 5 July 2026',
      'Headless WordPress blog, so staff publish on their own'] },
    { icon: 'LuLandmark', name: 'loanswithppfs.com', tag: 'Website for Loans with PPFS (Prosperity Partners)', items: [
      'Loan facilitation business in Gujarat with bank tie-ups',
      'Same section-by-section design cycle as navigatehr.in',
      'Content, forms, hosting and uptime maintained throughout'] },
  ];
  for (const [i, p] of projects.entries()) {
    const x = 0.6 + i * 4.15;
    card(s, x, 1.5, 3.83, 4.55, C.background2, p.name + ' card');
    await badge(s, p.icon, x + 0.3, 1.8, 0.7, C.text2, HEX.lt1, p.name);
    tx(s, p.name, { x: x + 0.3, y: 2.68, w: 3.23, h: 0.5, fontSize: 22, bold: true, color: C.text2,
      fontFace: HEAD, objectName: p.name + ' name' });
    tx(s, p.tag, { x: x + 0.3, y: 3.18, w: 3.23, h: 0.62, fontSize: 14, bold: true, color: C.accent2,
      objectName: p.name + ' tag' });
    tx(s, bullets(p.items), { x: x + 0.3, y: 3.85, w: 3.23, h: 2.1, fontSize: 14, objectName: p.name + ' points' });
  }
  tx(s, 'Every system was live, so each change had to be planned, tested and communicated.', {
    x: 0.6, y: 6.28, w: 12.13, h: 0.4, fontSize: 15, italic: true, color: C.accent5, objectName: 'Takeaway' });
  s.addNotes('Needle, the internal AI recruitment platform, was the main project. Alongside it I redesigned ' +
    'and launched navigatehr.in with its Navigate Wisdom blog, and built and maintained loanswithppfs.com. ' +
    'All three were live, so every change had to be planned and tested.');

  // 4. Timeline ------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Introduction' });
  title(s, '21 weeks in six phases');
  const phases = [
    ['Weeks 1–3', '22 Jun – 12 Jul', 'Websites', 'navigatehr.in redesigned and launched; Navigate Wisdom; loanswithppfs.com'],
    ['Weeks 4–5', '13 – 26 Jul', 'Prototype to production', 'Streamlit résumé matcher, then a production app; pilot from 24 July'],
    ['Weeks 6–8', '27 Jul – 16 Aug', 'Pilot and interface rework', 'Bugs from real use; screens reworked round by round'],
    ['Weeks 9–12', '17 Aug – 13 Sep', 'Features and cost review', 'Pilot requests, cost measured from real use, memory data files'],
    ['Weeks 13–17', '14 Sep – 18 Oct', 'Retrieval pipeline', 'BM25 and vector search; cost down to about ₹2,500 a month'],
    ['Weeks 18–21', '19 Oct – 16 Nov', 'Stabilise and hand over', 'Pilot evaluation, bug fixes, documentation and handover'],
  ];
  const colW = 12.133 / 6;
  const cx0 = 0.6 + colW / 2;
  s.addShape(SH.LINE, { x: cx0, y: 2.36, w: colW * 5, h: 0, line: { color: C.accent6, width: 2 },
    objectName: 'Timeline line' });
  phases.forEach(([weeks, dates, head, desc], i) => {
    const cx = cx0 + i * colW;
    const hot = i === 4;
    tx(s, weeks, { x: cx - 0.98, y: 1.5, w: 1.96, h: 0.4, align: 'center', fontSize: 14, bold: true,
      color: C.accent2, objectName: 'Phase ' + (i + 1) + ' weeks' });
    numberDot(s, String(i + 1), cx - 0.31, 2.05, 0.62, hot ? C.accent2 : C.text2, 18, 'Phase ' + (i + 1));
    tx(s, dates, { x: cx - 0.98, y: 2.82, w: 1.96, h: 0.35, align: 'center', fontSize: 12, color: C.accent5,
      objectName: 'Phase ' + (i + 1) + ' dates' });
    tx(s, head, { x: cx - 0.98, y: 3.22, w: 1.96, h: 0.75, align: 'center', fontSize: 17, bold: true,
      color: C.text2, fontFace: HEAD, objectName: 'Phase ' + (i + 1) + ' title' });
    tx(s, desc, { x: cx - 0.95, y: 4.05, w: 1.9, h: 1.9, align: 'center', fontSize: 14,
      objectName: 'Phase ' + (i + 1) + ' detail' });
  });
  tx(s, 'Weeks 1–3 came before the formal start on 13 July 2026. The initial term ended on 16 August, and the ' +
    'company extended the internship to 16 November.', {
    x: 0.6, y: 6.2, w: 12.13, h: 0.5, fontSize: 12, color: C.accent5, objectName: 'Timeline note' });
  s.addNotes('The first three weeks were the websites. Needle then went from a prototype to production and ' +
    'a live pilot, which brought bugs and an interface rework. From August came pilot features and a cost ' +
    'review, which led to the memory data files and the retrieval pipeline. The last weeks were ' +
    'stabilisation and handover.');

  // 5. navigatehr.in ---------------------------------------------------------
  pres.addSection({ title: 'Websites' });
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Websites' });
  title(s, 'navigatehr.in: redesigned section by section');
  tx(s, bullets([
    'Reworked the Figma design into an editorial, magazine-style layout suited to an executive search firm',
    'Removed the dark mode and replaced grids of cards with asymmetric split-screen and typographic layouts',
    'Built each section in React as soon as it was approved, with motion from Framer Motion',
    'Launched on 5 July 2026; loanswithppfs.com then went through the same cycle',
  ], { paraSpaceAfter: 14 }), { x: 0.6, y: 1.6, w: 6.55, h: 3.45, fontSize: 17, objectName: 'Website points' });
  tx(s, 'Built with', { x: 0.6, y: 5.2, w: 6.55, h: 0.35, fontSize: 14, bold: true, color: C.accent5,
    objectName: 'Stack label' });
  let chipX = 0.6;
  for (const [t, w] of [['Figma', 0.95], ['React', 0.95], ['Framer Motion', 1.75], ['Headless WordPress', 2.3]]) {
    card(s, chipX, 5.65, w, 0.6, C.background2, t + ' chip');
    tx(s, t, { x: chipX, y: 5.65, w, h: 0.6, align: 'center', valign: 'middle', fontSize: 14, bold: true,
      color: C.text2, objectName: t + ' chip text' });
    chipX += w + 0.2;
  }
  card(s, 7.55, 1.5, 5.18, 2.15, C.background2, 'Palette card');
  tx(s, 'Brand palette', { x: 7.85, y: 1.72, w: 4.6, h: 0.4, fontSize: 18, bold: true, color: C.text2,
    fontFace: HEAD, objectName: 'Palette heading' });
  tx(s, 'used in an 80 / 15 / 5 proportion, so each colour keeps one role', {
    x: 7.85, y: 2.1, w: 4.6, h: 0.35, fontSize: 12, color: C.accent5, objectName: 'Palette note' });
  [['Navy', C.text2], ['Crimson', C.accent2], ['Gold', C.accent3], ['Warm ivory', C.accent4]].forEach(([n, col], i) => {
    const x = 7.95 + i * 1.18;
    s.addShape(SH.OVAL, { x, y: 2.6, w: 0.58, h: 0.58, fill: { color: col },
      line: { color: C.accent6, width: 0.75 }, objectName: n + ' swatch' });
    tx(s, n, { x: x - 0.25, y: 3.22, w: 1.08, h: 0.3, align: 'center', fontSize: 12, color: C.text1,
      objectName: n + ' label' });
  });
  card(s, 7.55, 3.9, 5.18, 2.35, C.text2, 'Revision card');
  await badge(s, 'LuMoon', 7.85, 4.18, 0.6, C.accent2, HEX.lt1, 'Late nights');
  tx(s, 'Revised until it matched the vision', { x: 8.6, y: 4.18, w: 3.95, h: 0.6, valign: 'middle',
    fontSize: 18, bold: true, color: C.background1, fontFace: HEAD, objectName: 'Revision heading' });
  tx(s, 'The Managing Director reviewed every section himself and asked for several redesigns, often in ' +
    'working sessions past midnight and through the night.', {
    x: 7.85, y: 4.95, w: 4.6, h: 1.2, fontSize: 15, color: C.background1, objectName: 'Revision text' });
  s.addNotes('navigatehr.in was reworked from its Figma design into an editorial, magazine-style site. The ' +
    'hardest part was the review cycle: each section was revised several times until it matched the ' +
    'Managing Director\'s vision, often in late-night sessions. Approved sections were built in React straight ' +
    'away. The site launched on 5 July, and loanswithppfs.com went through the same cycle.');

  // 6. Navigate Wisdom and launch day ----------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Websites' });
  title(s, 'Navigate Wisdom and launch day');
  tx(s, 'Navigate Wisdom: a headless WordPress blog', { x: 0.6, y: 1.45, w: 12.13, h: 0.4, fontSize: 18,
    bold: true, color: C.text2, fontFace: HEAD, objectName: 'Blog heading' });
  const flow = [
    ['Staff write', 'in WordPress at wisdom.navigatehr.in'],
    ['REST API', 'delivers each article as data'],
    ['navigatehr.in', 'shows it at /navigate-wisdom in the site\'s design'],
    ['Readers', 'comment and react, with real data'],
  ];
  const fw = 2.66;
  flow.forEach(([h, d], i) => {
    const x = 0.6 + i * (fw + 0.497);
    card(s, x, 1.95, fw, 1.3, C.background2, h + ' step');
    tx(s, [
      { text: h, options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } },
      { text: d, options: { fontSize: 14 } },
    ], { x: x + 0.18, y: 2.07, w: fw - 0.36, h: 1.08, valign: 'middle', objectName: h + ' text' });
    if (i < flow.length - 1) arrow(s, x + fw + 0.08, 2.6, 0.33, 0, 'Arrow ' + (i + 1));
  });
  tx(s, 'Launch day, 5 July 2026: three enquiry-form faults, each traced and fixed', {
    x: 0.6, y: 3.6, w: 12.13, h: 0.4, fontSize: 18, bold: true, color: C.text2, fontFace: HEAD,
    objectName: 'Launch heading' });
  const faults = [
    'A validation pattern failed to compile on the server\'s newer PHP 8.4',
    'The server\'s mail function took about 20 seconds, so the form seemed to hang',
    'Browser autofill filled the hidden anti-spam field, so real enquiries were rejected as spam',
  ];
  for (const [i, f] of faults.entries()) {
    const x = 0.6 + i * 4.15;
    card(s, x, 4.1, 3.83, 1.55, C.background2, 'Fault ' + (i + 1) + ' card');
    await badge(s, 'LuBug', x + 0.25, 4.1 + (1.55 - 0.55) / 2, 0.55, C.accent2, HEX.lt1, 'Fault ' + (i + 1));
    tx(s, f, { x: x + 0.98, y: 4.18, w: 2.65, h: 1.39, valign: 'middle', fontSize: 15,
      objectName: 'Fault ' + (i + 1) + ' text' });
  }
  tx(s, 'Later, a security header in the main site\'s .htaccess also reached the WordPress admin area and broke ' +
    'its editor; a fix that limits the header to the public site was specified.', {
    x: 0.6, y: 5.9, w: 12.13, h: 0.55, fontSize: 12, color: C.accent5, objectName: 'Security note' });
  s.addNotes('Navigate Wisdom uses WordPress as a headless CMS, so staff publish on their own and articles ' +
    'appear in the main site\'s design through the REST API. Launch day brought three form faults that only ' +
    'showed on the live server; each was traced and fixed.');

  // 7. Needle: goals ----------------------------------------------------------
  pres.addSection({ title: 'Needle' });
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'Needle: what it had to achieve');
  card(s, 0.6, 1.5, 5.55, 3.5, C.text2, 'Problem card');
  tx(s, 'PROBLEM STATEMENT', { x: 0.95, y: 1.8, w: 4.9, h: 0.35, fontSize: 13, bold: true, charSpacing: 2,
    color: C.accent3, objectName: 'Problem label' });
  tx(s, '“Develop Needle so that it supports the firm\'s recruiters reliably and responsibly, at a running ' +
    'cost suitable for everyday use, with final decisions left to people.”', {
    x: 0.95, y: 2.35, w: 4.85, h: 2.45, fontSize: 22, italic: true, color: C.background1, fontFace: HEAD,
    objectName: 'Problem statement' });
  const goals = [
    ['LuUsers', 'Help recruiters handle more work in the same time, not replace them'],
    ['LuTarget', 'Improve the quality and consistency of results'],
    ['LuIndianRupee', 'Bring the running cost down to a level fit for everyday use'],
    ['LuRocket', 'Move from an early prototype to a secured production version, and support its pilot'],
    ['LuCircleCheck', 'Test and document every change'],
  ];
  for (const [i, [ic, g]] of goals.entries()) {
    const y = 1.5 + i * 0.71;
    await badge(s, ic, 6.5, y + 0.08, 0.5, C.text2, HEX.lt1, 'Goal ' + (i + 1));
    tx(s, g, { x: 7.18, y, w: 5.55, h: 0.66, valign: 'middle', fontSize: 15, objectName: 'Goal ' + (i + 1) + ' text' });
  }
  tx(s, 'Human in the loop', { x: 0.6, y: 5.42, w: 2.3, h: 0.9, valign: 'middle', fontSize: 17, bold: true,
    color: C.text2, fontFace: HEAD, objectName: 'Loop label' });
  const loop = ['Recruiter defines the need', 'AI suggests suitable profiles', 'Recruiter reviews and decides'];
  const chipW = (12.733 - 2.95 - 0.9) / 3;
  loop.forEach((t, i) => {
    const x = 2.95 + i * (chipW + 0.45);
    const ai = i === 1;
    card(s, x, 5.42, chipW, 0.9, ai ? C.text2 : C.background2, 'Loop step ' + (i + 1));
    tx(s, t, { x: x + 0.1, y: 5.42, w: chipW - 0.2, h: 0.9, align: 'center', valign: 'middle', fontSize: 15,
      bold: true, color: ai ? C.background1 : C.text2, objectName: 'Loop step ' + (i + 1) + ' text' });
    if (i < loop.length - 1) arrow(s, x + chipW + 0.07, 5.87, 0.31, 0, 'Loop arrow ' + (i + 1));
  });
  s.addNotes('Needle had to help recruiters, not replace them: better and more consistent results, a running ' +
    'cost fit for everyday use, a secured production version and a live pilot, with testing and ' +
    'documentation throughout. A person stays in charge of every decision about candidates.');

  // 8. Prototype to pilot -----------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'From a Streamlit prototype to a live pilot');
  const steps = [
    ['Week 4', 'Streamlit prototype', 'A recruiter enters a job description; résumés are ranked against it'],
    ['Week 4', 'Reference set and decision log', 'Fixed test cases for every change; a numbered log of decisions'],
    ['Week 5', 'Production app', 'MongoDB back end and login-based access for authorised recruiters'],
    ['24 July 2026', 'Live pilot', 'Three months of real hiring work with the recruiting team'],
    ['Weeks 6–9', 'Interface rework', 'New screens, each grouping several features, as fixes led to new needs'],
  ];
  const sw = (12.133 - 4 * 0.3) / 5;
  steps.forEach(([when, head, body], i) => {
    const x = 0.6 + i * (sw + 0.3);
    card(s, x, 1.5, sw, 3.2, C.background2, 'Step ' + (i + 1) + ' card');
    tx(s, when, { x: x + 0.2, y: 1.7, w: sw - 0.4, h: 0.35, fontSize: 13, bold: true, color: C.accent2,
      objectName: 'Step ' + (i + 1) + ' when' });
    tx(s, head, { x: x + 0.2, y: 2.08, w: sw - 0.4, h: 0.8, fontSize: 17, bold: true, color: C.text2,
      fontFace: HEAD, objectName: 'Step ' + (i + 1) + ' title' });
    tx(s, body, { x: x + 0.2, y: 2.95, w: sw - 0.4, h: 1.65, fontSize: 14, objectName: 'Step ' + (i + 1) + ' text' });
    if (i < steps.length - 1) arrow(s, x + sw + 0.04, 3.1, 0.22, 0, 'Step arrow ' + (i + 1));
  });
  card(s, 0.6, 4.95, 12.13, 1.6, C.text2, 'Vision card');
  await badge(s, 'LuMessagesSquare', 0.9, 5.2, 0.6, C.accent2, HEX.lt1, 'Vision');
  tx(s, 'A vision that was hard to put into words', { x: 1.75, y: 5.13, w: 10.7, h: 0.45, fontSize: 18,
    bold: true, color: C.background1, fontFace: HEAD, objectName: 'Vision heading' });
  tx(s, 'The Managing Director had a very different interface and set of features in mind from my first version. ' +
    'I built working screens he could react to and moved towards his idea round by round, while fixing bugs ' +
    'that surfaced even after the pilot began.', {
    x: 1.75, y: 5.6, w: 10.75, h: 0.85, fontSize: 15, color: C.background1, objectName: 'Vision text' });
  s.addNotes('Needle started as a Streamlit prototype, with a fixed reference set and a decision log from the ' +
    'start, and became a production app with login in week 5. The live pilot began on 24 July. The Managing ' +
    'Director had a different interface in mind and found it hard to describe, so I showed working screens ' +
    'he could react to.');

  // 9. The cost problem -------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'The cost problem, and the first fix');
  card(s, 0.6, 1.5, 5.4, 4.45, C.text2, 'Cost card');
  tx(s, '₹1.5 lakh', { x: 1.0, y: 1.85, w: 4.7, h: 1.0, fontSize: 60, bold: true, color: C.accent3,
    fontFace: HEAD, objectName: 'Cost figure' });
  tx(s, 'a month', { x: 1.0, y: 2.85, w: 4.7, h: 0.45, fontSize: 20, color: C.background1, objectName: 'Cost unit' });
  tx(s, 'What the first approach would have cost: every search sent candidate résumés to a language model.', {
    x: 1.0, y: 3.5, w: 4.65, h: 1.1, fontSize: 17, color: C.background1, objectName: 'Cost explanation' });
  tx(s, 'Usage-priced AI is a variable cost that rises with every search, unlike the mostly fixed cost of ' +
    'ordinary software.', {
    x: 1.0, y: 4.85, w: 4.65, h: 1.3, fontSize: 14, color: C.background2, objectName: 'Cost concept' });
  tx(s, 'First fix, week 5: a two-stage pipeline', { x: 6.4, y: 1.5, w: 6.33, h: 0.5, fontSize: 20, bold: true,
    color: C.text2, fontFace: HEAD, objectName: 'Fix heading' });
  const stages = [
    ['LuSearch', 'Stage 1 · Vector search', 'shortlists candidates from the whole pool by meaning'],
    ['LuSparkles', 'Stage 2 · Language model (Gemini API)', 'ranks only the shortlist'],
  ];
  for (const [i, [ic, h, d]] of stages.entries()) {
    const y = 2.15 + i * 1.45;
    card(s, 6.4, y, 6.33, 1.05, C.background2, 'Stage ' + (i + 1) + ' card');
    await badge(s, ic, 6.62, y + 0.25, 0.55, C.text2, HEX.lt1, 'Stage ' + (i + 1));
    tx(s, [
      { text: h, options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } },
      { text: d, options: { fontSize: 14 } },
    ], { x: 7.4, y: y + 0.1, w: 5.15, h: 0.85, valign: 'middle', objectName: 'Stage ' + (i + 1) + ' text' });
  }
  arrow(s, 9.565, 3.24, 0, 0.32, 'Stage arrow');
  tx(s, '> 95%', { x: 6.4, y: 4.95, w: 2.5, h: 1.0, fontSize: 48, bold: true, color: C.accent2, fontFace: HEAD,
    objectName: 'Saving figure' });
  tx(s, 'less compute for each search, as the company recorded in its letter of 28 July 2026', {
    x: 9.0, y: 5.05, w: 3.73, h: 0.9, valign: 'middle', fontSize: 15, color: C.text2, objectName: 'Saving label' });
  s.addNotes('The first approach sent résumés to a language model for every search, which would have cost ' +
    'around ₹1.5 lakh a month. Usage-priced AI is a variable cost, so this could not scale. The two-stage ' +
    'pipeline lets vector search shortlist first, and only the shortlist goes to the language model.');

  // 10. Retrieval pipeline -----------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'Memory data files and hybrid retrieval');
  const pipe = [
    ['LuDatabase', 'Candidate database', 'The whole pool is matched on every search'],
    ['LuFiles', 'Memory data files', 'Compact, pre-processed records, so profiles are not processed again each time'],
    ['LuListFilter', 'Hybrid retrieval', 'BM25 for exact skills and keywords, plus vector search for overall meaning'],
    ['LuSparkles', 'Language model', 'Ranks only the small shortlist that retrieval returns'],
    ['LuUserCheck', 'Personalised results', 'Shown to the recruiter in the app'],
  ];
  const pw = (12.133 - 4 * 0.4) / 5;
  for (const [i, [ic, h, d]] of pipe.entries()) {
    const x = 0.6 + i * (pw + 0.4);
    const core = i === 2;
    card(s, x, 1.5, pw, 3.55, core ? C.text2 : C.background2, h + ' card');
    await badge(s, ic, x + (pw - 0.62) / 2, 1.75, 0.62, core ? C.accent2 : C.text2, HEX.lt1, h);
    tx(s, h, { x: x + 0.15, y: 2.55, w: pw - 0.3, h: 0.75, align: 'center', fontSize: 17, bold: true,
      color: core ? C.background1 : C.text2, fontFace: HEAD, objectName: h + ' title' });
    tx(s, d, { x: x + 0.15, y: 3.32, w: pw - 0.3, h: 1.65, align: 'center', fontSize: 14,
      color: core ? C.background1 : C.text1, objectName: h + ' text' });
    if (i < pipe.length - 1) arrow(s, x + pw + 0.06, 3.27, 0.28, 0, 'Pipe arrow ' + (i + 1));
  }
  const notes10 = [
    ['LuLayers', 'Data is stored once and indexed, then queried in small, targeted steps'],
    ['LuCircleCheck', 'Every step was checked against the reference set, so quality held as the cost fell'],
  ];
  for (const [i, [ic, t]] of notes10.entries()) {
    const x = 0.6 + i * 6.215;
    card(s, x, 5.35, 5.92, 1.1, C.background2, 'Pipeline note ' + (i + 1));
    await badge(s, ic, x + 0.25, 5.6, 0.6, C.text2, HEX.lt1, 'Pipeline note ' + (i + 1));
    tx(s, t, { x: x + 1.05, y: 5.4, w: 4.7, h: 1.0, valign: 'middle', fontSize: 15,
      objectName: 'Pipeline note ' + (i + 1) + ' text' });
  }
  s.addNotes('Most of the internship went into bringing the cost down while still matching the whole database. ' +
    'Memory data files are compact, pre-processed records, so profiles are not processed again for every ' +
    'search. BM25, a keyword-ranking method from information retrieval that is much older than today\'s AI, ' +
    'catches exact skills; vector search captures meaning. Only the small shortlist reaches the language model.');

  // 11. Result -----------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'From ₹1.5 lakh to about ₹2,500 a month');
  s.addChart(pres.charts.BAR, [{
    name: 'Monthly AI running cost',
    labels: ['First approach', 'Hybrid retrieval'],
    values: [150000, 2500],
  }], {
    x: 0.6, y: 1.5, w: 6.5, h: 4.95, barDir: 'col', barGapWidthPct: 70,
    chartColors: [HEX.accent2, HEX.accent1],
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '"₹"#,##0',
    dataLabelFontSize: 16, dataLabelFontBold: true, dataLabelColor: C.text1, dataLabelFontFace: '+mn-lt',
    catAxisLabelColor: C.accent5, catAxisLabelFontSize: 14, catAxisLabelFontFace: '+mn-lt',
    catAxisLineShow: true, catAxisLineColor: HEX.accent6,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 170000,
    valGridLine: { style: 'none' }, catGridLine: { style: 'none' },
    showLegend: false,
    showTitle: true, title: 'Monthly AI running cost (₹)', titleColor: C.text2, titleFontSize: 16,
    titleFontFace: '+mn-lt',
    objectName: 'Cost chart',
  });
  const stats11 = [
    ['≈ 98%', 'lower monthly AI running cost', C.accent2, 48],
    ['Whole database', 'still matched on every search, with personalised results', C.text2, 30],
    ['No drop in quality', 'every step checked against the reference set before adoption', C.text2, 30],
  ];
  // Stacked with equal gaps: each block is its figure plus a one-line label.
  let statY = 1.75;
  stats11.forEach(([big, label, col, size], i) => {
    const bigH = size > 40 ? 0.85 : 0.62;
    tx(s, big, { x: 7.55, y: statY, w: 5.18, h: bigH, fontSize: size, bold: true, color: col,
      fontFace: HEAD, objectName: 'Result ' + (i + 1) });
    tx(s, label, { x: 7.55, y: statY + bigH + 0.02, w: 5.18, h: 0.35, fontSize: 15, color: C.accent5,
      objectName: 'Result label ' + (i + 1) });
    statY += bigH + 0.37 + 0.55;
  });
  s.addNotes('The monthly AI running cost fell from around ₹1.5 lakh to about ₹2,500, roughly 98% lower, ' +
    'while every search still covers the whole candidate database. Each step was checked against the ' +
    'reference set so that the quality of results did not drop.');

  // 12. Hurdles ------------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Needle' });
  title(s, 'Hurdles cleared on a live system');
  const hurdles = [
    ['LuTarget', 'Inconsistent early results', 'Logic reworked over several rounds; each change checked against a fixed reference set first'],
    ['LuSparkles', 'A newer AI model version', 'Compared with the current one on the same reference set, then adopted on evidence'],
    ['LuUndo2', 'Changes on live data', 'Made reversible; rolled back when live records changed unexpectedly, then re-checked'],
    ['LuNotebookPen', 'Keeping decisions consistent', 'A numbered decision log, read at the start of every work session'],
    ['LuMail', 'E-mail integration request', 'Scoped with OAuth 2.0 sign-in, so passwords are never handled; release after the pilot'],
    ['LuMessageSquare', 'Progress with nothing to show', 'Regular plain-language updates to the Managing Director on tests, rollbacks and cost'],
  ];
  for (const [i, [ic, h, d]] of hurdles.entries()) {
    const x = 0.6 + (i % 3) * 4.15;
    const y = 1.5 + Math.floor(i / 3) * 2.55;
    card(s, x, y, 3.83, 2.3, C.background2, h + ' card');
    await badge(s, ic, x + 0.25, y + 0.25, 0.55, C.text2, HEX.lt1, h);
    tx(s, h, { x: x + 0.95, y: y + 0.2, w: 2.7, h: 0.65, valign: 'middle', fontSize: 16, bold: true,
      color: C.text2, fontFace: HEAD, objectName: h + ' title' });
    tx(s, d, { x: x + 0.25, y: y + 0.98, w: 3.33, h: 1.2, fontSize: 14, objectName: h + ' text' });
  }
  s.addNotes('Working on a live system meant clearing hurdles safely: a reference set for consistency, evidence ' +
    'before adopting a new model version, reversible changes with rollback, a numbered decision log, an ' +
    'e-mail integration scoped with OAuth for after the pilot, and plain-language updates when the work had ' +
    'nothing visible to show.');

  // 13. Challenges and opportunities ---------------------------------------------
  pres.addSection({ title: 'Reflection' });
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Reflection' });
  title(s, 'Challenges and opportunities');
  card(s, 0.6, 1.5, 6.95, 4.95, C.background2, 'Challenges card');
  await badge(s, 'LuMountain', 0.9, 1.8, 0.62, C.accent2, HEX.lt1, 'Challenges');
  tx(s, 'Challenges', { x: 1.7, y: 1.8, w: 5.5, h: 0.62, valign: 'middle', fontSize: 22, bold: true,
    color: C.text2, fontFace: HEAD, objectName: 'Challenges heading' });
  tx(s, bullets([
    'Section designs revised many times, often through the night',
    'An interface vision that was hard to put into words',
    'Bugs that appeared only in real use, even after the pilot began',
    'At least 45 hours a week of remote work alongside classes',
    'Requirements arriving informally, by call, message and voice note',
    'Strict confidentiality around Needle and candidate data',
  ], { paraSpaceAfter: 12 }), { x: 0.9, y: 2.65, w: 6.4, h: 3.65, fontSize: 18, objectName: 'Challenges points' });
  card(s, 7.85, 1.5, 4.88, 4.95, C.text2, 'Opportunities card');
  await badge(s, 'LuRocket', 8.15, 1.8, 0.62, C.accent3, HEX.dk2, 'Opportunities');
  tx(s, 'Opportunities', { x: 8.95, y: 1.8, w: 3.6, h: 0.62, valign: 'middle', fontSize: 22, bold: true,
    color: C.background1, fontFace: HEAD, objectName: 'Opportunities heading' });
  tx(s, bullets([
    'Internship extended by three months, to 16 November 2026',
    'End-to-end ownership of an AI product and two live websites',
    'Hands-on AI product development, full-stack engineering and client work',
    'A clearer direction: machine learning engineering, data analysis and software engineering',
  ], { paraSpaceAfter: 12 }), { x: 8.15, y: 2.65, w: 4.35, h: 3.65, fontSize: 18, color: C.background1,
    objectName: 'Opportunities points' });
  s.addNotes('The challenges were repeated redesigns late at night, a vision that was hard to put into words, ' +
    'bugs after the pilot, long remote weeks alongside classes, informal requirements and confidentiality. ' +
    'The opportunities were the extension, end-to-end ownership and a clearer career direction.');

  // 14. Classroom to workplace ------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Reflection' });
  title(s, 'From the classroom to the workplace');
  const head = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
  const rows14 = [
    ['Fixed, variable, marginal and average cost', 'Bringing down Needle\'s running cost', 'A feature that works technically must also make economic sense'],
    ['Measurement and descriptive statistics', 'Measuring cost and results from real use', 'Measured figures replace assumptions; averages need their variation'],
    ['Controlled comparison and experimental design', 'The fixed reference set and the live pilot', 'Holding inputs constant isolates the effect of a change'],
    ['Model evaluation', 'Deciding whether to adopt a newer model version', 'Quality has to be demonstrated, not assumed'],
    ['Programming and data handling', 'Building application features', 'Production code needs error handling, logging and reproducibility'],
    ['Database concepts', 'Working with real-world data', 'Real-world data rarely fits a neat structure'],
    ['Ethics and data protection', 'Handling confidential and personal data', 'Responsible use of AI is a design requirement'],
  ];
  const table = [[head('Concept from the programme'), head('Where I used it'), head('What it taught me')]];
  rows14.forEach((r, i) => table.push(r.map((t) => ({
    text: t, options: { fill: { color: i % 2 ? C.background2 : C.background1 } } }))));
  s.addTable(table, {
    x: 0.6, y: 1.45, w: 12.13, colW: [3.55, 3.75, 4.83], fontSize: 16, color: C.text1,
    border: { type: 'solid', pt: 0.75, color: C.accent6 }, margin: [0.08, 0.12, 0.08, 0.12], valign: 'middle',
    autoPage: false, objectName: 'Concepts table',
  });
  s.addNotes('Concepts from the programme proved directly useful: cost concepts for the running cost, statistics ' +
    'for measurement and controlled comparison, model evaluation for adopting new versions, and ethics and data ' +
    'protection for handling personal data.');

  // 15. What I learnt -----------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Reflection' });
  title(s, 'What I learnt');
  const learn = [
    ['LuBriefcase', 'Application', [
      'Building software people rely on in their work',
      'Treating running cost as a design requirement',
      'Testing before adopting: sound-looking logic can fail in practice',
      'Reversible changes and rollbacks on live systems',
      'Turning informal feedback into clear tasks']],
    ['LuLightbulb', 'Concepts', [
      'Text as vectors, compared by meaning',
      'Language models: output varies between runs and with wording',
      'Evaluation: reference cases, precision and recall, offline tests and pilots',
      'The economics of usage-priced AI services',
      'Responsible AI and data protection in hiring']],
    ['LuWrench', 'Tools', [
      'Python, JavaScript and PHP',
      'React, Framer Motion and Figma',
      'Streamlit, MongoDB and the Gemini API',
      'Headless WordPress, its REST API and WPCode',
      'Git, Linux servers, Apache and HTTPS']],
  ];
  for (const [i, [ic, h, items]] of learn.entries()) {
    const x = 0.6 + i * 4.15;
    card(s, x, 1.5, 3.83, 4.95, C.background2, h + ' card');
    await badge(s, ic, x + 0.3, 1.8, 0.62, C.text2, HEX.lt1, h);
    tx(s, h, { x: x + 1.1, y: 1.8, w: 2.5, h: 0.62, valign: 'middle', fontSize: 22, bold: true, color: C.text2,
      fontFace: HEAD, objectName: h + ' heading' });
    tx(s, bullets(items, { paraSpaceAfter: 8 }), { x: x + 0.3, y: 2.65, w: 3.25, h: 3.65, fontSize: 15,
      objectName: h + ' points' });
  }
  s.addNotes('I learnt to build software people rely on, to treat cost as a design requirement and to test ' +
    'before adopting; how text becomes vectors and how to evaluate AI; and a broad set of tools across AI, ' +
    'web development and operations.');

  // 16. SDGs ------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Reflection' });
  title(s, 'Alignment with the SDGs');
  // Targets as cited in chapter 4 (content/sdg_alignment.json).
  const sdgs = [
    [8, 'Decent Work and Economic Growth', 'Recruiters find suitable candidates more quickly and consistently', '8.2 · 8.5 · 8.10'],
    [9, 'Industry, Innovation and Infrastructure', 'A small consultancy runs its own AI platform, at about ₹2,500 a month', '9.5 · 9.b'],
    [10, 'Reduced Inequalities', 'The whole pool is searched consistently; people make every decision', '10.2 · 10.3'],
    [4, 'Quality Education', 'Classroom concepts applied in a live business, building practical skills', '4.4'],
    [12, 'Responsible Consumption and Production', 'Far fewer model calls, so less computing for each search', '12.2'],
  ];
  const tw = (12.133 - 4 * 0.28) / 5;
  sdgs.forEach(([n, name, why, targets], i) => {
    const x = 0.6 + i * (tw + 0.28);
    card(s, x, 1.5, tw, 4.4, C.background2, 'SDG ' + n + ' card');
    numberDot(s, String(n), x + 0.25, 1.78, 0.85, SDG_HEX[n], 26, 'SDG ' + n);
    tx(s, 'SDG ' + n, { x: x + 1.2, y: 1.78, w: tw - 1.35, h: 0.85, valign: 'middle', fontSize: 15, bold: true,
      color: C.accent5, objectName: 'SDG ' + n + ' label' });
    tx(s, name, { x: x + 0.25, y: 2.85, w: tw - 0.45, h: 1.0, fontSize: 16, bold: true, color: C.text2,
      fontFace: HEAD, objectName: 'SDG ' + n + ' name' });
    tx(s, why, { x: x + 0.25, y: 3.95, w: tw - 0.45, h: 1.05, fontSize: 14, objectName: 'SDG ' + n + ' reason' });
    tx(s, [
      { text: 'TARGETS', options: { fontSize: 11, bold: true, charSpacing: 1, color: C.accent5, breakLine: true } },
      { text: targets, options: { fontSize: 15, bold: true, color: C.text2 } },
    ], { x: x + 0.25, y: 5.05, w: tw - 0.45, h: 0.7, objectName: 'SDG ' + n + ' targets' });
  });
  tx(s, 'Target numbers as in the 2030 Agenda, UN resolution A/RES/70/1. Chapter 4 of the report explains how ' +
    'the work meets each one.', {
    x: 0.6, y: 6.12, w: 12.13, h: 0.5, fontSize: 13, color: C.accent5, objectName: 'SDG note' });
  s.addNotes('The work aligns with five Sustainable Development Goals: decent work, innovation, reduced ' +
    'inequalities, quality education and the efficient use of resources.');

  // 17. Conclusion ------------------------------------------------------------------------
  pres.addSection({ title: 'Close' });
  s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: 'Close' });
  title(s, 'Conclusion and next steps');
  tx(s, 'What the internship delivered', { x: 0.6, y: 1.5, w: 6.95, h: 0.5, fontSize: 20, bold: true,
    color: C.text2, fontFace: HEAD, objectName: 'Delivered heading' });
  tx(s, bullets([
    'Needle went from an early prototype to a secured production platform in a live pilot',
    'Its AI running cost fell from around ₹1.5 lakh to about ₹2,500 a month, without loss of quality',
    'navigatehr.in and Navigate Wisdom were designed, launched and maintained; loanswithppfs.com was developed and maintained',
    'The company extended the internship by three months',
  ], { paraSpaceAfter: 14 }), { x: 0.6, y: 2.15, w: 6.95, h: 3.7, fontSize: 18, objectName: 'Delivered points' });
  card(s, 7.85, 1.5, 4.88, 4.35, C.background2, 'Next steps card');
  await badge(s, 'LuArrowRight', 8.15, 1.8, 0.6, C.text2, HEX.lt1, 'Next steps');
  tx(s, 'Next steps', { x: 8.95, y: 1.8, w: 3.5, h: 0.6, valign: 'middle', fontSize: 20, bold: true,
    color: C.text2, fontFace: HEAD, objectName: 'Next steps heading' });
  tx(s, bullets([
    'Complete the pilot evaluation and build the features requested during it, such as the e-mail integration',
    'Periodic reviews of Needle\'s suggestions for bias and fairness',
    'Consent, retention and deletion practices under the DPDP Act, 2023',
    'Better website performance, accessibility and search visibility',
  ], { paraSpaceAfter: 8 }), { x: 8.15, y: 2.6, w: 4.35, h: 3.15, fontSize: 15, objectName: 'Next steps points' });
  tx(s, '“The value of technology in a business depends as much on the discipline around it as on the ' +
    'technology itself.”', {
    x: 0.6, y: 6.05, w: 12.13, h: 0.65, fontSize: 17, italic: true, color: C.accent2, fontFace: HEAD,
    objectName: 'Closing thought' });
  s.addNotes('Needle reached a secured production version in a live pilot at a fraction of the original cost, ' +
    'and the websites were launched and maintained. Next steps are the pilot evaluation and e-mail ' +
    'integration, bias reviews, data-protection practices and website improvements.');

  // 18. Thank you ------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: 'CLOSING_DARK', sectionTitle: 'Close' });
  s.addText('Thank you', { placeholder: 'title' });
  tx(s, 'Questions and discussion', { x: 0.7, y: 3.1, w: 7.9, h: 0.6, fontSize: 26, color: C.accent3,
    objectName: 'Questions' });
  tx(s, [
    { text: 'Abhimanyu Sharma', options: { fontSize: 20, bold: true, color: C.background1, breakLine: true } },
    { text: 'Reg. No. 24112309  ·  5 BSc Economics & Analytics', options: { fontSize: 15, color: C.background2 } },
  ], { x: 0.7, y: 4.35, w: 7.9, h: 0.85, objectName: 'Presenter' });
  card(s, 9.2, 1.25, 3.45, 4.75, C.background1, 'QR card');
  s.addImage({ path: QR, x: 9.425, y: 1.5, w: 3.0, h: 3.0, objectName: 'QR code',
    altText: 'QR code linking to these slides and the internship report on GitHub' });
  tx(s, [
    { text: 'Scan for these slides', options: { fontSize: 17, bold: true, color: C.text2, breakLine: true } },
    { text: 'and the full internship report', options: { fontSize: 14, color: C.accent5 } },
  ], { x: 9.35, y: 4.65, w: 3.15, h: 1.1, align: 'center', valign: 'middle', objectName: 'QR caption' });
  s.addNotes('Thank the panel and invite questions. The QR code opens these slides and the full report.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('wrote', OUT);
}

build().catch((e) => { console.error(e); process.exit(1); });
