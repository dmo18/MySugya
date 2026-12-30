# Planted errors: for the lead only

Never give this file to a reviewer. The rules for counting them are in
`docs/certification-standard.md`.

`measured_cert.py seed` plants about ten errors per packet from a fixed
catalogue: a speaker changed on one step, two sages exchanged through a whole
topic, a number changed through a whole topic, a reversed term (pure for
impure), a wrong layer, a bottom line filled in, a sentence of another topic
added, Rashi English exchanged between two lines, reversed, or with a "not"
lost or added. The
key stays with the lead. The lead reads the key before use and re-rolls a
plant that does not produce a real error.

Plants are never put where the change would not be an error or cannot be
checked from the packet (amended 2026-12-16, after 12 of the 23 missed plants
on 2a to 10b turned out to be of these kinds): no polarity or layer plant in
a quiz distractor or a misconception (both state something false on
purpose) or in a background item about the previous amud; a speaker plant
must name a different speaker, not drop a qualifier ("Gemara, citing a
baraita" to "Gemara"); a name plant never exchanges two spellings of one
sage. Reviewers check the form of their findings file with
`reviewer_selfcheck.py` before hand-in, and the lead's `check-findings` runs
the same path checks, so a catch is not lost to a path written in another
convention.

Short pages have fewer places to plant. The seeder then plants more than one
error of a kind and fills from whichever layer has room; `seed` fails when it
cannot plant eight, and the lead tries another `--rng` value. Every Yoma amud
can take at least eight for some value. `seed --avoid-path <regex>` re-rolls in the same way
until no plant touches a field the reviewer cannot judge from this amud
(16a to 20b, 2026-12-17).

## Seed scheme 3 (2026-12-30)

Two critics found, and a separate count confirmed, that 5,170 of 22,355
planted errors (23%) used one of four stock sentences, such as "This became
the accepted practice in later generations", that occur nowhere on the site.
A filled-in ruling now names a sage of the topic, and an added sentence comes
from another topic of the same page. Keys made earlier still recompute under
their own scheme. Catch rates from before and after are not the same measure.

No plant removes a premise (P21): a program cannot tell a needed premise from
a detail. Do not read the planted rate as a measure of that kind of error.
