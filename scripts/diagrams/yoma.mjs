// Yoma diagrams, one per sugya id. Every fact is from that sugya's Gemara or
// from Rashi on it (named in the picture); directions follow the text.
import { INK, CARD, MUTED, RED, BLUE, GREEN, SAND, GOLD, STONE, text, lines, title, rect, card, dot, badge, path, north, curtain, person, walker, sun, goat, crown } from './kit.mjs';

const drop = (x, y, on) => `<path d="M${x} ${y - 30}C${x + 8} ${y - 14} ${x + 20} ${y - 4} ${x + 20} ${y + 9}A20 20 0 0 1 ${x - 20} ${y + 9}C${x - 20} ${y - 4} ${x - 8} ${y - 14} ${x} ${y - 30}Z" fill="${on ? BLUE : 'none'}" stroke="${on ? BLUE : '#b9ac93'}" stroke-width="3"/>`;
const ramp = (x, y, w, h) => rect(x, y, w, h, '#e3dac6') + text(x - 14, y + h - 40, 'Ramp', { size: 32, weight: 600, anchor: 'end' });
// A bull seen from above, tail at (x, y), body running down the page.
const bull = (x, y, head) => `<g fill="${RED}"><path d="M${x} ${y + 24}q-16 -22 2 -44" stroke="${RED}" stroke-width="8" fill="none"/><ellipse cx="${x}" cy="${y + 110}" rx="46" ry="92"/>${head}</g>`;

// The outer or golden altar from above with corner numbers, for two views side by side.
const corners = (x, y, w, order, skip) => {
  const at = { NE: [x + w, y], NW: [x, y], SW: [x, y + w], SE: [x + w, y + w] };
  const legs = order.slice(1).map((c, i) => {
    const [x1, y1] = at[order[i]], [x2, y2] = at[c], dx = Math.sign(x2 - x1), dy = Math.sign(y2 - y1);
    return path(`M${x1 + dx * 36} ${y1 + dy * 36}L${x2 - dx * 38} ${y2 - dy * 38}`, { arrow: true });
  }).join('');
  return rect(x, y, w, w, GOLD) + legs + order.map((c, i) => badge(...at[c], i + 1, c === skip ? RED : INK)).join('');
};

export default {
  'yoma-008a-s02': {
    alt: 'Chart of the seven days. R. Meir: both priests are sprinkled on all seven. R. Yosei: both only on the third and seventh. R. Chanina Segan HaKohanim: the priest who burns the parah on all seven, the High Priest of Yom Kippur only on the third and seventh.',
    draw() {
      const all = [1, 2, 3, 4, 5, 6, 7], two = [3, 7];
      let s = title('On which of the seven days is he sprinkled?');
      for (const [x, h] of [[60, 'High Priest of Yom Kippur'], [640, 'Priest who burns the parah']]) {
        s += text(x, 160, h, { size: 36, weight: 700, fill: BLUE });
        for (const d of all) s += text(x + 24 + (d - 1) * 76, 212, d, { size: 32, anchor: 'middle', fill: MUTED, weight: 600 });
      }
      [['R. Meir', all, all], ['R. Yosei', two, two], ['R. Chanina Segan HaKohanim', two, all]].forEach(([n, l, r], i) => {
        const y = 228 + i * 160;
        s += card(36, y, 1128, 148) + text(60, y + 46, n, { size: 36, weight: 700 });
        for (const [x, on] of [[60, l], [640, r]]) for (const d of all) s += drop(x + 24 + (d - 1) * 76, y + 102, on.includes(d));
      });
      return s + drop(80, 752, true) + text(112, 764, 'sprinkled', { size: 32 }) + drop(330, 752, false) + text(362, 764, 'not sprinkled', { size: 32 });
    },
  },

  'yoma-15b-s02': {
    alt: 'The outer altar from above. The base runs along the north and west sides and one cubit into the east and south, so the southeast corner has none. Starting from the south, where the ramp is, he goes around to the right, passes the southeast corner, places blood first at the northeast and then at the southwest.',
    draw() {
      const x = 420, y = 170, w = 380, b = 34;
      return title('Why northeast first, then southwest?')
        + `<path d="M${x - b} ${y - b}H${x + w + b}V${y + b}H${x + w}V${y}H${x}V${y + w}H${x + b}V${y + w + b}H${x - b}Z" fill="${GOLD}" stroke="${INK}" stroke-width="4"/>`
        + rect(x, y, w, w, STONE) + ramp(530, y + w, 160, 140)
        + text(610, 375, 'Outer altar', { size: 36, weight: 700, anchor: 'middle' })
        + path('M700 655H890V240', { stroke: BLUE, sw: 7, arrow: true })
        + badge(x + w, y, 1, RED) + badge(x, y + w, 2, RED)
        + path(`M${x + w - 24} ${y + w - 24}l48 48m0 -48l-48 48`, { stroke: INK, sw: 9 })
        + lines(912, 470, ['He goes around', 'to the right'], { size: 32, fill: BLUE, weight: 600 })
        + lines(912, 580, ['Southeast:', 'no base here'], { size: 32, weight: 600 })
        + rect(56, 206, 34, 34, GOLD) + text(106, 235, 'Base (yesod)', { weight: 600 })
        + badge(73, 310, 1, RED, 24) + text(106, 322, 'First blood', { weight: 600 })
        + badge(73, 390, 2, RED, 24) + text(106, 402, 'Then here', { weight: 600 })
        + north(1090, 150)
        + text(60, 752, 'An olah’s blood needs a base under it. Rashi: he stands on the floor.', { size: 30 });
    },
  },

  'yoma-16b-s01': {
    alt: 'The width of the courtyard from south to north, 135 cubits, as Middot counts it: ramp and altar 62, then 8, the rings 24, 4, 4, and 8 to the wall, with the remainder by the south wall and at the pillars. Most of the altar is south of the middle.',
    draw() {
      const k = 8, x0 = 60, y = 260, h = 130;
      let at = 0, s = title('Is the altar in the middle of the courtyard?');
      const cells = [[12.5, 'url(#rest)', ''], [30, '#e3dac6', 'Ramp'], [32, GOLD, 'Altar'], [8, CARD, '8'], [24, '#b9cbd6', '24'], [4, CARD, '4'], [4, CARD, '4'], [12.5, 'url(#rest)', ''], [8, CARD, '8']];
      const mid = [];
      for (const [n, fill, label] of cells) {
        const x = x0 + at * k; mid.push(x + n * k / 2);
        s += rect(x, y, n * k, h, fill, { sw: 3 });
        if (label) s += text(x + n * k / 2, y + 78, label, { anchor: 'middle', weight: 700, size: label.length > 2 ? 36 : 32 });
        at += n;
      }
      const m = x0 + 67.5 * k;
      s += path(`M${m} 200V440`, { stroke: RED, sw: 6, dash: '14 8' }) + text(m, 184, 'middle of the 135 cubits', { anchor: 'middle', fill: RED, weight: 700, size: 32 })
        + text(60, 236, 'South wall', { size: 32, weight: 600 }) + text(1140, 236, 'North wall', { size: 32, weight: 600, anchor: 'end' })
        + path('M160 425V408H656V425', { sw: 4 }) + text(330, 462, 'ramp and altar: 62', { anchor: 'middle', weight: 600 })
        + text(60, 530, 'North of the altar, in cubits:', { weight: 700 })
        + lines(60, 580, ['8 to the rings', '24 for the rings', '4 to the tables'], { gap: 46 })
        + lines(480, 580, ['4 to the pillars', 'the place of the pillars', '8 to the courtyard wall'], { gap: 46 })
        + rect(890, 552, 34, 34, 'url(#rest)', { sw: 3 }) + lines(938, 580, ['the remainder', '(drawn here as', 'two equal parts)'], { size: 30, gap: 46 })
        + text(60, 756, 'Middot’s count: most of the altar stands in the south.', { size: 36, weight: 700, fill: RED });
      return s;
    },
  },

  'yoma-021b-s03': {
    alt: 'The altar smoke and the four directions. Leaning north: the poor are glad and householders sad. Leaning south: the poor are sad and householders glad. Leaning east: all are glad. Leaning west: all are sad.',
    draw() {
      const arm = (d) => path(d, { stroke: MUTED, sw: 9, arrow: true });
      return title('Which way does the altar smoke lean?')
        + arm('M600 385V315') + arm('M600 525V595') + arm('M680 455H750') + arm('M520 455H450')
        + rect(540, 395, 120, 120, STONE) + text(600, 465, 'Altar', { anchor: 'middle', weight: 700 })
        + card(290, 120, 620, 176) + lines(600, 166, ['North', 'The poor are glad, householders sad', 'Much rain: their fruit rots'], { anchor: 'middle', gap: 50, weight: 600 })
        + card(290, 616, 620, 164) + lines(600, 660, ['South', 'The poor are sad, householders glad', 'Little rain: their fruit keeps'], { anchor: 'middle', gap: 48, weight: 600 })
        + card(772, 380, 370, 150) + lines(957, 440, ['East', 'All are glad'], { anchor: 'middle', gap: 52, weight: 600, fill: GREEN })
        + card(58, 380, 370, 150) + lines(243, 440, ['West', 'All are sad'], { anchor: 'middle', gap: 52, weight: 600, fill: RED })
        + lines(60, 160, ['As the last', 'day of the', 'Chag ends'], { size: 30, fill: MUTED });
    },
  },

  'yoma-033b-s01': {
    alt: 'The Sanctuary from above. The table is in the north and the menorah in the south, each two and a half cubits from its wall and in sight of each other. The altar is centered between them but drawn a little east, toward the entrance, so one who enters meets it first.',
    draw() {
      const menorah = (x, y) => path([18, 36, 54].map(r => `M${x - r} ${y - 30}v6a${r} ${r} 0 0 0 ${2 * r} 0v-6`).join('') + `M${x} ${y - 30}V${y + 52}M${x - 26} ${y + 52}H${x + 26}`, { stroke: '#a87a12', sw: 7 });
      const gap = (y1, y2) => path(`M430 ${y1}V${y2}`, { stroke: MUTED, sw: 4 }) + path(`M418 ${y1}h24M418 ${y2}h24`, { stroke: MUTED, sw: 4 });
      return title('What does he meet first in the Sanctuary?')
        + path('M960 330V140H90V680H960V490', { sw: 14 })
        + curtain(150, 160, 660) + text(186, 420, 'Curtain', { fill: RED, weight: 600, size: 32 })
        + rect(420, 210, 180, 80, '#c98f4e') + text(510, 262, 'Table', { anchor: 'middle', weight: 700 })
        + menorah(510, 552) + text(590, 572, 'Menorah', { weight: 700 })
        + gap(150, 206) + text(452, 190, '2½ cubits', { size: 30, fill: MUTED })
        + gap(612, 670) + text(452, 654, '2½ cubits', { size: 30, fill: MUTED })
        + path('M510 302V506', { stroke: BLUE, sw: 5, dash: '12 9' })
        + lines(490, 396, ['in sight of', 'each other'], { size: 30, fill: BLUE, anchor: 'end', gap: 38 })
        + rect(600, 360, 110, 100, GOLD) + text(655, 421, 'Altar', { anchor: 'middle', weight: 700 })
        + path('M1080 410H730', { stroke: RED, sw: 8, arrow: true })
        + lines(985, 460, ['He enters', 'and meets', 'the altar', 'first'], { size: 30, fill: RED, weight: 600, gap: 38 })
        + north(1090, 150)
        + text(60, 756, 'The altar stands slightly outward. Rashi: east, toward the entrance.', { size: 32 });
    },
  },

  'yoma-036a-s02': {
    alt: 'Two drawings from above with the Sanctuary in the west and the altar in the east. Why not stand the bull straight, its rear to the altar? It might drop dung. This way: its tail to the north, its head to the south, and its head bent so that its face is to the west.',
    draw() {
      const side = (x, h, fill) => card(x, 110, 548, 590) + text(x + 24, 160, h, { size: 36, weight: 700, fill })
        + rect(x + 20, 250, 74, 330, '#e3dac6') + `<text transform="translate(${x + 68} 415) rotate(-90)" text-anchor="middle" font-size="32" font-weight="700" fill="${INK}">Sanctuary</text>`
        + rect(x + 390, 330, 138, 250, STONE) + text(x + 459, 466, 'Altar', { anchor: 'middle', weight: 700 });
      const headW = x => `<ellipse cx="${x - 34}" cy="${424}" rx="40" ry="24" fill="${RED}"/><path d="M${x - 14} 404q6 -20 -12 -30M${x - 14} 444q6 20 -12 30" stroke="${INK}" stroke-width="7" fill="none"/>`;
      return title('Head to the south, face to the west: how?')
        + side(36, 'Why not stand it straight?', MUTED)
        + `<g transform="translate(30 0) rotate(90 260 455)">${bull(260, 345, `<ellipse cx="260" cy="568" rx="24" ry="40"/><path d="M240 548q-20 6 -30 -12M280 548q20 6 30 -12" stroke="${INK}" stroke-width="7" fill="none"/>`)}</g>`
        + lines(60, 634, ['Its rear would face the altar', 'Abaye: it might drop dung'], { size: 32 })
        + side(616, 'Rav: it bends its head', RED)
        + bull(830, 222, '') + headW(806)
        + lines(640, 634, ['Tail north, head south (Rashi)', 'Face turned west'], { size: 32 })
        + text(60, 756, 'Seen from above, north at the top. The place of the tail follows Rashi.', { size: 32 });
    },
  },

  'yoma-037a-s04': {
    alt: 'Three positions of a student walking with his teacher, seen from above. Alongside him: a boor. Directly behind him: arrogant. Partly to the side and partly behind, so that part of the teacher’s side is covered: the answer, as Rashi explains.',
    draw() {
      const panel = (i, sx, sy, head, res, fill) => {
        const x = 36 + i * 382, c = x + 150;
        return card(x, 110, 364, 560) + text(x + 182, 164, head, { anchor: 'middle', weight: 700, size: 34 })
          + path(`M${c} 262V212`, { stroke: MUTED, arrow: true })
          + walker(c + sx, 330 + sy, fill) + walker(c, 330, INK)
          + lines(x + 182, 582, res, { anchor: 'middle', weight: 700, fill, size: 34 });
      };
      return title('Where does a student walk with his teacher?')
        + panel(0, 132, 0, 'Alongside him', ['A boor'], RED)
        + panel(1, 0, 110, 'Behind him', ['Arrogant'], RED)
        + panel(2, 92, 76, 'Partly to the side', ['This is how', 'he walks'], GREEN)
        + walker(90, 736, INK).replace('<g ', '<g transform="translate(27 220) scale(.7)" ') + text(150, 746, 'teacher', { size: 32 })
        + text(330, 746, 'Rashi: he covers part of his teacher’s side.', { size: 32 });
    },
  },

  'yoma-052b-s02': {
    alt: 'Plan of the route to the Ark, seen from above. He enters at the southern opening of the outer curtain, walks north between the two curtains, enters at the northern opening of the inner curtain, then turns south and walks along the curtain to the Ark. The Gemara asks which Temple had both two curtains and an Ark.',
    draw() {
      const y0 = 130, y1 = 610;
      return title('The Mishnah’s route to the Ark')
        + path(`M1140 ${y0}H60V${y1}H1140`, { sw: 14 })
        + curtain(560, 244, y1 + 1) + curtain(740, y0 + 8, 490)
        + rect(255, 315, 110, 110, GOLD) + text(310, 381, 'Ark', { anchor: 'middle', weight: 700 })
        + path('M1060 550H650V195H480V370H385', { stroke: BLUE, sw: 8, arrow: true })
        + badge(850, 550, 1, BLUE) + badge(650, 390, 2, BLUE) + badge(560, 195, 3, BLUE) + badge(480, 290, 4, BLUE)
        + lines(120, 190, ['Holy of', 'Holies'], { weight: 700, size: 36 })
        + text(775, 190, 'Sanctuary', { weight: 700, size: 36 })
        + lines(775, 380, ['Outer curtain:', 'open at the south'], { fill: RED, weight: 600, size: 32 })
        + lines(100, 520, ['Inner curtain:', 'open at the north'], { fill: RED, weight: 600, size: 32 })
        + north(1100, 165)
        + lines(60, 656, ['1  In at the southern opening', '2  North between the curtains'], { size: 32, gap: 44 })
        + lines(600, 656, ['3  In at the northern opening', '4  South along the curtain to the Ark'], { size: 32, gap: 44 })
        + text(60, 762, 'The Gemara asks: which Temple had both two curtains and an Ark?', { size: 32, weight: 700, fill: RED });
    },
  },

  'yoma-058b-s01': {
    alt: 'The golden altar from above. The corners are numbered in the order of the Mishnah’s first view: northeast, northwest, southwest, southeast. R. Eliezer: he stood in his place. When he sprinkles on the curtain, on Yom Kippur he stands on the inner side, between the altar and the curtain; for the other bull he stands on the outer side (R. Nechemya).',
    draw() {
      const go = d => path(d, { arrow: true });
      return title('The golden altar, seen from above')
        + curtain(80, 130, 650) + text(116, 160, 'Curtain', { size: 36, weight: 700, fill: RED })
        + rect(500, 250, 280, 280, GOLD) + lines(640, 382, ['Golden', 'altar'], { size: 36, weight: 700, anchor: 'middle' })
        + go('M738 250H542') + go('M500 292V488') + go('M542 530H738')
        + badge(780, 250, 1) + badge(500, 250, 2) + badge(500, 530, 3) + badge(780, 530, 4)
        + person(285, 385, BLUE) + text(285, 480, 'Yom Kippur:', { size: 36, anchor: 'middle', weight: 700, fill: BLUE }) + text(285, 522, 'inner side', { size: 36, anchor: 'middle', fill: BLUE })
        + person(990, 385, RED) + text(990, 480, 'The other bull:', { size: 36, anchor: 'middle', weight: 700, fill: RED }) + text(990, 522, 'outer side', { size: 36, anchor: 'middle', fill: RED })
        + lines(990, 562, ['(Rashi: the anointed', 'priest’s bull and the', 'community’s bull)'], { size: 30, gap: 36, anchor: 'middle', fill: RED })
        + north(1110, 120)
        + lines(60, 706, ['1 to 4: the first view in the Mishnah. R. Eliezer: he stood in place.', 'Figures: where he stands to sprinkle on the curtain (R. Nechemya)'], { gap: 50, weight: 600 });
    },
  },

  'yoma-062b-s01': {
    alt: 'The altar from above. The morning daily offering is slaughtered at the northwest corner and the afternoon one at the northeast corner, each at the second ring, on the side away from the sun. Rashi: in the morning this keeps it far from the shadow of the high east wall.',
    draw() {
      const ring = (x, y, on, c) => `<circle cx="${x}" cy="${y}" r="24" fill="${on ? c : 'none'}" stroke="${on ? c : MUTED}" stroke-width="7"/>`;
      return title('Where is each daily offering slaughtered?')
        + rect(440, 400, 320, 230, STONE) + text(600, 526, 'Altar', { anchor: 'middle', weight: 700, size: 36 })
        + ring(470, 340, false) + ring(470, 250, true, BLUE) + ring(730, 340, false) + ring(730, 250, true, RED)
        + lines(600, 262, ['2nd ring'], { anchor: 'middle', size: 32, weight: 600 }) + text(600, 352, '1st ring', { anchor: 'middle', size: 32, fill: MUTED })
        + lines(420, 216, ['Morning lamb', 'northwest corner'], { anchor: 'end', fill: BLUE, weight: 700 })
        + lines(780, 216, ['Afternoon lamb', 'northeast corner'], { fill: RED, weight: 700 })
        + sun(960, 420) + lines(960, 530, ['Morning sun,', 'from the east'], { anchor: 'middle', fill: BLUE, weight: 600, size: 32 })
        + sun(190, 480) + lines(190, 590, ['Afternoon sun,', 'from the west'], { anchor: 'middle', fill: RED, weight: 600, size: 32 })
        + north(1110, 270)
        + lines(60, 706, ['“Two for the day”: opposite the day.', 'Rashi: in the morning, far from the high east wall and its shadow.'], { gap: 50, weight: 600 });
    },
  },

  'yoma-025a-s01': {
    alt: 'The Chamber of Hewn Stone from above, split in two. The lottery circle is in the east, in the sacred half; the elder sits in the west, in the non-sacred half. One doorway opens to each side.',
    draw() {
      let ring = '';
      for (let i = 0; i < 12; i++) ring += dot(760 + 88 * Math.cos(i * Math.PI / 6), 350 + 88 * Math.sin(i * Math.PI / 6), 17, BLUE);
      return title('Abaye: a chamber half sacred, half not')
        + rect(200, 140, 400, 410, CARD, { sw: 0 }) + rect(600, 140, 400, 410, '#dfe7ec', { sw: 0 })
        + path('M200 290V140H1000V290M1000 410V550H200V410', { sw: 14 }) + path('M600 147V543', { stroke: MUTED, dash: '14 10' })
        + text(400, 200, 'Not sacred', { anchor: 'middle', weight: 700, size: 36, fill: RED }) + text(800, 200, 'Sacred', { anchor: 'middle', weight: 700, size: 36, fill: BLUE })
        + person(420, 350, RED) + lines(420, 440, ['The elder sits', 'in the west'], { anchor: 'middle', weight: 600 })
        + ring + lines(760, 340, ['The', 'lottery'], { anchor: 'middle', weight: 600, size: 32, gap: 38 }) + text(790, 500, 'in the east', { anchor: 'middle', weight: 600 })
        + path('M190 350H70', { stroke: RED, sw: 7, arrow: true }) + lines(60, 410, ['Doorway'], { size: 30, fill: RED, weight: 600 })
        + path('M1010 350H1130', { stroke: BLUE, sw: 7, arrow: true }) + lines(1020, 410, ['Doorway'], { size: 30, fill: BLUE, weight: 600 })
        + lines(60, 612, ['All sacred? No: only kings of David’s house may sit in the courtyard.', 'All non-sacred? No: the lottery must be “in the house of God”.'], { size: 32, gap: 48, weight: 600 })
        + text(60, 752, 'The walls the doorways are in are only for illustration.', { size: 30, fill: MUTED });
    },
  },

  'yoma-037a-s05': {
    alt: 'Three ways to put lots on the two goats. Two lots on each: no. Both the Lord’s and Azazel’s lot on each: no. One lot for the Lord on one goat and one lot for Azazel on the other: yes.',
    draw() {
      const tile = (x, y, s) => rect(x, y, 134, 50, '#e9d3a4', { sw: 3, rx: 8 }) + (s ? text(x + 67, y + 36, s, { anchor: 'middle', size: 30, weight: 600 }) : '');
      const panel = (i, head, lots, res, fill) => {
        const x = 36 + i * 382;
        return card(x, 110, 364, 540) + lines(x + 182, 160, head, { anchor: 'middle', weight: 700, gap: 40 })
          + lots.map((l, j) => goat(x + 120, 310 + j * 170, 0.95) + l.map((s, k) => tile(x + 208, 292 + j * 170 + (k - (l.length - 1) / 2) * 60 - 6, s)).join('')).join('')
          + text(x + 182, 620, res, { anchor: 'middle', weight: 700, fill, size: 40 });
      };
      return title('How are the two lots placed?')
        + panel(0, ['Two lots', 'on each goat?'], [['', ''], ['', '']], 'No', RED)
        + panel(1, ['Both kinds', 'on each goat?'], [['Lord', 'Azazel'], ['Lord', 'Azazel']], 'No', RED)
        + panel(2, ['One lot', 'on each goat'], [['Lord'], ['Azazel']], 'Yes', GREEN)
        + lines(60, 704, ['“One lot for the Lord and one lot for Azazel.”', '“Lots”: the two are alike in material and in size.'], { gap: 50, weight: 600 });
    },
  },

  'yoma-039a-s02': {
    alt: 'Table. In the forty years of Shimon HaTzaddik the lot came up in the right hand, the crimson strip turned white, the western lamp burned, the altar fire grew strong, and there was blessing in the omer, the two loaves and the showbread. From then onward the first four happened only sometimes, and a curse was sent into the omer, the loaves and the showbread.',
    draw() {
      const rows = [['The lot', 'in the right hand', 'sometimes right,', 'sometimes left'], ['Crimson strip', 'turned white', 'sometimes white,', 'sometimes not'], ['Western lamp', 'kept burning', 'sometimes burned,', 'sometimes went out'], ['Altar fire', 'grew strong', 'sometimes strong,', 'sometimes not'], ['Omer, two loaves,', 'blessing', 'curse', '']];
      return title('Shimon HaTzaddik’s forty years, and after')
        + rect(396, 112, 366, 660, '#e4ebdc', { sw: 0, rx: 16 }) + rect(778, 112, 386, 660, '#f1dfd6', { sw: 0, rx: 16 })
        + text(579, 164, 'His forty years', { anchor: 'middle', weight: 700, size: 36, fill: GREEN }) + text(971, 164, 'From then onward', { anchor: 'middle', weight: 700, size: 36, fill: RED })
        + rows.map(([a, b, c, d], i) => {
          const y = 190 + i * 116;
          return path(`M40 ${y}H1160`, { stroke: STONE, sw: 3 }) + (i === 4 ? lines(48, y + 52, [a, 'showbread'], { weight: 700, size: 32 }) : text(48, y + 70, a, { weight: 700, size: 36 }))
            + text(579, y + 70, b, { anchor: 'middle', weight: 600, size: 34 }) + (d ? lines(971, y + 50, [c, d], { anchor: 'middle', weight: 600, size: 34 }) : text(971, y + 70, c, { anchor: 'middle', weight: 600, size: 34 }));
        }).join('');
    },
  },

  'yoma-058b-s02': {
    alt: 'Two routes around the golden altar, seen from above. Rabbi Akiva: southeast, southwest, northwest, northeast. Rabbi Yosei HaGelili: northeast, northwest, southwest, southeast. Neither starts at the corner he meets first, which Rashi says is the southwest for Rabbi Akiva and the northwest for Rabbi Yosei HaGelili.',
    draw() {
      const half = (x, name, order, first, way) => card(x, 110, 548, 500) + text(x + 24, 162, name, { size: 36, weight: 700 })
        + curtain(x + 50, 200, 510) + corners(x + 190, 240, 230, order, first)
        + text(x + 24, 582, way, { size: 31, weight: 600, fill: BLUE });
      return title('Which corner of the golden altar is first?')
        + half(36, 'R. Akiva', ['SE', 'SW', 'NW', 'NE'], 'SW', 'Rashi: he goes around to the left')
        + half(616, 'R. Yosei HaGelili', ['NE', 'NW', 'SW', 'SE'], 'NW', 'Rashi: he goes around to the right')
        + north(1110, 270)
        + dot(76, 656, 20, RED) + text(110, 668, 'The corner he meets first, by Rashi. He does not start there:', { size: 32, weight: 600 })
        + text(110, 712, '“and he shall go out to the altar”, until he is past the whole altar.', { size: 32 })
        + text(110, 760, 'The curtain is on the west side.', { size: 32, fill: MUTED });
    },
  },

  'yoma-059a-s07': {
    alt: 'Pouring the leftover blood. The outer altar from above, with the Sanctuary to its west and the ramp to its south. First baraita: coming out of the Sanctuary he pours on the near western base, and coming down the ramp on the near southern base. Rabbi Yishmael: both on the west. Rabbi Shimon ben Yochai: both on the south; Rav Ashi explains that he holds the entrance is south of the altar. In his school they taught that Rabbi Yishmael too said both south.',
    draw() {
      const view = (y, who, a, b) => card(690, y, 474, 150) + text(714, y + 46, who, { weight: 700 }) + text(714, y + 90, `Inner blood: ${a}`, { size: 32, fill: BLUE, weight: 600 }) + text(714, y + 132, `Outer blood: ${b}`, { size: 32, fill: RED, weight: 600 });
      return title('On which base is the leftover blood poured?')
        + rect(40, 190, 90, 300, '#e3dac6') + `<text transform="translate(97 340) rotate(-90)" text-anchor="middle" font-size="34" font-weight="700" fill="${INK}">Sanctuary</text>`
        + rect(320, 210, 270, 270, STONE) + text(455, 356, 'Outer altar', { anchor: 'middle', weight: 700 })
        + rect(400, 480, 110, 150, '#e3dac6') + text(528, 566, 'Ramp', { size: 32, weight: 600 })
        + path('M140 340H308', { stroke: BLUE, sw: 8, arrow: true }) + lines(148, 262, ['west', 'base'], { fill: BLUE, weight: 700 })
        + path('M455 505V596H360V494', { stroke: RED, sw: 8, arrow: true }) + lines(228, 540, ['south', 'base'], { fill: RED, weight: 700 })
        + north(84, 526)
        + view(110, 'First baraita', 'west', 'south') + view(276, 'R. Yishmael', 'west', 'west') + view(442, 'R. Shimon ben Yochai', 'south', 'south')
        + lines(60, 690, ['Drawn: the first baraita. Each time he pours on the base nearest him.', 'R. Shimon (Rav Ashi): the entrance is south of the altar, not as drawn.', 'In his school they taught that R. Yishmael too said: both south.'], { size: 32, gap: 41, weight: 600 });
    },
  },

  'yoma-072b-s02': {
    alt: 'Three crowns. The altar’s, which Rashi explains as priesthood: Aaron merited it and took it. The table’s, kingship: David merited it and took it. The ark’s, Torah: it still lies there, and whoever wishes may come and take it.',
    draw() {
      const col = (i, name, sign, who, fill) => {
        const x = 36 + i * 382;
        return card(x, 110, 364, 520) + crown(x + 182, 260, fill) + text(x + 182, 326, name, { anchor: 'middle', size: 40, weight: 700 })
          + text(x + 182, 382, `Rashi: ${sign}`, { anchor: 'middle', size: 34, fill: MUTED, weight: 600 }) + lines(x + 182, 460, who, { anchor: 'middle', size: 34, weight: 600, gap: 46 });
      };
      return title('R. Yochanan: three crowns')
        + col(0, 'The altar', 'priesthood', ['Aaron merited it', 'and took it'], '#d9d4c8') + col(1, 'The table', 'kingship', ['David merited it', 'and took it'], '#d9d4c8')
        + col(2, 'The ark', 'Torah', ['Still lying there:', 'whoever wishes', 'may come', 'and take it'], GOLD)
        + lines(60, 700, ['Is the ark’s crown worth less? No: “By me kings reign.”', 'Rashi: the one who makes kings is greater than the king.'], { gap: 50, weight: 600 });
    },
  },

  'yoma-081a-s02': {
    alt: 'Rabbi Yehoshua’s rule as a grid. Same impurity and same measure: they combine. Same impurity but different measure, same measure but different impurity, or neither the same: they do not combine.',
    draw() {
      const cell = (x, y, yes, eg) => rect(x, y, 440, 190, yes ? '#e4ebdc' : CARD, { stroke: SAND, sw: 3, rx: 12 })
        + text(x + 220, y + 60, yes ? 'Combine' : 'Do not combine', { anchor: 'middle', size: 40, weight: 700, fill: yes ? GREEN : RED })
        + lines(x + 220, y + 114, eg, { anchor: 'middle', size: 30, gap: 40 });
      return title('R. Yehoshua: when do two halves combine?')
        + text(480, 152, 'Same measure', { anchor: 'middle', size: 36, weight: 700 }) + text(940, 152, 'Different measure', { anchor: 'middle', size: 36, weight: 700 })
        + lines(48, 262, ['Same', 'impurity'], { size: 36, weight: 700 }) + lines(48, 462, ['Different', 'impurity'], { size: 36, weight: 700 })
        + cell(260, 176, true, ['half an olive’s bulk', 'from each of two corpses']) + cell(720, 176, false, ['a creeping creature', 'and an animal carcass'])
        + cell(260, 380, false, ['a human corpse', 'and an animal carcass']) + cell(720, 380, false, [])
        + text(260, 610, 'The examples are Rashi’s.', { size: 30, fill: MUTED })
        + lines(48, 668, ['Eating and drinking on Yom Kippur do not combine. Rav Chisda: that is', 'R. Yehoshua’s view. Rav Nachman: the Rabbis agree here, since the two', 'together do not settle a person’s mind.'], { size: 32, gap: 44, weight: 600 });
    },
  },

  'yoma-082a-s01': {
    alt: 'Ages for training children to fast. Rav Huna, a girl: 8 and 9 trained for hours, 10 and 11 complete the fast by rabbinic law, 12 by Torah law. Rav Nachman, a boy: 9 and 10 for hours, 11 and 12 by rabbinic law, 13 by Torah law. Rabbi Yochanan: 10 and 11 for hours, 12 by Torah law, with no rabbinic stage.',
    draw() {
      const HOURS = '#f0d9a0', RAB = '#a9c1d0', TORAH = BLUE, x0 = 330, w = 134;
      const row = (y, who, note, from, stages) => text(48, y + 46, who, { size: 36, weight: 700 }) + text(48, y + 88, note, { size: 32, fill: MUTED })
        + stages.map((c, i) => rect(x0 + (from + i - 8) * w, y, w, 100, c, { sw: 3 }) + text(x0 + (from + i - 7.5) * w, y + 64, from + i, { anchor: 'middle', size: 40, weight: 700, fill: c === TORAH ? '#fff' : INK })).join('');
      return title('At what age does a child fast on Yom Kippur?')
        + row(140, 'Rav Huna', 'a girl', 8, [HOURS, HOURS, RAB, RAB, TORAH]) + row(290, 'Rav Nachman', 'a boy', 9, [HOURS, HOURS, RAB, RAB, TORAH]) + row(440, 'R. Yochanan', 'no rabbinic stage', 10, [HOURS, HOURS, TORAH])
        + [[HOURS, 'Trained to fast for some hours'], [RAB, 'Completes the fast by rabbinic law'], [TORAH, 'Completes the fast by Torah law']].map(([c, s], i) => rect(60, 600 + i * 56, 40, 40, c, { sw: 3 }) + text(120, 632 + i * 56, s, { weight: 600 })).join('');
    },
  },

  'yoma-022a-s02': {
    alt: 'The race up the ramp, seen from above as a strip: four cubits of ground, the first four cubits of the ramp, the middle of the ramp, and the last four cubits next to the altar. Rav Pappa rules out the first three and says the four cubits next to the altar decide. He then asks whether those four include the cubit of the base and the cubit of the ledge or are besides them; it is left open.',
    draw() {
      const zone = (x, w, fill, a, b) => rect(x, 200, w, 150, fill) + lines(x + w / 2, b ? 262 : 286, b ? [a, b] : [a], { size: 30, weight: 700, anchor: 'middle', fill: fill === GREEN ? '#fff' : INK });
      const row = (y, fill, head, why) => dot(76, y - 11, 14, fill) + text(108, y, head, { weight: 700, size: 32 }) + text(470, y, why, { size: 32 });
      return title('Which four cubits decide the race?')
        + zone(60, 180, '#fff', 'Ground', '4 cubits') + zone(240, 180, '#e3dac6', 'Ramp', 'first 4') + zone(420, 330, '#e3dac6', 'Ramp', 'in between') + zone(750, 180, GREEN, 'Ramp', 'last 4') + zone(930, 210, STONE, 'Altar', '')
        + path('M80 160H700', { stroke: BLUE, sw: 8, arrow: true }) + text(730, 172, 'the priests run up', { fill: BLUE, weight: 700, size: 32 })
        + row(424, RED, 'Ground: no', '“They run and go up the ramp”')
        + row(478, RED, 'First four: no', 'First they go up, then “whoever gets ahead”')
        + row(532, RED, 'In between: no', 'No marker shows where it is')
        + row(586, GREEN, 'Next to the altar', 'Clear to Rav Pappa: this is what we learned')
        + lines(60, 672, ['He asks: do those four cubits include the cubit of the base', 'and the cubit of the ledge, or are they besides them? (Left open.)'], { weight: 700, fill: BLUE, gap: 46 });
    },
  },

  'yoma-031a-s02': {
    alt: 'Side view. The courtyard floor is at the bottom. The opening of the Water Gate is twenty cubits high, and three cubits of water for immersion stand above it, twenty-three in all. The spring Ein Eitam is drawn at the same height of twenty-three cubits, because its water reaches the top of the gate.',
    draw() {
      const base = 640, u = 19, y20 = base - 20 * u, y23 = base - 23 * u;
      return title('How high was the spring of Ein Eitam?')
        + `<path d="M40 ${base}V${y23 + 40}Q90 ${y23 - 10} 190 ${y23}L300 ${base}Z" fill="${GREEN}" stroke="${INK}" stroke-width="4"/>`
        + text(60, 170, 'Ein Eitam', { weight: 700, fill: GREEN })
        + path(`M190 ${y23}H606`, { stroke: BLUE, sw: 8, dash: '18 12', arrow: true }) + text(398, y23 - 22, 'its water', { fill: BLUE, weight: 700, anchor: 'middle' })
        + rect(560, y20, 50, 20 * u, STONE) + rect(790, y20, 50, 20 * u, STONE) + rect(610, y23, 180, 3 * u, '#9fc0d6')
        + text(700, y23 + 41, 'water', { anchor: 'middle', weight: 700, size: 32 }) + lines(700, 440, ['Water', 'Gate'], { anchor: 'middle', weight: 700 })
        + path(`M40 ${base}H1160`, { sw: 8 }) + text(1150, base - 20, 'Courtyard floor', { anchor: 'end', size: 32, weight: 600 })
        + path(`M880 ${base - 6}V${y20 + 6}`, { arrow: true }) + lines(904, 430, ['opening:', '20 cubits'], { weight: 700, size: 32 })
        + path(`M880 ${y20 - 2}V${y23}`, { stroke: BLUE, sw: 8 }) + text(1150, 160, 'For his first immersion:', { size: 32, anchor: 'end', fill: BLUE }) + text(904, y20 - 18, 'water: 3 cubits', { weight: 700, size: 32, fill: BLUE })
        + lines(60, 700, ['Abaye: the spring is 23 cubits above the courtyard floor.', 'Rashi: water cannot rise higher than the place it springs from.'], { size: 34, gap: 48, weight: 600 });
    },
  },

  'yoma-032a-s02': {
    alt: 'The five services of the High Priest on Yom Kippur in order, with an immersion and two sanctifications for each: the morning daily offering in gold garments, the service of the day in white, his ram and the people’s ram in gold, taking out the ladle and the fire-pan in white, and the afternoon daily offering in gold. Five immersions and ten sanctifications. In the order the verses are written there would be only three and six.',
    draw() {
      const row = (i, name, gold) => {
        const y = 112 + i * 100;
        return rect(60, y, 800, 84, gold ? GOLD : '#fff', { sw: 3, rx: 12 }) + badge(108, y + 42, i + 1) + text(160, y + 54, name, { weight: 700 }) + text(840, y + 54, gold ? 'gold' : 'white', { anchor: 'end', weight: 600 });
      };
      return title('Five services, five changes of garments')
        + row(0, 'Morning daily offering', true) + row(1, 'The service of the day', false) + row(2, 'His ram, the people’s ram', true) + row(3, 'Taking out ladle and pan', false) + row(4, 'Afternoon daily offering', true)
        + card(884, 112, 280, 484) + lines(1024, 172, ['Each service:'], { anchor: 'middle', weight: 700 }) + lines(1024, 226, ['1 immersion', '2 sanctifications'], { anchor: 'middle', size: 32, gap: 44 })
        + text(1024, 370, 'Together:', { anchor: 'middle', weight: 700 }) + lines(1024, 426, ['5 immersions', '10 sanctifications'], { anchor: 'middle', size: 30, gap: 44, weight: 700, fill: BLUE })
        + lines(60, 664, ['“And Aaron shall come” (step 4) is written before step 3.', 'Rav Chisda: tradition gives 5 and 10; in the written order', 'there would be only 3 immersions and 6 sanctifications.'], { gap: 48, weight: 600 });
    },
  },

  'yoma-045a-s06': {
    alt: 'Which arrangements of wood burn on the altar. Rabbi Yehuda: the large one and the one for incense, two every day and three on Yom Kippur. Rabbi Yosei adds one for keeping the fire, three and four. Rabbi Meir adds one for limbs and fats not consumed in the evening, four and five. All add one more on Yom Kippur.',
    draw() {
      const flame = (x, y, fill) => `<path d="M${x} ${y - 32}C${x + 2} ${y - 14} ${x + 22} ${y - 10} ${x + 20} ${y + 8}C${x + 18} ${y + 22} ${x - 18} ${y + 22} ${x - 20} ${y + 8}C${x - 21} ${y - 4} ${x - 14} ${y - 8} ${x - 13} ${y - 20}C${x - 6} ${y - 16} ${x - 5} ${y - 12} ${x - 5} ${y - 8}C${x + 1} ${y - 14} ${x + 2} ${y - 22} ${x} ${y - 32}Z" fill="${fill}"/>` + path(`M${x - 30} ${y + 28}L${x + 30} ${y + 16}M${x - 30} ${y + 16}L${x + 30} ${y + 28}`, { sw: 8 });
      const X = [560, 780, 1000];
      return title('How many arrangements of wood on the altar?')
        + ['R. Yehuda', 'R. Yosei', 'R. Meir'].map((s, i) => text(X[i], 160, s, { anchor: 'middle', weight: 700, size: 32 })).join('')
        + [0, 1, 2, 3, 4].map(r => card(36, 184 + r * 84, 1128, 76)).join('')
        + [['The large arrangement', [1, 1, 1]], ['For the incense', [1, 1, 1]], ['To keep the fire going', [0, 1, 1]], ['For limbs left from evening', [0, 0, 1]], ['Added today, Yom Kippur', [1, 1, 1]]].map(([s, u], r) => text(60, 234 + r * 84, s, { size: 34, weight: 600, fill: r === 4 ? '#8a5f00' : INK })
          + u.map((v, i) => { const x = X[i], y = 224 + r * 84; return v ? flame(x, y, r === 4 ? GOLD : RED) : text(x, y + 10, 'no', { anchor: 'middle', fill: MUTED, size: 32 }); }).join('')).join('')
        + text(60, 646, 'Every day', { weight: 700 }) + [2, 3, 4].map((n, i) => text(X[i], 650, n, { anchor: 'middle', size: 44, weight: 700, fill: RED })).join('')
        + text(60, 700, 'Yom Kippur', { weight: 700, fill: '#8a5f00' }) + [3, 4, 5].map((n, i) => text(X[i], 704, n, { anchor: 'middle', size: 44, weight: 700, fill: '#8a5f00' })).join('')
        + text(60, 762, 'R. Yehuda and R. Yosei: leftover limbs go back on the large one.', { size: 32, weight: 600 });
    },
  },

  'yoma-051b-s03': {
    alt: 'The Sanctuary from above, west at the left with the curtain, and the entrance from the east. The table is in the north, the menorah in the south and the golden altar between them, drawn slightly toward the east. Rabbi Yehuda: he walks between the altar and the menorah; there are two curtains, the outer open at the south and the inner at the north. Rabbi Meir: between the table and the altar, to an opening in the north. Some say, and Rav Chisda says it is Rabbi Yosei: between the table and the north wall.',
    draw() {
      const way = (d, fill) => path(d, { stroke: fill, sw: 8, arrow: true });
      return title('By which path does he walk to the curtain?')
        + rect(160, 110, 880, 440, CARD, { sw: 10 }) + rect(1034, 270, 12, 120, CARD, { sw: 0 })
        + curtain(200, 122, 540) + `<text transform="translate(130 330) rotate(-90)" text-anchor="middle" font-size="32" font-weight="700" fill="${RED}">Curtain</text>`
        + rect(420, 206, 190, 74, '#c89b5a') + text(515, 255, 'Table', { anchor: 'middle', weight: 700 })
        + rect(580, 300, 100, 80, GOLD) + text(630, 351, 'Altar', { anchor: 'middle', weight: 700, size: 32 })
        + rect(420, 430, 190, 60, GOLD) + text(515, 472, 'Menorah', { anchor: 'middle', weight: 700 })
        + way('M1130 316H960V164H246', GREEN) + way('M1130 330H750Q720 330 700 290H560Q530 318 480 318H300L246 230', BLUE) + way('M1130 346H750Q720 346 700 408H560Q520 390 480 390H300L246 470', RED)
        + text(1110, 250, 'East', { size: 30, weight: 600, anchor: 'middle' }) + north(1110, 420)
        + [['Between table and wall: “some say”; Rav Chisda: R. Yosei', GREEN], ['Between table and altar: R. Meir', BLUE], ['Between altar and menorah: R. Yehuda', RED]].map(([s, c], i) => dot(76, 576 + i * 41, 14, c) + text(108, 588 + i * 41, s, { weight: 700, fill: c })).join('')
        + lines(60, 712, ['R. Yehuda: two curtains, the outer open at the south, the inner north.', 'R. Meir, R. Yosei: north. R. Meir avoids the way by the wall: the', 'tables block it, or it is not proper before the Shechina.'], { weight: 600, size: 31, gap: 34 });
    },
  },

  'yoma-052a-s01': {
    alt: 'The hundred cubits of the Sanctuary building in the order the Mishnah lists them: wall of the Entrance Hall 5, Entrance Hall 11, wall of the Sanctuary 6, its length 40, the partition 1, the Holy of Holies 20, wall of the Sanctuary 6, the chamber 6, and wall of the chamber 5. The one cubit of the partition is marked: the doubt is whether its holiness is like the inside or like the outside.',
    draw() {
      const parts = [[5, INK, 'Wall of the Entrance Hall'], [11, SAND, 'Entrance Hall'], [6, INK, 'Wall of the Sanctuary'], [40, '#fff', 'Sanctuary'], [1, RED, 'Partition'], [20, '#cfdce4', 'Holy of Holies'], [6, INK, 'Wall of the Sanctuary'], [6, SAND, 'Chamber'], [5, INK, 'Wall of the chamber']];
      let x = 60, bar = '';
      for (const [n, fill] of parts) { const w = n * 10.8; bar += rect(x, 130, w, 150, fill, { sw: 3 }) + (n > 1 ? text(x + w / 2, 219, n, { anchor: 'middle', size: 36, weight: 700, fill: fill === INK ? '#fff' : INK }) : ''); x += w; }
      const px = 60 + 62.5 * 10.8;
      return title('A hundred cubits, and one in doubt')
        + bar + path(`M${px} 360V300`, { stroke: RED, sw: 7, arrow: true }) + text(px, 398, 'The partition: 1 cubit', { anchor: 'middle', weight: 700, fill: RED })
        + text(395, 326, 'Sanctuary', { anchor: 'middle', weight: 700 }) + text(900, 326, 'Holy of Holies', { anchor: 'middle', weight: 700 })
        + lines(173, 326, ['Entrance', 'Hall'], { anchor: 'middle', size: 30, weight: 600, gap: 36 }) + text(1050, 366, 'Chamber', { anchor: 'middle', size: 30, weight: 600 }) + text(1140, 420, 'dark: walls', { anchor: 'end', size: 30, fill: MUTED })
        + lines(60, 476, ['R. Natan: the Sages did not decide about this cubit.', 'Ravina: is it that the verse gives 40 and 20, and we do not', 'know which of them includes it? But the Mishnah counts it', 'separately: 5 + 11 + 6 + 40 + 1 + 20 + 6 + 6 + 5 = 100.'], { gap: 48, weight: 600 })
        + lines(60, 692, ['So the doubt is its holiness: is it like the inside,', 'or like the outside?'], { gap: 48, weight: 700, fill: RED });
    },
  },

  'yoma-055a-s03': {
    alt: 'How the High Priest counts the sprinklings. Rabbi Meir: one, one and one, one and two, up to one and seven. Rabbi Yehuda: one, one and one, two and one, up to seven and one. They do not disagree: each follows the way of counting in his own place.',
    draw() {
      const N = ['one', 'two', 'three', 'four', 'five', 'six', 'seven'];
      const col = (x, who, say) => card(x, 106, 550, 484) + text(x + 28, 156, who, { weight: 700, size: 38 }) + dot(x + 48, 196, 16, RED) + text(x + 84, 208, 'one', { weight: 700, fill: RED })
        + N.map((n, i) => dot(x + 48, 246 + i * 50, 16, BLUE) + text(x + 84, 258 + i * 50, say(n), { weight: 600 })).join('');
      return title('Counting: one sprinkled up, seven down')
        + col(36, 'R. Meir', n => `one and ${n}`) + col(614, 'R. Yehuda', n => `${n} and one`)
        + text(60, 646, 'No dispute: each counts the way people count in his place.', { weight: 700, size: 34 })
        + lines(60, 692, ['Why count the first each time? R. Elazar: so he will not err.', 'R. Yochanan: it is learned from the extra word “he shall sprinkle”.', 'They differ if he did not count and did not err.'], { size: 32, gap: 41, weight: 500 });
    },
  },

  'yoma-067a-s01': {
    alt: 'The road from Jerusalem to the cliff in three opinions. Rabbi Meir: ten booths and twelve mil; Rashi puts the booths one mil apart, with two mil from the last booth to the cliff. Rabbi Yehuda: nine booths and ten mil. Rabbi Yosei: five booths and ten mil.',
    draw() {
      const x0 = 80, u = 86;
      const booth = (x, y) => `<path d="M${x - 24} ${y}V${y - 30}L${x} ${y - 52}L${x + 24} ${y - 30}V${y}Z" fill="${GOLD}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
      const road = (y, who, what, len, at) => text(60, y - 96, who, { weight: 700, size: 38 }) + text(270, y - 96, what, { weight: 600 }) + path(`M${x0} ${y}H${x0 + len * u}`, { sw: 8 })
        + rect(x0 - 36, y - 46, 36, 50, BLUE, { sw: 3 }) + at.map(a => booth(x0 + a * u, y)).join('') + `<path d="M${x0 + len * u} ${y - 4}V${y + 44}H${x0 + len * u + 34}V${y - 60}Z" fill="${RED}"/>`;
      return title('How many booths on the way to the cliff?')
        + road(250, 'R. Meir', '10 booths, 12 mil', 12, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) + road(430, 'R. Yehuda', '9 booths, 10 mil', 10, [1, 2, 3, 4, 5, 6, 7, 8, 9]) + road(610, 'R. Yosei', '5 booths, 10 mil', 10, [1, 2, 3, 4, 5].map(i => i * 10 / 6))
        + text(1026, 296, '2 mil', { anchor: 'middle', weight: 700, fill: RED, size: 32 })
        + rect(60, 660, 24, 32, BLUE, { sw: 3 }) + text(98, 688, 'Jerusalem', { size: 32 }) + rect(300, 660, 24, 32, RED, { sw: 0 }) + text(338, 688, 'the cliff', { size: 32 })
        + text(1140, 688, 'R. Meir spaced by Rashi, others drawn evenly', { size: 30, anchor: 'end', fill: MUTED })
        + text(60, 752, 'R. Yosei: by means of an eiruv. R. Meir: the last escort watches from afar.', { weight: 600, size: 31 });
    },
  },

  'yoma-002a-s04': {
    alt: 'A square with north at the top. The priest who will burn the red heifer stays in a chamber in the northeast corner: north, because the heifer is called a sin offering and a sin offering needs the north, and east, because of the verse “toward the front of the Tent of Meeting”.',
    draw() {
      return title('The red heifer priest: why the northeast?')
        + rect(330, 150, 400, 330, CARD, { sw: 8 }) + rect(570, 150, 160, 120, RED, { sw: 8 }) + text(650, 222, 'Chamber', { anchor: 'middle', weight: 700, fill: '#fff', size: 30 })
        + text(530, 136, 'north', { anchor: 'middle', weight: 700, fill: BLUE }) + text(530, 526, 'south', { anchor: 'middle', fill: MUTED, weight: 600 }) + text(312, 326, 'west', { anchor: 'end', fill: MUTED, weight: 600 }) + text(752, 326, 'east', { weight: 700, fill: GREEN })
        + text(60, 588, 'North:', { weight: 700, fill: BLUE }) + text(190, 588, 'the heifer is called a sin offering, which needs the north.', { weight: 600 })
        + text(60, 640, 'East:', { weight: 700, fill: GREEN }) + text(190, 640, '“toward the front of the Tent of Meeting”.', { weight: 600 })
        + lines(60, 706, ['Why? So that he has a reminder. Rashi: the heifer itself', 'is not slaughtered in the north, but on the Mount of Olives.'], { gap: 46, weight: 500 });
    },
  },

  'yoma-004b-s02': {
    alt: 'Two timelines from Sivan to the breaking of the tablets on the 17th of Tammuz. Rabbi Akiva: the Torah was given and Moses went up on the 7th of Sivan; 24 days of Sivan and 16 of Tammuz make forty. Rabbi Yosei HaGelili: the Torah was given on the 6th; the six days of separation are counted inside the forty, so it also ends on the 17th of Tammuz, not on the 23rd.',
    draw() {
      const x = d => 80 + (d - 5) * 22.5;
      const mark = (d, y, s, o = {}) => path(`M${x(d)} ${y}V${y + 26}`, { sw: 5, stroke: o.fill || INK }) + text(x(d), y + 60, s, { anchor: 'middle', weight: 700, size: 32, ...o });
      const seg = (a, b, y, fill, s, dark) => rect(x(a), y, x(b) - x(a), 70, fill, { sw: 3 }) + text((x(a) + x(b)) / 2, y + 46, s, { anchor: 'middle', weight: 700, size: 32, fill: dark ? '#fff' : INK });
      return title('Forty days, to the 17th of Tammuz')
        + text(60, 142, 'R. Akiva: the Torah was given on 7 Sivan', { weight: 700, size: 36 })
        + seg(7, 31, 166, BLUE, '24 days of Sivan', true) + seg(31, 47, 166, '#cfdce4', '16 of Tammuz') + mark(7, 236, '7 Sivan') + mark(47, 236, '17 Tammuz', { fill: RED })
        + text(60, 380, 'R. Yosei HaGelili: the Torah was given on 6 Sivan', { weight: 700, size: 36 })
        + dot(x(6), 439, 13, RED) + text(60, 534, '6 Sivan: given; 7 Sivan: he goes up', { weight: 700, size: 32 }) + path(`M${x(7)} 474V500`, { sw: 5 }) + seg(7, 13, 404, GOLD, '6 days') + seg(13, 47, 404, BLUE, 'the rest of the forty', true) + path(`M${x(6)} 474V500`, { sw: 5, stroke: RED }) + mark(47, 474, '17 Tammuz', { fill: RED })
        + lines(60, 612, ['Problem: six days of separation and then forty would end', 'on 23 Tammuz, but the tablets were broken on the 17th.'], { gap: 46, weight: 500 })
        + text(60, 716, 'He answers: the six days are part of the forty.', { weight: 700, fill: RED, size: 38 });
    },
  },

  'yoma-15a-s03': {
    alt: 'The altar from above, twice, with north at the top. The daily offering’s blood goes on the northeast corner and the southwest corner. In the first drawing each corner gets one placement that covers two sides. In the second, Rabbi Shimon Ish HaMitzpa’s, the southwest corner gets two placements, first on the west and then on the south.',
    draw() {
      const L = (x, y, dx, dy) => path(`M${x + dx * 90} ${y}H${x}V${y + dy * 90}`, { stroke: RED, sw: 16 });
      const alt = (x, who, sw) => card(x, 106, 550, 420) + lines(x + 28, 156, who, { weight: 700, size: 34 }) + rect(x + 165, 210, 230, 230, STONE) + text(x + 280, 337, 'Altar', { anchor: 'middle', weight: 700 }) + L(x + 407, 198, -1, 1) + sw(x);
      return title('Blood of the daily offering, on two corners')
        + alt(36, ['The mishnah in Tamid'], x => L(x + 153, 452, 1, -1))
        + alt(614, ['R. Shimon Ish HaMitzpa'], x => path(`M${x + 153} 350V440`, { stroke: RED, sw: 16 }) + path(`M${x + 165} 452H${x + 255}`, { stroke: BLUE, sw: 16 }) + text(x + 132, 402, '1 west', { anchor: 'end', weight: 700, fill: RED, size: 32 }) + text(x + 210, 500, '2 south', { anchor: 'middle', weight: 700, fill: BLUE, size: 32 }))
        + north(1100, 330)
        + lines(60, 580, ['Northeast: one placement covers two sides, like a burnt offering.', 'Southwest, by R. Shimon: two placements, like a sin offering.', 'His reason: “one goat for a sin offering … besides the daily burnt', 'offering”. Do with the burnt offering an act of a sin offering.'], { gap: 50, weight: 600, size: 33 });
    },
  },

  'yoma-020a-s02': {
    alt: 'A night divided into three watches. The ashes are removed from the altar on Festivals from the first watch, on Yom Kippur from midnight, and on all other days at the rooster’s crow, or near it, before or after.',
    draw() {
      const x0 = 60, w = 1080, third = w / 3;
      const pin = (x, y, fill) => path(`M${x} ${y}V276`, { stroke: fill, sw: 7, arrow: true });
      return title('When are the ashes removed from the altar?')
        + [0, 1, 2].map(i => rect(x0 + i * third, 130, third, 130, ['#4a5a78', '#39455f', '#4a5a78'][i], { sw: 3 }) + text(x0 + (i + .5) * third, 206, ['First watch', 'Second watch', 'Third watch'][i], { anchor: 'middle', weight: 700, fill: '#fff' })).join('')
        + pin(x0 + third, 360, RED) + pin(x0 + w / 2, 460, GOLD) + pin(x0 + w - 60, 360, BLUE)
        + lines(x0 + third - 20, 404, ['Festivals:', 'the first watch'], { weight: 700, fill: RED, anchor: 'end' }) + lines(x0 + w / 2, 506, ['Yom Kippur:', 'midnight'], { weight: 700, fill: '#8a5f00', anchor: 'middle' }) + lines(1140, 404, ['Other days:', 'the rooster’s crow,', 'or near it'], { weight: 700, fill: BLUE, anchor: 'end' })
        + lines(60, 634, ['On Festivals the courtyard was full of Israel before the rooster crowed.', 'Rashi: the first watch is a third of the night.'], { gap: 50, weight: 600, size: 32 })
        + text(60, 744, 'The rooster’s place on the bar is only for illustration.', { fill: MUTED, size: 30 });
    },
  },

  'yoma-043a-s01': {
    alt: 'Who may do each stage with the ashes of the red heifer. Gathering the ashes: a woman may, a minor may not. Putting the ashes in water: by the Sages a woman may and a minor may not; by Rabbi Yehuda a minor may and a woman may not. Sprinkling: by the Sages a minor may and a woman may not; by Rabbi Yehuda a woman may and a minor may not.',
    draw() {
      const cell = (x, y, on) => on ? dot(x, y, 24, GREEN) + path(`M${x - 11} ${y}l8 10l15 -19`, { stroke: '#fff', sw: 6 }) : text(x, y + 12, 'no', { anchor: 'middle', fill: RED, weight: 700, size: 34 });
      const row = (y, who, w, m) => (who && text(520, y + 12, who, { weight: 600 })) + cell(860, y, w) + cell(1050, y, m);
      return title('The red heifer’s ashes: who may do it?')
        + text(860, 146, 'Woman', { anchor: 'middle', weight: 700 }) + text(1050, 146, 'Minor', { anchor: 'middle', weight: 700 })
        + card(36, 166, 1128, 90) + text(60, 223, '1. Gathering the ashes', { weight: 700 }) + row(211, '', true, false)
        + card(36, 270, 1128, 160) + lines(60, 340, ['2. Putting the ashes', 'in the water'], { weight: 700 }) + row(312, 'The Sages', true, false) + row(388, 'R. Yehuda', false, true)
        + card(36, 444, 1128, 160) + lines(60, 514, ['3. Sprinkling', 'the water'], { weight: 700 }) + row(486, 'The Sages', false, true) + row(562, 'R. Yehuda', true, false)
        + lines(60, 660, ['In the first two a non-priest is fit too; a deaf-mute and one', 'not of sound mind are not.'], { gap: 44, weight: 600, size: 32 })
        + text(60, 756, 'The Gemara goes on to question the third stage.', { fill: MUTED, size: 32 });
    },
  },

  'yoma-055a-s02': {
    alt: 'A table of the sprinklings above and below for the bull and the goat. The verses give the goat one above and the bull seven below. From “as he did”, that all his acts be equal, the bull also gets one above and the goat also seven below.',
    draw() {
      const cell = (x, y, n, known) => rect(x, y, 330, 140, known ? CARD : '#cfdce4', { sw: 4, rx: 12 }) + text(x + 165, y + 66, n, { anchor: 'middle', size: 52, weight: 700, fill: known ? INK : BLUE }) + text(x + 165, y + 116, known ? 'from the verse' : 'learned', { anchor: 'middle', size: 32, weight: 600, fill: known ? MUTED : BLUE });
      return title('How many above, and how many below?')
        + text(465, 154, 'Bull', { anchor: 'middle', weight: 700, size: 40 }) + text(935, 154, 'Goat', { anchor: 'middle', weight: 700, size: 40 })
        + text(60, 256, 'Above', { weight: 700, size: 38 }) + cell(300, 176, 'one', false) + cell(770, 176, 'one', true) + text(60, 442, 'Below', { weight: 700, size: 38 }) + cell(300, 362, 'seven', true) + cell(770, 362, 'seven', false)
        + path('M758 246H646', { stroke: BLUE, sw: 8, arrow: true }) + path('M642 432H754', { stroke: BLUE, sw: 8, arrow: true })
        + lines(60, 574, ['Why not learn within one animal, one place from the other?', 'Then the goat’s “below” would be one, and the bull’s “above” seven.'], { gap: 48, weight: 500, size: 33 })
        + lines(60, 684, ['The verse says “as he did with the blood of the bull”:', 'all that he does with the two must be equal.'], { gap: 48, weight: 700, fill: BLUE });
    },
  },
};
