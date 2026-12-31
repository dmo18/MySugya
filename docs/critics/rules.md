# How this reading runs

Your folder has four pages. For each there are two files.

1. `N-...-1-page.txt`: the page itself, in Hebrew. Read it first, to the end, and work through it as you always do, before you open the second file. Decide for yourself where the student will be stopped (Rashi), or where the page is difficult (Tosafot).
2. `N-...-2-ours.txt`: what our site shows with it: the English, our English of Rashi, and our notes. The reader of the site is an ordinary Orthodox adult who is not learned. Judge every sentence we wrote against the page.

Finish one page completely, with its report written, before you open the next.

Things to know:
- Each copy has one or two mistakes put into it on purpose, to see that you are awake. Do not guess which they are. Report every mistake the same way.
- A note keeps to its own amud on purpose. What is settled only on the next amud is left out by rule; do not fault that.
- `misconceptions[n].misconception` is a wrong idea on purpose; its `correction` must be right.
- The bold words of the Gemara English are Sefaria's translation and the plain words are explanations its translators added. Report an error there only when it teaches something false.

After your remarks on a page, add a short block for the bookkeeper, one line for each thing that should be changed on the site and nothing else:

`FIX | page | field name exactly as in the ours file, or rashi R12, or english l05 | weight | the Hebrew words that prove it, with line number | what is wrong, in one sentence`

weight is one of: `false` (we teach something untrue), `misleads` (a careful reader is left with a wrong or broken understanding of a real step, or cannot follow it, although this page or its Rashi supplies what is missing), `small` (anything less). Be strict with yourself about the first two.

Then one last line: `VERDICT | page | teach from it as it is / repair it first | one sentence why`.

Write in English with the Hebrew words where they matter. Never use long dashes; use a plain hyphen. Use only the files named here. No web, no other folders, no helpers.

## After a page's report is written

Only then open `N-...-3-steinsaltz.txt`, a modern explanation of the same page by a human scholar. Change nothing you wrote. Add a section `## After Steinsaltz` with two kinds of lines only: `ADDED |` in the same form as FIX, for a place where he supplies something this page needs, our notes lack, and you had not noticed; and `AGREES | <field>` or `AGAINST | <field> | why`, for each of your own `false` or `misleads` lines that he bears out or contradicts. If he adds nothing, say so.
