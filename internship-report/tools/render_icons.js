/* Render Lucide icons (react-icons/lu) to PNG files for build_progress_deck.py.
 *
 * Usage:
 *   NODE_PATH=<node_modules with react, react-dom, react-icons, sharp> \
 *   node render_icons.js <out_dir> <hex colour> <IconName> [<IconName> ...]
 *
 * Writes <out_dir>/<IconName>-<HEX>.png: 256 x 256 px, transparent background, drawn in the
 * given colour. build_progress_deck.py prints the exact commands when an icon is missing.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const sharp = require('sharp');
const lu = require('react-icons/lu');

const [out, hex, ...names] = process.argv.slice(2);
if (!out || !/^[0-9A-Fa-f]{6}$/.test(hex || '') || names.length === 0) {
  console.error('usage: node render_icons.js <out_dir> <hex colour> <IconName> [<IconName> ...]');
  process.exit(2);
}
fs.mkdirSync(out, { recursive: true });

(async () => {
  for (const name of names) {
    const Comp = lu[name];
    if (!Comp) throw new Error('unknown Lucide icon: ' + name);
    const svg = renderToStaticMarkup(React.createElement(Comp, { size: 256 }))
      .replace(/currentColor/g, '#' + hex);
    const file = path.join(out, `${name}-${hex.toUpperCase()}.png`);
    await sharp(Buffer.from(svg)).resize(256, 256).png().toFile(file);
  }
  console.log(`${names.length} icons written to ${out}`);
})().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
