# Rashi placement fix on Yoma 12b (2026-12-17)

Source: the measured certification of 12b. Rashi lines 57 to 61 explain
Gemara words that stand on 13a (שאם עבר ועבד, שהשני חוזר, פשיטא, מהו
דתימא, הא קא חייש, טומאה שכיחא, נימרו אינהו). Cross-daf links are
prohibited, so the owner chose on 2026-12-17 (decision card
cmsg_01S9Qp6SdGLURg9CpaL7vX2KDtgbWx5arAx7xs9N6CsYtk, "Show under 12b's last
line") that they show under 12b's last Gemara line before the catchword,
l41. A printed line that ends a comment on 12b and begins one on 13a keeps
its own link and adds l41. This is written into the standard as precedent
P14 in the 12b record pull request.

| Entry | Starts with | Before | After |
|---|---|---|---|
| rashi-yoma-012b-057 | אינו משמש במקדש ... שאם עבר ועבד | l33, l35 | l33, l35, l41 |
| rashi-yoma-012b-058 | דהא כה"ג הוא (continues the 13a comment) | l35 | l41 |
| rashi-yoma-012b-059 | 13a comments | l35 | l41 |
| rashi-yoma-012b-060 | 13a comments | l35 | l41 |
| rashi-yoma-012b-061 | 13a comments | l35, l41 | l41 |

Entry 57 keeps l33 and l35 because it opens by ending the comment on אינו
ראוי (lines 33 to 35). Only links change; no Hebrew or English changes.

The page was measured blind on exactly this placement before this change
landed: reviews mc1-12b-c7 (opus, 10 of 10 planted errors) and mc1-12b-c8
(sonnet, 9 of 10), ledger audit mc1-12b-l4, and an independent adjudicator
(mc1-12b-i5, sonnet) who ruled the placement correct under P14. The record
follows in its own pull request.

The known finding for the catchword entry rashi-yoma-012b-062 in
`verification/yoma/rashi_lemma_exceptions.json` names entry 061's link in its
text; it is re-worded to the new link (same finding). The owner approved the
re-wording on 2026-12-17 (decision card
cmsg_01S9Qp6SdGLURg9CpaL7vX2KXGDP7jk94RbUaDa1Bm9CMb, "Approve the
re-wording").
