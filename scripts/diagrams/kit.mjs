// Shared look and drawing helpers for the sugya diagrams.
// Canvas 1200 x 800. On a phone it is about 350px wide, so no text is set
// smaller than 30 units.
export const INK = '#2c2a35', BG = '#f7f0e1', CARD = '#fffaf0', MUTED = '#6d6676',
  RED = '#a23b2a', BLUE = '#2f5d7c', GREEN = '#4c6b3c', SAND = '#e6d7b8', GOLD = '#d9a93a', STONE = '#cfc3a8';

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
export const text = (x, y, s, { size = 34, weight = 500, fill = INK, anchor = 'start' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}">${esc(s)}</text>`;
export const lines = (x, y, list, o = {}) => list.map((s, i) => text(x, y + i * (o.gap || 42), s, o)).join('');
export const title = s => text(60, 78, s, { size: 44, weight: 700 });
export const rect = (x, y, w, h, fill, { stroke = INK, sw = 4, rx = 0 } = {}) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
export const card = (x, y, w, h) => rect(x, y, w, h, CARD, { stroke: SAND, sw: 3, rx: 16 });
export const dot = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
export const badge = (x, y, n, fill = INK, r = 30) => dot(x, y, r, fill) + text(x, y + 13, n, { anchor: 'middle', fill: '#fff', weight: 700, size: 36 });
export const path = (d, { stroke = INK, sw = 5, dash = '', arrow = false } = {}) =>
  `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"${dash ? ` stroke-dasharray="${dash}"` : ''}${arrow ? ` marker-end="url(#a)"` : ''}/>`;
export const north = (x, y) => path(`M${x} ${y + 80}V${y}`, { sw: 6, arrow: true }) + text(x, y + 116, 'North', { size: 30, weight: 600, anchor: 'middle' });
export const curtain = (x, y1, y2) => {
  let d = `M${x} ${y1}`;
  for (let y = y1; y + 40 <= y2; y += 40) d += 'q18 10 0 20q-18 10 0 20';
  return path(d, { stroke: RED, sw: 11 });
};
// A person seen from the front.
export const person = (x, y, fill) => `<g fill="${fill}"><circle cx="${x}" cy="${y - 46}" r="21"/><path d="M${x - 34} ${y + 48}Q${x - 34} ${y - 18} ${x} ${y - 18}Q${x + 34} ${y - 18} ${x + 34} ${y + 48}Z"/></g>`;
// A person seen from above, facing up the page.
export const walker = (x, y, fill) => `<g fill="${fill}" stroke="${CARD}" stroke-width="4"><ellipse cx="${x}" cy="${y}" rx="62" ry="28"/><path d="M${x - 10} ${y - 26}L${x} ${y - 42}L${x + 10} ${y - 26}Z"/><circle cx="${x}" cy="${y}" r="27"/></g>`;
export const sun = (x, y) => {
  let r = '';
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; r += `M${x + 42 * Math.cos(a)} ${y + 42 * Math.sin(a)}L${x + 60 * Math.cos(a)} ${y + 60 * Math.sin(a)}`; }
  return path(r, { stroke: GOLD, sw: 8 }) + dot(x, y, 32, GOLD);
};
// A sheep from the side, facing left.
export const sheep = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-30 20V52M-12 22V54M18 22V54M34 20V52" stroke="${INK}" stroke-width="8"/><g fill="#fff" stroke="${INK}" stroke-width="4"><ellipse cx="2" cy="0" rx="54" ry="32"/></g><ellipse cx="-58" cy="-16" rx="21" ry="15" fill="${INK}"/><path d="M-46 -26l16 -8l-4 14z" fill="${INK}"/></g>`;
// A goat from the side, facing left.
export const goat = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})" fill="${MUTED}" stroke="${MUTED}"><path d="M-30 16V54M-14 20V56M20 20V56M34 16V54" stroke-width="8"/><path d="M50 -10l14 -16" stroke-width="7"/><path d="M-48 -20Q0 -30 48 -20Q60 0 46 22H-40Q-52 8 -48 -20Z"/><path d="M-40 -8L-62 -44L-92 -34L-90 -24L-66 -20L-48 14Z"/><path d="M-66 -44q4 -26 24 -30M-72 -42q0 -28 18 -36" fill="none" stroke-width="5"/><path d="M-84 -24l2 16l8 -14z" stroke-width="1"/></g>`;
// A crown whose base is centred on (x, y).
export const crown = (x, y, fill) => `<path d="M${x - 70} ${y}L${x - 80} ${y - 70}L${x - 38} ${y - 36}L${x} ${y - 90}L${x + 38} ${y - 36}L${x + 80} ${y - 70}L${x + 70} ${y}Z" fill="${fill}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
export const svg = body => `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" viewBox="0 0 1200 800" font-family="Inter, 'Liberation Sans', Arial, sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker><pattern id="rest" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="16" height="16" fill="${CARD}"/><rect width="5" height="16" fill="${STONE}"/></pattern></defs><rect width="1200" height="800" fill="${BG}"/>${body}</svg>`;
