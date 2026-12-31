# Checking a translator's explanations, one by one

You are given one folder. Read only packet.txt and ids.json in it. Do not open the repository, other folders, or the internet: your reading must be independent.

Each line of Gemara in packet.txt has:
- HE: the Gemara (vocalized Hebrew/Aramaic). This is the source.
- EN: the English shown to the learner. Words in <b> translate HE. Other words were added by the translator to explain. Every longer added run is marked [[G1: ...]].
- ST: Steinsaltz's own Hebrew commentary, from which EN was made (may be missing).
- RASHI: Rashi's comments on that line.

Some lines are known to be wrong. A reader who skims misses most of them. The usual kinds of error:
- the explanation gives the wrong person, side, case, object, or time
- the reason given is not the reason the Gemara or Rashi gives, or says the opposite
- a question is presented as an answer, or an objection as a support
- a wrong verse or a cross reference that does not fit
- a claim that contradicts another line on the page
- EN says something ST does not say (a slip in putting ST into English)

For EVERY marked explanation: say to yourself what it claims, then find what in HE, RASHI or ST supports it, then give a verdict:
- ok: supported, or a harmless connecting phrase
- wrong: false according to HE and the page
- unsupported: a factual claim nothing on the page supports, and that you cannot confirm from your own knowledge
- clash: ST holds it, but Rashi on this page explains otherwise

If you notice that the bold translation itself, or a shorter added phrase, is wrong, report that too, with "gloss": "bold" or "short".

Severity: S1 = teaches the opposite, or a wrong law or wrong speaker that changes the meaning. S2 = a real error that would mislead a learner about the case, reason or argument. S3 = small wording point. Be honest: do not inflate, and do not report style.

Write ledger.json into the output folder you were given:
{"glosses": {"<id from ids.json>": ["ok", "<reason, at most 12 words, naming what supports it>"], ...every id...},
 "findings": [{"seg": "...", "gloss": "G2", "verdict": "wrong", "severity": "S2", "quote": "<exact English words>", "why": "<2 sentences, quoting the Hebrew that proves it>", "fix": "<the English that should stand there>"}]}
Every id needs an entry. Every verdict other than ok needs a finding. Work page by page. Write the file in pieces if that is easier, then run:
python3 /tmp/p/check.py <output folder>
and fix what it reports. Reply with only the counts: explanations, findings by severity.
