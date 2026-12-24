// Kiddushin diagrams, one per sugya id. Every fact is from that sugya's Gemara
// or from Rashi on it (named in the picture).
import { INK, CARD, MUTED, RED, BLUE, GREEN, SAND, GOLD, STONE, text, lines, title, rect, card, dot, path, person, sheep } from './kit.mjs';

export default {
  'kiddushin-055a-s01': {
    alt: 'A circle around Jerusalem whose edge is at Migdal Eder, the same distance in every direction, with a stray animal inside. An animal found there: males are burnt offerings, females are peace offerings. But a male may be a peace offering too, so, Rashi explains, one who takes on its value brings money for both.',
    draw() {
      return title('An animal is found near Jerusalem')
        + `<circle cx="350" cy="410" r="270" fill="${CARD}" stroke="${BLUE}" stroke-width="6" stroke-dasharray="18 12"/>`
        + path('M350 410H610', { stroke: BLUE, sw: 5, dash: '4 10' })
        + rect(310, 370, 80, 80, '#d9a93a') + text(350, 350, 'Jerusalem', { anchor: 'middle', weight: 700, size: 36 })
        + dot(620, 410, 18, BLUE) + text(646, 422, 'Migdal Eder', { weight: 700, fill: BLUE, size: 36 })
        + sheep(290, 560)
        + lines(676, 180, ['Found within this distance,', 'in any direction:'], { size: 34 })
        + text(676, 272, 'Males: burnt offerings', { weight: 700, size: 38 }) + text(676, 322, 'Females: peace offerings', { weight: 700, size: 38 })
        + lines(676, 490, ['But a male may be a peace', 'offering too! Rabbi Oshaya:', 'he takes on its value. Rashi:', 'he brings money for both,', 'not the animal itself.'], { size: 34, gap: 46, fill: RED, weight: 600 })
        + text(60, 756, 'The side on which Migdal Eder is drawn here is only for illustration.', { size: 30 });
    },
  },

  'kiddushin-058b-s04': {
    alt: 'Two timelines. The first man says “after thirty days” and a second man betroths her within them: she is betrothed to the second man. The first man says “from now and after thirty days” and a second man betroths her within them: she is betrothed and not betrothed.',
    draw() {
      const row = (y, quote, fromNow, result, note, fill) => card(36, y, 1128, 330)
        + text(64, y + 50, `First man: ${quote}`, { size: 36, weight: 700, fill: RED })
        + rect(90, y + 125, 720, 44, CARD, { sw: 3 }) + path(`M810 ${y + 147}H1110`, { arrow: true })
        + text(64, y + 108, 'now', { size: 32, fill: MUTED }) + text(810, y + 108, 'after 30 days', { size: 32, fill: MUTED, anchor: 'middle' })
        + [450, 810, ...(fromNow ? [90] : [])].map((x, i) => dot(x, y + 147, 28, '#fff') + dot(x, y + 147, 23, i ? RED : BLUE)).join('')
        + text(450, y + 212, 'second man betroths her', { anchor: 'middle', size: 32, weight: 600, fill: BLUE })
        + text(64, y + 288, result, { weight: 700, size: 40, fill })
        + (note ? text(1136, y + 288, note, { size: 32, anchor: 'end', fill: MUTED }) : '');
      return title('A second man betroths her within the thirty days')
        + row(110, '“after thirty days”', false, 'She is betrothed to the second man', '', BLUE)
        + row(456, '“from now and after thirty days”', true, 'She is betrothed and not betrothed', 'Rashi: to both men', INK);
    },
  },

  'kiddushin-007a-s01': {
    alt: 'Three cases of a maneh. She says: give it to someone else and I am betrothed to you; betrothed to the giver, learned from a guarantor. He says: here is a maneh, be betrothed to someone else, whose agent he is (Rashi); betrothed to that other man, learned from a Canaanite slave. She says: give it to someone else and I am betrothed to him; betrothed to the one who received it, learned from both.',
    draw() {
      const row = (i, quote, [from, fill1], [to, fill2], res, law, note = '') => {
        const y = 104 + i * 224;
        return card(36, y, 1128, 212) + text(60, y + 44, quote, { weight: 700, size: 32 })
          + person(110, y + 126, fill1) + text(156, y + 146, from, { size: 32, weight: 600, fill: fill1 })
          + path(`M330 ${y + 136}H500`, { arrow: true }) + text(410, y + 118, 'maneh', { size: 30, anchor: 'middle' })
          + person(556, y + 126, fill2) + text(602, y + 146, to, { size: 32, weight: 600, fill: fill2 })
          + text(1140, y + 110, 'Betrothed to:', { size: 30, anchor: 'end', fill: MUTED }) + text(1140, y + 150, res, { size: 36, weight: 700, anchor: 'end', fill: RED })
          + text(1140, y + 194, `From: ${law}`, { size: 30, anchor: 'end', fill: MUTED })
          + (note && text(156, y + 192, note, { size: 30, fill: MUTED }));
      };
      return title('Who gives, who receives, who is betrothed?')
        + row(0, 'She says: “Give a maneh to so-and-so, and I am betrothed to you”', ['the man', RED], ['so-and-so', BLUE], 'the man who gave', 'a guarantor')
        + row(1, 'He says: “Here is a maneh, be betrothed to so-and-so”', ['the giver', BLUE], ['the woman', INK], 'so-and-so', 'a Canaanite slave', 'Rashi: so-and-so’s agent')
        + row(2, 'She says: “Give a maneh to so-and-so, and I am betrothed to him”', ['the giver', BLUE], ['so-and-so', RED], 'so-and-so', 'both together');
    },
  },

  'kiddushin-030a-s01': {
    alt: 'Two bars of ages for “while your hand is on your son’s neck”. One version: from sixteen until twenty-two. Another version: from eighteen until twenty-four.',
    draw() {
      const x = a => 366 + (a - 16) * 95;
      const bar = (y, from, to, name, fill) => text(60, y - 18, name, { weight: 700, size: 36, fill }) + rect(x(from), y, x(to) - x(from), 76, fill, { sw: 0, rx: 10 })
        + text((x(from) + x(to)) / 2, y + 52, `${from} until ${to}`, { anchor: 'middle', fill: '#fff', weight: 700, size: 40 });
      return title('“While your hand is on your son’s neck”')
        + [16, 18, 20, 22, 24].map(a => path(`M${x(a)} 130V480`, { stroke: STONE, sw: 3 }) + text(x(a), 522, a, { anchor: 'middle', size: 36, weight: 600, fill: MUTED })).join('')
        + bar(180, 16, 22, 'First version', BLUE) + bar(350, 18, 24, 'Second version', RED) + text(60, 522, 'Age', { size: 36, weight: 600, fill: MUTED })
        + lines(60, 590, ['R. Yehuda and R. Nechemya: same two ranges, on “train a child”.', 'Rashi’s main explanation: the years to teach him with reproof.', 'His other explanation: the years to marry him off.'], { size: 34, gap: 56, weight: 600 });
    },
  },

  'kiddushin-064b-s02': {
    alt: 'In each row, four daughters in order of age, as an example: two from the first wife, then two from the second. He betrothed “the elder”: Rabbi Meir forbids all but the youngest of all; Rabbi Yosei permits all but the oldest of all. He betrothed “the younger”: Rabbi Meir forbids all but the oldest of all; Rabbi Yosei permits all but the youngest of all.',
    draw() {
      const X = [500, 650, 870, 1020];
      const row = (y, who, forb) => text(60, y + 12, who, { weight: 700, size: 36 }) + X.map((x, i) => `<g transform="translate(${x} ${y}) scale(.72)">${person(0, 8, forb[i] ? RED : GREEN)}</g>`).join('');
      const block = (y, quote, m, j) => card(36, y, 1128, 266) + text(60, y + 48, quote, { weight: 700, size: 34 }) + row(y + 118, 'R. Meir', m) + row(y + 212, 'R. Yosei', j);
      return title('Which daughter did he betroth?')
        + text(575, 126, 'Older group', { anchor: 'middle', weight: 700, size: 32 }) + text(945, 126, 'Younger group', { anchor: 'middle', weight: 700, size: 32 })
        + block(144, '“My elder daughter”, and he does not know which', [1, 1, 1, 0], [1, 0, 0, 0]) + block(424, '“My younger daughter”, and he does not know which', [0, 1, 1, 1], [0, 0, 0, 1])
        + dot(76, 733, 16, RED) + text(106, 745, 'forbidden', { weight: 700, fill: RED }) + dot(306, 733, 16, GREEN) + text(336, 745, 'permitted', { weight: 700, fill: GREEN })
        + text(1140, 745, 'Example: two in each group, oldest first', { size: 32, anchor: 'end', fill: MUTED });
    },
  },

  'kiddushin-002a-s01': {
    alt: 'A woman is acquired in three ways, money, a document or relations, and acquires herself in two, a get or her husband’s death. A yevamah is acquired by relations and acquires herself by chalitzah or the yavam’s death. How much money: Beit Shammai, a dinar or its worth; Beit Hillel, a perutah or its worth, one eighth of an Italian issar.',
    draw() {
      const col = (x, who, into, out) => card(x, 106, 550, 450) + text(x + 28, 158, who, { weight: 700, size: 40 })
        + text(x + 28, 216, 'Acquired by', { weight: 700, fill: BLUE }) + lines(x + 28, 262, into, { weight: 600, gap: 44 })
        + text(x + 28, 424, 'Acquires herself by', { weight: 700, fill: RED }) + lines(x + 28, 470, out, { weight: 600, gap: 44 });
      return title('How is a woman acquired, and how is she free?')
        + col(36, 'A woman', ['money', 'a document', 'relations'], ['a get', 'the husband’s death']) + col(614, 'A yevamah', ['relations'], ['chalitzah', 'the yavam’s death'])
        + text(60, 618, 'How much money?', { weight: 700 }) + lines(60, 668, ['Beit Shammai: a dinar, or what is worth a dinar.', 'Beit Hillel: a perutah (1/8 of an Italian issar), or its worth.'], { gap: 48, weight: 600 });
    },
  },

  'kiddushin-014b-s02': {
    alt: 'How Hebrew slaves are acquired and go free. A Hebrew slave: acquired by money or a document; free after six years, at the Jubilee, or by deducted money. A Hebrew maidservant: the same, and also by the signs of maturity. A slave whose ear was pierced: acquired by the piercing; free at the Jubilee or at the master’s death.',
    draw() {
      const col = (x, who, into, out) => card(x, 106, 366, 520) + lines(x + 24, 156, who, { weight: 700, size: 36, gap: 42 })
        + text(x + 24, 264, 'Acquired by', { weight: 700, fill: BLUE, size: 32 }) + lines(x + 24, 308, into, { weight: 600, size: 32 })
        + text(x + 24, 418, 'Goes free by', { weight: 700, fill: RED, size: 32 }) + lines(x + 24, 462, out, { weight: 600, size: 32 });
      return title('Hebrew slaves: in and out')
        + col(36, ['Hebrew slave'], ['money', 'a document'], ['six years', 'the Jubilee', 'deducted money']) + col(417, ['Hebrew', 'maidservant'], ['money', 'a document'], ['six years', 'the Jubilee', 'deducted money', 'signs of maturity']) + col(798, ['His ear was', 'pierced'], ['the piercing'], ['the Jubilee', 'the master’s death'])
        + lines(60, 684, ['Deducted money (Rashi): he redeems himself, and the master', 'takes off the value of the years he has already served.'], { gap: 46, weight: 600 });
    },
  },

  'kiddushin-022b-s02': {
    alt: 'A Canaanite slave is acquired by money, a document or possession, like an ancestral field, but unlike the field he does not go back at the Jubilee. He goes free, by Rabbi Meir, with money through others or a document through himself; by the Sages, with money through himself or a document through others, provided the money belongs to others.',
    draw() {
      const col = (x, who, a, b) => card(x, 392, 550, 220) + text(x + 28, 444, who, { weight: 700, size: 38 }) + text(x + 28, 508, 'Money:', { weight: 600 }) + text(x + 250, 508, a, { weight: 700, fill: a.endsWith('others') ? RED : BLUE }) + text(x + 28, 564, 'Document:', { weight: 600 }) + text(x + 250, 564, b, { weight: 700, fill: b.endsWith('others') ? RED : BLUE });
      return title('A Canaanite slave: in and out')
        + card(36, 106, 1128, 212) + text(64, 158, 'Acquired by: money, a document, possession', { weight: 700, size: 38 })
        + lines(64, 216, ['Learned from an ancestral field, acquired in the same three ways.', 'Unlike the field, he does not go back at the Jubilee: “forever”.'], { size: 33, gap: 52 })
        + text(60, 368, 'Goes free by:', { weight: 700, size: 38 }) + col(36, 'R. Meir', 'through others', 'through himself') + col(614, 'The Sages', 'through himself', 'through others')
        + lines(60, 670, ['The Sages add: the money must belong to others.', 'Rashi: a slave has nothing; what he finds or is given is his master’s.'], { gap: 48, weight: 600, size: 33 });
    },
  },

  'kiddushin-026a-s01': {
    alt: 'Land is acquired by money, a document or possession. Movable goods alone are acquired only by pulling. Movable goods sold together with land are acquired with the land, by money, a document or possession. For an oath it goes the other way: the movable goods bring the land into the oath.',
    draw() {
      const land = (x, y) => `<path d="M${x} ${y}h170l-34 -62h-102z" fill="${GREEN}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
      const box = (x, y) => rect(x, y - 58, 74, 58, '#c89b5a') + path(`M${x} ${y - 38}H${x + 74}`, { sw: 4 });
      const row = (y, pic, head, how) => card(36, y, 1128, 142) + pic + text(400, y + 58, head, { weight: 700, size: 36 }) + text(400, y + 110, how, { weight: 600, fill: BLUE });
      return title('Land and movable goods')
        + row(106, land(90, 210), 'Land', 'money, a document or possession')
        + row(262, box(138, 366), 'Movable goods alone', 'only pulling')
        + row(418, land(64, 522) + box(256, 522), 'Movable goods together with land', 'with the land: money, document, possession')
        + row(574, box(64, 678) + path('M152 650H196', { arrow: true }) + land(204, 678), 'An oath', 'movable goods bring the land into the oath')
        + text(60, 764, 'Rashi: about land alone no oath is taken.', { weight: 600 });
    },
  },

  'kiddushin-029a-s02': {
    alt: 'Who is obligated. What a father must do for his son: men only. What children must do for their father: men and women. Positive mitzvot caused by time: men only. Positive mitzvot not caused by time: men and women. Prohibitions: men and women, but women are exempt from three: not rounding the head, not destroying the beard, and a priest not becoming impure for the dead. A father’s duties: to circumcise him, redeem him, teach him Torah, marry him off and teach him a trade; some say also to swim.',
    draw() {
      const cell = (x, y, on) => on ? dot(x, y, 24, GREEN) + path(`M${x - 11} ${y}l8 10l15 -19`, { stroke: '#fff', sw: 6 }) : text(x, y + 12, 'exempt', { anchor: 'middle', fill: RED, weight: 700, size: 32 });
      const row = (i, s, w) => { const y = 164 + i * 78; return card(36, y, 1128, 70) + text(60, y + 47, s, { weight: 600 }) + cell(880, y + 35, true) + cell(1060, y + 35, w); };
      return title('Which mitzvot are for men, and which for women?')
        + text(880, 146, 'Men', { anchor: 'middle', weight: 700 }) + text(1060, 146, 'Women', { anchor: 'middle', weight: 700 })
        + row(0, 'A father’s duties to his son', false) + row(1, 'Children’s duties to a father', true) + row(2, 'Positive mitzvot caused by time', false) + row(3, 'Positive mitzvot not caused by time', true) + row(4, 'Prohibitions, except three*', true)
        + lines(60, 594, ['* Women are exempt from: rounding the head, destroying the beard,', '   and a priest becoming impure for the dead.'], { size: 32, gap: 40, fill: MUTED, weight: 600 })
        + lines(60, 700, ['A father’s duties: circumcise him, redeem him, teach him Torah,', 'marry him off, teach him a trade. Some say: also to swim.'], { gap: 48, weight: 600 });
    },
  },

  'kiddushin-066b-s03': {
    alt: 'Whose status the child follows, in four cases. Betrothal and no transgression: the father. Betrothal with a transgression: the flawed one of the two. No betrothal with him but with others: the child is a mamzer. No betrothal with him or with others: the child is like the mother.',
    draw() {
      const row = (i, a, b, res, eg) => {
        const y = 104 + i * 168;
        return card(36, y, 1128, 158) + text(60, y + 48, a, { weight: 700 }) + text(60, y + 92, b, { weight: 700 }) + path(`M600 ${y + 58}H676`, { arrow: true }) + text(700, y + 72, res, { weight: 700, size: 38, fill: RED }) + text(60, y + 138, eg, { size: 30, fill: MUTED });
      };
      return title('Whose status does the child follow?')
        + row(0, 'Betrothal takes effect,', 'no transgression', 'The father', 'A priest’s daughter and an Israelite; a Levite’s daughter and a priest')
        + row(1, 'Betrothal takes effect,', 'with a transgression', 'The flawed one', 'A widow and a High Priest; a mamzeret and an Israelite')
        + row(2, 'No betrothal with him,', 'but possible with others', 'A mamzer', 'One of the forbidden relations in the Torah')
        + row(3, 'No betrothal with him', 'or with others', 'Like the mother', 'The child of a maidservant or of a non-Jewish woman');
    },
  },

  'kiddushin-069a-s04': {
    alt: 'The ten lineages that came up from Babylonia, with three bars for who may marry one another: priests, Levites and Israelites; Levites, Israelites, chalalim, converts and freed slaves; converts, freed slaves, mamzerim, netinim, shetuki and asufi.',
    draw() {
      const names = ['Priests', 'Levites', 'Israelites', 'Chalalim', 'Converts', 'Freed slaves', 'Mamzerim', 'Netinim', 'Shetuki', 'Asufi'], h = 53, y0 = 146;
      const bar = (x, a, b, fill) => rect(x, y0 + a * h + 5, 170, (b - a + 1) * h - 10, fill, { sw: 0, rx: 16 }) + names.map((_, i) => i >= a && i <= b ? dot(x + 85, y0 + i * h + h / 2, 11, '#fff') : '').join('');
      return title('Ten lineages: who may marry whom?')
        + text(730, 132, 'One color: they may marry one another', { anchor: 'middle', size: 32, fill: MUTED, weight: 600 })
        + names.map((n, i) => (i ? path(`M60 ${y0 + i * h}H1140`, { stroke: SAND, sw: 3 }) : '') + text(60, y0 + i * h + 38, n, { weight: 700 })).join('')
        + bar(380, 0, 2, BLUE) + bar(640, 1, 5, GREEN) + bar(900, 4, 9, RED)
        + lines(60, 724, ['Shetuki: knows his mother, not his father.', 'Asufi: gathered from the market, knows neither.'], { gap: 44, weight: 600, size: 32 });
    },
  },

  'kiddushin-017a-s02': {
    alt: 'The gift to a Hebrew slave who goes free, in three opinions. Rabbi Meir: fifteen sela, five each from the flock, the threshing floor and the winepress. Rabbi Yehuda: thirty, like the thirty of a slave. Rabbi Shimon: fifty, like the fifty of valuations.',
    draw() {
      const coins = (x, y, n, fill, per = 25) => Array.from({ length: n }, (_, i) => dot(x + (i % per) * 30, y + Math.floor(i / per) * 32, 12, fill)).join('');
      return title('The gift to a Hebrew slave who goes free')
        + card(36, 106, 1128, 256) + text(60, 158, 'R. Meir: 15 sela', { weight: 700, size: 38 }) + text(1140, 158, '5 of each, like redeeming a firstborn', { anchor: 'end', size: 32, fill: MUTED })
        + [['flock', GREEN], ['threshing floor', GOLD], ['winepress', RED]].map(([s, c], i) => coins(74, 200 + i * 52, 5, c) + text(240, 212 + i * 52, `5 from the ${s}`, { weight: 600 })).join('')
        + card(36, 376, 1128, 142) + text(60, 428, 'R. Yehuda: 30 sela', { weight: 700, size: 38 }) + text(1140, 428, 'like the thirty of a slave', { anchor: 'end', size: 32, fill: MUTED }) + coins(74, 476, 30, BLUE, 35)
        + card(36, 532, 1128, 166) + text(60, 584, 'R. Shimon: 50 sela', { weight: 700, size: 38 }) + text(1140, 584, 'like the fifty of valuations', { anchor: 'end', size: 32, fill: MUTED }) + coins(74, 626, 50, INK, 35)
        + text(60, 752, 'R. Meir: less of one kind and more of another is fine, if it is 15.', { weight: 600 });
    },
  },

  'kiddushin-060a-s02': {
    alt: 'A stepped stack of bricks, staggered so that part of the brick below stays free for the next. In the same way, says Rav Mesharshiya, the betrothals of many men in a row, each made “from now and after” some days, can all take hold, because each leaves room for the next.',
    draw() {
      const brick = (x, y, s, fill) => rect(x, y, 300, 74, fill, { sw: 4, rx: 4 }) + text(x + 150, y + 49, s, { anchor: 'middle', weight: 700, fill: '#fff' });
      return title('“Even a hundred take hold of her”')
        + lines(60, 142, ['Each man says: “from now', 'and after so many days”'], { weight: 700, fill: BLUE, gap: 44 })
        + brick(90, 420, 'first man', RED) + brick(240, 346, 'second man', BLUE) + brick(390, 272, 'third man', GREEN) + brick(540, 198, 'fourth man', '#7a5a2e') + text(720, 178, '… and so on', { weight: 700 })
        + [[390, 0, 300], [690, 0, 300], [990, 0, 150], [540, 1, 300], [840, 1, 300], [690, 2, 300], [990, 2, 150], [840, 3, 300]].map(([x, i, w]) => rect(x, 420 - i * 74, w, 74, STONE, { sw: 4, rx: 4 })).join('')
        + path('M60 496H1160', { sw: 8 })
        + lines(60, 562, ['R. Yochanan: even a hundred such betrothals take hold.', 'Rav Mesharshiya: like a row of bricks, each leaves room for the next.'], { gap: 48, weight: 600, size: 33 })
        + lines(60, 678, ['Rashi: the bricks are staggered, so part of the one below stays free.', 'So each man found free time for his betrothal, and all forbid her.'], { gap: 48, size: 33 });
    },
  },
};
