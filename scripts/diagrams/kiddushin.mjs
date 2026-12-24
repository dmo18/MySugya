// Kiddushin diagrams, one per sugya id. Every fact is from that sugya's Gemara
// or from Rashi on it (named in the picture).
import { INK, CARD, MUTED, RED, BLUE, GREEN, STONE, text, lines, title, rect, card, dot, path, person, sheep } from './kit.mjs';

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
};
