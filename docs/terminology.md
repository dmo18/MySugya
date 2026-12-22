# Common terminology

Generated from `scripts/terminology.json` by `python3 scripts/terminology_lint.py --markdown`. Do not edit by hand.

Owner decision, 2026-12-22: in our own text, in every tractate, use the term learners commonly use,
not the stiff translation word. This covers the page summary, the glossary, every topic field, topic
tags and the Rashi helper English. Sefaria's English keeps its own wording. A stiff word may follow the
common term once in parentheses as a gloss. `npm run lint:terminology` checks it.

The owner's test for any word: would a Modern Orthodox reader who is not a learned person clearly
understand it? Church or old translation words fail (the list below). Plain English that such a reader
knows passes and is not swapped for learned Hebrew: High Priest, priest, sin offering, burnt offering,
bill of divorce, agent, betrothal, leper and deaf-mute stay, and so do Kohen Gadol, kohen, get,
kiddushin and metzora where they are written. A Hebrew term that reader may not know (chatat, olah,
shaliach, cheresh) takes a short gloss at its first use on the page.

| Use | Not | Note |
| --- | --- | --- |
| korban pesach | Paschal offering, Paschal lamb, Paschal sacrifice, Passover offering, Pesach offering | The offering. The festival is Pesach. |
| tefillin | phylacteries |  |
| tzitzit | ritual fringes |  |
| Shabbat | Sabbath | Not the Sabbatical year, which is a different word. |
| Yom Kippur | Day of Atonement |  |
| Sukkot | Tabernacles, Festival of Booths | The singular Tabernacle (the Mishkan) is not this term. |
| Shavuot | Pentecost, Festival of Weeks |  |
| mikveh | ritual bath, immersion pool |  |
| terumah | heave-offering |  |
| karet | excision, extirpation |  |
| niddah | menstruant, menstruating woman |  |
| matzah | unleavened bread |  |
| chametz | leavened bread | Leaven by itself (se'or) is a different thing and is not checked. |
| nazir | Nazirite |  |

Plurals and hyphenated forms count too; the exact patterns are in `scripts/terminology.json`.
A word that is not on the list but is stiff in the same way gets the same treatment: use the common
term and add the word to the list in the same pull request.
