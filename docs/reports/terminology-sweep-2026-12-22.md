# Stiff terms in our own text, 2026-12-22

The owner asked (2026-12-22, after Kiddushin 42a) that our own text use the common term, not the
stiff translation word, in every tractate. The rule is precedent P18 of `docs/certification-standard.md`,
the list is `docs/terminology.md`, and `npm run lint:terminology` keeps new ones out. This report lists
where the listed words stand today, from `python3 scripts/terminology_lint.py --report` on main at 15.914.

## Kiddushin

13 place(s), all on 42a ("Paschal offering"). 42a is changed to "korban pesach" and measured again in
the same batch of work as this report.

## Yoma

62 place(s) on 27 page(s). 6 of those pages have a MEASURED record
today (4a, 11b, 12a, 15a, 16a, 28b). Under the standard a logged S3 on a measured
page is not fixed alone, because any edit needs the full measurement again, so these are fixed when each
page is next opened. Decision by Claude, 2026-12-22: after the 31a to 88a pages have landed, one sweep
changes all of them, with the Rashi helper English first and the reviews each edit requires.

Page-and-term pairs listed in the baseline that are not on main yet: 31a|mikveh, 31b|mikveh, 49a|korban-pesach, 50a|korban-pesach, 51b|korban-pesach, 64b|korban-pesach. They come
from finished pages waiting to land (`/mnt/project-files/measured/ready/yoma`), read when the baseline was
written, so that work measured before this check existed can still land.

```
yoma 4a rashiTranslations[1].en: "menstruant" -> niddah
yoma 11b summary: "ritual bath" -> mikveh
yoma 11b sugyot[0].display.shortSummary: "ritual bath" -> mikveh
yoma 11b sugyot[0].argumentFlow[1].text: "ritual bath" -> mikveh
yoma 11b sugyot[0].misconceptions[0].correction: "ritual bath" -> mikveh
yoma 11b sugyot[0].quizSeeds[0].answer: "ritual bath" -> mikveh
yoma 11b glossary[0].en: "ritual bath" -> mikveh
yoma 12a rashiTranslations[21].en: "Nazirite" -> nazir
yoma 15a rashiTranslations[24].en: "day of Atonement" -> Yom Kippur
yoma 16a sugyot[0].learning.coreMove: "nazirites" -> nazir
yoma 16a sugyot[0].argumentFlow[2].text: "nazirites" -> nazir
yoma 16a sugyot[0].argumentFlow[2].sourceRefs[1].note: "nazirites" -> nazir
yoma 28b rashiTranslations[16].en: "Paschal lambs" -> korban pesach
yoma 28b sugyot[1].argumentFlow[3].text: "Pesach offerings" -> korban pesach
yoma 33b rashiTranslations[13].en: "phylactery" -> tefillin
yoma 33b rashiTranslations[14].en: "phylactery" -> tefillin
yoma 33b rashiTranslations[14].en: "phylactery" -> tefillin
yoma 33b rashiTranslations[15].en: "phylactery" -> tefillin
yoma 33b rashiTranslations[17].en: "phylactery" -> tefillin
yoma 34b sugyot[1].visualizableElements[0].item: "immersion pool" -> mikveh
yoma 45b rashiTranslations[6].en: "Day of Atonement" -> Yom Kippur
yoma 49b sugyot[1].display.hint: "Passover offering" -> korban pesach
yoma 49b sugyot[1].learning.learnerQuestion: "Passover offering" -> korban pesach
yoma 49b sugyot[1].learning.takeaway.text: "Passover offering" -> korban pesach
yoma 49b sugyot[1].argumentFlow[0].text: "Passover offering" -> korban pesach
yoma 49b sugyot[1].argumentFlow[0].label: "Passover offering" -> korban pesach
yoma 49b sugyot[1].misconceptions[0].misconception: "Passover offering" -> korban pesach
yoma 49b sugyot[1].finalRuling: "Passover offering" -> korban pesach
yoma 49b sugyot[1].prerequisiteKnowledge[0]: "Passover offering" -> korban pesach
yoma 49b rashiTranslations[6].en: "Paschal offering" -> korban pesach
yoma 51a rashiTranslations[15].en: "Pesach-offering" -> korban pesach
yoma 51a rashiTranslations[18].en: "Pesach-offering" -> korban pesach
yoma 59a sugyot[6].learning.coreTension: "day of atonement" -> Yom Kippur
yoma 61b rashiTranslations[26].en: "nazirite" -> nazir
yoma 61b rashiTranslations[34].en: "nazirite" -> nazir
yoma 62a rashiTranslations[17].en: "Paschal offering" -> korban pesach
yoma 62b rashiTranslations[36].en: "Sabbath" -> Shabbat
yoma 63a rashiTranslations[16].en: "Pesach-offering" -> korban pesach
yoma 63a rashiTranslations[18].en: "Pesach-offering" -> korban pesach
yoma 63a rashiTranslations[22].en: "Pesach-offering" -> korban pesach
yoma 63a rashiTranslations[45].en: "nazirite" -> nazir
yoma 63a rashiTranslations[52].en: "Pesach-offering" -> korban pesach
yoma 63b sugyot[0].learning.coreMove: "excision" -> karet
yoma 63b sugyot[0].learning.takeaway.text: "excision" -> karet
yoma 63b sugyot[0].argumentFlow[3].text: "excision" -> karet
yoma 64a rashiTranslations[30].en: "Pesach-offering" -> korban pesach
yoma 64a rashiTranslations[32].en: "Pesach-offering" -> korban pesach
yoma 66a rashiTranslations[32].en: "Pesach-offering" -> korban pesach
yoma 73a rashiTranslations[7].en: "excision" -> karet
yoma 73b glossary[1].en: "excision" -> karet
yoma 76a rashiTranslations[37].en: "sabbath" -> Shabbat
yoma 76b glossary[1].en: "Nazirite" -> nazir
yoma 78a sugyot[0].argumentFlow[0].text: "menstruating women" -> niddah
yoma 78a sugyot[0].argumentFlow[1].text: "ritual bath" -> mikveh
yoma 78a sugyot[0].argumentFlow[1].text: "menstruating woman" -> niddah
yoma 78a sugyot[0].quizSeeds[0].answer: "ritual bath" -> mikveh
yoma 78a sugyot[0].finalRuling: "menstruating women" -> niddah
yoma 79b sugyot[0].argumentFlow[4].text: "leavened bread" -> chametz
yoma 79b sugyot[0].argumentFlow[5].text: "leavened bread" -> chametz
yoma 79b sugyot[0].argumentFlow[5].text: "leavened bread" -> chametz
yoma 81b sugyot[0].learning.coreTension: "day of atonement" -> Yom Kippur
yoma 86b rashiTranslations[37].en: "Sabbath" -> Shabbat
```

## Pairs that stay as written

The owner's test (2026-12-22): the word a Modern Orthodox reader who is not a learned person would clearly
understand. By it both words of each of these pairs pass, so neither is replaced and the check leaves them
alone: High Priest and Kohen Gadol; priest and kohen; bill of divorce and get; betrothal and kiddushin;
leper and metzora. In these pairs the plain English is the clear word and stays, and the Hebrew, where a
page uses it, takes a short gloss at first use: agent (shaliach); sin offering (chatat); burnt offering
(olah); deaf-mute (cheresh). The goat sent to Azazel may also be called the scapegoat.
