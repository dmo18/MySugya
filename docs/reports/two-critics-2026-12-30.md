# Two critics: method and 26 pages (2026-12-30)

The owner asked for two critics, one in the role of Rashi and one in the role
of Tosafot, to check content, pipeline and logic, and then chose "Fix the
method, test 20 pages" (decision card `cmsg_01S9Qp6SdGLURg9CpaL7vX2K79Hs23NZv3CcXKcFxLZ5mu`).
Both are Claude in a role, not outside parties.

## Result

| | Pages | False statements of ours (S1) | Pages with a confirmed missing premise (S2) |
|---|---|---|---|
| Chosen for risk | 6 | 0 | 2 (Yoma 8b, Kiddushin 35a) |
| Random | 20 | 0 | 8, of which both critics found 5 |

Random pages: Yoma 3b, 30a, 33b, 64b, 77a, 78a; Kiddushin 23b, 34a, 38b, 50b,
75b, 76a; Bava Kamma 7a, 34b, 47b, 59a, 63b, 84a, 86a, 90b (Python
`random.Random(20261230)`).

Confirmed by the lead against the Hebrew, found by both critics:

- Bava Kamma 7a: why "all the more so for the Temple" rejects the suggestion
  (Rashi 28 to 31); and the limit of two hundred zuz for the tithe for the
  poor (Rashi 50, 54 to 58).
- Bava Kamma 34b: he is exempt from paying because he is liable with his life
  (line 40).
- Bava Kamma 84a: who seizes (Rashi 37 to 38).
- Kiddushin 75b: relations with a gentile or a slave are not under karet
  (Rashi 6), which is what makes the objection an objection.
- Yoma 3b: that what is learned is the seven-day separation (Rashi 35, 39).

Found by one critic: Bava Kamma 63b (how the oath leads to the double payment,
Rashi 35 to 38), Kiddushin 76a (why not being expert bars the marriage, Rashi
8 to 10), Yoma 64b (which sin-offering was lost, Rashi 36 to 38).

Ruled minor or not a finding: Bava Kamma 59a, Kiddushin 34a and 38b, and the
other referents on Bava Kamma 84a and Kiddushin 75b. These rulings are the
lead's alone; each page gets blind reviewers when it is opened.

Planted errors caught: 24 of 24 on the first six pages; on the random pages 38
of 38 (Rashi) and 36 of 39 (Tosafot). Three plants of the second round were
not counted: two sat in a field the critics were not shown, and one was in a
misconception, which is false on purpose.

## Changes to the method

- P21 in the standard, with a question in the reviewer brief and a line in
  "Nothing beyond the page".
- Seed scheme 3: no stock sentences (`docs/planted-errors.md`, for the lead).
- The first page of the standard no longer promises a chance of error that
  "Published numbers" says is not published.
- The About page and the help panel say that AI wrote and checked the notes.

## Not changed

- The lint for a ruling on an open question was not widened: "does not
  decide" matched seven topics, and all seven state an agreed rule beside the
  open question.
- An outside reading of Bava Kamma was asked for and is not available.
