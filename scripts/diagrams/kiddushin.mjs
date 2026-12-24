// Kiddushin diagrams, one per sugya id. Every fact is from that sugya's Gemara
// or from Rashi on it (named in the picture).
import { INK, CARD, MUTED, RED, BLUE, text, lines, title, rect, card, dot, path, sheep } from './kit.mjs';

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
};
