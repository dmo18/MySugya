/* ============================================
   Kiddushin -- canonical learning data (GENERATED)
   Do NOT edit by hand. Regenerate with:
     python3 scripts/build_learning_data.py
   Source line layer: source_store.js (verbatim he/en, Vilna-aligned).
   Learning layer:    assets/learning/kiddushin/<daf>.learning.json
   ============================================ */
// Tractate Kiddushin, partial module: 42a-44b only, all in chapter 2 (HaIsh Mekadesh)
const DATA_VERSION = "1.0";        // module data-layer version, independent from platform VERSION
const DATA_SCHEMA_VERSION = "1.0";   // sugya/line object shape version
const LEARNING_DATA_VERSION = DATA_VERSION;
const TRACTATE_META = {
  id: "kiddushin",
  title: "Kiddushin",
  title_he: "קִידּוּשִׁין",
  seder: "Nashim",
  schemaVersion: "1.0",
  sourceEdition: "Vilna / Sefaria / talmud.dev",
  dafRange: {
    first: "42a",
    last: "44b"
  },
  totalDaf: 6,
  fullyStructured: [
    "42a",
    "42b",
    "43a",
    "43b",
    "44a",
    "44b"
  ]
};
TRACTATE_META.dataVersion = DATA_VERSION;  // always mirrors DATA_VERSION - never a stale literal
TRACTATE_META.enCorrections = {
  "kiddushin-044b-l41": {
    "sefariaEn": "The Gemara comments: Rav Kahana <b>raised the objection and he resolved it:</b> The mishna refers to a case <b>where she became</b> like <b>an orphan in her father’s lifetime,</b> i.e., her father betrothed her to a man, and she was subsequently widowed or divorced while still a minor. In that case, the same <i>halakha</i> as that of an orphan applies to her, in that her father does not have the right to betroth her again, although he is still alive. If she then would betroth herself, her betrothal is not effective by Torah law, because she is still a minor. It does take effect by rabbinic law, and she can annul that marriage by performing refusal. This would not be a question for Ulla, as he stated his ruling in a case where it was the first betrothal of the minor.",
    "en": "The Gemara comments: Rav Kahana <b>raised the objection and he resolved it:</b> The mishna refers to a case <b>where she became</b> like <b>an orphan in her father’s lifetime,</b> i.e., her father married her off to a man, and she was subsequently widowed or divorced while still a minor. In that case, the same <i>halakha</i> as that of an orphan applies to her, in that her father does not have the right to betroth her again, although he is still alive. If she then would betroth herself, her betrothal is not effective by Torah law, because she is still a minor. It does take effect by rabbinic law, and she can annul that marriage by performing refusal. This would not be a question for Ulla, as he stated his ruling in a case where it was the first betrothal of the minor.",
    "reason": "Rashi: כגון שהשיאה אביה לאחר ונתארמלה או נתגרשה בקטנותה ... דכיון שהשיאה אין לאביה רשות בה. The father's authority ends when he marries her off (nisuin), not when he betroths her; after betrothal alone she returns to his authority and the resolution would fail. Steinsaltz's own Hebrew also says שהשיאה אביה, and Soncino writes 'marries (not merely betroths)'."
  },
  "kiddushin-044a-l31": {
    "sefariaEn": "The Gemara asks: <b>But can you establish this</b> mishna <b>in accordance with</b> the opinion of <b>Rabbi Yehuda? But the last clause,</b> in the following mishna (46b), <b>teaches:</b> In the case of <b>one who says to a woman: Be betrothed to me with this date</b> and adds: <b>Be betrothed to me with that</b> date, she is betrothed only if one of them is worth one <i>peruta</i> on its own. <b>And we say: Who</b> is the <i>tanna</i> who <b>taught</b> that the two dates are valued separately only if he said: <b>Become betrothed</b> and: <b>Become betrothed,</b> in a separate statement when giving each date, but that if he said: Become betrothed, only once, the value of the two dates are added together?",
    "en": "The Gemara asks: <b>But can you establish this</b> mishna <b>in accordance with</b> the opinion of <b>Rabbi Yehuda? But the last clause,</b> in the following mishna (46a), <b>teaches:</b> In the case of <b>one who says to a woman: Be betrothed to me with this date</b> and adds: <b>Be betrothed to me with that</b> date, she is betrothed only if one of them is worth one <i>peruta</i> on its own. <b>And we say: Who</b> is the <i>tanna</i> who <b>taught</b> that the two dates are valued separately only if he said: <b>Become betrothed</b> and: <b>Become betrothed,</b> in a separate statement when giving each date, but that if he said: Become betrothed, only once, the value of the two dates are added together?",
    "reason": "The mishna quoted here (האומר לאשה התקדשי לי בתמרה זו התקדשי לי בזו) stands on Kiddushin 46a, not 46b. Only the page number in the added reference changes."
  }
};  // owner-approved, see assets/en_corrections.json
const PERAKIM = [
  { n: 2, name_he: "הָאִישׁ מְקַדֵּשׁ", name_en: "HaIsh Mekadesh", topic: "Betrothal and divorce through an agent, and who may accept them", start: "42a", end: "44b" },
];

const DAF_INDEX = [
  { id: "42a", perek: 2, status: "rich", topic: "Agency for offerings derived from the Paschal lamb; the tribal princes and acting for minors; orphans dividing an estate" },
  { id: "42b", perek: 2, status: "rich", topic: "Protesting over location; brothers who divide are like purchasers; no agency for a transgression, and the exceptions" },
  { id: "43a", perek: 2, status: "rich", topic: "Two verses that come as one; one who sends an agent to kill; can an agent serve as a witness?" },
  { id: "43b", perek: 2, status: "rich", topic: "Agents as witnesses in monetary cases, and the oath; may a betrothed young woman accept divorce or betrothal herself?" },
  { id: "44a", perek: 2, status: "rich", topic: "Levirate betrothal and the dispute of Rabbi Yochanan and Reish Lakish; whose opinion is the Mishnah; Rabbi Avin's report" },
  { id: "44b", perek: 2, status: "rich", topic: "Can a young woman appoint an agent to receive her divorce? A minor betrothed without her father's knowledge" },
];

const DAF_CONTENT = {
  // KIDDUSHIN 42a
  "42a": {
    canonicalRef: "Kiddushin 42a",
    daf: "42a",
    summary: "The amud opens in the middle of a teaching that all Israel can fulfill their obligation with one Paschal offering, and asks where the one who teaches this finds agency for offerings. After a verse about a partner is set aside, a second verse is applied to an agent who has no share. Rav Giddel's teachings in Rav's name on \"one prince from each tribe\" follow: the Gemara tests whether the verse teaches agency, acting for a person's benefit in his absence, or a court steward who may act for orphans even to their disadvantage in order to benefit them. Shmuel and Rav Nachman then differ on whether orphans who grow up can protest the court's division, and Rav Nachman's reasoning is set against his ruling on the judges' appraisal. The Gemara says this is not difficult, and the explanation follows on the next amud.",
    sugyot: [
      {
        id: "kiddushin-042a-s01",
        canonicalRef: "Kiddushin 42a",
        daf: "42a",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-042a-l01",
          endLineId: "kiddushin-042a-l13",
          startVilnaLine: 1,
          endVilnaLine: 15
        },
        display: {
          title: "Where does agency for offerings come from?",
          whats: "The amud opens with the verse that the whole assembly of Israel shall slaughter the Paschal offering. Since only one person does the slaughtering, the verse is read as teaching that all Israel can fulfill their obligation with one offering. The Gemara asks where this view finds agency for offerings. The same verse will not do, because the one who slaughters is himself a partner. A second verse, \"a man, a lamb for a father's house\", also describes a partner, so it is not needed for that case and is applied to an agent who has no share. The Gemara then checks that this verse is not already used for something else.",
          hint: "If the one who slaughters also has a share in the offering, what does his act prove about an agent who has none?"
        },
        learning: {
          learnerQuestion: "How can a verse about people who share an offering teach about an agent who has no share in it?",
          coreTension: "Both verses about the Paschal offering describe someone who has a share in it. A partner's act may count because of his own share, so it does not show that a mere agent can act.",
          coreMove: "If the second verse only repeated the case of a partner, it would not be needed. The Gemara therefore applies it to the case where the one acting has no share.",
          resolution: "The verse \"a man, a lamb for a father's house\" is the source. Rabbi Yitzchak's teaching about a minor comes from another verse, and slaughtering for an individual is not a problem, because this view holds that one does not slaughter the Paschal offering for an individual.",
          takeaway: {
            type: "derivation_principle",
            text: "A verse that is not needed for the case it describes can be applied to a case it does not describe."
          },
          ahaMoment: "The words \"a man\" are claimed for three teachings here: agency, the rule that a man acquires and a minor does not, and slaughtering for an individual. The Gemara has to find a place for each before the source for agency holds.",
          learningBlocker: "It is easy to miss that there are two verses with the words \"a man\" in play. One is \"they shall take for themselves, each man, a lamb\"; the other is \"each man according to his eating\".",
          memoryAnchor: "Partner in the first verse, partner in the second verse, so the second verse is moved to the agent who is no partner."
        },
        lines: [
          { id: "kiddushin-042a-l01", kind: "gemara", he: "בְּפֶסַח אֶחָד? שֶׁנֶּאֱמַר: ״וְשָׁחֲטוּ אֹתוֹ כֹּל קְהַל\nעֲדַת יִשְׂרָאֵל בֵּין הָעַרְבָּיִם״, וְכִי כׇּל הַקָּהָל כּוּלָּם\nשׁוֹחֲטִים? וַהֲלֹא אֵינוֹ שׁוֹחֵט אֶלָּא אֶחָד! אֶלָּא\nמִכָּאן שֶׁכׇּל יִשְׂרָאֵל יוֹצְאִים בְּפֶסַח אֶחָד – שָׁלִיחַ\nבְּקָדָשִׁים מְנָא לֵיהּ?",
            vilna_line: 1, en: "<b>with one Paschal offering?</b> Although it is impossible for all of the Jewish people to each eat an olive-bulk from one offering, they nevertheless fulfill their obligation to sacrifice the Paschal offering by sacrificing one animal, <b>as it is stated</b> with regard to the Paschal offering: <b>“And the whole assembly of the congregation of Israel shall slaughter it in the afternoon”</b> (Exodus 12:6). <b>Is it so that the whole assembly slaughters</b> it? <b>But only one</b> person from each group <b>slaughters. Rather,</b> it can be derived <b>from here that all of the Jews can fulfill</b> their obligations <b>with one Paschal</b> offering, despite the fact that not everyone will be able to eat from it. Since Rabbi Yonatan derives from this verse that one offering suffices, <b>from where does he</b> derive the <i>halakha</i> of <b>agency with regard to offerings?</b>", en_lit: "with one Paschal offering? as it is stated “And the whole assembly of the congregation of Israel shall slaughter it in the afternoon” Is it so that the whole assembly slaughters But only one slaughters. Rather, from here that all of the Jews can fulfill with one Paschal from where does he agency with regard to offerings?",
            sefaria_ref: "Kiddushin.42a.1", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l05", kind: "gemara", he: "– מִינֵּיהּ. וְדִילְמָא שָׁאנֵי הָתָם,\nדְּאִית לֵיהּ שׁוּתָּפוּת בְּגַוַּיְיהוּ.",
            vilna_line: 5, en: "The Gemara answers: He derives it <b>from that</b> very same verse, as it can be seen that one person slaughters the animal on behalf of the rest of the assembly. The Gemara rejects this: <b>But perhaps it is different there, since</b> the one slaughtering the animal <b>has partnership with them</b> in the offering. This does not prove that there is agency when the agent has no share in the offering.", en_lit: "from that But perhaps it is different there, since has partnership with them",
            sefaria_ref: "Kiddushin.42a.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l06", kind: "gemara", he: "אֶלָּא מֵהָכָא:\n״וְיִקְחוּ לָהֶם אִישׁ שֶׂה לְבֵית אָבֹת שֶׂה\nלַבָּיִת״. וְדִילְמָא הָתָם נָמֵי, דְּאִית לֵיהּ\nשׁוּתָּפוּת בְּגַוַּיְיהוּ? אִם כֵּן תְּרֵי קְרָאֵי לְמָה לִי?\nאִם אֵינוֹ עִנְיָן לְהֵיכָא דְּשָׁיֵיךְ תְּנֵיהוּ עִנְיָן לְהֵיכָא\nדְּלָא שָׁיֵיךְ.",
            vilna_line: 6, en: "<b>Rather,</b> he derives agency with regard to offerings <b>from here: “And they shall take to them every man a lamb, according to their fathers’ houses, a lamb for a household”</b> (Exodus 12:3). This demonstrates that one person takes a lamb and slaughters it on behalf of the entire family. The Gemara asks: <b>But perhaps there too</b> there is agency <b>since</b> the one slaughtering the animal <b>has partnership with them?</b> The Gemara rejects this: <b>If so, why do I</b> need <b>two verses</b> to teach the same <i>halakha</i>? <b>If</b> the <i>halakha</i> stated in this verse <b>is not applicable for where it belongs,</b> i.e., with regard to an agent who is a partner in the offering, <b>apply it to where it does not belong,</b> so that even one who does not have a share in the offering can act as an agent.", en_lit: "Rather, from here: “And they shall take to them every man a lamb, according to their fathers’ houses, a lamb for a household” But perhaps there too since has partnership with them? If so, why do I two verses If is not applicable for where it belongs, apply it to where it does not belong,",
            sefaria_ref: "Kiddushin.42a.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l11", kind: "gemara", he: "הַאי מִיבְּעֵי לֵיהּ לְכִדְרַבִּי יִצְחָק.\nדְּאָמַר רַבִּי יִצְחָק: ״אִישׁ״ זוֹכֶה, וְלֹא הַקָּטָן זוֹכֶה.\nהָהוּא מֵ״אִישׁ לְפִי אׇכְלוֹ״ נָפְקָא.",
            vilna_line: 11, en: "The Gemara rejects this: <b>This</b> verse <b>is required for him to</b> teach another <i>halakha</i>, <b>that of Rabbi Yitzḥak, as Rabbi Yitzḥak says:</b> This verse is the source for the <i>halakha</i> that <b>a man,</b> i.e., an adult, <b>can acquire</b> an item on behalf of others, <b>but</b> that <b>a minor cannot acquire</b> an item on behalf of others. The Gemara answers: <b>That</b> <i>halakha</i>, that only an adult can acquire an item on behalf of others, <b>is derived from</b> the verse: <b>“According to every man’s eating</b> you shall make your count for the lamb” (Exodus 12:4). By employing the term “man,” which indicates an adult, the verse teaches that only an adult can acquire an item on behalf of others.", en_lit: "This is required for him to that of Rabbi Yitzḥak, as Rabbi Yitzḥak says: a man, can acquire but a minor cannot acquire That is derived from “According to every man’s eating",
            sefaria_ref: "Kiddushin.42a.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l13", kind: "gemara", he: "וְאַכַּתִּי מִיבְּעֵי\nלֵיהּ דְּשׁוֹחֲטִין אֶת הַפֶּסַח עַל הַיָּחִיד. סָבַר\nלַהּ כְּמַאן דְּאָמַר: אֵין שׁוֹחֲטִין אֶת הַפֶּסַח עַל הַיָּחִיד.",
            vilna_line: 13, en: "The Gemara asks another question: <b>And still</b> the verse “according to every man’s eating” <b>is required for him</b> to teach the <i>halakha</i> <b>that one may slaughter a Paschal offering for an individual.</b> It does not have to be “a lamb, according to their fathers’ houses,” as implied by the previous verse. A lamb may be slaughtered even by one person, i.e., “every man” for himself. The Gemara answers: Rabbi Yonatan <b>holds in accordance with</b> the opinion of <b>the one who says</b> that <b>one may not slaughter a Paschal offering for an individual.</b>", en_lit: "And still is required for him that one may slaughter a Paschal offering for an individual. holds in accordance with the one who says one may not slaughter a Paschal offering for an individual.",
            sefaria_ref: "Kiddushin.42a.5", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "derivation",
            label: "One offering for all Israel",
            speaker: "Rabbi Yonatan (continued from 41b)",
            text: "\"The whole assembly of the congregation of Israel shall slaughter it in the afternoon\": does the whole assembly slaughter? Only one person does. From here it is learned that all Israel can fulfill their obligation with one Paschal offering.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l01",
                vilnaLine: 1,
                note: "All Israel, one offering"
              }
            ]
          },
          {
            id: "step-02",
            type: "question",
            label: "What is his source for agency in offerings?",
            speaker: "Gemara",
            text: "If the verse teaches about one offering for all, from where does he know that there is agency for offerings?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l01",
                vilnaLine: 4,
                note: "Agency for offerings: from where?"
              }
            ]
          },
          {
            id: "step-03",
            type: "proposal",
            label: "From the same verse",
            speaker: "Gemara",
            text: "He learns it from that verse itself. Rashi explains: in any case, one of them slaughters as the agent of the others.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l05",
                vilnaLine: 5,
                note: "From it"
              }
            ]
          },
          {
            id: "step-04",
            type: "rejection",
            label: "A partner is different",
            speaker: "Gemara",
            text: "Perhaps it is different there, because the one who slaughters has a share together with them.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l05",
                vilnaLine: 5,
                note: "He has partnership"
              }
            ]
          },
          {
            id: "step-05",
            type: "proposal",
            label: "A second verse",
            speaker: "Gemara",
            text: "Rather, he learns it from \"they shall take for themselves, each man, a lamb for a father's house, a lamb for a household\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l06",
                vilnaLine: 6,
                note: "\"Each man, a lamb\""
              }
            ]
          },
          {
            id: "step-06",
            type: "objection",
            label: "He is a partner there too",
            speaker: "Gemara",
            text: "Perhaps there too it is because he has a share together with them.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l06",
                vilnaLine: 8,
                note: "Partnership there too"
              }
            ]
          },
          {
            id: "step-07",
            type: "answer",
            label: "Why have two verses?",
            speaker: "Gemara",
            text: "If so, why are two verses needed? If the second is not relevant to a case where he has a share, apply it to a case where he does not.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l06",
                vilnaLine: 9,
                note: "Apply it where he has no share"
              }
            ]
          },
          {
            id: "step-08",
            type: "objection",
            label: "Rabbi Yitzchak needs the verse",
            speaker: "Gemara",
            text: "The verse is needed for Rabbi Yitzchak's teaching: \"a man\" can acquire, and a minor cannot acquire. Rashi explains that a minor has no power to take the animal on behalf of others so that they acquire it through him.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l11",
                vilnaLine: 11,
                note: "Rabbi Yitzchak: a man, not a minor"
              }
            ]
          },
          {
            id: "step-09",
            type: "answer",
            label: "That comes from another verse",
            speaker: "Gemara",
            text: "Rabbi Yitzchak's teaching is derived from \"each man according to his eating\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l11",
                vilnaLine: 13,
                note: "\"According to his eating\""
              }
            ]
          },
          {
            id: "step-10",
            type: "objection",
            label: "That verse is also needed",
            speaker: "Gemara",
            text: "It is still needed to teach that one may slaughter the Paschal offering for an individual.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l13",
                vilnaLine: 13,
                note: "Slaughtering for an individual"
              }
            ]
          },
          {
            id: "step-11",
            type: "resolution",
            label: "He holds that one does not",
            speaker: "Gemara",
            text: "He holds like the one who says that one does not slaughter the Paschal offering for an individual.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l13",
                vilnaLine: 14,
                note: "One does not slaughter for an individual"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [
          "Background from the previous amud (41b): the Gemara is looking for the sources that a person's agent is like himself, and it reaches Rabbi Yonatan, who learns from the Paschal verse that all Israel can fulfill their obligation with one offering."
        ],
        misconceptions: [
          {
            misconception: "The verse about the whole assembly slaughtering is the source for agency in offerings.",
            correction: "The Gemara sets it aside, because the one who slaughters has a share in that offering. The source it reaches is the second verse, \"each man, a lamb for a father's house\"."
          }
        ],
        relatedSugyot: [
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s02",
            reason: "It continues the search for a verse that teaches agency."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "One person slaughtering a lamb in which he has a share, beside an agent slaughtering for others with no share of his own"
          }
        ],
        quizSeeds: [
          {
            question: "Why does the Gemara reject the first verse as a source for agency in offerings?",
            answer: "Because the one who slaughters there has a share in the offering, so it may be different from a case of an agent with no share.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l05",
                vilnaLine: 5,
                note: "He has partnership"
              }
            ]
          },
          {
            question: "From which verse is Rabbi Yitzchak's teaching derived, that a man can acquire and a minor cannot?",
            answer: "From \"each man according to his eating\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l11",
                vilnaLine: 13,
                note: "\"According to his eating\""
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agency",
          "paschal-offering",
          "partnership",
          "derivation-from-verses",
          "minor",
          "rabbi-yitzchak"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-042a-s02",
        canonicalRef: "Kiddushin 42a",
        daf: "42a",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-042a-l16",
          endLineId: "kiddushin-042a-l27",
          startVilnaLine: 16,
          endVilnaLine: 32
        },
        display: {
          title: "\"One prince from each tribe\": agency, benefit, or a court steward?",
          whats: "Rav Giddel says in Rav's name that a person's agent is like himself, from the verse \"one prince, one prince from each tribe\". The Gemara asks why agency is not learned from there, and answers that the verse cannot be about agency, since minors were included and minors are not capable of agency. It then tries reading the verse as teaching that one may act for a person's benefit in his absence, but dividing the land was not only a benefit, since one person prefers the hill and another the valley. It ends with a third teaching in Rav's name: when orphans come to divide their father's property, the court appoints a steward for them, who may act even to their disadvantage in order to benefit them.",
          hint: "When a prince receives land for a tribe that includes children, and some would have preferred other land, what is he acting as?"
        },
        learning: {
          learnerQuestion: "What does the verse about the princes who divided the land teach about acting for someone else?",
          coreTension: "The princes acted for the whole tribe. They could not have been agents of the minors, and they were not only bringing a benefit, since a portion that suits one person does not suit another.",
          coreMove: "Each time a reading fails, the Gemara replaces it: first agency, then benefit in a person's absence, and then a steward appointed by the court, whose acts may include a disadvantage.",
          resolution: "The verse is taken to teach that the court appoints a steward for orphans, \"to their disadvantage in order to benefit them\". Rashi says that the act stands even though the portion that fell is at times not to a person's liking.",
          takeaway: {
            type: "legal_principle",
            text: "A steward appointed by the court for orphans may act even to their disadvantage, when it is in order to benefit them."
          },
          ahaMoment: "The same words, \"one prince, one prince from each tribe\", are quoted for three different teachings, and all three are reported by Rav Giddel in Rav's name.",
          learningBlocker: "\"To their disadvantage\" can sound as if the court may simply harm the orphans. The Gemara asks exactly that, \"to their disadvantage, why?\", and explains that it means a disadvantage in order to benefit them.",
          memoryAnchor: "Hill or valley: what pleases one heir does not please another, so dividing the land was not only a benefit."
        },
        lines: [
          { id: "kiddushin-042a-l16", kind: "gemara", he: "וְאֶלָּא הָא דְּאָמַר רַב גִּידֵּל אָמַר רַב: מִנַּיִן\nשֶׁשְּׁלוּחוֹ שֶׁל אָדָם כְּמוֹתוֹ? שֶׁנֶּאֱמַר: ״וְנָשִׂיא אֶחָד\nנָשִׂיא אֶחָד מִמַּטֶּה״. תִּיפּוֹק לֵיהּ שְׁלִיחוּת\nמֵהָכָא! וְתִיסְבְּרָא דְּהָא שְׁלִיחוּת הוּא? וְהָא קְטַנִּים\nלָאו בְּנֵי שְׁלִיחוּת נִינְהוּ!",
            vilna_line: 16, en: "The Gemara asks a question from a different source: <b>But</b> consider <b>that</b> which <b>Rav Giddel says</b> that <b>Rav says: From where</b> is it derived <b>that</b> the legal status of <b>a person’s agent is like</b> that of <b>himself?</b> It is <b>as it is stated</b> with regard to the division of Eretz Yisrael among the Jewish people: <b>“And you shall take one prince of every tribe,</b> to take possession of the land” (Numbers 34:18). This indicates that the prince of each tribe acted as the agent to claim the land for each member of his tribe. <b>Let</b> the <i>halakha</i> of <b>agency be derived from here;</b> why is there a need to have the sources quoted above? The Gemara answers: <b>And</b> how can <b>you understand that this</b> process of the princes claiming the land <b>was</b> due to <b>agency? But minors cannot be</b> involved in <b>agency,</b> and the princes claimed the land for all members of their tribe, adults and minors alike.", en_lit: "But that Rav Giddel says Rav says: From where that a person’s agent is like himself? as it is stated “And you shall take one prince of every tribe, Let agency be derived from here; And you understand that this was agency? But minors cannot be agency,",
            sefaria_ref: "Kiddushin.42a.6", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l20", kind: "gemara", he: "אֶלָּא, כִּי הָא דְּרָבָא בַּר\nרַב הוּנָא. דְּאָמַר רָבָא בַּר רַב הוּנָא אָמַר רַב\nגִּידֵּל אָמַר רַב: מִנַּיִן שֶׁזָּכִין לְאָדָם שֶׁלֹּא בְּפָנָיו?\nשֶׁנֶּאֱמַר: ״וְנָשִׂיא אֶחָד נָשִׂיא אֶחָד״. וְתִיסְבְּרַאּ\nזְכוּת הִיא? הָא חוֹבָה נָמֵי אִיכָּא, דְּאִיכָּא\nדְּנִיחָא לֵיהּ בְּהַר, וְלָא נִיחָא לֵיהּ בְּבִקְעָה,\nוְאִיכָּא דְּנִיחָא לֵיהּ בְּבִקְעָה וְלָא נִיחָא לֵיהּ בְּהַר!",
            vilna_line: 20, en: "<b>Rather,</b> the distribution of the land by the princes follows a different principle, <b>like that</b> statement <b>of Rava bar Rav Huna, as Rava bar Rav Huna says</b> that <b>Rav Giddel says</b> that <b>Rav says: From where</b> is it derived <b>that one can act in a person’s interest in his absence?</b> It is <b>as</b> it <b>is stated: “And</b> you shall take <b>one prince.”</b> The princes were not appointed as agents and could act for the benefit of the minors. The Gemara asks: <b>And</b> how can <b>you understand</b> that <b>it is a benefit? But it was also</b> to their <b>disadvantage, as there is</b> one person <b>for whom it is preferable to him</b> to receive a portion <b>on a hill and it is not preferable to him</b> to receive a portion <b>in a valley, and there is</b> one person <b>for whom it is preferable to him</b> to receive a portion <b>in a valley and it is not preferable to him</b> to receive a portion <b>on a hill.</b> The prince might claim land for members of his tribe that they do not want, and one cannot act to another’s disadvantage in his absence.", en_lit: "Rather, like that of Rava bar Rav Huna, as Rava bar Rav Huna says Rav Giddel says Rav says: From where that one can act in a person’s interest in his absence? as is stated: “And one prince.” And you understand it is a benefit? But it was also disadvantage, as there is for whom it is preferable to him on a hill and it is not preferable to him in a valley, and there is for whom it is preferable to him in a valley and it is not preferable to him on a hill.",
            sefaria_ref: "Kiddushin.42a.7", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l27", kind: "gemara", he: "וְאֶלָּא כִּדְרָבָא בַּר רַב הוּנָא. דְּאָמַר רָבָא בַּר\nרַב הוּנָא אָמַר רַב גִּידֵּל אָמַר רַב: מִנַּיִן לִיתוֹמִים\nשֶׁבָּאוּ לַחֲלוֹק בְּנִכְסֵי אֲבִיהֶן שֶׁבֵּית דִּין מַעֲמִידִין\nלָהֶם אַפּוֹטְרוֹפּוֹס לָחוּב וְלִזְכּוֹת? ״לָחוּב״ אַמַּאי?\nאֶלָּא: ״לָחוּב עַל מְנָת לִזְכּוֹת״ – תַּלְמוּד לוֹמַר: ״וְנָשִׂיא אֶחָד נָשִׂיא\nאֶחָד מִמַּטֶּה תִּקְחוּ״.",
            vilna_line: 27, en: "<b>Rather,</b> the verse is required to teach a different <i>halakha</i>, <b>like that</b> statement <b>of Rava bar Rav Huna, as Rava bar Rav Huna says</b> that <b>Rav Giddel says</b> that <b>Rav says: From where</b> is it derived <b>that</b> if <b>orphans came to divide their father’s property, that the court appoints a steward for them,</b> both <b>to</b> their <b>disadvantage and to</b> their <b>benefit?</b> Before the Gemara completes the quote, it analyzes the statement: <b>Why</b> would the court appoint a steward <b>to</b> their <b>disadvantage? Rather,</b> it means <b>to</b> their <b>disadvantage in order to</b> achieve their eventual <b>benefit.</b> Once a steward has been appointed to control the orphans’ estate, he has the authority to act to their temporary disadvantage if they are ultimately likely to benefit from the action. And the source of this <i>halakha</i> is as <b>the verse states: “And you shall take one prince of every tribe”</b> (Numbers 34:18).", en_lit: "Rather, like that of Rava bar Rav Huna, as Rava bar Rav Huna says Rav Giddel says Rav says: From where that orphans came to divide their father’s property, that the court appoints a steward for them, to disadvantage and to benefit? Why to disadvantage? Rather, to disadvantage in order to benefit. the verse states: “And you shall take one prince of every tribe”",
            sefaria_ref: "Kiddushin.42a.8", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "objection",
            label: "Learn agency from the princes",
            speaker: "Gemara, citing Rav Giddel in Rav's name",
            text: "Rav Giddel said in Rav's name: from where do we know that a person's agent is like himself? From \"one prince, one prince from each tribe\". Let agency be derived from here.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l16",
                vilnaLine: 16,
                note: "A person's agent is like himself"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l16",
                vilnaLine: 18,
                note: "Derive agency from here"
              }
            ]
          },
          {
            id: "step-02",
            type: "rejection",
            label: "Minors are not capable of agency",
            speaker: "Gemara",
            text: "Can you think that this is agency? Minors are not capable of agency. Rashi explains that there were minors among those who inherited the land.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l16",
                vilnaLine: 19,
                note: "Is this agency?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l16",
                vilnaLine: 19,
                note: "Minors"
              }
            ]
          },
          {
            id: "step-03",
            type: "proposal",
            label: "Benefit in a person's absence",
            speaker: "Rava bar Rav Huna, citing Rav Giddel in Rav's name",
            text: "Rather, it is like this teaching: from where do we know that one may act for a person's benefit in his absence? From \"one prince, one prince\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l20",
                vilnaLine: 20,
                note: "Rather, like Rava bar Rav Huna"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l20",
                vilnaLine: 22,
                note: "Benefit in his absence"
              }
            ]
          },
          {
            id: "step-04",
            type: "rejection",
            label: "It is also a disadvantage",
            speaker: "Gemara",
            text: "Can you think that this is a benefit? There is a disadvantage too: one person is pleased with a hill and not with a valley, and another is pleased with a valley and not with a hill.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l20",
                vilnaLine: 24,
                note: "A disadvantage too"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l20",
                vilnaLine: 25,
                note: "Hill and valley"
              }
            ]
          },
          {
            id: "step-05",
            type: "resolution",
            label: "The court appoints a steward for orphans",
            speaker: "Rava bar Rav Huna, citing Rav Giddel in Rav's name",
            text: "Rather, it is like this teaching: from where do we know that when orphans come to divide their father's property, the court appoints a steward for them, to their disadvantage and to their benefit?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l27",
                vilnaLine: 27,
                note: "A steward for orphans"
              }
            ]
          },
          {
            id: "step-06",
            type: "clarification",
            label: "A disadvantage in order to benefit",
            speaker: "Gemara",
            text: "To their disadvantage, why? Rather, to their disadvantage in order to benefit them. The verse states: \"one prince, one prince from each tribe you shall take\". Rashi explains that the steward may litigate for them, and if they are found liable in the judgment, what was done is done.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l27",
                vilnaLine: 30,
                note: "In order to benefit"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "The Gemara accepts \"one prince from each tribe\" as its source that a person's agent is like himself.",
            correction: "It rejects that reading, because the tribe included minors, and minors are not capable of agency."
          }
        ],
        relatedSugyot: [
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s03",
            reason: "It takes up the same case of orphans who come to divide their father's property."
          },
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s01",
            reason: "It asks for a source for agency in offerings."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "One heir pleased with a portion on a hill and another pleased with a portion in a valley"
          },
          {
            type: "person",
            item: "A prince receiving a portion of land for his tribe, adults and minors together"
          }
        ],
        quizSeeds: [
          {
            question: "Why can the verse about the princes not be teaching agency?",
            answer: "Because minors were among those for whom the princes acted, and minors are not capable of agency.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l16",
                vilnaLine: 19,
                note: "Minors"
              }
            ]
          },
          {
            question: "What does \"to their disadvantage\" mean in the teaching about the court's steward for orphans?",
            answer: "A disadvantage in order to benefit them.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l27",
                vilnaLine: 30,
                note: "In order to benefit"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "intermediate",
        alternateAngles: [],
        topicTags: [
          "agency",
          "acting-in-absence",
          "orphans",
          "court-steward",
          "division-of-the-land",
          "minor",
          "rav-giddel"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-042a-s03",
        canonicalRef: "Kiddushin 42a",
        daf: "42a",
        sugyaNumber: 3,
        lineRange: {
          startLineId: "kiddushin-042a-l32",
          endLineId: "kiddushin-042a-l42",
          startVilnaLine: 32,
          endVilnaLine: 42
        },
        display: {
          title: "Can orphans protest the court's division when they grow up?",
          whats: "Shmuel says that when orphans come to divide their father's property, the court appoints a steward for them and selects a fine portion for them, and when they grow up they can protest. Rav Nachman, who reports this, says in his own name that they cannot protest, \"for if so, what is the power of the court worth?\" The Gemara asks whether Rav Nachman accepts that reasoning, since in the mishna about the judges' appraisal it is Rabban Shimon ben Gamliel who uses it, and Rav Nachman said that the halakha follows the Sages. The Gemara replies that this is not difficult, and the amud ends before it explains why.",
          hint: "If Rav Nachman follows the Sages, who cancel the judges' mistaken sale, how can he also argue from the power of the court?"
        },
        learning: {
          learnerQuestion: "Does a division made by the court bind the orphans once they are grown?",
          coreTension: "Rav Nachman says that the orphans cannot protest because of the power of the court. In the mishna about the judges' appraisal, that reasoning belongs to Rabban Shimon ben Gamliel, and Rav Nachman rules like the Sages against him.",
          coreMove: "The Gemara sets Rav Nachman's own reasoning beside a ruling reported in his name and asks whether he can hold both.",
          resolution: "The Gemara says \"this is not difficult\". What separates the two rulings is not stated on this amud.",
          takeaway: {
            type: "open_question",
            text: "Rav Nachman relies on the power of the court in one case and rules against it in another. This amud says only that the two are not in conflict."
          },
          ahaMoment: "Rav Nachman is on both sides of the question: he passes on Shmuel's ruling that the orphans can protest, and then says the opposite in his own name.",
          learningBlocker: "\"Rav Nachman said in the name of Shmuel\" and \"Rav Nachman said his own view\" are two different rulings. In the first the orphans can protest, and in the second they cannot.",
          memoryAnchor: "\"If so, what is the power of the court worth?\" Rabban Shimon ben Gamliel says it about a sale, and Rav Nachman says it about orphans."
        },
        lines: [
          { id: "kiddushin-042a-l32", kind: "gemara", he: "אָמַר רַב נַחְמָן אָמַר שְׁמוּאֵל:\nיְתוֹמִים שֶׁבָּאוּ לַחְלוֹק בְּנִכְסֵי אֲבִיהֶם – בֵּית\nדִּין מַעֲמִידִים לָהֶם אַפּוֹטְרוֹפּוֹס, וּבוֹרְרִים לָהֶם\nחֵלֶק יָפֶה, וְאִם הִגְדִּילוּ – יְכוֹלִים לְמַחוֹת. וְרַב\nנַחְמָן דִּידֵיהּ אָמַר: אִם הִגְדִּילוּ אֵינָם יְכוֹלִים\nלְמַחוֹת, דְּאִם כֵּן מָה כֹּחַ בֵּית דִּין יָפֶה?",
            vilna_line: 32, en: "§ With regard to the <i>halakhot</i> of stewardship, <b>Rav Naḥman says</b> that <b>Shmuel says:</b> If <b>orphans came to divide their father’s property, the court appoints</b> a steward <b>for them, and they select for them,</b> i.e., for each of the orphans, <b>a fine portion. And when they have grown up,</b> the orphans <b>can protest</b> the division and demand redistribution of the property. <b>And Rav Naḥman said his own</b> statement: <b>When they have grown up, they cannot protest, as if so, what advantage</b> is there to <b>the power of the court</b> over an ordinary person? In other words, to strengthen the authority of the court, it is required that its decisions not be questioned later on.", en_lit: "Rav Naḥman says Shmuel says: orphans came to divide their father’s property, the court appoints for them, and they select for them, a fine portion. And when they have grown up, can protest And Rav Naḥman said his own When they have grown up, they cannot protest, as if so, what advantage the power of the court",
            sefaria_ref: "Kiddushin.42a.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l37", kind: "gemara", he: "וּמִי\nאִית לֵיהּ לְרַב נַחְמָן ״אִם כֵּן מָה כֹּחַ בֵּית דִּין יָפֶה״? וְהָתְנַן: שׁוּם הַדַּיָּינִים\nשֶׁפִּיחֲתוּ שְׁתוּת אוֹ הוֹתִירוּ שְׁתוּת – מִכְרָן בָּטֵל. רַבָּן שִׁמְעוֹן בֶּן גַּמְלִיאֵל\nאוֹמֵר: מִכְרָן קַיָּים. (וְאָמַר רַבָּן שִׁמְעוֹן בֶּן גַּמְלִיאֵל): אִם כֵּן – מָה כֹּחַ בֵּית דִּין יָפֶה!\nוְאָמַר רַב הוּנָא בַּר חִינָּנָא אָמַר רַב נַחְמָן: הֲלָכָה כְּדִבְרֵי חֲכָמִים.",
            vilna_line: 37, en: "The Gemara asks: <b>And is Rav Naḥman of</b> the opinion that there is a consideration of: <b>If so, what advantage</b> does <b>the court have</b> over an ordinary person? <b>But didn’t we learn</b> in a mishna (<i>Ketubot</i> 99b): The <i>halakha</i> with regard to <b>the appraisal by the judges</b> of the value of a piece of property in order to sell it is as follows: <b>Where they decreased</b> the price by <b>one-sixth</b> of its market value <b>or added one-sixth</b> to its market value, <b>their sale is void. Rabban Shimon ben Gamliel says: Their sale is valid. And Rabban Shimon ben Gamliel said: If so,</b> if the sale is void, then <b>what advantage</b> is there to <b>the power of the court</b> over an ordinary person? <b>And Rav Huna bar Ḥinnana says</b> that <b>Rav Naḥman says:</b> The <b><i>halakha</i></b> is <b>in accordance with the statement of the Rabbis.</b> This indicates that Rav Naḥman does not accept the consideration of: What advantage is there to the power of the court over an ordinary person?", en_lit: "And is Rav Naḥman of If so, what advantage the court have But didn’t we learn the appraisal by the judges Where they decreased one-sixth or added one-sixth their sale is void. Rabban Shimon ben Gamliel says: Their sale is valid. And Rabban Shimon ben Gamliel said: If so, what advantage the power of the court And Rav Huna bar Ḥinnana says Rav Naḥman says: halakha in accordance with the statement of the Rabbis.",
            sefaria_ref: "Kiddushin.42a.10", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l41", kind: "gemara", he: "לָא קַשְׁיָא:",
            vilna_line: 41, en: "The Gemara answers: This is <b>not difficult.</b>", en_lit: "not difficult.",
            sefaria_ref: "Kiddushin.42a.11", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042a-l42", kind: "gemara", he: "הא",
            vilna_line: 42, en: "",
            sefaria_ref: "Kiddushin.42a.12", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "ruling",
            label: "Shmuel: they can protest",
            speaker: "Rav Nachman, in the name of Shmuel",
            text: "When orphans come to divide their father's property, the court appoints a steward for them and selects a fine portion for them, and when they grow up they can protest.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l32",
                vilnaLine: 32,
                note: "The steward and the fine portion"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l32",
                vilnaLine: 35,
                note: "They can protest"
              }
            ]
          },
          {
            id: "step-02",
            type: "dispute",
            label: "Rav Nachman: they cannot protest",
            speaker: "Rav Nachman, his own view",
            text: "When they grow up they cannot protest, for if so, what is the power of the court worth?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l32",
                vilnaLine: 36,
                note: "They cannot protest"
              }
            ]
          },
          {
            id: "step-03",
            type: "challenge",
            label: "Does Rav Nachman accept this reasoning?",
            speaker: "Gemara, citing a mishna",
            text: "The mishna teaches that if the judges, in their appraisal, went a sixth too low or a sixth too high, their sale is void. Rabban Shimon ben Gamliel says that their sale is valid, for if so, what is the power of the court worth?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l37",
                vilnaLine: 37,
                note: "Does Rav Nachman hold this?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l37",
                vilnaLine: 39,
                note: "A sixth too low or too high"
              }
            ]
          },
          {
            id: "step-04",
            type: "proof",
            label: "He rules like the Sages",
            speaker: "Rav Huna bar Chinnana, in the name of Rav Nachman",
            text: "The halakha is like the words of the Sages, who say that the sale is void.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l37",
                vilnaLine: 41,
                note: "The halakha is like the Sages"
              }
            ]
          },
          {
            id: "step-05",
            type: "answer",
            label: "\"This is not difficult\"",
            speaker: "Gemara",
            text: "The Gemara answers that this is not difficult. The amud ends here, before the explanation.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l41",
                vilnaLine: 41,
                note: "This is not difficult"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-042a-s02"
        ],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Rav Nachman agrees with Shmuel that the orphans can protest when they grow up.",
            correction: "He reports that ruling in Shmuel's name, but his own view is that they cannot protest."
          }
        ],
        relatedSugyot: [
          {
            daf: "42b",
            sugyaId: "kiddushin-042b-s01",
            reason: "It gives the explanation that this amud leaves for the next one."
          },
          {
            daf: "42b",
            sugyaId: "kiddushin-042b-s02",
            reason: "It returns to the same mishna about the judges' appraisal."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "Two rulings beside each other: orphans who can protest the court's division, and orphans who cannot"
          }
        ],
        quizSeeds: [
          {
            question: "What reason does Rav Nachman give for saying that the orphans cannot protest?",
            answer: "If they could, what would the power of the court be worth?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l32",
                vilnaLine: 36,
                note: "They cannot protest"
              }
            ]
          },
          {
            question: "In the mishna about the judges' appraisal, what do the Sages and Rabban Shimon ben Gamliel say about a sale that was off by a sixth?",
            answer: "The Sages say that the sale is void, and Rabban Shimon ben Gamliel says that it is valid.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042a-l37",
                vilnaLine: 39,
                note: "A sixth too low or too high"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "intermediate",
        alternateAngles: [],
        topicTags: [
          "orphans",
          "court-steward",
          "power-of-the-court",
          "judges-appraisal",
          "rav-nachman",
          "shmuel",
          "rabban-shimon-ben-gamliel"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "שליחות",
        translit: "shelichut",
        en: "Agency: one person acting for another, so that a person's agent is like himself."
      },
      {
        he: "זכין לאדם שלא בפניו",
        translit: "zachin le'adam shelo befanav",
        en: "Acting for a person's benefit when he is not present."
      },
      {
        he: "אפוטרופוס",
        translit: "apotropos",
        en: "A steward whom the court appoints for orphans."
      },
      {
        he: "שום הדיינים",
        translit: "shum hadayanim",
        en: "The judges' appraisal. Rashi: they appraised a borrower's property for a lender when the borrower was absent, or without the borrower's consent."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-042a-001",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 1,
        he: "בפסח אחד. אע\"פ שאין בו כזית לכל אחד דקסבר אכילת פסחים",
        en: "\"With one Paschal offering\" - even though it does not hold an olive-bulk for each one, for he holds that eating Paschal offerings",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l01"
        ]
      },
      {
        id: "rashi-kiddushin-042a-002",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 2,
        he: "לא מעכבא אלא זריקת דם לחודא: מיניה. מן המקרא עצמו דמכל",
        en: "is not indispensable; only the sprinkling of the blood is. \"From it\" - from the verse itself, for in any",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l01",
          "kiddushin-042a-l05"
        ]
      },
      {
        id: "rashi-kiddushin-042a-003",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 3,
        he: "מקום אחד מהן שוחטו בשליחותם: דאית ליה שותפות. דהא של",
        en: "case one of them slaughters it as their agent. \"He has partnership\" - for it belongs",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l05"
        ]
      },
      {
        id: "rashi-kiddushin-042a-004",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 4,
        he: "כל הקהל הוא אבל שליח בעלמא לא: ויקחו להם איש וגו'. אחד",
        en: "to the whole assembly; but a mere agent, no. \"And they shall take for themselves, each man\", etc. - one",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l05",
          "kiddushin-042a-l06"
        ]
      },
      {
        id: "rashi-kiddushin-042a-005",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 5,
        he: "לוקח לכל המשפחה: איש זוכה.",
        en: "takes for the whole family. \"A man acquires\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l06",
          "kiddushin-042a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-042a-006",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 6,
        he: "ולעולם משום דאית ליה שותפות",
        en: "and in truth [he takes for them] because he has partnership",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-042a-007",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 7,
        he: "בגוייהו ודקאמרת אם אינו ענין ענין",
        en: "with them; and as for what you said, \"if it is not relevant\", it is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-042a-008",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 8,
        he: "הוא לו דאיצטריך לו למעוטי קטן",
        en: "relevant, for it is needed to exclude a minor,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-042a-009",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 9,
        he: "שאין לו כח ליקח בשביל אחרים",
        en: "who has no power to take on behalf of others",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-042a-010",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 10,
        he: "להיותו זוכה להן במקחו: ואכתי",
        en: "so that he acquires for them by his taking. \"And still",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l11",
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-011",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 11,
        he: "מיבעי ליה. איש לפי אכלו תכוסו",
        en: "it is needed\" - \"each man according to his eating you shall count\" [Exodus 12:4] [is needed to teach]",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-012",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 12,
        he: "דשוחטין את הפסח על היחיד ולא",
        en: "that one slaughters the Paschal offering for an individual, and no [verse]",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-013",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 13,
        he: "אייתר לן שליחות היכא דלא שייך:",
        en: "is left over for us for agency where [the agent] has no share.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-014",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 14,
        he: "אין שוחטין את הפסח על היחיד.",
        en: "\"One does not slaughter the Paschal offering for an individual\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-015",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 15,
        he: "רבי יהודה אמרה ויליף לה מלא",
        en: "Rabbi Yehuda said it, and he derives it from \"You may",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-016",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 16,
        he: "תוכל לזבוח את הפסח באחד ביחיד:",
        en: "not slaughter the Paschal offering in one\" [Deuteronomy 16:5]: for an individual.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l13"
        ]
      },
      {
        id: "rashi-kiddushin-042a-017",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 17,
        he: "והא הוו נמי קטנים. בנוחלי הארץ",
        en: "\"But there were also minors\" - among those who inherited the land;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-042a-018",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 18,
        he: "וכי הזוכים להם בתורת שלוחין באו",
        en: "and did those who acquired for them come as agents?",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-042a-019",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 19,
        he: "והלא אין שליחות לקטן דגבי ושלח",
        en: "But there is no agency for a minor, for regarding \"and he sends\"",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-042a-020",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 20,
        he: "ושלחה איש כתיב (דברים כד) כי",
        en: "and \"and he sends her\" it is written \"a man\" [Deuteronomy 24:1]: \"When a man",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-042a-021",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 21,
        he: "יקח איש ומינה ילפינן (בב\"מ דף עא:)",
        en: "takes a wife\", and from this we learn (Bava Metzia 71b)",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-042a-022",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 22,
        he: "דאין הקטן עושה שליח: אלא. ההוא",
        en: "that a minor does not appoint an agent. \"Rather\" - that [verse]",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l16",
          "kiddushin-042a-l20"
        ]
      },
      {
        id: "rashi-kiddushin-042a-023",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 23,
        he: "לאו לאתויי שליח אתא אלא לזכין",
        en: "does not come to include an agent. Rather, it comes for acting for the benefit",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l20"
        ]
      },
      {
        id: "rashi-kiddushin-042a-024",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 24,
        he: "לאדם שלא בפניו אתא דקטנים כשלא",
        en: "of a person in his absence, for minors are as if",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l20"
        ]
      },
      {
        id: "rashi-kiddushin-042a-025",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 25,
        he: "בפניו דמו וכיון דנחלת הארץ זכות",
        en: "they were absent; and since the inheritance of the land is a benefit",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l20"
        ]
      },
      {
        id: "rashi-kiddushin-042a-026",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 26,
        he: "היא להם היתה חלוקתם חלוקה:",
        en: "for them, their division was a [valid] division.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l20"
        ]
      },
      {
        id: "rashi-kiddushin-042a-027",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 27,
        he: "אלא כדרבא. כלומר לא זכות שלא",
        en: "\"Rather, like Rava\" - that is to say, it is not only benefit in a person's",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-028",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 28,
        he: "בפניו גרידתא איכא למשמע מינה",
        en: "absence that is to be learned from it,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-029",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 29,
        he: "לגדולים אלא לאורויי נמי דלקטנים",
        en: "for adults; it also teaches that for minors",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-030",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 30,
        he: "אפי' חובה הבאה מחמת זכות רשאין",
        en: "the court is permitted to do even a disadvantage that comes because of a benefit,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-031",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 31,
        he: "ב\"ד לעשות להן כי הכא דלזכותם",
        en: "as here, where it was for their benefit,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-032",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 32,
        he: "בנחלה באו ואע\"פ שפעמים שחלוקה",
        en: "in the inheritance, that they came; and even though at times this division",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-033",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 33,
        he: "זו חובתם דאיכא דלא ניחא ליה בחלק",
        en: "is to their disadvantage, for there is one who is not pleased with the portion",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-034",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 34,
        he: "שנפל לו אפ\"ה לא הדרי בהו: לחוב",
        en: "that fell to him, even so they do not retract. \"To their disadvantage,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-035",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 35,
        he: "אמאי. אי פשיטא לן שיבא לחובתם",
        en: "why\" - if it is clear to us that it will come to their disadvantage,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-036",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 36,
        he: "מה לנו להעמיד אפוטרופוס לכך:",
        en: "why should we appoint a steward for this?",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-037",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 37,
        he: "אלא לחוב ע\"מ לזכות. אנו נעמידו",
        en: "\"Rather, to their disadvantage in order to benefit\" - we appoint him",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-038",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 38,
        he: "לדון ולערער בשבילם לזכותם",
        en: "to litigate and contest for them, for their benefit",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-039",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 39,
        he: "ולהנאתם ואם יתחייבו בדין מה",
        en: "and their advantage; and if they are found liable in the judgment, what",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-040",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 40,
        he: "שעשו עשו: נשיא אחד. והכא זכות",
        en: "they did is done. \"One prince\" - and here there was benefit",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-041",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 41,
        he: "וחובה הוה כדאמרן דאיכא דניחא",
        en: "and disadvantage, as we said, for there is one who is pleased",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27"
        ]
      },
      {
        id: "rashi-kiddushin-042a-042",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 42,
        he: "ליה (בהו) בהכי כו' כדאמרן: ובוררין",
        en: "with this, etc., as we said. \"And they select",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l27",
          "kiddushin-042a-l32"
        ]
      },
      {
        id: "rashi-kiddushin-042a-043",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 43,
        he: "לו חלק יפה. לכל אחד יפה לזה ויפה",
        en: "a fine portion for him\" - for each one, fine for this one and fine",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l32"
        ]
      },
      {
        id: "rashi-kiddushin-042a-044",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 44,
        he: "לזה: שום הדיינים. ששמו נכסי",
        en: "for that one. \"The judges' appraisal\" - who appraised the property",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l32",
          "kiddushin-042a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-042a-045",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 45,
        he: "לוה למלוה שלא בפני לוה או שלא",
        en: "of a borrower for a lender, when the borrower was not present, or without",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-042a-046",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 46,
        he: "מדעתו משום דלא הוה ציית דינא:",
        en: "his consent, because he would not obey the law.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-042a-047",
        sourceType: "rashi",
        daf: "42a",
        vilnaLine: 47,
        he: "הא",
        en: "Catchword: 'This one' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042a-l42"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
  // KIDDUSHIN 42b
  "42b": {
    canonicalRef: "Kiddushin 42b",
    daf: "42b",
    summary: "The amud opens with an answer that separates a case where an error was made from a case where it was not, and says that where no error was made, a protest can still be about location. Rav Nachman then rules that brothers who divide are like purchasers, with the rules for an error of less than a sixth, more than a sixth, and exactly a sixth, and Rava limits each rule. The Gemara turns to a mishna about sending a fire through another person and teaches that there is no agent for a matter of transgression. A baraita about misuse of consecrated property seems to disagree. Misuse is learned from teruma, and nothing more general is learned from it, because misuse and misappropriating a deposit are two verses that come as one. This works for Beit Hillel, and the amud ends in the middle of the question according to Beit Shammai.",
    sugyot: [
      {
        id: "kiddushin-042b-s01",
        canonicalRef: "Kiddushin 42b",
        daf: "42b",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-042b-l01",
          endLineId: "kiddushin-042b-l01",
          startVilnaLine: 1,
          endVilnaLine: 2
        },
        display: {
          title: "What is left for the orphans to protest?",
          whats: "The Gemara explains that one ruling speaks of a case where they erred and the other of a case where they did not err. This raises a question: if they did not err, what does it mean that the orphans can protest? The answer is that they can protest about the locations. Rashi gives an example: a brother whose portion fell in the south says that a portion in the north suits him better, because he has a field next to it that came to him from his mother.",
          hint: "If the division was accurate, what could an heir still object to?"
        },
        learning: {
          learnerQuestion: "How can there be a protest against a division in which no error was made?",
          coreTension: "The answer places one ruling in a case with no error. But if nothing was wrong with the division, it is hard to see what the orphans' protest would be about.",
          coreMove: "The Gemara shifts the protest from the amount to the place: the portions can be correct, and an heir can still object to where his portion lies.",
          resolution: "One ruling is about a case with an error and the other about a case without one, and where there was no error the protest is about the locations.",
          takeaway: {
            type: "conceptual",
            text: "A division can be free of error and still leave an heir with something to protest: where his portion lies."
          },
          ahaMoment: "Rashi's example turns on something outside the inheritance from the father: the heir already owns a neighboring field that came from his mother.",
          learningBlocker: "\"Locations\" translates a word that means winds or directions. Rashi explains it through north and south.",
          memoryAnchor: "A portion in the south, a mother's field in the north."
        },
        lines: [
          { id: "kiddushin-042b-l01", kind: "gemara", he: "הָא – דִּטְעוֹ, הָא – דְּלָא טְעוֹ. אִי דְּלָא טְעוֹ, מַאי\nיְכוֹלִים לְמַחוֹת? יְכוֹלִים לְמַחוֹת בְּרוּחוֹת.",
            vilna_line: 1, en: "In <b>this</b> case, where Rav Naḥman ruled that their transaction is void, in accordance with the Rabbis, the court <b>erred</b> by one-sixth. But in <b>that</b> case, where Rav Naḥman ruled that the orphans cannot protest when they grow up, <b>they did not err</b> by one-sixth. The Gemara asks: <b>If</b> Rav Naḥman’s ruling that the orphans cannot protest is referring to a case <b>where they did not err</b> by one-sixth, <b>why</b> did Shmuel say that <b>they can</b> later <b>protest;</b> what is the nature of their protest? The Gemara answers: <b>They can protest with regard to</b> the <b>locations.</b> One of the orphans can contend that he prefers property in a different location than he was given.", en_lit: "this erred that they did not err If where they did not err why they can protest; They can protest with regard to locations.",
            sefaria_ref: "Kiddushin.42b.1", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "answer",
            label: "Two different cases",
            speaker: "Gemara (continued from 42a)",
            text: "One ruling is about a case where they erred, and the other about a case where they did not err.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l01",
                vilnaLine: 1,
                note: "Erred, or did not err"
              }
            ]
          },
          {
            id: "step-02",
            type: "question",
            label: "Then what is the protest?",
            speaker: "Gemara",
            text: "If they did not err, what does \"they can protest\" mean?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l01",
                vilnaLine: 1,
                note: "What can they protest?"
              }
            ]
          },
          {
            id: "step-03",
            type: "answer",
            label: "They can protest about the locations",
            speaker: "Gemara",
            text: "They can protest about the locations. Rashi explains that one whose portion fell in the south says that a portion in the north suits him, because he has a field next to it.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l01",
                vilnaLine: 2,
                note: "Protest about locations"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-042a-s03"
        ],
        prerequisiteKnowledge: [
          "Background from the previous amud (42a): Shmuel says that orphans who grow up can protest the division made by the court, and Rav Nachman says that they cannot, because of the power of the court. The Gemara set this against Rav Nachman's ruling like the Sages, that a sale is void when the judges' appraisal was off by a sixth."
        ],
        misconceptions: [
          {
            misconception: "Where no error was made in the division, there is nothing left to protest.",
            correction: "The Gemara explains that, according to the ruling that they can protest, the protest is about the locations."
          }
        ],
        relatedSugyot: [
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s03",
            reason: "It raises the difficulty that is answered here."
          }
        ],
        visualizableElements: [
          {
            type: "place",
            item: "Two fields, one in the south that fell to an heir and one in the north beside the field that came to him from his mother"
          }
        ],
        quizSeeds: [
          {
            question: "According to the Gemara, what can orphans protest when no error was made in the division?",
            answer: "The locations of the portions.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l01",
                vilnaLine: 2,
                note: "Protest about locations"
              }
            ]
          },
          {
            question: "In Rashi's example, why does the heir prefer a portion in the north?",
            answer: "Because he has a field next to it that came to him from his mother.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l01",
                vilnaLine: 2,
                note: "Protest about locations"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "intro",
        alternateAngles: [],
        topicTags: [
          "orphans",
          "division-of-inheritance",
          "protest",
          "location"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-042b-s02",
        canonicalRef: "Kiddushin 42b",
        daf: "42b",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-042b-l02",
          endLineId: "kiddushin-042b-l14",
          startVilnaLine: 2,
          endVilnaLine: 20
        },
        display: {
          title: "Brothers who divide are like purchasers, and Rava's limits",
          whats: "Rav Nachman rules that brothers who divide property are like purchasers. With an error of less than a sixth, the purchase stands; with more than a sixth, it is void; with exactly a sixth, it stands and the overcharge is returned. Rava then limits each rule. The first applies only when the brother did not appoint an agent. The second applies only when they did not say \"let us divide by the court's appraisal\". The third applies only to movable property, since there is no overcharge for land. For land, too, this is so only when they divided by value; if they divided by measure, the rule is like Rabba's, that anything set by measure, weight or number goes back even when the error is smaller than an overcharge.",
          hint: "When does a small mistake in dividing an inheritance still undo or change the division?"
        },
        learning: {
          learnerQuestion: "Does the ordinary law of price errors apply when brothers divide an inheritance?",
          coreTension: "The rules for purchasers let small errors stand. But some divisions are made through an agent, some by a court's appraisal, some are of land, and some are by measure, and the ordinary rule does not fit all of them.",
          coreMove: "Rava goes through Rav Nachman's three rules in order and says of each one, \"we said this only when...\".",
          resolution: "Brothers are like purchasers, within Rava's limits: an agent who erred can be told \"I sent you to help and not to harm\", a division agreed on by the court's appraisal stands, and an error in measuring land goes back even when it is small.",
          takeaway: {
            type: "legal_principle",
            text: "Brothers who divide are like purchasers, but the rule for an error depends on how they divided: through an agent, by a court's appraisal, by value, or by measure."
          },
          ahaMoment: "The size of the error is not the whole story. An error of less than a sixth, which stands in an ordinary purchase, does not bind a brother who acted through an agent, and it goes back when the mistake was in the measuring.",
          learningBlocker: "\"There is no overcharge for land\" does not mean that every mistake about land stands. Rava says it applies when the division was by value, and not when it was by measure.",
          memoryAnchor: "\"I sent you to help me, not to harm me.\""
        },
        lines: [
          { id: "kiddushin-042b-l02", kind: "gemara", he: "אָמַר\nרַב נַחְמָן: הָאַחִין שֶׁחָלְקוּ הֲרֵי הֵן כְּלָקוֹחוֹת.\nפָּחוֹת מִשְּׁתוּת – נִקְנֶה מִקָּח. יָתֵר עַל שְׁתוּת –\nבָּטֵל מִקָּח. שְׁתוּת – קָנָה, וּמַחְזִיר אוֹנָאָה.",
            vilna_line: 2, en: "§ <b>Rav Naḥman says:</b> With regard to <b>brothers who divided</b> property received as an inheritance, <b>they are</b> considered <b>like</b> they are <b>purchasers</b> from each other, and the <i>halakhot</i> of fraud are like those for regular transactions: If there was an error of <b>less than one-sixth</b> in the distribution, the <b>transaction is acquired,</b> i.e., valid. If it was <b>more than one-sixth,</b> the <b>transaction is void.</b> If the error was precisely <b>one-sixth,</b> it is <b>acquired, and</b> the one who received more than his fair share <b>must return</b> the amount of the <b>fraud.</b>", en_lit: "Rav Naḥman says: brothers who divided they are like purchasers less than one-sixth transaction is acquired, more than one-sixth, transaction is void. one-sixth, acquired, and must return fraud.",
            sefaria_ref: "Kiddushin.42b.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l05", kind: "gemara", he: "אָמַר\nרָבָא: הָא דַּאֲמַרַן ״פָּחוֹת מִשְּׁתוּת – נִקְנֶה מִקָּח״ –\nלָא אֲמַרַן אֶלָּא דְּלָא שַׁוְּיֵהּ שָׁלִיחַ, אֲבָל שַׁוְּיֵהּ\nשָׁלִיחַ, אָמַר: לְתַקּוֹנֵי שַׁדַּרְתָּיךָ וְלָא לְעַוּוֹתֵי.",
            vilna_line: 5, en: "<b>Rava says: That which we said,</b> that with regard to <b>less than one-sixth</b> the <b>transaction</b> is valid and the item <b>is acquired, we said only</b> in a case <b>where</b> the brother receiving a smaller share <b>did not appoint an agent</b> to deal with the distribution on his behalf. <b>But if</b> the brother receiving a smaller share <b>appointed an agent,</b> this <i>halakha</i> does not apply, as the one who appointed the agent can <b>say: I sent you to</b> act for <b>my benefit and not to my detriment.</b> The agent’s right to act in this capacity did not extend to a case where it was to the detriment of the one who appointed him.", en_lit: "Rava says: That which we said, less than one-sixth transaction is acquired, we said only where did not appoint an agent But if appointed an agent, say: I sent you to my benefit and not to my detriment.",
            sefaria_ref: "Kiddushin.42b.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l09", kind: "gemara", he: "וְהָא דַּאֲמַרַן ״יָתֵר מִשְּׁתוּת – בָּטֵל מִקָּח״ – לָא\nאֲמַרַן אֶלָּא דְּלָא אָמַר (נִיפְלִיגַן) [נִפְלוֹג] בְּשׁוּמָא דְּבֵי\nדִינָא, אֲבָל אָמַר נִפְלוֹג בְּשׁוּמָא דְּבֵי דִינָא –\nמִכְרָן קַיָּים, דִּתְנַן: שׁוּם הַדַּיָּינִים שֶׁפִּיחֲתוּ\nשְׁתוּת אוֹ הוֹתִירוּ שְׁתוּת – מִכְרָן בָּטֵל. רַבָּן שִׁמְעוֹן בֶּן גַּמְלִיאֵל\nאוֹמֵר: מִכְרָן קַיָּים.",
            vilna_line: 9, en: "Rava continues: <b>And that which we said,</b> that if the brothers erred by <b>more than one-sixth</b> the <b>transaction is void, we said only when</b> the brother receiving a smaller share <b>did not say: Let us divide</b> the estate <b>by an appraisal of the court. But</b> if <b>he said: Let us divide</b> it <b>by an appraisal of the court, the transaction is valid, as we learned</b> in a mishna (<i>Ketubot</i> 99b): This is the <i>halakha</i> with regard to <b>the appraisal</b> of an article’s value in order to sell it, as done by <b>the judges:</b> In a case <b>where they decreased</b> the price by <b>one-sixth</b> of its market value <b>or added one-sixth</b> to its market value, <b>their sale is void. Rabban Shimon ben Gamliel says: Their sale is valid.</b>", en_lit: "And that which we said, more than one-sixth transaction is void, we said only when did not say: Let us divide by an appraisal of the court. But he said: Let us divide by an appraisal of the court, the transaction is valid, as we learned the appraisal the judges: where they decreased one-sixth or added one-sixth their sale is void. Rabban Shimon ben Gamliel says: Their sale is valid.",
            sefaria_ref: "Kiddushin.42b.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l14", kind: "gemara", he: "וְהָא דַּאֲמַרַן ״שְׁתוּת – קָנָה,\nוּמַחְזִיר אוֹנָאָה״ – לָא אֲמַרַן אֶלָּא בְּמִטַּלְטְלֵי, אֲבָל\nבִּמְקַרְקְעֵי – אֵין אוֹנָאָה לְקַרְקָעוֹת. וּבִמְקַרְקְעֵי\nלָא אֲמַרַן, אֶלָּא דִּפְלוּג בְּעִילּוּיָא, אֲבָל פְּלוּג\nבְּמִשְׁחֲתָא – לָא, כִּדְרַבָּה. דְּאָמַר רַבָּה: כׇּל\nדָּבָר שֶׁבְּמִדָּה וְשֶׁבְּמִשְׁקָל וְשֶׁבְּמִנְיָן, אֲפִילּוּ\nפָּחוֹת מִכְּדֵי אוֹנָאָה – נָמֵי חוֹזֵר.",
            vilna_line: 14, en: "Rava continues: <b>And that which we said,</b> that if the brothers erred by <b>one-sixth</b> the one receiving a larger share <b>acquired</b> it <b>and he must return</b> the amount of the <b>fraud, we said only with regard to movable property. But with regard to land,</b> the <i>halakha</i> is that <b>there is no fraud with regard to land. And with regard to land, we said</b> that the <i>halakha</i> of fraud does not apply <b>only when they divided</b> it <b>according to the value</b> of the land. <b>But</b> if <b>they divided</b> it <b>by measure</b> and erred in the measurement, we do <b>not</b> say that there is no fraud. This is in accordance <b>with</b> the statement <b>of Rabba, as Rabba said: Any matter that is according to measure, or according to weight, or according to number,</b> if it turned out to be in error, <b>even</b> if the error was <b>less than the amount</b> that constitutes <b>fraud,</b> it <b>is also returned.</b>", en_lit: "And that which we said, one-sixth acquired and he must return fraud, we said only with regard to movable property. But with regard to land, there is no fraud with regard to land. And with regard to land, we said only when they divided according to the value But they divided by measure not with of Rabba, as Rabba said: Any matter that is according to measure, or according to weight, or according to number, even less than the amount fraud, is also returned.",
            sefaria_ref: "Kiddushin.42b.5", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "ruling",
            label: "Three sizes of error",
            speaker: "Rav Nachman",
            text: "Brothers who divided are like purchasers: less than a sixth, the purchase stands; more than a sixth, the purchase is void; a sixth, he acquires and returns the overcharge.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l02",
                vilnaLine: 3,
                note: "Like purchasers"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l02",
                vilnaLine: 4,
                note: "Less than, more than, exactly a sixth"
              }
            ]
          },
          {
            id: "step-02",
            type: "qualification",
            label: "Less than a sixth: only without an agent",
            speaker: "Rava",
            text: "We said that the purchase stands only when he did not appoint an agent. If he appointed an agent, he can say: \"I sent you to help and not to harm\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l05",
                vilnaLine: 7,
                note: "No agent was appointed"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l05",
                vilnaLine: 8,
                note: "To help and not to harm"
              }
            ]
          },
          {
            id: "step-03",
            type: "qualification",
            label: "More than a sixth: only without a court's appraisal",
            speaker: "Rava",
            text: "We said that the purchase is void only when he did not say \"let us divide by the court's appraisal\". If he said this, the sale stands.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l09",
                vilnaLine: 10,
                note: "The court's appraisal"
              }
            ]
          },
          {
            id: "step-04",
            type: "proof",
            label: "The mishna on the judges' appraisal",
            speaker: "Mishnah, cited by the Gemara",
            text: "If the judges went a sixth too low or a sixth too high, their sale is void; Rabban Shimon ben Gamliel says that their sale stands. Rashi explains that Rava follows Rabban Shimon ben Gamliel.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l09",
                vilnaLine: 12,
                note: "The judges' appraisal"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l09",
                vilnaLine: 13,
                note: "Rabban Shimon ben Gamliel"
              }
            ]
          },
          {
            id: "step-05",
            type: "qualification",
            label: "Exactly a sixth: only movable property",
            speaker: "Rava",
            text: "We said that he returns the overcharge only for movable property, but there is no overcharge for land.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l14",
                vilnaLine: 15,
                note: "Movable property"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l14",
                vilnaLine: 16,
                note: "No overcharge for land"
              }
            ]
          },
          {
            id: "step-06",
            type: "distinction",
            label: "Land divided by value or by measure",
            speaker: "Rava",
            text: "For land, too, we said this only when they divided by value, but not when they divided by measure.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l14",
                vilnaLine: 17,
                note: "By value, not by measure"
              }
            ]
          },
          {
            id: "step-07",
            type: "support",
            label: "Measure, weight and number",
            speaker: "Rabba",
            text: "Anything set by measure, by weight or by number goes back even when the error is less than an overcharge. Rashi explains that no one can set a price exactly, but an error in measuring is a mistake.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l14",
                vilnaLine: 18,
                note: "Rabba's rule"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Because there is no overcharge for land, an error in dividing land always stands.",
            correction: "Rava says this only where the land was divided by value. Where it was divided by measure, it goes back even for a small error, as Rabba said."
          }
        ],
        relatedSugyot: [
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s03",
            reason: "It cites the same mishna about the judges' appraisal."
          }
        ],
        visualizableElements: [
          {
            type: "comparison",
            item: "Three outcomes side by side for an error of less than a sixth, more than a sixth, and exactly a sixth"
          },
          {
            type: "contrast",
            item: "Land divided by value beside land divided with a measuring rope"
          }
        ],
        quizSeeds: [
          {
            question: "What does Rav Nachman rule when the error in the brothers' division is exactly a sixth?",
            answer: "He acquires, and the overcharge is returned.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l02",
                vilnaLine: 5,
                note: "Less than, more than, exactly a sixth"
              }
            ]
          },
          {
            question: "Why does an error of less than a sixth not bind a brother who appointed an agent?",
            answer: "He can say, \"I sent you to help and not to harm\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l05",
                vilnaLine: 8,
                note: "To help and not to harm"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "division-of-inheritance",
          "purchasers",
          "overcharge",
          "one-sixth",
          "agency",
          "judges-appraisal",
          "land",
          "rava",
          "rabba"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-042b-s03",
        canonicalRef: "Kiddushin 42b",
        daf: "42b",
        sugyaNumber: 3,
        lineRange: {
          startLineId: "kiddushin-042b-l20",
          endLineId: "kiddushin-042b-l46",
          startVilnaLine: 20,
          endVilnaLine: 46
        },
        display: {
          title: "There is no agent for a matter of transgression",
          whats: "A mishna teaches that one who sends a fire through a deaf-mute, a person lacking competence, or a minor is exempt in human law and liable in the law of Heaven, but if he sends it through a competent person, the competent person is liable. The Gemara asks why a person's agent is not like himself here, and answers that there is no agent for a matter of transgression: when the words of the master and the words of the student conflict, whose words does one obey? Yet a baraita says that when an agent carried out his agency, the householder has committed misuse of consecrated property. Misuse is different, because it is learned from teruma. The Gemara asks why this is not applied everywhere, and answers that misuse and misappropriating a deposit are two verses that come as one, which do not teach. This works for Beit Hillel, but for Beit Shammai the question is raised again as the amud ends.",
          hint: "If a person's agent is like himself, why is the competent person who was sent with the fire the one who is liable?"
        },
        learning: {
          learnerQuestion: "When someone sends another person to do something forbidden, who is responsible?",
          coreTension: "The rule that a person's agent is like himself would make the sender liable. The mishna about the fire makes the messenger liable, and the baraita about misuse makes the sender liable.",
          coreMove: "The Gemara gives a reason why agency fails for transgression, treats misuse as an exception learned from teruma, and keeps the exception from spreading because a second verse, about a deposit, teaches the same thing.",
          resolution: "On Beit Hillel's reading, there is no agent for a matter of transgression apart from the cases the verses teach. On Beit Shammai's reading, the verse about a deposit teaches something else, and the question is left open at the foot of the amud.",
          takeaway: {
            type: "legal_principle",
            text: "There is no agent for a matter of transgression: when the words of the master and the words of the student conflict, whose words does one obey?"
          },
          ahaMoment: "Having two verses makes the lesson narrower and not wider. Because the Torah teaches agency for a transgression in two places, the Gemara says that it does not extend to others.",
          learningBlocker: "The words \"a person's agent is like himself\" are not rejected here. The Gemara limits them: they do not apply to a matter of transgression, except where a verse says so.",
          memoryAnchor: "The words of the master and the words of the student: whose words does one obey?"
        },
        lines: [
          { id: "kiddushin-042b-l20", kind: "gemara", he: "וְהָא דִּתְנַן:\nהַשּׁוֹלֵחַ אֶת הַבְּעֵירָה בְּיַד חֵרֵשׁ שׁוֹטֶה וְקָטָן –\nפָּטוּר מִדִּינֵי אָדָם, וְחַיָּיב בְּדִינֵי שָׁמַיִם. שִׁילַּח\nבְּיַד פִּיקֵּחַ – פִּיקֵּחַ חַיָּיב.",
            vilna_line: 20, en: "§ The Gemara returns to discuss various aspects of agency. <b>And</b> there is a difficulty from <b>that which we learned</b> in a mishna (<i>Bava Kamma</i> 59b): In the case of <b>one who sends</b> an item that causes <b>a fire in the hands of a deaf-mute, an imbecile, or a minor,</b> the one who sent it <b>is exempt according to human laws but liable according to the laws of Heaven.</b> If <b>he sent</b> it <b>in the hands of</b> a halakhically <b>competent person,</b> only <b>the</b> halakhically <b>competent person is liable.</b>", en_lit: "And that which we learned one who sends a fire in the hands of a deaf-mute, an imbecile, or a minor, is exempt according to human laws but liable according to the laws of Heaven. he sent in the hands of competent person, the competent person is liable.",
            sefaria_ref: "Kiddushin.42b.6", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l23", kind: "gemara", he: "וְאַמַּאי? נֵימָא: שְׁלוּחוֹ שֶׁל\nאָדָם כְּמוֹתוֹ! שָׁאנֵי הָתָם דְּאֵין שָׁלִיחַ לִדְבַר\nעֲבֵירָה. דְּאָמְרִינַן: דִּבְרֵי הָרַב וְדִבְרֵי תַּלְמִיד –\nדִּבְרֵי מִי שׁוֹמְעִים?",
            vilna_line: 23, en: "<b>But why</b> is the halakhically competent person liable? <b>Let us say</b> that the legal status of <b>a person’s agent is like</b> that of <b>himself.</b> The Gemara answers: <b>There</b> it <b>is different, as there is no agency for transgression, as we say:</b> When there is a conflict between <b>the words of the Master,</b> i.e., God, <b>and the words of</b> the <b>student,</b> i.e., a human being, <b>whose words</b> should be <b>listened to?</b> Consequently, the agent is considered to have acted of his own accord, and the one who sent him bears no responsibility.", en_lit: "But why Let us say a person’s agent is like himself. There is different, as there is no agency for transgression, as we say: the words of the Master, and the words of student, whose words listened to?",
            sefaria_ref: "Kiddushin.42b.7", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l26", kind: "gemara", he: "וְהָדְתַנְיָא: שָׁלִיחַ שֶׁלֹּא\nעָשָׂה שְׁלִיחוּתוֹ – שָׁלִיחַ מָעַל, עָשָׂה שְׁלִיחוּתוֹ –\nבַּעַל הַבַּיִת מָעַל. כִּי עָשָׂה שְׁלִיחוּתוֹ דְּבַעַל\nהַבַּיִת – בַּעַל הַבַּיִת מִיהָא מָעַל. אַמַּאי? נֵימָא: אֵין\nשָׁלִיחַ לִדְבַר עֲבֵירָה!",
            vilna_line: 26, en: "The Gemara comments: <b>And</b> there is a difficulty from <b>that which is taught</b> in a <i>baraita</i> with regard to the <i>halakhot</i> of misuse of consecrated property: In the case of <b>an agent who did not perform his agency</b> but deviated from the instructions of the one who appointed him and made use of consecrated property, the <b>agent has misused</b> consecrated property and is liable to bring the guilt-offering for that sin. In the case of an agent who <b>performed his agency, the owner has misused</b> consecrated property and is liable to bring the offering. The Gemara asks: The <i>baraita</i> states that <b>when</b> the agent <b>performed the agency of the owner, the owner</b> has <b>in any event misused</b> consecrated property. <b>Why? Let us say</b> that <b>there is no agency for transgression.</b>", en_lit: "And that which is taught an agent who did not perform his agency agent has misused performed his agency, the owner has misused when performed the agency of the owner, the owner in any event misused Why? Let us say there is no agency for transgression.",
            sefaria_ref: "Kiddushin.42b.8", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l30", kind: "gemara", he: "שָׁאנֵי מְעִילָה, דְּיָלְפָא\n״חֵטְא״ ״חֵטְא״ מִתְּרוּמָה: מָה תְּרוּמָה מְשַׁוֵּי שָׁלִיחַ –\nאַף מְעִילָה מְשַׁוֵּי שָׁלִיחַ.",
            vilna_line: 30, en: "The Gemara answers: The case of <b>misuse</b> of consecrated property <b>is different, as</b> it <b>is derived</b> by means of a verbal analogy of <b>“sin”</b> in this case and <b>“sin” from <i>teruma</i>,</b> as the verse states: “And sin through error” (Leviticus 5:15), with regard to misuse of consecrated property, and it states: “Lest they bear sin for it” (Leviticus 22:9) with regard to <i>teruma</i>: <b>Just as</b> with <b><i>teruma</i></b> one can <b>appoint an agent, so too</b> with <b>misuse</b> of consecrated property one can <b>appoint an agent,</b> although the latter is a transgression.", en_lit: "misuse is different, as is derived “sin” “sin” from teruma, Just as teruma appoint an agent, so too misuse appoint an agent,",
            sefaria_ref: "Kiddushin.42b.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l32", kind: "gemara", he: "וְנֵילַף מִינַּהּ! מִשּׁוּם\nדְּהָוֵי מְעִילָה וּשְׁלִיחוּת יָד שְׁנֵי כְּתוּבִים הַבָּאִים\nכְּאֶחָד, וְכֹל שְׁנֵי כְתוּבִים הַבָּאִים כְּאֶחָד אֵין\nמְלַמְּדִין. מְעִילָה – הָא דַּאֲמַרַן. שְׁלִיחוּת יָד מַאי\nהִיא?",
            vilna_line: 32, en: "The Gemara suggests: <b>And let us derive</b> a principle <b>from</b> misuse of consecrated property, that one can appoint an agent even to perform a transgression. The Gemara explains: This is not done <b>because misuse</b> of consecrated property <b>and misappropriation</b> of a deposit, i.e., a bailee using an item that was deposited with him, <b>are two verses that come as one,</b> i.e., they teach the same matter, that an agent can be appointed to perform a transgression. <b>And any two verses that come as one do not teach</b> their common aspect to apply to other cases. The Gemara clarifies this statement: The verse pertaining to <b>misuse</b> of consecrated property <b>is that which we said,</b> but <b>what is</b> the verse pertaining to <b>misappropriation?</b>", en_lit: "And let us derive from because misuse and misappropriation are two verses that come as one, And any two verses that come as one do not teach misuse is that which we said, what is misappropriation?",
            sefaria_ref: "Kiddushin.42b.10", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l36", kind: "gemara", he: "דְּתַנְיָא: ״עַל כׇּל דְּבַר פֶּשַׁע״, בֵּית שַׁמַּאי אוֹמְרִים: לְחַיֵּיב\nעַל הַמַּחְשָׁבָה כְּמַעֲשֶׂה. וּבֵית הִלֵּל אוֹמְרִים: אֵינוֹ חַיָּיב עַד\nשֶׁיִּשְׁלַח בּוֹ יָד, שֶׁנֶּאֱמַר: ״אִם לֹא שָׁלַח יָדוֹ וְגוֹ׳״.",
            vilna_line: 36, en: "This is <b>as it is taught</b> in a <i>baraita</i>: The Torah uses the inclusive term “every” with regard to one suspected of misappropriating a deposit: <b>“For every matter of trespass”</b> (Exodus 22:8). <b>Beit Shammai say:</b> This inclusive term “every” serves <b>to render</b> one <b>liable for</b> speech and <b>thought,</b> i.e., intent to misappropriate, <b>like action. And Beit Hillel say: One is liable only if he</b> actually <b>misappropriates it, as</b> it <b>is stated: “Whether he has not put his hand</b> unto his neighbor’s goods” (Exodus 22:7).", en_lit: "as it is taught “For every matter of trespass” Beit Shammai say: to render liable for thought, like action. And Beit Hillel say: One is liable only if he misappropriates it, as is stated: “Whether he has not put his hand",
            sefaria_ref: "Kiddushin.42b.11", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l39", kind: "gemara", he: "אָמְרוּ בֵּית שַׁמַּאי לְבֵית הִלֵּל: וַהֲלֹא נֶאֱמַר ״עַל כׇּל דְּבַר פֶּשַׁע״!\nאָמְרוּ לָהֶם בֵּית הִלֵּל לְבֵית שַׁמַּאי: וַהֲלֹא נֶאֱמַר ״אִם לֹא\nשָׁלַח יָדוֹ בִּמְלֶאכֶת רֵעֵהוּ״! אָמְרוּ בֵּית שַׁמַּאי לְבֵית הִלֵּל:\nאִם כֵּן, ״עַל כׇּל דְּבַר פֶּשַׁע״ לְמָה לִי? שֶׁיָּכוֹל אֵין לִי\nאֶלָּא הוּא, אָמַר לְעַבְדּוֹ וְלִשְׁלוּחוֹ מִנַּיִן – תַּלְמוּד לוֹמַר:\n״עַל כׇּל דְּבַר פֶּשַׁע״.",
            vilna_line: 39, en: "<b>Beit Shammai said to Beit Hillel: But isn’t it stated: “For every matter of trespass,”</b> which indicates that one is liable without actually misappropriating the deposit? <b>Beit Hillel said to Beit Shammai: But isn’t it stated: “Whether he has not put his hand unto his neighbor’s goods”? Beit Shammai said to Beit Hillel: If so,</b> if one is liable only for actual misappropriation, <b>why do I</b> need: <b>“For every matter of trespass”?</b> Beit Hillel replied: It is necessary, <b>as</b> one <b>might</b> have thought that <b>I have</b> derived liability <b>only</b> if <b>he</b> himself misappropriated it; <b>from where</b> do I derive that he is liable also if he <b>told his slave or his agent</b> to do so? <b>The verse states: “For every matter of trespass,”</b> to teach that the bailee is liable if one acting on his behalf misappropriates the deposit.", en_lit: "Beit Shammai said to Beit Hillel: But isn’t it stated: “For every matter of trespass,” Beit Hillel said to Beit Shammai: But isn’t it stated: “Whether he has not put his hand unto his neighbor’s goods”? Beit Shammai said to Beit Hillel: If so, why do I “For every matter of trespass”? as might I have only he from where told his slave or his agent The verse states: “For every matter of trespass,”",
            sefaria_ref: "Kiddushin.42b.12", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l44", kind: "gemara", he: "הָנִיחָא לְבֵית הִלֵּל. אֶלָּא לְבֵית שַׁמַּאי,\nדְּמוֹקְמִי לֵיהּ לְהַאי קְרָא בְּמַחְשָׁבָה כְּמַעֲשֶׂה,",
            vilna_line: 44, en: "The Gemara explains further: <b>This</b> answer, that misuse of consecrated property and misappropriation are two verses that come to teach the same matter, <b>works out well</b> according <b>to</b> the opinion of <b>Beit Hillel. But</b> according <b>to</b> the opinion of <b>Beit Shammai, who establish this verse</b> as rendering one liable <b>for thought like action</b> and do not learn from here that the bailee is liable if one acting on his behalf misappropriates the deposit,", en_lit: "This works out well to Beit Hillel. But to Beit Shammai, who establish this verse for thought like action",
            sefaria_ref: "Kiddushin.42b.13", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-042b-l46", kind: "gemara", he: "נילף",
            vilna_line: 46, en: "",
            sefaria_ref: "Kiddushin.42b.14", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "case",
            label: "Sending a fire",
            speaker: "Mishnah, cited by the Gemara",
            text: "One who sends a fire through a deaf-mute, a person lacking competence, or a minor is exempt in human law and liable in the law of Heaven. If he sent it through a competent person, the competent person is liable.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l20",
                vilnaLine: 20,
                note: "Sending a fire"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l20",
                vilnaLine: 22,
                note: "Through a competent person"
              }
            ]
          },
          {
            id: "step-02",
            type: "challenge",
            label: "His agent should be like himself",
            speaker: "Gemara",
            text: "Why? Let us say that a person's agent is like himself. Rashi explains that then the sender would be liable and not the agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l23",
                vilnaLine: 23,
                note: "Let us say that his agent is like himself"
              }
            ]
          },
          {
            id: "step-03",
            type: "answer",
            label: "No agent for transgression",
            speaker: "Gemara",
            text: "It is different there, because there is no agent for a matter of transgression, as we say: the words of the master and the words of the student, whose words does one obey?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l23",
                vilnaLine: 24,
                note: "No agent for transgression"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l23",
                vilnaLine: 25,
                note: "The master and the student"
              }
            ]
          },
          {
            id: "step-04",
            type: "challenge",
            label: "The householder committed misuse",
            speaker: "Gemara, citing a baraita",
            text: "An agent who did not carry out his agency: the agent committed misuse. If he carried out his agency, the householder committed misuse. Why? Let us say that there is no agent for a matter of transgression.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l26",
                vilnaLine: 27,
                note: "The agent committed misuse"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l26",
                vilnaLine: 28,
                note: "The householder committed misuse"
              }
            ]
          },
          {
            id: "step-05",
            type: "answer",
            label: "Misuse is learned from teruma",
            speaker: "Gemara",
            text: "Misuse is different, because it is learned from teruma through the word \"sin\" that appears in both: just as with teruma one appoints an agent, so with misuse one appoints an agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l30",
                vilnaLine: 31,
                note: "\"Sin\" and \"sin\", from teruma"
              }
            ]
          },
          {
            id: "step-06",
            type: "question",
            label: "Then learn from misuse",
            speaker: "Gemara",
            text: "Let us derive other cases from it. Rashi explains: every matter of transgression, that there is an agent for it.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l32",
                vilnaLine: 32,
                note: "Let us derive from it"
              }
            ]
          },
          {
            id: "step-07",
            type: "answer",
            label: "Two verses that come as one",
            speaker: "Gemara",
            text: "Misuse and misappropriating a deposit are two verses that come as one, and two verses that come as one do not teach.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l32",
                vilnaLine: 33,
                note: "Misuse and misappropriation"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l32",
                vilnaLine: 34,
                note: "They do not teach"
              }
            ]
          },
          {
            id: "step-08",
            type: "proof",
            label: "The verse about a deposit",
            speaker: "Baraita: Beit Shammai and Beit Hillel",
            text: "\"For every matter of trespass\": Beit Shammai say that this makes him liable for the thought as for the deed. Beit Hillel say that he is not liable until he puts forth his hand to it, as it says \"if he did not put forth his hand\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l36",
                vilnaLine: 36,
                note: "\"For every matter of trespass\""
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l36",
                vilnaLine: 37,
                note: "Beit Hillel: until he puts forth his hand"
              }
            ]
          },
          {
            id: "step-09",
            type: "explanation",
            label: "Beit Hillel's use of the verse",
            speaker: "Baraita: Beit Shammai and Beit Hillel",
            text: "Beit Shammai ask why, if so, \"for every matter of trespass\" is needed. The baraita explains: I might have thought that he is liable only when he acts himself. If he told his slave or his agent, from where do we know? The verse says \"for every matter of trespass\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l39",
                vilnaLine: 41,
                note: "Why is the verse needed?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l39",
                vilnaLine: 43,
                note: "His slave or his agent"
              }
            ]
          },
          {
            id: "step-10",
            type: "objection",
            label: "And for Beit Shammai?",
            speaker: "Gemara",
            text: "This works for Beit Hillel. But according to Beit Shammai, who explain this verse as making the thought like the deed, the question remains. The amud ends in the middle of this question.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l44",
                vilnaLine: 44,
                note: "This works for Beit Hillel"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l44",
                vilnaLine: 45,
                note: "But for Beit Shammai"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "One who sends a fire through a deaf-mute, a person lacking competence, or a minor bears no liability at all.",
            correction: "The mishna exempts him in human law but says that he is liable in the law of Heaven."
          }
        ],
        relatedSugyot: [
          {
            daf: "43a",
            sugyaId: "kiddushin-043a-s01",
            reason: "It continues the question according to Beit Shammai."
          },
          {
            daf: "43a",
            sugyaId: "kiddushin-043a-s02",
            reason: "It discusses a sender's liability when he tells his agent to kill."
          },
          {
            daf: "42a",
            sugyaId: "kiddushin-042a-s02",
            reason: "It cites the teaching that a person's agent is like himself."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "A sender handing fire to a competent person, who is liable, beside a sender handing it to a minor, where the sender is liable only in the law of Heaven"
          },
          {
            type: "text",
            item: "The word \"sin\" written about misuse of consecrated property and about teruma"
          }
        ],
        quizSeeds: [
          {
            question: "What reason does the Gemara give for saying that there is no agent for a matter of transgression?",
            answer: "When the words of the master and the words of the student conflict, whose words does one obey?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l23",
                vilnaLine: 25,
                note: "The master and the student"
              }
            ]
          },
          {
            question: "Why does the Gemara not learn from misuse that every transgression can have an agent?",
            answer: "Because misuse and misappropriating a deposit are two verses that come as one, and such verses do not teach.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-042b-l32",
                vilnaLine: 34,
                note: "They do not teach"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agency-for-transgression",
          "agency",
          "misuse-of-consecrated-property",
          "teruma",
          "misappropriating-a-deposit",
          "two-verses-as-one",
          "beit-hillel",
          "beit-shammai"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "לקוחות",
        translit: "lekochot",
        en: "Purchasers. Brothers who divide an inheritance are treated like people who bought from one another."
      },
      {
        he: "אונאה",
        translit: "ona'ah",
        en: "Overcharge: an error in price, which is returned when it is exactly a sixth."
      },
      {
        he: "אין שליח לדבר עבירה",
        translit: "ein shaliach lidvar aveirah",
        en: "There is no agent for a matter of transgression."
      },
      {
        he: "מעילה",
        translit: "me'ilah",
        en: "Misuse of consecrated property."
      },
      {
        he: "שליחות יד",
        translit: "shelichut yad",
        en: "Literally \"putting forth a hand\": misappropriating a deposit."
      },
      {
        he: "שני כתובים הבאים כאחד",
        translit: "shnei ketuvim haba'im ke'echad",
        en: "Two verses that come as one. The Gemara here says that such verses do not teach about other cases."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-042b-001",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 1,
        he: "הא דטעו. הא דפיחת שתות או הותיר: ברוחות. מי שנפל לו",
        en: "\"This one is where they erred\" - that one, where they went a sixth too low or a sixth too high. \"About the locations\" - one to whom there fell",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l01"
        ]
      },
      {
        id: "rashi-kiddushin-042b-002",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 2,
        he: "חלק בדרום אומר נוח לי חלק בצפון שהיתה לו שם שדה סמוכה לה",
        en: "a portion in the south says: a portion in the north suits me, for he had there a field next to it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l01"
        ]
      },
      {
        id: "rashi-kiddushin-042b-003",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 3,
        he: "שנפלה לו מאמו: הרי הן כלקוחות כו'. כך דינן של לקוחות קצוב",
        en: "that had fallen to him from his mother. \"They are like purchasers\", etc. - this is the law of purchasers, set out",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l01",
          "kiddushin-042b-l02"
        ]
      },
      {
        id: "rashi-kiddushin-042b-004",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 4,
        he: "בפרק הזהב (ב\"מ דף מט:): ה\"ג והא דאמרן יתר על שתות בטל",
        en: "in the chapter HaZahav (Bava Metzia 49b). This is the reading: \"And that which we said, more than a sixth, void",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l02",
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-005",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 5,
        he: "מקח לא אמרן אלא דלא אמר נפלוג",
        en: "is the purchase, we said it only where he did not say, let us divide",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-006",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 6,
        he: "בשומא דבי דינא. הא דאמר יתר על",
        en: "by the court's appraisal\" - that which was said, that with more than",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-007",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 7,
        he: "שתות בטלה חלוקה לגמרי לא אמרן",
        en: "a sixth the division is entirely void, we said only",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-008",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 8,
        he: "אלא שלא התנו מתחילה להיות שומת",
        en: "where they did not stipulate from the start that the appraisal",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-009",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 9,
        he: "הנכסים בשלשה שהן ב\"ד אבל קבלו",
        en: "of the property would be by three, who are a court; but if they accepted",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-010",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 10,
        he: "עליהם להיות חלוקתם כדין שום",
        en: "upon themselves that their division be like the law of the",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-011",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 11,
        he: "הדיינין אפי' יותר על שתות מכרן",
        en: "judges' appraisal, then even with more than a sixth their sale",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-012",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 12,
        he: "קיים דקי\"ל כרשב\"ג דאמר מכרן קיים",
        en: "stands, for we hold like Rabban Shimon ben Gamliel, who said that their sale stands,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-013",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 13,
        he: "במסכת כתובות פרק אלמנה ניזונית",
        en: "in tractate Ketubot, in the chapter \"A widow is maintained\"",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-014",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 14,
        he: "(ד' צט:) ולא ס\"ל לרבא הא דאמר רב",
        en: "(99b); and Rava does not hold what Rav",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-042b-015",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 15,
        he: "נחמן לעיל הלכה כדברי חכמים: והא",
        en: "Nachman said above, that the halakha is like the words of the Sages. \"And that",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l09",
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-016",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 16,
        he: "דאמרן שתות צריך להחזיר אונאה לא",
        en: "which we said, a sixth, he must return the overcharge\", they said it only",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-017",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 17,
        he: "אמרו אלא במטלטלי. דאונאה כתיבה",
        en: "of movable property - for overcharge is written",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-018",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 18,
        he: "בהן או קנה מיד עמיתך אל תונו דבר",
        en: "about such things, \"or buy from your fellow's hand, do not wrong\" [Leviticus 25:14]: a thing",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-019",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 19,
        he: "הנקנה מיד ליד: בעילויא. שלא",
        en: "that is acquired from hand to hand. \"By value\" - that they did not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-020",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 20,
        he: "חלקום בחבל ליטול כל אחד ברעה",
        en: "divide it with a rope, each one taking of the poor",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-021",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 21,
        he: "וביפה אלא העלום בדמים ונטל זה",
        en: "and of the good, but assessed it in money, and this one took",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-022",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 22,
        he: "ברעה כפי דמים וזה ביפה כפי דמים:",
        en: "of the poor by its money's worth and that one of the good by its money's worth.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-023",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 23,
        he: "חוזר. שאין זה כשאר אונאות דקי\"ל",
        en: "\"It goes back\" - for this is not like other overcharges, where we hold,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-024",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 24,
        he: "בהזהב (ב\"מ דף מט:) פחות משתות",
        en: "in HaZahav (Bava Metzia 49b), that less than a sixth",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-025",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 25,
        he: "מחיל אינש דהתם אין כל אדם יכול",
        en: "a person forgoes; for there no one is able",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-026",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 26,
        he: "לצמצם הדמים אבל טועה במדה טעות",
        en: "to set the money exactly, but when one errs in measure, it is a mistake,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-042b-027",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 27,
        he: "הוא ואדעתא דהכי לא עביד: נימא",
        en: "and he did not act on that understanding. \"Let us say",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l14",
          "kiddushin-042b-l23"
        ]
      },
      {
        id: "rashi-kiddushin-042b-028",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 28,
        he: "שלוחו של אדם כמותו. יתחייב שולחו",
        en: "that a person's agent is like himself\" - let the one who sent him be liable",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l23"
        ]
      },
      {
        id: "rashi-kiddushin-042b-029",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 29,
        he: "ולא השליח: אין שליח. חשוב שליח",
        en: "and not the agent. \"There is no agent\" - he is not considered an agent",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l23"
        ]
      },
      {
        id: "rashi-kiddushin-042b-030",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 30,
        he: "לדבר עבירה שיתחייב שולחו אלא",
        en: "for a matter of transgression, so that the one who sent him would be liable; rather,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l23"
        ]
      },
      {
        id: "rashi-kiddushin-042b-031",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 31,
        he: "הרי הוא כעושה מאיליו: שליח שלא",
        en: "he is like one who acts on his own. \"An agent who did not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l23",
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-032",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 32,
        he: "עשה שליחותו. גבי הקדש קאי שהיו",
        en: "carry out his agency\" - this refers to consecrated property: there was",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-033",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 33,
        he: "אצלו מעות הקדש וטעה כסבור שהן",
        en: "consecrated money with him, and he erred, thinking that it was",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-034",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 34,
        he: "של חולין ומסרו לשליח ליקח בהן",
        en: "non-sacred, and handed it to an agent to buy with it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-035",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 35,
        he: "חלוק וקנה בהן טלית שליח מעל ולא",
        en: "a robe, and he bought a cloak with it: the agent committed misuse, and not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-036",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 36,
        he: "השולחו שבדבר זה אינו שלוחו: אבל",
        en: "the one who sent him, for in this matter he is not his agent. But",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-037",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 37,
        he: "אם עשה שליחותו בעל הבית מעל.",
        en: "\"if he carried out his agency, the householder committed misuse\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-042b-038",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 38,
        he: "ומביא קרבן מעילה: חטא חטא",
        en: "and he brings an offering for misuse. \"'Sin', 'sin',",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l26",
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-039",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 39,
        he: "מתרומה. לרוב דברים היא",
        en: "from teruma\" - in many matters it is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-040",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 40,
        he: "למודה מתרומה במסכת מעילה",
        en: "learned from teruma, in tractate Me'ila",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-041",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 41,
        he: "(דף יח:) כתיב הכא וחטאה",
        en: "(18b): here it is written, \"and sins",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-042",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 42,
        he: "בשגגה מקדשי ה' וכתיב בתרומה",
        en: "in error in the holy things of the Lord\" [Leviticus 5:15], and it is written about teruma,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-043",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 43,
        he: "באוכלה בשוגג ולא ישאו עליו",
        en: "of one who eats it in error, \"and they shall not bear for it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-044",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 44,
        he: "חטא : משוי שליח. להרמתה:",
        en: "sin\" [Leviticus 22:9]. \"Appoints an agent\" - to separate it.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l30"
        ]
      },
      {
        id: "rashi-kiddushin-042b-045",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 45,
        he: "ונילף מינה. לכל דבר עבירה",
        en: "\"And let us derive from it\" - for every matter of transgression,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-042b-046",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 46,
        he: "דיש שליח: שליחות יד. בפקדון:",
        en: "that there is an agent. \"Putting forth a hand\" - to a deposit.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-042b-047",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 47,
        he: "על כל דבר פשע. בתר אם לא שלח",
        en: "\"For every matter of trespass\" - after \"if he did not put forth",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-048",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 48,
        he: "ידו כתיב: לחייב על המחשבה.",
        en: "his hand\" it is written. \"To make him liable for the thought\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-049",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 49,
        he: "או על הדיבור שאם אמר",
        en: "or for the speech: that if he said",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-050",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 50,
        he: "או חשב לשלוח יד בפקדון הרי",
        en: "or thought to put forth a hand to the deposit, it is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-051",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 51,
        he: "הוא ברשותו מאותה שעה ואילך",
        en: "in his domain from that time onward,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-052",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 52,
        he: "להתחייב בכל אונסין שיעלו בו",
        en: "to be liable for all accidents that happen to it,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-053",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 53,
        he: "אפילו הוי שומר חנם שלא היה",
        en: "even if he was an unpaid guardian, who was not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-042b-054",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 54,
        he: "חייב עד עכשיו אלא בפשיעה: אין",
        en: "liable until now except for negligence. \"I have",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l36",
          "kiddushin-042b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-042b-055",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 55,
        he: "לי. שנתחייב באונסין בשליחות יד",
        en: "only\" - that he becomes liable for accidents by putting forth a hand",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-042b-056",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 56,
        he: "אלא בזמן ששלח בה יד הוא עצמו:",
        en: "except when he himself put forth a hand to it.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-042b-057",
        sourceType: "rashi",
        daf: "42b",
        vilnaLine: 57,
        he: "ניליף",
        en: "Catchword: 'Let us derive' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-042b-l46"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
  // KIDDUSHIN 43a
  "43a": {
    canonicalRef: "Kiddushin 43a",
    daf: "43a",
    summary: "The amud completes the question about misuse of consecrated property and answers it with a second pair of verses: misuse, and the slaughter or sale of a stolen animal. For the view that two such verses do teach about other cases, the Gemara finds a verse about offerings slaughtered outside that teaches \"he and not his agent\". A baraita then discusses one who tells his agent to kill a person: the first opinion exempts the sender, and Shammai the Elder, in the name of the prophet Haggai, holds him liable, from the verse \"him you killed with the sword of the children of Ammon\". The Gemara offers several explanations, and Rava limits Shammai's view. The last topic is whether an agent can also be a witness, which Rav and the school of Rabbi Sheila dispute. The Gemara rules that an agent can become a witness, and Rav Nachman's ruling that two agents are themselves the witnesses begins at the foot of the amud.",
    sugyot: [
      {
        id: "kiddushin-043a-s01",
        canonicalRef: "Kiddushin 43a",
        daf: "43a",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-043a-l01",
          endLineId: "kiddushin-043a-l20",
          startVilnaLine: 1,
          endVilnaLine: 21
        },
        display: {
          title: "\"He and not his agent\": sources for no agency in transgression",
          whats: "The amud opens by asking why other cases are not derived from misuse. The answer is that misuse and the slaughter or sale of a stolen animal are two verses that come as one, and such verses do not teach. Three sources are given for agency in slaughter and sale: the comparison to a sale, which needs another person; the word \"or\"; and the word \"in place of\". The Gemara then asks about the view that two such verses do teach. For that view, the Torah revealed in the case of offerings slaughtered outside that \"that man\" means he and not his agent, and since \"that man\" is written again, it is applied to the whole Torah. The Gemara ends by asking what each side does with the two mentions of \"that\".",
          hint: "If two verses teach that an agent can act in a transgression, how does the Gemara keep that from becoming the rule everywhere?"
        },
        learning: {
          learnerQuestion: "What stops us from learning, from the cases where a sender is liable, that a sender is always liable for a transgression?",
          coreTension: "There are verses in which an agent's act makes the sender liable. If they are examples of a general rule, there would be agency for every transgression.",
          coreMove: "The Gemara answers each view separately. If two verses that come as one do not teach, nothing extends from them. If they do teach, the repeated \"that man\" in the passage on offerings slaughtered outside is applied to the whole Torah.",
          resolution: "On both views there is no agent for a matter of transgression in the rest of the Torah: on one, because the two verses do not teach, and on the other, because of \"he and not his agent\".",
          takeaway: {
            type: "derivation_principle",
            text: "When a word is repeated and is not needed for its own subject, it can be applied to the whole Torah."
          },
          ahaMoment: "The two views disagree about how verses teach and still reach the same rule, each with its own source.",
          learningBlocker: "The questions \"and the other?\" at the end switch sides. First the Gemara asks about the view that two verses do teach, and then about the view that they do not.",
          memoryAnchor: "\"That man\": he, and not his agent."
        },
        lines: [
          { id: "kiddushin-043a-l01", kind: "gemara", he: "נֵילַף מִינֵּיהּ! מִשּׁוּם דְּהָוֵה מְעִילָה טְבִיחָה\nוּמְכִירָה שְׁנֵי כְתוּבִים הַבָּאִים כְּאֶחָד, וְכֹל שְׁנֵי\nכְתוּבִים הַבָּאִים כְּאֶחָד אֵין מְלַמְּדִין. מְעִילָה – הָא\nדַּאֲמַרַן, טְבִיחָה וּמְכִירָה מַאי הִיא? אָמַר קְרָא:\n״וּטְבָחוֹ אוֹ מְכָרוֹ״ – מָה מְכִירָה עַל יְדֵי אַחֵר, אַף\nטְבִיחָה עַל יְדֵי אַחֵר.",
            vilna_line: 1, en: "<b>let us derive</b> a principle from misuse of consecrated property, that an agent can be appointed to perform a transgression. The Gemara answers: This is not done, <b>because misuse</b> of consecrated property <b>and</b> the <b>slaughter or sale</b> of a stolen cow or sheep <b>are two verses that come as one, and any two verses that come as one do not teach</b> their common aspect to apply to other cases. The Gemara clarifies: The verse pertaining to <b>misuse</b> of consecrated property is <b>that which we said,</b> but <b>what is</b> the verse with regard to <b>slaughter or sale? The verse states: “And he slaughters it or sells it”</b> (Exodus 21:37), juxtaposing selling to slaughtering: <b>Just as a sale</b> is necessarily performed <b>by means of another,</b> since every transaction involves two parties, <b>so too slaughter</b> can likewise be performed <b>by means of another,</b> and the thief is liable even if the act of slaughtering is performed by his agent.", en_lit: "let us derive because misuse and slaughter or sale are two verses that come as one, and any two verses that come as one do not teach misuse that which we said, what is slaughter or sale? The verse states: “And he slaughters it or sells it” Just as a sale by means of another, so too slaughter by means of another,",
            sefaria_ref: "Kiddushin.43a.1", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l06", kind: "gemara", he: "דְּבֵי רַבִּי יִשְׁמָעֵאל תָּנָא: ״אוֹ״ –\nלְרַבּוֹת אֶת הַשָּׁלִיחַ. דְּבֵי חִזְקִיָּה תָּנָא: ״תַּחַת״ –\nלְרַבּוֹת אֶת הַשָּׁלִיחַ.",
            vilna_line: 6, en: "The Gemara quotes two other explanations. <b>The school of Rabbi Yishmael taught</b> that the word <b>“or”</b> in the verse “and he slaughters it or sells it,” serves <b>to include an agent. The school of Ḥizkiyya taught:</b> When the verse states with regard to sale or slaughter: “He shall pay five oxen for an ox, and four sheep for a sheep” (Exodus 21:37), repetition of the word <b>“for”</b> is superfluous and serves <b>to include an agent.</b> It teaches that the one who appointed the agent is liable for the action of the agent.", en_lit: "The school of Rabbi Yishmael taught “or” to include an agent. The school of Ḥizkiyya taught: “for” to include an agent.",
            sefaria_ref: "Kiddushin.43a.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l08", kind: "gemara", he: "הָנִיחָא לְמַאן דְּאָמַר שְׁנֵי כְתוּבִים\nהַבָּאִים כְּאֶחָד אֵין מְלַמְּדִין. אֶלָּא לְמַאן דְּאָמַר מְלַמְּדִין,\nמַאי אִיכָּא לְמֵימַר? גַּלִּי רַחֲמָנָא בִּשְׁחוּטֵי חוּץ,\n״דָּם יֵחָשֵׁב לָאִישׁ הַהוּא דָּם שָׁפָךְ״ – הוּא וְלֹא\nשְׁלוּחוֹ.",
            vilna_line: 8, en: "The Gemara asks: <b>This works out well according to the one who said</b> that <b>two verses that come as one do not teach</b> a precedent that applies to other cases, <b>but according to the one who said</b> that two verses do <b>teach</b> a precedent, <b>what can be said?</b> Why not derive from the case of misuse of consecrated property and that of slaughter or sale that an agent can be appointed to perform a transgression? The Gemara answers: <b>The Merciful One reveals</b> in the Torah that an agent cannot be appointed to perform a transgression <b>in</b> the case of an offering <b>slaughtered outside</b> the Temple, as it states: <b>“It shall be considered blood for that [<i>hahu</i>] man; he has spilled blood”</b> (Leviticus 17:4). The emphasis of “that man” teaches that <b>he</b> is liable for his actions, <b>but</b> he is <b>not</b> liable for the actions of <b>his agent.</b>", en_lit: "This works out well according to the one who said two verses that come as one do not teach but according to the one who said teach what can be said? The Merciful One reveals in slaughtered outside “It shall be considered blood for that [hahu] man; he has spilled blood” he but not his agent.",
            sefaria_ref: "Kiddushin.43a.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l12", kind: "gemara", he: "אַשְׁכְּחַן גַּבֵּי שְׁחוּטֵי חוּץ, בְּכׇל הַתּוֹרָה\nמְנָלַן? דְּיָלֵיף מִשְּׁחוּטֵי חוּץ.",
            vilna_line: 12, en: "The Gemara asks: <b>We found</b> a source for the <i>halakha</i> that an agent cannot be appointed to perform a transgression <b>with regard to</b> the prohibition of offerings <b>slaughtered outside. From where do we</b> derive that this <i>halakha</i> applies <b>to the entire Torah?</b> The Gemara answers: It is <b>derived</b> as a principle <b>from</b> the case of offerings <b>slaughtered outside,</b> by means of analogy.", en_lit: "We found with regard to slaughtered outside. From where do we to the entire Torah? derived from slaughtered outside,",
            sefaria_ref: "Kiddushin.43a.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l13", kind: "gemara", he: "אַדְּיָלֵיף מִשְּׁחוּטֵי\nחוּץ, נֵילַיף מֵהָנָךְ! הֲדַר כְּתַב רַחֲמָנָא: ״וְנִכְרַת\nהָאִישׁ הַהוּא״ – אִם אֵינוֹ עִנְיָן לְגוּפוֹ, תְּנֵהוּ עִנְיָן\nלְכׇל הַתּוֹרָה כּוּלָּהּ.",
            vilna_line: 13, en: "The Gemara asks: But <b>before deriving</b> that an agent cannot be appointed to perform a transgression <b>from</b> the case of offerings <b>slaughtered outside, let us derive</b> the <i>halakha</i> <b>from these</b> other cases, i.e., misuse of consecrated property and slaughter or sale, where the <i>halakha</i> is that an agent can be appointed to perform a transgression. The Gemara answers: <b>The Merciful One again writes</b> in that same verse in connection to the prohibition of slaughtering offerings outside the Temple: <b>“And that [<i>hahu</i>] man shall be cut off</b> from among his people” (Leviticus 17:4). <b>If</b> the <i>halakha</i> derived from the emphasis of the word <i>hahu</i> written in this part of the verse <b>is not needed for</b> this <b>matter itself,</b> since the verse already taught that he is liable only for his own act and not for that of his agent, <b>apply it to the matter of the entire Torah,</b> so that one is held liable only for one’s own actions and not for those of an agent.", en_lit: "before deriving from slaughtered outside, let us derive from these The Merciful One again writes “And that [hahu] man shall be cut off If is not needed for matter itself, apply it to the matter of the entire Torah,",
            sefaria_ref: "Kiddushin.43a.5", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l16", kind: "gemara", he: "וּלְמַאן דְּאָמַר שְׁנֵי כְתוּבִים הַבָּאִים\nכְּאֶחָד אֵין מְלַמְּדִים, הָנֵי ״הָהוּא״ ״הָהוּא״ מַאי\nדָּרֵישׁ בְּהוּ? חַד, לְמַעוֹטֵי שְׁנַיִם שֶׁאוֹחֲזִים\nבְּסַכִּין וְשׁוֹחֲטִים, וְחַד, ״הוּא״ – וְלֹא אָנוּס,\n״הוּא״ – וְלֹא שׁוֹגֵג, ״הוּא״ – וְלֹא מוּטְעֶה.",
            vilna_line: 16, en: "The Gemara asks: <b>And according to the one who says</b> that <b>two verses that come as one do not teach</b> a precedent, and there is no reason to learn from the misuse of consecrated property and slaughter or sale that one can appoint an agent to perform a transgression, <b>what does he interpret those</b> terms: <b>“That</b> man” and: <b>“That</b> man” to be teaching? Since he does not need to counter a derivation from the two verses, he should not require them to teach that one cannot appoint an agent to perform a transgression. The Gemara answers: <b>One</b> of them serves <b>to exclude</b> from liability the case of <b>two who hold a knife and slaughter</b> an offering outside together. <b>And</b> the other <b>one</b> emphasizes: <b>“That</b> man” is liable, <b>but not one</b> who is <b>compelled</b> to slaughter the animal; <b>“that</b> man” is liable, <b>but not</b> one who does so <b>unwittingly;</b> and <b>“that</b> man” is liable, <b>and not</b> one who <b>was mistaken,</b> e.g., one who did not know that the animal was an offering. In order to be liable one must have acted with full awareness and completely willingly.", en_lit: "And according to the one who says two verses that come as one do not teach what does he interpret those “That “That One to exclude two who hold a knife and slaughter And one “That but not one compelled “that but not unwittingly; “that and not was mistaken,",
            sefaria_ref: "Kiddushin.43a.6", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l20", kind: "gemara", he: "וְאִידָּךְ? מֵ״הוּא״\n״הָהוּא״. וְאִידָּךְ? ״הוּא״ ״הַהוּא״ לָא דָּרֵישׁ.",
            vilna_line: 20, en: "The Gemara asks: <b>And</b> how does <b>the other</b> opinion, i.e., the one who holds that two verses that come as one do teach a precedent, which derives from the word “that [<i>hahu</i>]” that an agent cannot be appointed to perform a transgression, derive these <i>halakhot</i>? The Gemara answers: He derives them from the fact that the pronoun “<i>hahu</i>” is composed of two parts, the article <i>ha</i>, meaning: The, and the pronoun <i>hu</i>, meaning: He. He derives <i>halakhot</i> both <b>from “<i>hu</i>”</b> and from the additional article in <b>“<i>hahu</i>.”</b> Therefore, he is able to derive both the principle that an agent cannot be appointed to perform a transgression and the <i>halakhot</i> of two that slaughter and one who acts without full awareness. <b>And the other</b> opinion, i.e., the one who holds that two verses that come as one do not teach a precedent, which derives these <i>halakhot</i> from the entire word “<i>hahu</i>,” <b>does not interpret</b> the variation from <b>“<i>hu</i>”</b> to <b>“<i>hahu</i>.”</b> He holds that one cannot derive separate <i>halakhot</i> from each part of this word.", en_lit: "And the other from “hu” “hahu.” And the other does not interpret “hu” “hahu.”",
            sefaria_ref: "Kiddushin.43a.7", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "question",
            label: "Learn from misuse",
            speaker: "Gemara (continued from 42b)",
            text: "Let us derive from it. Rashi explains: from misuse.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l01",
                vilnaLine: 1,
                note: "Let us derive from it"
              }
            ]
          },
          {
            id: "step-02",
            type: "answer",
            label: "Another pair of verses",
            speaker: "Gemara",
            text: "Misuse and the slaughter or sale of a stolen animal are two verses that come as one, and two verses that come as one do not teach.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l01",
                vilnaLine: 2,
                note: "Two verses that come as one"
              }
            ]
          },
          {
            id: "step-03",
            type: "derivation",
            label: "\"And slaughters it or sells it\"",
            speaker: "Gemara",
            text: "What is the source for slaughter and sale? \"And slaughters it or sells it\": just as a sale is through another person, so slaughter can be through another person. Rashi explains that in a sale the thief sells and the buyer buys.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l01",
                vilnaLine: 4,
                note: "Slaughter and sale"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l01",
                vilnaLine: 5,
                note: "Through another person"
              }
            ]
          },
          {
            id: "step-04",
            type: "alternative",
            label: "\"Or\"",
            speaker: "The school of Rabbi Yishmael",
            text: "\"Or\" comes to include the agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l06",
                vilnaLine: 6,
                note: "\"Or\" includes the agent"
              }
            ]
          },
          {
            id: "step-05",
            type: "alternative",
            label: "\"In place of\"",
            speaker: "The school of Chizkiyah",
            text: "\"In place of\" comes to include the agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l06",
                vilnaLine: 7,
                note: "\"In place of\" includes the agent"
              }
            ]
          },
          {
            id: "step-06",
            type: "challenge",
            label: "What if two verses do teach?",
            speaker: "Gemara",
            text: "This works for the one who says that two verses that come as one do not teach. What is there to say for the one who says that they do teach?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l08",
                vilnaLine: 8,
                note: "This works for one view"
              }
            ]
          },
          {
            id: "step-07",
            type: "answer",
            label: "\"He and not his agent\"",
            speaker: "Gemara",
            text: "The Torah revealed it for offerings slaughtered outside: \"it shall be considered blood for that man, he has spilled blood\": he and not his agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l08",
                vilnaLine: 10,
                note: "Offerings slaughtered outside"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l08",
                vilnaLine: 11,
                note: "He and not his agent"
              }
            ]
          },
          {
            id: "step-08",
            type: "question",
            label: "From where for the whole Torah?",
            speaker: "Gemara",
            text: "We have found it for offerings slaughtered outside. From where do we know it for the whole Torah? It is learned from offerings slaughtered outside.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l12",
                vilnaLine: 12,
                note: "For the whole Torah"
              }
            ]
          },
          {
            id: "step-09",
            type: "objection",
            label: "Learn from the other verses instead",
            speaker: "Gemara",
            text: "Instead of learning from offerings slaughtered outside, let us learn from those others.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l13",
                vilnaLine: 13,
                note: "Learn from those"
              }
            ]
          },
          {
            id: "step-10",
            type: "resolution",
            label: "\"That man\" is written again",
            speaker: "Gemara",
            text: "The Torah wrote again, \"and that man shall be cut off\". If it is not relevant to its own subject, apply it to the whole Torah.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l13",
                vilnaLine: 14,
                note: "\"And that man shall be cut off\""
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l13",
                vilnaLine: 15,
                note: "Apply it to the whole Torah"
              }
            ]
          },
          {
            id: "step-11",
            type: "question",
            label: "What does the other view learn from \"that\"?",
            speaker: "Gemara",
            text: "The one who says that two verses that come as one do not teach: what does he learn from the two mentions of \"that\"? One excludes two people who hold a knife and slaughter together. The other teaches: he, and not one who was forced; he, and not one who acted in error; he, and not one who was mistaken.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l16",
                vilnaLine: 16,
                note: "Two verses do not teach"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l16",
                vilnaLine: 18,
                note: "Two who hold a knife"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l16",
                vilnaLine: 19,
                note: "Forced, in error, mistaken"
              }
            ]
          },
          {
            id: "step-12",
            type: "clarification",
            label: "\"He\" and \"that\"",
            speaker: "Gemara",
            text: "And the other view? It learns these from the difference between \"he\" and \"that\". And the other? He does not learn anything from that difference.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l20",
                vilnaLine: 20,
                note: "\"He\" and \"that\""
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-042b-s03"
        ],
        prerequisiteKnowledge: [
          "Background from the previous amud (42b): the Gemara taught that there is no agent for a matter of transgression, but that in misuse of consecrated property the householder who sent an agent is liable. It asked why other cases are not learned from misuse, first according to Beit Hillel and then according to Beit Shammai."
        ],
        misconceptions: [
          {
            misconception: "The Gemara has only one way to explain why there is no agent for transgression in the whole Torah.",
            correction: "It gives an answer for each view: two verses that come as one do not teach, or \"that man\" teaches that it is he and not his agent."
          }
        ],
        relatedSugyot: [
          {
            daf: "42b",
            sugyaId: "kiddushin-042b-s03",
            reason: "It teaches that there is no agent for a matter of transgression."
          },
          {
            daf: "43a",
            sugyaId: "kiddushin-043a-s02",
            reason: "It explains Shammai the Elder's view through the rules set out here."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "A thief selling a stolen animal to a buyer, beside a thief whose agent slaughters it for him"
          },
          {
            type: "text",
            item: "The two mentions of \"that man\" in the passage about offerings slaughtered outside"
          }
        ],
        quizSeeds: [
          {
            question: "What does the school of Rabbi Yishmael learn from the word \"or\"?",
            answer: "That it includes the agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l06",
                vilnaLine: 6,
                note: "\"Or\" includes the agent"
              }
            ]
          },
          {
            question: "For the view that two verses that come as one do teach, what shows that there is no agent for transgression in the whole Torah?",
            answer: "\"That man\" is written again about offerings slaughtered outside, and it is applied to the whole Torah: he and not his agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l13",
                vilnaLine: 15,
                note: "Apply it to the whole Torah"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agency-for-transgression",
          "two-verses-as-one",
          "slaughter-and-sale-of-stolen-animal",
          "offerings-slaughtered-outside",
          "misuse-of-consecrated-property",
          "derivation-from-verses"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-043a-s02",
        canonicalRef: "Kiddushin 43a",
        daf: "43a",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-043a-l21",
          endLineId: "kiddushin-043a-l37",
          startVilnaLine: 21,
          endVilnaLine: 41
        },
        display: {
          title: "One who tells his agent to kill: Shammai in the name of Haggai",
          whats: "A baraita teaches that if someone tells his agent, \"Go, kill that person\", the agent is liable and the sender is exempt. Shammai the Elder says in the name of the prophet Haggai that the sender is liable, as it says \"him you killed with the sword of the children of Ammon\". The Gemara explains Shammai in three ways: he learns from two verses that come as one; or he means liability in the law of Heaven, and the dispute is about a great or a small judgment; or killing is different because the verse revealed it. The other opinion reads the verse differently, and says that Uriah was a rebel against the kingship. Rava adds that even Shammai concedes that a sender is exempt when the agent had the benefit of the transgression.",
          hint: "Is a person who orders a killing judged as the killer, or as someone who caused it?"
        },
        learning: {
          learnerQuestion: "Is someone who sends another person to kill liable for the killing?",
          coreTension: "If there is no agent for a matter of transgression, the sender should be exempt. Yet the verse says \"him you killed\" to one who did not strike the blow himself.",
          coreMove: "The Gemara asks what Shammai's \"liable\" means, and offers different readings: liable because verses teach it, liable in the law of Heaven, or liable because killing is a special case.",
          resolution: "The Gemara gives several explanations of Shammai and does not choose between them. Rava says that even on the first explanation, Shammai concedes that the sender is exempt when he sent the agent to forbidden relations or to eat forbidden fat.",
          takeaway: {
            type: "conceptual",
            text: "The Gemara measures the sender's responsibility in more than one way: in human law, in the law of Heaven, and as a great or a small judgment."
          },
          ahaMoment: "Both sides use the same verse. For Shammai it says that the sender killed. For the other opinion it compares the death to the sword of Ammon: as one is not punished for that, so one is not punished for Uriah.",
          learningBlocker: "The statement that the sender is exempt does not mean that he has no share in the act. The Gemara is surprised at the thought that the first opinion exempts him even in the law of Heaven, and says that they differ over a great or a small judgment.",
          memoryAnchor: "\"Him you killed with the sword of the children of Ammon.\""
        },
        lines: [
          { id: "kiddushin-043a-l21", kind: "gemara", he: "וְהָא\nדְּתָנֵי: הָאוֹמֵר לִשְׁלוּחוֹ: ״צֵא הֲרוֹג אֶת הַנֶּפֶשׁ״,\nהוּא – חַיָּיב, וְשׁוֹלְחָיו – פָּטוּר. שַׁמַּאי הַזָּקֵן אוֹמֵר\nמִשּׁוּם חַגַּי הַנָּבִיא: שׁוֹלְחָיו חַיָּיב, שֶׁנֶּאֱמַר: ״אֹתוֹ\nהָרַגְתָּ בְּחֶרֶב בְּנֵי עַמּוֹן״.",
            vilna_line: 21, en: "The Gemara questions the statement that there is no agency for transgressions: <b>But</b> there is <b>that which is taught</b> in a <i>baraita</i>: <b>One who says to his agent: Go kill a person, he,</b> the killer, <b>is liable</b> if he kills, <b>and the one who appointed him is exempt. Shammai the Elder says in the name of Haggai the prophet: The one who appointed him is liable, as it stated</b> with regard to David, who directed Joab to kill Uriah: <b>“Him you have slain with the sword of the children of Ammon”</b> (II Samuel 12:9). David was held responsible for the death of Uriah.", en_lit: "But that which is taught One who says to his agent: Go kill a person, he, is liable and the one who appointed him is exempt. Shammai the Elder says in the name of Haggai the prophet: The one who appointed him is liable, as it stated “Him you have slain with the sword of the children of Ammon”",
            sefaria_ref: "Kiddushin.43a.8", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l25", kind: "gemara", he: "מַאי טַעְמֵיהּ דְּשַׁמַּאי\nהַזָּקֵן? קָסָבַר: שְׁנֵי כְתוּבִים הַבָּאִים כְּאֶחָד\nמְלַמְּדִין, וְ״הוּא״ ״הַהוּא״ לָא דָּרֵישׁ. וְאִיבָּעֵית\nאֵימָא: לְעוֹלָם דָּרֵישׁ, וּמַאי חַיָּיב – חַיָּיב בְּדִינֵי\nשָׁמַיִם.",
            vilna_line: 25, en: "The Gemara asks: <b>What is the reason of Shammai the Elder?</b> How can he say that there is agency for transgression? The Gemara answers: <b>He holds</b> that <b>two verses that come as one do teach</b> a precedent, and therefore he learns from the two cases of misuse of consecrated property and slaughter or sale that there is agency for transgression. <b>And</b> as for the derivation from one who slaughters an offering outside the Temple, which teaches that there is no agent for transgression, Shammai <b>does not interpret</b> the variation from <b>“<i>hu</i>”</b> to <b>“<i>hahu</i>.” And if you wish, say</b> instead: <b>Actually</b> it is possible that he does <b>interpret</b> the variation, and he agrees that there is no agent for transgression. <b>And what</b> is the meaning of Shammai’s statement that the one who appoints him is <b>liable?</b> It means he is <b>liable according to the laws of Heaven,</b> although he cannot be punished by a human court.", en_lit: "What is the reason of Shammai the Elder? He holds two verses that come as one do teach And does not interpret “hu” “hahu.” And if you wish, say Actually interpret And what liable? liable according to the laws of Heaven,",
            sefaria_ref: "Kiddushin.43a.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l29", kind: "gemara", he: "מִכְּלָל דְּתַנָּא קַמָּא סָבַר: אֲפִילּוּ מִדִּינֵי שָׁמַיִם\nנָמֵי פָּטוּר?! אֶלָּא: דִּינָא רַבָּה וְדִינָא זוּטָא אִיכָּא\nבֵּינַיְיהוּ.",
            vilna_line: 29, en: "The Gemara asks: <b>By inference,</b> does this mean <b>that the first <i>tanna</i> holds</b> that <b>he is exempt even according to the laws of Heaven?</b> The one who appointed him must bear some responsibility. <b>Rather,</b> the first <i>tanna</i> also agrees that the one who appointed the killer is liable according to the laws of Heaven, and <b>the</b> difference <b>between them</b> pertains to <b>a great judgment and a small judgment.</b> According to Shammai, his liability is great, to the extent that Heaven considers him fully responsible, whereas the first <i>tanna</i> holds that his liability is of a lesser degree.", en_lit: "By inference, that the first tanna holds he is exempt even according to the laws of Heaven? Rather, the between them a great judgment and a small judgment.",
            sefaria_ref: "Kiddushin.43a.10", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l31", kind: "gemara", he: "וְאִיבָּעֵית אֵימָא: שָׁאנֵי הָתָם דְּגַלִּי\nרַחֲמָנָא: ״אֹתוֹ הָרַגְתָּ בְּחֶרֶב בְּנֵי עַמּוֹן״.",
            vilna_line: 31, en: "<b>And if you wish, say</b> instead: Everyone agrees that there is no agent for transgression. Nevertheless, Shammai holds that <b>there,</b> with regard to killing, it <b>is different, since the Merciful One reveals: “Him you have slain with the sword of the children of Ammon,”</b> explicitly rendering David accountable for this transgression and indicating that killing is different from all other transgressions.", en_lit: "And if you wish, say there, is different, since the Merciful One reveals: “Him you have slain with the sword of the children of Ammon,”",
            sefaria_ref: "Kiddushin.43a.11", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l32", kind: "gemara", he: "וְאִידַּךְ:\nהֲרֵי לְךָ כְּחֶרֶב בְּנֵי עַמּוֹן, מָה חֶרֶב בְּנֵי עַמּוֹן –\nאֵין אַתָּה נֶעֱנָשׁ עָלָיו, אַף אוּרִיָּה הַחִתִּי – אִי\nאַתָּה נֶעֱנָשׁ עָלָיו. מַאי טַעְמָא – מוֹרֵד בַּמַּלְכוּת\nהֲוָה, דְּקָאָמַר לֵיהּ: ״וַאדֹנִי יוֹאָב וְעַבְדֵי\nאֲדֹנִי עַל פְּנֵי הַשָּׂדֶה חֹנִים״.",
            vilna_line: 32, en: "<b>And the other</b> opinion, i.e., the first <i>tanna</i>, who holds that the one who appoints the killer is exempt, explains the verse as follows: <b>Behold</b> this killing is <b>for you like the sword of Ammon. Just as you are not punished</b> for those killed by <b>the sword of Ammon</b> in the course of the war, <b>so too you are not punished for</b> the death of <b>Uriah the Hittite,</b> not even according to the laws of Heaven. <b>What is the reason</b> for this? Uriah <b>was a rebel against the monarchy</b> and was consequently liable to the death penalty, <b>as he said to</b> King David: <b>“And my lord Joab, and the servants of my lord, are encamped in the open field”</b> (II Samuel 11:11). By referring to Joab as his lord in front of the king, he indicated that he answered to Joab rather than to the king, which is tantamount to rebellion.", en_lit: "And the other Behold for you like the sword of Ammon. Just as you are not punished the sword of Ammon so too you are not punished for Uriah the Hittite, What is the reason was a rebel against the monarchy as he said to “And my lord Joab, and the servants of my lord, are encamped in the open field”",
            sefaria_ref: "Kiddushin.43a.12", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l37", kind: "gemara", he: "אָמַר רָבָא: אִם תִּמְצֵי לוֹמַר\nסָבַר שַׁמַּאי שְׁנֵי כְתוּבִים הַבָּאִים כְּאֶחָד\nמְלַמְּדִין, וְ״הוּא״ ״הַהוּא״ לָא דָּרֵישׁ, מוֹדֶה בְּאוֹמֵר לִשְׁלוּחוֹ ״צֵא בְּעוֹל אֶת הָעֶרְוָה״\nוֶ״אֱכוֹל אֶת הַחֵלֶב״ שֶׁהוּא חַיָּיב, וְשׁוֹלְחָיו פָּטוּר. שֶׁלֹּא מָצִינוּ בְּכׇל הַתּוֹרָה כּוּלָּהּ זֶה\nנֶהֱנֶה וְזֶה מִתְחַיֵּיב.",
            vilna_line: 37, en: "<b>Rava said: If you say</b> that <b>Shammai holds</b> that <b>two verses that come as one do teach</b> a precedent, <b>and he does not interpret</b> the variation from <b>“<i>hu</i>”</b> to <b>“<i>hahu</i>,”</b> the combination of which would result in him holding that there is agency for transgression in all cases, even he <b>concedes with regard to one who says to his agent: Go and engage in sexual intercourse with a forbidden relative,</b> or: Go <b>and eat</b> forbidden <b>fat, that</b> the agent <b>is liable and the one who appointed him is exempt, as we have not found in the entire Torah</b> a case where <b>this</b> person physically <b>benefits</b> from the transgression <b>but that</b> one <b>becomes liable.</b>", en_lit: "Rava said: If you say Shammai holds two verses that come as one do teach and he does not interpret “hu” “hahu,” concedes with regard to one who says to his agent: Go and engage in sexual intercourse with a forbidden relative, and eat fat, that is liable and the one who appointed him is exempt, as we have not found in the entire Torah this benefits but that becomes liable.",
            sefaria_ref: "Kiddushin.43a.13", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "case",
            label: "\"Go, kill that person\"",
            speaker: "Baraita, first opinion",
            text: "If one says to his agent, \"Go, kill that person\", the agent is liable and the one who sent him is exempt.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l21",
                vilnaLine: 22,
                note: "\"Go, kill that person\""
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l21",
                vilnaLine: 23,
                note: "The sender is exempt"
              }
            ]
          },
          {
            id: "step-02",
            type: "dispute",
            label: "The sender is liable",
            speaker: "Shammai the Elder, in the name of Haggai the prophet",
            text: "The one who sent him is liable, as it says, \"him you killed with the sword of the children of Ammon\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l21",
                vilnaLine: 23,
                note: "Shammai the Elder"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l21",
                vilnaLine: 24,
                note: "\"Him you killed\""
              }
            ]
          },
          {
            id: "step-03",
            type: "explanation",
            label: "He learns from two verses",
            speaker: "Gemara",
            text: "What is Shammai the Elder's reason? He holds that two verses that come as one do teach, and he does not learn from the difference between \"he\" and \"that\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l25",
                vilnaLine: 25,
                note: "Shammai's reason"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l25",
                vilnaLine: 26,
                note: "Two verses do teach"
              }
            ]
          },
          {
            id: "step-04",
            type: "alternative",
            label: "Liable in the law of Heaven",
            speaker: "Gemara",
            text: "If you wish, say that he does learn from it, and \"liable\" means liable in the law of Heaven.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l25",
                vilnaLine: 28,
                note: "The law of Heaven"
              }
            ]
          },
          {
            id: "step-05",
            type: "clarification",
            label: "A great judgment and a small judgment",
            speaker: "Gemara",
            text: "Does it follow that the first opinion exempts him even in the law of Heaven? Rather, they differ about a great judgment and a small judgment. Rashi explains that for Shammai the sender receives a great punishment, and for the first opinion he is not punished as the killer himself but as one who caused it.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l29",
                vilnaLine: 29,
                note: "Does the first opinion exempt him?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l29",
                vilnaLine: 30,
                note: "Great and small judgment"
              }
            ]
          },
          {
            id: "step-06",
            type: "alternative",
            label: "Killing is different",
            speaker: "Gemara",
            text: "If you wish, say that it is different there, because the Torah revealed, \"him you killed with the sword of the children of Ammon\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l31",
                vilnaLine: 31,
                note: "The verse revealed it"
              }
            ]
          },
          {
            id: "step-07",
            type: "interpretation",
            label: "The other reading of the verse",
            speaker: "Gemara, for the other opinion",
            text: "It is for you like the sword of the children of Ammon: just as you are not punished for the sword of the children of Ammon, so you are not punished for Uriah the Hittite. Why? He was a rebel against the kingship, for he said to him, \"and my lord Yoav, and the servants of my lord, are camped on the open field\". Rashi explains that the rebellion was calling Yoav \"lord\" before the king.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l32",
                vilnaLine: 33,
                note: "Like the sword of Ammon"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l32",
                vilnaLine: 35,
                note: "A rebel against the kingship"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l32",
                vilnaLine: 36,
                note: "\"My lord Yoav\""
              }
            ]
          },
          {
            id: "step-08",
            type: "qualification",
            label: "Where the agent benefits",
            speaker: "Rava",
            text: "If you say that Shammai holds that two verses that come as one do teach, and does not learn from \"he\" and \"that\", he concedes that when one tells his agent \"go, have forbidden relations\" or \"eat the forbidden fat\", the agent is liable and the sender is exempt, for we do not find in the whole Torah that one person benefits and another becomes liable.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l37",
                vilnaLine: 39,
                note: "Rava: Shammai concedes"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l37",
                vilnaLine: 40,
                note: "One benefits and another is liable"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043a-s01"
        ],
        prerequisiteKnowledge: [
          "The verses quoted here are spoken in the Book of Samuel in connection with King David and Uriah the Hittite."
        ],
        misconceptions: [
          {
            misconception: "Shammai the Elder would hold a sender liable for every transgression he sends an agent to do.",
            correction: "Rava says that Shammai concedes in a case of forbidden relations or eating forbidden fat: the agent is liable and the sender is exempt, since we do not find that one person benefits and another becomes liable."
          }
        ],
        relatedSugyot: [
          {
            daf: "42b",
            sugyaId: "kiddushin-042b-s03",
            reason: "It teaches that there is no agent for a matter of transgression."
          },
          {
            daf: "43a",
            sugyaId: "kiddushin-043a-s01",
            reason: "It sets out the rule about two verses that come as one, used here to explain Shammai."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "A sender who told his agent to kill, beside a sender who told his agent to eat forbidden fat"
          }
        ],
        quizSeeds: [
          {
            question: "What verse does Shammai the Elder bring to show that the sender is liable?",
            answer: "\"Him you killed with the sword of the children of Ammon\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l21",
                vilnaLine: 24,
                note: "\"Him you killed\""
              }
            ]
          },
          {
            question: "According to Rava, why is the sender exempt when he tells his agent to eat forbidden fat?",
            answer: "Because we do not find in the whole Torah that one person benefits and another becomes liable.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l37",
                vilnaLine: 40,
                note: "One benefits and another is liable"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agency-for-transgression",
          "killing",
          "shammai-the-elder",
          "haggai",
          "uriah",
          "law-of-heaven",
          "rebel-against-the-kingship",
          "rava"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-043a-s03",
        canonicalRef: "Kiddushin 43a",
        daf: "43a",
        sugyaNumber: 3,
        lineRange: {
          startLineId: "kiddushin-043a-l41",
          endLineId: "kiddushin-043a-l51",
          startVilnaLine: 41,
          endVilnaLine: 51
        },
        display: {
          title: "Can an agent also be a witness?",
          whats: "Rav says that an agent becomes a witness, and the school of Rabbi Sheila say that he does not. The Gemara rejects one explanation of the school of Rabbi Sheila, that the agent was not told \"be a witness for me\", because a betrothal before two people is valid even if they were not told that they are witnesses. The dispute is instead this: Rav holds that being the agent strengthens the matter, and the school of Rabbi Sheila hold that since a person's agent is like himself, he is like the sender's own person. A baraita is raised against Rav, and the Gemara says that he follows another version of the dispute between Beit Shammai and Beit Hillel. Rav Acha son of Rava taught the two opinions the other way around. The Gemara rules that an agent becomes a witness, and Rav Nachman applies this to one who sends two people to betroth a woman for him.",
          hint: "If a person's agent is like himself, can the agent testify about what he was sent to do?"
        },
        learning: {
          learnerQuestion: "Can the person who carried out the act also testify that it was done?",
          coreTension: "An agent is like the one who sent him, and that seems to rule him out as a witness. But he is also the one who did the act, and that seems to make his word stronger.",
          coreMove: "The Gemara rules out the idea that the problem is a missing appointment as witness, and places the dispute in the meaning of agency itself.",
          resolution: "The halakha is that an agent becomes a witness. Rav Nachman says that when a man sends two people to betroth a woman for him, they are his agents and they are his witnesses.",
          takeaway: {
            type: "legal_principle",
            text: "The halakha is that an agent becomes a witness, so the people sent to do the act can also be the witnesses to it."
          },
          ahaMoment: "The rule that a person's agent is like himself is used here against the agent: it makes him too close to the sender to be a witness.",
          learningBlocker: "Witnesses to a betrothal do not need to be told \"you are my witnesses\". The Gemara uses this to reject its first explanation of the school of Rabbi Sheila.",
          memoryAnchor: "Two people sent: they are his agents, they are his witnesses."
        },
        lines: [
          { id: "kiddushin-043a-l41", kind: "gemara", he: "אִיתְּמַר, רַב אָמַר: שָׁלִיחַ נַעֲשֶׂה עֵד. דְּבֵי רַבִּי שֵׁילָא אָמְרִי:\nאֵין שָׁלִיחַ נַעֲשֶׂה עֵד. מַאי טַעְמָא דְּבֵי רַבִּי שֵׁילָא? אִילֵּימָא מִשּׁוּם דְּלָא אֲמַר לֵיהּ: ״הֱוֵי לִי עֵד״ –\nאֶלָּא מֵעַתָּה קִידֵּשׁ אִשָּׁה בִּפְנֵי שְׁנַיִם וְלָא אָמַר לָהֶם: ״אַתֶּם עֵדַיי״ – הָכִי נָמֵי דְּלָא הָווּ\nקִידּוּשֵׁי?",
            vilna_line: 41, en: "§ <b>It was stated</b> that <i>amora’im</i> engaged in a dispute concerning the following issue: <b>Rav says: An agent can become a witness.</b> If one was appointed as an agent to perform a certain task, he can then serve as a witness that the action was performed. <b>In the school of Rabbi Sheila they say: An agent cannot become a witness.</b> The Gemara asks: <b>What is the reason of the school of Rabbi Sheila? If we say</b> it is <b>because</b> the one who appointed him <b>did not say to</b> the agent: <b>Be a witness for me,</b> and appointed him only as an agent; <b>if that is so,</b> if one <b>betrothed a woman in the presence of two</b> people <b>and did not say to them: You are my witnesses, so too</b> would they hold <b>that it is not a betrothal?</b> It is not necessary to explicitly appoint witnesses.", en_lit: "It was stated Rav says: An agent can become a witness. In the school of Rabbi Sheila they say: An agent cannot become a witness. What is the reason of the school of Rabbi Sheila? If we say because did not say to Be a witness for me, if that is so, betrothed a woman in the presence of two and did not say to them: You are my witnesses, so too that it is not a betrothal?",
            sefaria_ref: "Kiddushin.43a.14", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l44", kind: "gemara", he: "אֶלָּא, רַב אָמַר: שָׁלִיחַ נַעֲשֶׂה עֵד – אַלּוֹמֵי קָא מְאַלֵּימְנָא לְמִילְּתֵיהּ. דְּבֵי רַבִּי שֵׁילָא אָמְרִי: אֵין שָׁלִיחַ\nנַעֲשֶׂה עֵד – כֵּיוָן דְּאָמַר מָר: ״שְׁלוּחוֹ שֶׁל אָדָם כְּמוֹתוֹ״ – הָוֵה לֵיהּ כְּגוּפֵיהּ.",
            vilna_line: 44, en: "<b>Rather,</b> the dispute is as follows. <b>Rav says: An agent can become a witness,</b> since <b>we strengthen his words</b> of testimony because he attests to a matter of which he is certain, as he is the one that performed the action. <b>In the school of Rabbi Sheila they say: An agent cannot become a witness. Since the Master said</b> that the legal status of <b>a person’s agent is like</b> that of <b>himself,</b> the agent <b>is considered like</b> the one who appointed him <b>himself.</b> Just as one cannot testify with regard to a matter that concerns himself, the same applies to one’s agent.", en_lit: "Rather, Rav says: An agent can become a witness, we strengthen his words In the school of Rabbi Sheila they say: An agent cannot become a witness. Since the Master said a person’s agent is like himself, is considered like himself.",
            sefaria_ref: "Kiddushin.43a.15", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l45", kind: "gemara", he: "מֵיתִיבִי: אָמַר לִשְׁלֹשָׁה ״צְאוּ וְקַדְּשׁוּ\nלִי הָאִשָּׁה״ – אֶחָד שָׁלִיחַ וּשְׁנַיִם עֵדִים, דִּבְרֵי בֵּית שַׁמַּאי. וּבֵית הִלֵּל אוֹמְרִים: כּוּלָּם שְׁלוּחִין הֵן, וְאֵין שָׁלִיחַ נַעֲשֶׂה עֵד. עַד\nכָּאן לָא פְּלִיגִי אֶלָּא בִּשְׁלֹשָׁה, אֲבָל בִּשְׁנַיִם – דִּבְרֵי הַכֹּל לָא!",
            vilna_line: 45, en: "<b>The Gemara raises an objection</b> from a <i>baraita</i> to the statement of Rav: If one <b>said to three</b> people: <b>Go out and betroth the woman for me,</b> then <b>one</b> of them is the <b>agent</b> for the betrothal <b>and two</b> of them serve as <b>witnesses;</b> this is <b>the statement of Beit Shammai. And Beit Hillel say: They are all</b> potential <b>agents, and</b> as <b>an agent cannot become a witness</b> none of them can be witnesses. Beit Shammai and Beit Hillel <b>disagree only with regard to</b> a case where one said this to <b>three</b> people. <b>But with regard to two</b> people, <b>all agree</b> that agents are <b>not</b> able to serve as witnesses.", en_lit: "The Gemara raises an objection said to three Go out and betroth the woman for me, one agent and two witnesses; the statement of Beit Shammai. And Beit Hillel say: They are all agents, and an agent cannot become a witness disagree only with regard to three But with regard to two all agree not",
            sefaria_ref: "Kiddushin.43a.16", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l47", kind: "gemara", he: "הוּא דְּאָמַר כִּי הַאי תַּנָּא, דְּתַנְיָא: רַבִּי נָתָן אוֹמֵר, בֵּית\nשַׁמַּאי אוֹמְרִים: שָׁלִיחַ וְעֵד אֶחָד. וּבֵית הִלֵּל אוֹמְרִים: שָׁלִיחַ וּשְׁנֵי עֵדִים. וְרַב כְּבֵית שַׁמַּאי?! אֵיפוֹךְ. וְרַב אַחָא בְּרֵיהּ דְּרָבָא\nמַתְנִי אִיפְּכָא: רַב אָמַר: אֵין שָׁלִיחַ נַעֲשֶׂה עֵד, דְּבֵי רַבִּי שֵׁילָא אָמְרִי: שָׁלִיחַ נַעֲשֶׂה עֵד. וְהִילְכְתָא: שָׁלִיחַ נַעֲשֶׂה עֵד.",
            vilna_line: 47, en: "The Gemara answers: It was <b>he,</b> Rav, <b>who said</b> his ruling <b>in accordance with</b> the opinion of <b>that <i>tanna</i>,</b> i.e., the version of Beit Shammai as presented by Rabbi Natan. <b>As it is taught</b> in a <i>baraita</i>: <b>Rabbi Natan says: Beit Shammai say</b> that <b>the agent and one witness</b> are sufficient to carry out the agency and testify, <b>and Beit Hillel say: The agent and two witnesses</b> are needed. The Gemara questions this explanation: <b>And</b> would <b>Rav</b> rule <b>in accordance with</b> the opinion of <b>Beit Shammai?</b> The Gemara answers: <b>Reverse</b> the opinions, so that it is Beit Hillel who said that the agent and one witness suffice. <b>And Rav Aḥa, son of Rava, taught</b> the dispute of the <i>amora’im</i> in the <b>opposite</b> manner. <b>Rav says: An agent cannot become a witness,</b> and <b>in the school of Rabbi Sheila they say: An agent can become a witness.</b> The Gemara concludes: <b>And the <i>halakha</i></b> is that <b>an agent can become a witness.</b>", en_lit: "he, who said in accordance with that tanna, As it is taught Rabbi Natan says: Beit Shammai say the agent and one witness and Beit Hillel say: The agent and two witnesses And Rav in accordance with Beit Shammai? Reverse And Rav Aḥa, son of Rava, taught opposite Rav says: An agent cannot become a witness, in the school of Rabbi Sheila they say: An agent can become a witness. And the halakha an agent can become a witness.",
            sefaria_ref: "Kiddushin.43a.17", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l50", kind: "gemara", he: "אָמַר רָבָא אָמַר רַב נַחְמָן: אָמַר לִשְׁנַיִם: ״צְאוּ וְקַדְּשׁוּ לִי אֶת הָאִשָּׁה״ – הֵן הֵן שְׁלוּחָיו, הֵן הֵן עֵדָיו. וְכֵן בְּגֵירוּשִׁין,",
            vilna_line: 50, en: "<b>Rava says</b> that <b>Rav Naḥman says:</b> It follows that if one <b>said to two</b> people: <b>Go and betroth the woman for me, the very same</b> people who are <b>his agents</b> for the betrothal <b>are his witnesses. And a similar</b> <i>halakha</i> is true <b>with regard to divorce:</b> If a man sent a bill of divorce to his wife with two people, they serve both as agents of delivery and as witnesses to the divorce.", en_lit: "Rava says Rav Naḥman says: said to two Go and betroth the woman for me, the very same his agents are his witnesses. And a similar with regard to divorce:",
            sefaria_ref: "Kiddushin.43a.18", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043a-l51", kind: "gemara", he: "וכן",
            vilna_line: 51, en: "",
            sefaria_ref: "Kiddushin.43a.19", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "dispute",
            label: "Rav and the school of Rabbi Sheila",
            speaker: "Rav; the school of Rabbi Sheila",
            text: "Rav said that an agent becomes a witness. The school of Rabbi Sheila say that an agent does not become a witness.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l41",
                vilnaLine: 41,
                note: "An agent becomes a witness"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l41",
                vilnaLine: 42,
                note: "The school of Rabbi Sheila"
              }
            ]
          },
          {
            id: "step-02",
            type: "proposal",
            label: "He was not appointed as a witness",
            speaker: "Gemara",
            text: "What is the reason of the school of Rabbi Sheila? Perhaps it is because he did not say to him, \"be a witness for me\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l41",
                vilnaLine: 42,
                note: "\"Be a witness for me\""
              }
            ]
          },
          {
            id: "step-03",
            type: "rejection",
            label: "Betrothal before two people",
            speaker: "Gemara",
            text: "If so, when a man betrothed a woman before two people and did not say to them \"you are my witnesses\", would that also not be a betrothal?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l41",
                vilnaLine: 43,
                note: "\"You are my witnesses\""
              }
            ]
          },
          {
            id: "step-04",
            type: "reason",
            label: "What the dispute is about",
            speaker: "Gemara",
            text: "Rather, Rav says that an agent becomes a witness because this strengthens the matter. The school of Rabbi Sheila say that he does not, because the master said that a person's agent is like himself, so he is like his own person.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l44",
                vilnaLine: 44,
                note: "It strengthens the matter"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l44",
                vilnaLine: 45,
                note: "Like his own person"
              }
            ]
          },
          {
            id: "step-05",
            type: "objection",
            label: "A baraita about three people",
            speaker: "Gemara, citing a baraita",
            text: "If he said to three people, \"go and betroth the woman for me\", Beit Shammai say that one is the agent and two are witnesses, and Beit Hillel say that they are all agents, and an agent does not become a witness. They disagree only about three people, but with two, all agree that he does not.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l45",
                vilnaLine: 45,
                note: "He said to three people"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l45",
                vilnaLine: 46,
                note: "Beit Hillel"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l45",
                vilnaLine: 47,
                note: "With two, all agree"
              }
            ]
          },
          {
            id: "step-06",
            type: "answer",
            label: "Rav follows another tanna",
            speaker: "Gemara, citing Rabbi Natan",
            text: "He says it like this tanna: Rabbi Natan says that Beit Shammai say an agent and one witness, and Beit Hillel say an agent and two witnesses.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 47,
                note: "Like this tanna"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 48,
                note: "Rabbi Natan's version"
              }
            ]
          },
          {
            id: "step-07",
            type: "clarification",
            label: "Reverse the opinions",
            speaker: "Gemara",
            text: "Would Rav follow Beit Shammai? Reverse the opinions. Rashi explains: give Beit Hillel's opinion to Beit Shammai.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 48,
                note: "Reverse them"
              }
            ]
          },
          {
            id: "step-08",
            type: "alternative",
            label: "The dispute taught the other way",
            speaker: "Rav Acha son of Rava",
            text: "He teaches the opposite: Rav said that an agent does not become a witness, and the school of Rabbi Sheila say that he does.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 49,
                note: "Rav Acha son of Rava"
              }
            ]
          },
          {
            id: "step-09",
            type: "ruling",
            label: "The halakha",
            speaker: "Gemara",
            text: "The halakha is that an agent becomes a witness.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 49,
                note: "The halakha"
              }
            ]
          },
          {
            id: "step-10",
            type: "application",
            label: "Two people sent to betroth",
            speaker: "Rava, in the name of Rav Nachman",
            text: "If he said to two people, \"go and betroth the woman for me\", they are his agents and they are his witnesses. The same is so in divorce.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l50",
                vilnaLine: 50,
                note: "They are his agents, they are his witnesses"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l50",
                vilnaLine: 50,
                note: "And so in divorce"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "A betrothal is not valid unless the witnesses were told \"you are my witnesses\".",
            correction: "The Gemara takes it as clear that a betrothal before two people is valid without this, and uses it to reject an explanation."
          }
        ],
        relatedSugyot: [
          {
            daf: "43b",
            sugyaId: "kiddushin-043b-s01",
            reason: "It continues Rav Nachman's ruling with monetary law."
          }
        ],
        visualizableElements: [
          {
            type: "person",
            item: "Two people sent to betroth a woman, who are both the agents and the witnesses"
          }
        ],
        quizSeeds: [
          {
            question: "What is the reason of the school of Rabbi Sheila for saying that an agent does not become a witness?",
            answer: "A person's agent is like himself, so the agent is like the sender's own person.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l44",
                vilnaLine: 45,
                note: "Like his own person"
              }
            ]
          },
          {
            question: "What is the halakha at the end of the discussion?",
            answer: "An agent becomes a witness.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043a-l47",
                vilnaLine: 49,
                note: "The halakha"
              }
            ]
          }
        ],
        finalRuling: "The halakha is that an agent becomes a witness.",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agent-as-witness",
          "agency",
          "testimony",
          "betrothal",
          "divorce",
          "rav",
          "school-of-rabbi-sheila",
          "rav-nachman",
          "beit-hillel",
          "beit-shammai"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "טביחה ומכירה",
        translit: "tevichah umechirah",
        en: "Slaughtering or selling a stolen animal, for which the thief pays four or five times."
      },
      {
        he: "שחוטי חוץ",
        translit: "shechutei chutz",
        en: "Offerings slaughtered outside."
      },
      {
        he: "דינא רבה ודינא זוטא",
        translit: "dina rabbah vedina zuta",
        en: "A great judgment and a small judgment. Rashi: a great punishment for the sender, or a lesser one, as someone who caused the killing."
      },
      {
        he: "שליח נעשה עד",
        translit: "shaliach na'aseh ed",
        en: "An agent becomes a witness to the act he was sent to do."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-043a-001",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 1,
        he: "ניליף מיניה. ממעילה: מה מכירה. אינה מתקיימת אלא ע\"י אחר",
        en: "\"Let us derive from it\" - from misuse. \"Just as a sale\" - does not take effect except through another person:",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l01"
        ]
      },
      {
        id: "rashi-kiddushin-043a-002",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 2,
        he: "הגנב מוכר והלוקח לוקח: אף טביחה. אפילו טבחה שליח נתחייב",
        en: "the thief sells and the buyer buys. \"So slaughter\" - even if an agent slaughtered it, the thief is liable",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l01"
        ]
      },
      {
        id: "rashi-kiddushin-043a-003",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 3,
        he: "הגנב בתשלומי ד' וה': או מכרו. לרבות אפילו שליח: תחת השור",
        en: "for the payments of four and five. \"Or sells it\" - to include even an agent. \"In place of the ox\",",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l01",
          "kiddushin-043a-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043a-004",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 4,
        he: "תחת השה. דחד מינייהו יתירה הוא ודרוש לרבות שאם מינה שליח",
        en: "\"in place of the sheep\" - one of them is extra, and it is expounded to include that if he appointed an agent",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043a-005",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 5,
        he: "תחתיו לטבוח חייב הגנב: מאי איכא",
        en: "in his place to slaughter, the thief is liable. \"What is there",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l06",
          "kiddushin-043a-l08"
        ]
      },
      {
        id: "rashi-kiddushin-043a-006",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 6,
        he: "למימר. נילף מיניה דיש שליח לדבר",
        en: "to say\" - let us derive from it that there is an agent for a matter",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l08"
        ]
      },
      {
        id: "rashi-kiddushin-043a-007",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 7,
        he: "עבירה: הוא ולא שלוחו גרסינן:",
        en: "of transgression. We read: \"he and not his agent\".",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l08"
        ]
      },
      {
        id: "rashi-kiddushin-043a-008",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 8,
        he: "ולמ\"ד אין מלמדין. ולית לן למילף",
        en: "\"And according to the one who says they do not teach\" - and we cannot derive",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-009",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 9,
        he: "ממעילה וטביחה דיש שליח לדבר",
        en: "from misuse and slaughter that there is an agent for a matter",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-010",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 10,
        he: "עבירה ומסברא אין שליח דאית לן",
        en: "of transgression, and by reasoning there is no agent, for we can",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-011",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 11,
        he: "למימר דיש לו לשמוע דברי הרב והני",
        en: "say that he should have listened to the words of the Master: then these",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-012",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 12,
        he: "ההוא ההוא מאי דריש בהו: למעוטי",
        en: "\"that\", \"that\", what does he expound from them? \"To exclude",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-013",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 13,
        he: "שנים אוחזין וכו'. שפטורין מחטאת",
        en: "two who hold\", etc. - that they are exempt from a sin-offering",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-014",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 14,
        he: "דשחוטי חוץ: ההוא ולא אנוס.",
        en: "for offerings slaughtered outside. \"'That one', and not one who was forced\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-015",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 15,
        he: "דההוא משמע שיהא בהוייתו וביישוב",
        en: "for \"that\" implies that he is in his own state and with a settled",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16"
        ]
      },
      {
        id: "rashi-kiddushin-043a-016",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 16,
        he: "דעתו: קסבר שני כתובים הבאים",
        en: "mind. \"He holds that two verses that come",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l16",
          "kiddushin-043a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-043a-017",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 17,
        he: "כאחד מלמדים. ויליף ממעילה",
        en: "as one do teach\" - and he derives from misuse",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-043a-018",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 18,
        he: "וטביחה דיש שליח לדבר עבירה",
        en: "and slaughter that there is an agent for a matter of transgression,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-043a-019",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 19,
        he: "והני ההוא דריש להו חד למעוטי",
        en: "and these mentions of \"that\" he expounds, one to exclude",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-043a-020",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 20,
        he: "שנים אוחזים וחד למעוטי אנוס",
        en: "two who hold and one to exclude one who was forced,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-043a-021",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 21,
        he: "ולית ליה דרשה דהוא ההוא: מכלל",
        en: "and he does not have the exposition of \"he\", \"that\". \"It follows",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l25",
          "kiddushin-043a-l29"
        ]
      },
      {
        id: "rashi-kiddushin-043a-022",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 22,
        he: "דת\"ק כו'. בתמיה: דינא רבה",
        en: "that the first tanna\", etc. - in astonishment. \"A great judgment",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l29"
        ]
      },
      {
        id: "rashi-kiddushin-043a-023",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 23,
        he: "ודינא זוטא איכא בינייהו. לשמאי",
        en: "and a small judgment is between them\" - for Shammai",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l29"
        ]
      },
      {
        id: "rashi-kiddushin-043a-024",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 24,
        he: "מיחייב בדינא רבה בעונש גדול",
        en: "he is liable to a great judgment, to a great punishment,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l29"
        ]
      },
      {
        id: "rashi-kiddushin-043a-025",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 25,
        he: "ולת\"ק לא מיענש כולי האי כהורג",
        en: "and for the first tanna he is not punished so much, as the killer",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l29"
        ]
      },
      {
        id: "rashi-kiddushin-043a-026",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 26,
        he: "עצמו אלא כגורם: ואדוני יואב.",
        en: "himself, but as one who causes it. \"And my lord Yoav\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l29",
          "kiddushin-043a-l32"
        ]
      },
      {
        id: "rashi-kiddushin-043a-027",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 27,
        he: "זהו מרד שקראו אדון בפני המלך:",
        en: "this is a rebellion, that he called him \"lord\" before the king.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l32"
        ]
      },
      {
        id: "rashi-kiddushin-043a-028",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 28,
        he: "אם ת\"ל. דהאי חייב דקאמר שמאי",
        en: "\"If you say\" - that this \"liable\" that Shammai said,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-043a-029",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 29,
        he: "בדיני אדם קאמר ויליף ממעילה",
        en: "he said of human law, and he derives from misuse",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-043a-030",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 30,
        he: "וטביחה וקסבר שני כתובים הבאים",
        en: "and slaughter, and holds that two verses that come",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-043a-031",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 31,
        he: "כאחד כו' אפ\"ה מודה הוא באומר",
        en: "as one, etc.: even so he concedes about one who says,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l37"
        ]
      },
      {
        id: "rashi-kiddushin-043a-032",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 32,
        he: "כו' הואיל ונהנה שליח זה: שליח",
        en: "etc., since this agent had the benefit. \"An agent",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l37",
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-033",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 33,
        he: "נעשה עד. בין לקידושין בין ששלח",
        en: "becomes a witness\" - whether for betrothal or where he sent",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-034",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 34,
        he: "ממון לבעל חובו מצטרף שליח עם",
        en: "money to his creditor, the agent joins with a",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-035",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 35,
        he: "עד להיות שנים או אם שניהם",
        en: "witness to be two; or if the two of them",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-036",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 36,
        he: "שלוחים היו ביחד שניהם מעידים",
        en: "were agents together, the two of them testify",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-037",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 37,
        he: "בדבר: ה\"נ דלא הוו קידושי. הרי",
        en: "to the matter. \"So too that it is not a betrothal\" - after all, they",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-038",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 38,
        he: "ראו וכי אמרינן בסנהדרין (דף כט.)",
        en: "saw it; and when we say in Sanhedrin (29a)",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-039",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 39,
        he: "צריך שיאמר אתם עדיי ה\"מ בעדי",
        en: "that he must say \"you are my witnesses\", that is about witnesses",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-040",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 40,
        he: "הודאה שפעמים שאדם מודה לתובעו",
        en: "to an admission, for sometimes a person admits to one who claims",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-041",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 41,
        he: "מנה ואומר הדין עמך מפני שרוצה",
        en: "a maneh from him and says \"the law is with you\", because he wants",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-042",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 42,
        he: "להשתיקו מעליו עד לאחר זמן ואע\"פ",
        en: "to quiet him until some time later, even though",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-043",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 43,
        he: "שאינו חייב לו כלום לפיכך אין השומע",
        en: "he owes him nothing; therefore one who hears it cannot",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-044",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 44,
        he: "יכול להעיד בפני הודה עד שיאמר",
        en: "testify \"he admitted before me\" until he says",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41"
        ]
      },
      {
        id: "rashi-kiddushin-043a-045",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 45,
        he: "אתם עדי אבל בעלמא לא: אלומי",
        en: "\"you are my witnesses\"; but in general, no. \"They surely",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l41",
          "kiddushin-043a-l44"
        ]
      },
      {
        id: "rashi-kiddushin-043a-046",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 46,
        he: "אלמוה למילתא. דעדות כשעשה",
        en: "strengthened the matter\" - of the testimony, when he did",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l44"
        ]
      },
      {
        id: "rashi-kiddushin-043a-047",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 47,
        he: "הדבר ע\"י השליח: הוא דאמר.",
        en: "the thing through the agent. \"He is the one who says\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l44",
          "kiddushin-043a-l47"
        ]
      },
      {
        id: "rashi-kiddushin-043a-048",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 48,
        he: "רב: שליח ועד אחד. יכולין להעיד",
        en: "Rav. \"An agent and one witness\" - they can testify",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l47"
        ]
      },
      {
        id: "rashi-kiddushin-043a-049",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 49,
        he: "על הדבר: איפוך. דב\"ה לב\"ש:",
        en: "to the matter. \"Reverse it\" - Beit Hillel's to Beit Shammai.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l47"
        ]
      },
      {
        id: "rashi-kiddushin-043a-050",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 50,
        he: "מתני איפכא. לפלוגתא דאמוראי:",
        en: "\"Teaches the opposite\" - for the dispute of the amoraim.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l47"
        ]
      },
      {
        id: "rashi-kiddushin-043a-051",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 51,
        he: "והלכתא שליח נעשה עד גרסי': הן הן",
        en: "We read: \"And the halakha is that an agent becomes a witness\". \"They themselves are",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l47",
          "kiddushin-043a-l50"
        ]
      },
      {
        id: "rashi-kiddushin-043a-052",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 52,
        he: "עדיו. דשליח נעשה עד: וכן בגרושין.",
        en: "his witnesses\" - for an agent becomes a witness. \"And so in divorce\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l50"
        ]
      },
      {
        id: "rashi-kiddushin-043a-053",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 53,
        he: "אם שלח גט לאשתו ע\"י שנים:",
        en: "if he sent a bill of divorce to his wife through two people.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l50"
        ]
      },
      {
        id: "rashi-kiddushin-043a-054",
        sourceType: "rashi",
        daf: "43a",
        vilnaLine: 54,
        he: "וכן",
        en: "Catchword: 'And so' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043a-l51"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
  // KIDDUSHIN 43b
  "43b": {
    canonicalRef: "Kiddushin 43b",
    daf: "43b",
    summary: "The amud extends to monetary law the ruling that two agents are also the witnesses, and explains why betrothal, divorce and monetary law each had to be stated. In monetary law the agents could have an interest in their testimony, so the Gemara asks what the ruling holds about repaying a loan before witnesses. It adds that now that the Sages instituted the oath of heset, the agents swear that they gave the money, the lender swears that he did not take it, and the borrower pays the lender. The second topic is a betrothed young woman's bill of divorce. The mishna says that she and her father may receive it, and Rabbi Yehuda says that only her father may. Reish Lakish and Rabbi Yochanan differ on whether the same dispute applies to betrothal. A reason is given for Rabbi Yochanan's view, and an objection to it from ma'amar begins at the foot of the amud.",
    sugyot: [
      {
        id: "kiddushin-043b-s01",
        canonicalRef: "Kiddushin 43b",
        daf: "43b",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-043b-l01a",
          endLineId: "kiddushin-043b-l12",
          startVilnaLine: 1,
          endVilnaLine: 14
        },
        display: {
          title: "Two agents as witnesses in monetary law",
          whats: "The ruling that two agents are also the witnesses is applied to monetary law. Rashi's case is a man who sent a debt to his lender through two people. The Gemara explains why betrothal, divorce and monetary law all had to be stated. In betrothal the two come to make her forbidden. In divorce one might suspect that an agent has set his eyes on her, but a woman cannot belong to two. In money, the two might divide it between them. The Gemara then asks what the ruling holds about a loan. If a loan made before witnesses must be repaid before witnesses, the agents have an interest in their testimony, so the ruling must hold that it need not be, and the agents could have said that they returned the money to the borrower. But now that the Sages instituted the oath of heset, the agents and the lender swear, and the borrower pays the lender.",
          hint: "What could two agents gain by saying that they delivered the money when they did not?"
        },
        learning: {
          learnerQuestion: "Can the two people sent to repay a loan be believed when they say that they gave the money to the lender?",
          coreTension: "The agents were there and can say what happened. But they were holding someone else's money, and what they say decides whether they owe it.",
          coreMove: "The Gemara asks what the agents could have said instead. If they could simply say \"we returned it to the borrower\", then nothing pushes them to say \"we paid the lender\", and they can be believed.",
          resolution: "At first the agents are believed, on the view that a loan made before witnesses need not be repaid before witnesses. Now that the Sages instituted the oath of heset, the agents swear that they gave it, the lender swears that he did not take it, and the borrower pays the lender.",
          takeaway: {
            type: "legal_principle",
            text: "People who have an interest in what they say are not ordinary witnesses. Whether the agents have such an interest depends on what else they could have said."
          },
          ahaMoment: "An oath that the Sages added changes the outcome. Rashi explains that the agents would now have to swear if they said that they returned the money, so they have an interest in their testimony.",
          learningBlocker: "When the Gemara asks about repaying, its question is whether the agents stand to lose something by giving a different answer.",
          memoryAnchor: "\"We returned it to the borrower\": because they could say this, they are believed when they say \"we paid the lender\"."
        },
        lines: [
          { id: "kiddushin-043b-l01a", kind: "gemara", he: "וְכֵן בְּדִינֵי מָמוֹנוֹת.",
            vilna_line: 1, en: "<b>And a similar</b> <i>halakha</i> applies <b>with regard to</b> cases of <b>monetary law.</b> If one appoints agents to perform a transaction for him, e.g., paying a debt to his creditor, they can testify that he has paid.", en_lit: "And a similar with regard to monetary law.",
            sefaria_ref: "Kiddushin.43b.1", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l01b", kind: "gemara", he: "וּצְרִיכָא דְּאִי אַשְׁמְעִינַן\nבְּקִידּוּשִׁין – מִשּׁוּם דִּלְמֵיסְרַהּ קָאָתֵי, אֲבָל גֵּירוּשִׁין –\nנֵיחוּשׁ שֶׁמָּא עֵינָיו נָתַן בָּהּ.",
            vilna_line: 1, en: "The Gemara comments: <b>And</b> it is <b>necessary</b> for Rav Naḥman to teach this <i>halakha</i> in each of these legal domains, <b>as had he taught us</b> this <i>halakha</i> <b>only in</b> the case of <b>betrothal</b> one could say that the agents can serve as witnesses <b>because</b> they <b>are coming to render her forbidden</b> to everyone else, and therefore there is no reason to suspect them of lying, as their testimony renders her forbidden to them as well. <b>But</b> with regard to <b>divorce, we should be concerned</b> that <b>perhaps</b> the agent <b>cast his eyes upon her</b> and is testifying falsely so that he can marry her.", en_lit: "And necessary as had he taught us only in betrothal because are coming to render her forbidden But divorce, we should be concerned perhaps cast his eyes upon her",
            sefaria_ref: "Kiddushin.43b.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l03", kind: "gemara", he: "וְאִי אַשְׁמְעִינַן\nגֵּירוּשִׁין – מִשּׁוּם דְּאִיתְּתָא לְבֵי תְרֵי לָא חַזְיָא,\nאֲבָל מָמוֹנָא – אֵימָא: הָנֵי מִיפְלָג פָּלְגִי. צְרִיכִי.",
            vilna_line: 3, en: "<b>And had</b> Rav Naḥman <b>taught us</b> this <i>halakha</i> only in the case of <b>divorce,</b> it could have been said that the agents are not suspected of lying <b>because a woman is not fit for</b> marrying <b>two</b> people, and since they testify as a pair there is no concern that they both might have designs upon her. <b>But</b> with regard to <b>money,</b> one might <b>say</b> that <b>these</b> two can <b>divide</b> it between them, and perhaps they never paid the debt but kept the money themselves. Therefore, all the examples <b>are necessary.</b>", en_lit: "And had taught us divorce, because a woman is not fit for two But money, say these divide are necessary.",
            sefaria_ref: "Kiddushin.43b.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l06", kind: "gemara", he: "מַאי קָסָבַר? אִי קָסָבַר הַמַּלְוֶה חֲבֵירוֹ בְּעֵדִים\nצָרִיךְ לְפוֹרְעוֹ בְּעֵדִים – הָנֵי נוֹגְעִים בְּעֵדוּת\nנִינְהוּ, דְּאִי אָמְרִי: ״לָא פְּרַעְנֵיהּ״ אָמַר לְהוּ: ״פְּרָעוּנִי״!",
            vilna_line: 6, en: "The Gemara asks: <b>What does</b> Rav Naḥman <b>hold? If he holds</b> that in the case of <b>one who lends</b> money to <b>another in</b> the presence of <b>witnesses,</b> the debtor <b>must repay him in</b> the presence of <b>witnesses,</b> then <b>these</b> agents <b>are affected by their testimony. As, if they say: We did not repay him</b> but returned the money to the one who appointed us, then the one who appointed them will <b>say to them: Pay me</b> back the money I gave you to repay the debt. The agents are considered as the debtors of the one who appointed them, as they took money from him. They would not be deemed credible to state that they returned the money to the one who appointed them, as they do not have witnesses that they did so. Consequently, they have a financial incentive to testify falsely that they fulfilled their agency and repaid the debt.", en_lit: "What does hold? If he holds one who lends another in witnesses, must repay him in witnesses, these are affected by their testimony. As, if they say: We did not repay him say to them: Pay me",
            sefaria_ref: "Kiddushin.43b.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l09", kind: "gemara", he: "אֶלָּא לְעוֹלָם קָסָבַר: הַמַּלְוֶה אֶת חֲבֵירוֹ\nבְּעֵדִים אֵין צָרִיךְ לְפוֹרְעוֹ בְּעֵדִים, וּמִגּוֹ דְּיָכְלִי לְמֵימַר:\n״אַהְדְּרִינְהוּ לְלֹוֶה״, יְכוֹלִין לְמֵימַר: ״פְּרַעְנֵיהּ לְמַלְוֶה״.",
            vilna_line: 9, en: "<b>Rather,</b> Rav Naḥman <b>actually holds</b> that in the case of <b>one who lends</b> money to <b>another in</b> the presence of <b>witnesses,</b> the debtor <b>does not need to repay him in</b> the presence of <b>witnesses. And since</b> the agents <b>are able to say: We returned</b> the money <b>to the debtor,</b> even without there being witnesses to substantiate their claim, <b>they can</b> also be deemed credible <b>to say: We repaid the creditor,</b> as they have no financial incentive to lie.", en_lit: "Rather, actually holds one who lends another in witnesses, does not need to repay him in witnesses. And since are able to say: We returned to the debtor, they can to say: We repaid the creditor,",
            sefaria_ref: "Kiddushin.43b.5", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l12", kind: "gemara", he: "וְהַשְׁתָּא דְּתַקּוּן רַבָּנַן שְׁבוּעַת הֶיסֵּת – מִשְׁתַּבְעִי\nהָנֵי עֵדִים דְּיָהֵיבְנָא לֵיהּ, וּמִשְׁתְּבַע מַלְוֶה דְּלָא\nשָׁקֵיל לֵיהּ, וּפָרַע לֵיהּ לֹוֶה לְמַלְוֶה.",
            vilna_line: 12, en: "The Gemara comments: <b>And now,</b> since the time of Rav Naḥman, <b>when the Sages instituted an oath of inducement,</b> an oath instituted by the Sages in a case where a defendant completely denies a claim, these witnesses are affected by their testimony. If they were to claim that they returned the money to the one who appointed them, they would be required to take an oath of inducement to that effect. Consequently, they have an incentive to lie and claim that they fulfilled their agency and repaid the loan. Therefore, their testimony that they fulfilled their agency is not deemed credible. Instead, <b>these witnesses take an oath</b> in court <b>that they gave</b> the money <b>to him,</b> i.e., the lender, <b>and</b> the <b>lender</b> in turn <b>takes an oath that he did not take</b> the money owed to him, <b>and</b> then <b>the debtor pays the lender</b> his debt a second time, as the Sages ruled in similar cases.", en_lit: "And now, when the Sages instituted an oath of inducement, these witnesses take an oath that they gave to him, and lender takes an oath that he did not take and the debtor pays the lender",
            sefaria_ref: "Kiddushin.43b.6", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "ruling",
            label: "Monetary law too",
            speaker: "Rav Nachman (continued from 43a)",
            text: "The same is so in monetary law. Rashi explains: if he sent a debt to the lender through two people.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l01a",
                vilnaLine: 1,
                note: "And so in monetary law"
              }
            ]
          },
          {
            id: "step-02",
            type: "reason",
            label: "Why divorce had to be stated",
            speaker: "Gemara",
            text: "If we had been told only about betrothal, we might say it is because they come to make her forbidden. But in divorce we might be concerned that he has set his eyes on her.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l01b",
                vilnaLine: 2,
                note: "They come to make her forbidden"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l01b",
                vilnaLine: 3,
                note: "He has set his eyes on her"
              }
            ]
          },
          {
            id: "step-03",
            type: "reason",
            label: "Why monetary law had to be stated",
            speaker: "Gemara",
            text: "If we had been told only about divorce, we might say it is because a woman is not fit for two. But with money, say that these two divide it. So all of them are needed.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l03",
                vilnaLine: 4,
                note: "Not fit for two"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l03",
                vilnaLine: 5,
                note: "They divide it"
              }
            ]
          },
          {
            id: "step-04",
            type: "question",
            label: "What does he hold about repaying?",
            speaker: "Gemara",
            text: "If he holds that one who lends to another before witnesses must be repaid before witnesses, these agents are affected by their testimony, for if they say \"we did not pay him\", he will say to them, \"pay me\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l06",
                vilnaLine: 6,
                note: "What does he hold?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l06",
                vilnaLine: 8,
                note: "\"Pay me\""
              }
            ]
          },
          {
            id: "step-05",
            type: "resolution",
            label: "No witnesses are needed for repaying",
            speaker: "Gemara",
            text: "Rather, he holds that one who lends to another before witnesses need not be repaid before witnesses. Since they can say \"we returned it to the borrower\", they can say \"we paid it to the lender\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l09",
                vilnaLine: 10,
                note: "Not before witnesses"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l09",
                vilnaLine: 11,
                note: "\"We returned it to the borrower\""
              }
            ]
          },
          {
            id: "step-06",
            type: "ruling",
            label: "After the oath of heset",
            speaker: "Gemara",
            text: "Now that the Sages instituted the oath of heset, these witnesses swear \"we gave it to him\", the lender swears that he did not take it, and the borrower pays the lender.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l12",
                vilnaLine: 12,
                note: "The oath of heset"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l12",
                vilnaLine: 13,
                note: "The lender swears"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l12",
                vilnaLine: 14,
                note: "The borrower pays"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043a-s03"
        ],
        prerequisiteKnowledge: [
          "Background from the previous amud (43a): Rav Nachman said that if a man tells two people to betroth a woman for him, they are his agents and they are his witnesses, and that the same is so in divorce."
        ],
        misconceptions: [
          {
            misconception: "Today, the two agents' word that they paid the lender ends the matter.",
            correction: "The Gemara says that now that the Sages instituted the oath of heset, both the agents and the lender swear, and the borrower pays the lender."
          }
        ],
        relatedSugyot: [
          {
            daf: "43a",
            sugyaId: "kiddushin-043a-s03",
            reason: "It gives the ruling that two agents are also the witnesses, for betrothal and divorce."
          }
        ],
        visualizableElements: [
          {
            type: "sequence",
            item: "A borrower hands money to two agents, the agents swear that they gave it, the lender swears that he did not take it, and the borrower pays the lender"
          }
        ],
        quizSeeds: [
          {
            question: "Why might one have thought that two agents are believed about divorce but not about money?",
            answer: "A woman is not fit for two, but two people can divide money between them.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l03",
                vilnaLine: 4,
                note: "Not fit for two"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l03",
                vilnaLine: 5,
                note: "They divide it"
              }
            ]
          },
          {
            question: "What happens now that the Sages instituted the oath of heset?",
            answer: "The agents swear that they gave the money, the lender swears that he did not take it, and the borrower pays the lender.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l12",
                vilnaLine: 12,
                note: "The oath of heset"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l12",
                vilnaLine: 14,
                note: "The borrower pays"
              }
            ]
          }
        ],
        finalRuling: "Now that the Sages instituted the oath of heset, the agents swear that they gave the money to the lender, the lender swears that he did not take it, and the borrower pays the lender.",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "agent-as-witness",
          "monetary-law",
          "oath-of-heset",
          "interested-witnesses",
          "repaying-a-loan",
          "divorce",
          "betrothal"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-043b-s02",
        canonicalRef: "Kiddushin 43b",
        daf: "43b",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-043b-l14",
          endLineId: "kiddushin-043b-l28",
          startVilnaLine: 14,
          endVilnaLine: 28
        },
        display: {
          title: "Who receives a betrothed young woman's divorce and betrothal?",
          whats: "A mishna teaches that a betrothed young woman and her father may receive her bill of divorce. Rabbi Yehuda says that two hands do not acquire as one, and only her father receives it. Reish Lakish says that the same dispute applies to betrothal. Rabbi Yochanan says that the dispute is only about divorce, and that in betrothal all agree that it is her father and not she. Rabbi Yosei son of Rabbi Chanina explains Rabbi Yochanan's view according to the Rabbis: by divorce she brings herself into her father's authority, so either may receive it, but by betrothal she removes herself from her father's authority, so it is her father and not she. The Gemara begins to object from ma'amar, in which she also removes herself from her father's authority.",
          hint: "Why might a young woman be able to receive her own bill of divorce but not her own betrothal?"
        },
        learning: {
          learnerQuestion: "While a young woman is in her father's authority, can she act for herself in divorce and in betrothal?",
          coreTension: "The mishna gives both her and her father a hand in her divorce. It is not clear whether betrothal works the same way, since the effect on her father's authority is the opposite.",
          coreMove: "Rabbi Yosei son of Rabbi Chanina separates the two acts by their direction: divorce brings her into her father's authority, and betrothal takes her out of it.",
          resolution: "Reish Lakish and Rabbi Yochanan remain in dispute on this amud, and an objection to the reason given for Rabbi Yochanan has just begun.",
          takeaway: {
            type: "conceptual",
            text: "An act that returns her to her father's authority and an act that takes her out of it need not follow the same rule."
          },
          ahaMoment: "Rashi explains that, in divorce, her father is also content that she receive it, since it brings her back into his authority.",
          learningBlocker: "The mishna's words \"she and her father\" do not mean that both must receive it together. Rashi explains: either she or her father.",
          memoryAnchor: "Divorce brings her in, betrothal takes her out."
        },
        lines: [
          { id: "kiddushin-043b-l14", kind: "gemara", he: "הָאִישׁ\nמְקַדֵּשׁ אֶת בִּתּוֹ. תְּנַן הָתָם: נַעֲרָה הַמְאוֹרָסָה –\nהִיא וְאָבִיהָ מְקַבְּלִין אֶת גִּיטָּהּ. אָמַר רַבִּי יְהוּדָה:\nאֵין שְׁתֵּי יָדַיִם זוֹכוֹת כְּאֶחָד, אֶלָּא אָבִיהָ\nמְקַבֵּל אֶת גִּיטָּהּ. וְכֹל שֶׁאֵין יְכוֹלָה לִשְׁמוֹר אֶת\nגִּיטָּהּ – אֵין יְכוֹלָה לְהִתְגָּרֵשׁ.",
            vilna_line: 14, en: "§ The mishna teaches that <b>a man can betroth his daughter</b> to a man when she is a young woman. <b>We learned</b> in a mishna <b>there</b> (<i>Gittin</i> 64b): With regard to <b>a betrothed young woman, she and her father</b> are each eligible to <b>receive her bill of divorce. Rabbi Yehuda said: Two hands do not</b> have the right to <b>acquire</b> an item on behalf of one person <b>as one.</b> If the young woman is able to acquire an item on her own, her father cannot receive her bill of divorce. Conversely, if she is not able to acquire an item on her own, only her father can receive the bill of divorce. <b>Rather, her father</b> alone <b>receives her bill of divorce</b> on her behalf. The mishna states another principle: <b>And any</b> female <b>who is unable to safeguard her bill of divorce,</b> either due to her young age or mental incompetence, <b>is unable to be divorced,</b> since a bill of divorce is effective only for one who understands the severing of ties that a divorce engenders.", en_lit: "a man can betroth his daughter We learned there a betrothed young woman, she and her father receive her bill of divorce. Rabbi Yehuda said: Two hands do not acquire as one. Rather, her father receives her bill of divorce And any who is unable to safeguard her bill of divorce, is unable to be divorced,",
            sefaria_ref: "Kiddushin.43b.7", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l19", kind: "gemara", he: "אָמַר רֵישׁ לָקִישׁ:\nכְּמַחְלוֹקֶת לְגֵירוּשִׁין, כָּךְ מַחְלוֹקֶת לְקִידּוּשִׁין.\nוְרַבִּי יוֹחָנָן אָמַר: מַחְלוֹקֶת לְגֵירוּשִׁין, אֲבָל\nלְקִידּוּשִׁין – דִּבְרֵי הַכֹּל אָבִיהָ וְלֹא הִיא.",
            vilna_line: 19, en: "<b>Reish Lakish says: Just as</b> there is <b>a dispute with regard to divorce,</b> as to whether both a young woman and her father can accept her bill of divorce or only the father can do so, <b>so too</b> there is <b>a dispute with regard to betrothal. And Rabbi Yoḥanan says: The dispute is with regard to divorce, but</b> with regard to <b>betrothal everyone agrees</b> that <b>her father</b> has the right to accept it <b>but not her.</b>", en_lit: "Reish Lakish says: Just as a dispute with regard to divorce, so too a dispute with regard to betrothal. And Rabbi Yoḥanan says: The dispute is with regard to divorce, but betrothal everyone agrees her father but not her.",
            sefaria_ref: "Kiddushin.43b.8", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l22", kind: "gemara", he: "וְאָמַר\nרַבִּי יוֹסֵי בְּרַבִּי חֲנִינָא: מַאי טַעְמֵיהּ דְּרַבִּי יוֹחָנָן\nאַלִּיבָּא דְּרַבָּנַן? גֵּירוּשִׁין, דְּמַכְנֶסֶת עַצְמָהּ לִרְשׁוּת\nאָבִיהָ – בֵּין הִיא וּבֵין אָבִיהָ. קִידּוּשִׁין, דְּמַפְקַעַת\nעַצְמָהּ מֵרְשׁוּת אָבִיהָ – אָבִיהָ וְלֹא הִיא.",
            vilna_line: 22, en: "<b>And Rabbi Yosei, son of Rabbi Ḥanina, said: What is the reason of Rabbi Yoḥanan, in accordance with</b> the opinion <b>of the Rabbis,</b> that there is a distinction between divorce and betrothal? In the case of <b>divorce, when she brings herself</b> back <b>into her father’s authority</b> by means of the bill of divorce, it is considered as though the father has obtained the bill of divorce via his daughter, and therefore <b>either she or her father</b> can receive it. In the case of <b>betrothal, where she removes herself from her father’s authority,</b> she cannot do this by herself. Consequently, only <b>her father</b> can accept the betrothal, <b>but not her.</b>", en_lit: "And Rabbi Yosei, son of Rabbi Ḥanina, said: What is the reason of Rabbi Yoḥanan, in accordance with of the Rabbis, divorce, when she brings herself into her father’s authority either she or her father betrothal, where she removes herself from her father’s authority, her father but not her.",
            sefaria_ref: "Kiddushin.43b.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l26", kind: "gemara", he: "וַהֲרֵי\nמַאֲמָר, דְּמַפְקַעַת עַצְמָהּ מֵרְשׁוּת אָבִיהָ, וּתְנַן:",
            vilna_line: 26, en: "The Gemara asks: <b>But isn’t there</b> the case of <b>levirate betrothal,</b> where the <i>yevama</i> <b>removes herself from her father’s authority, and</b> yet <b>we learned</b> in a <i>baraita</i>:", en_lit: "But isn’t there levirate betrothal, removes herself from her father’s authority, and we learned",
            sefaria_ref: "Kiddushin.43b.10", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-043b-l28", kind: "gemara", he: "קטנה",
            vilna_line: 28, en: "",
            sefaria_ref: "Kiddushin.43b.11", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "quotation",
            label: "The words of the mishna",
            speaker: "Mishnah",
            text: "\"A man betroths his daughter.\" The Gemara cites these words and turns to a mishna taught elsewhere.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l14",
                vilnaLine: 14,
                note: "A man betroths his daughter"
              }
            ]
          },
          {
            id: "step-02",
            type: "case",
            label: "A betrothed young woman's bill of divorce",
            speaker: "Mishnah, cited by the Gemara",
            text: "A betrothed young woman: she and her father receive her bill of divorce.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l14",
                vilnaLine: 16,
                note: "She and her father"
              }
            ]
          },
          {
            id: "step-03",
            type: "dispute",
            label: "Two hands do not acquire as one",
            speaker: "Rabbi Yehuda",
            text: "Two hands do not acquire as one; rather, her father receives her bill of divorce.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l14",
                vilnaLine: 17,
                note: "Two hands"
              }
            ]
          },
          {
            id: "step-04",
            type: "ruling",
            label: "One who cannot guard her bill of divorce",
            speaker: "Mishnah, cited by the Gemara",
            text: "Anyone who cannot guard her bill of divorce cannot be divorced.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l14",
                vilnaLine: 18,
                note: "Guarding the bill of divorce"
              }
            ]
          },
          {
            id: "step-05",
            type: "position",
            label: "The same dispute in betrothal",
            speaker: "Reish Lakish",
            text: "As the dispute is about divorce, so the dispute is about betrothal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l19",
                vilnaLine: 20,
                note: "Reish Lakish"
              }
            ]
          },
          {
            id: "step-06",
            type: "position",
            label: "In betrothal, all agree",
            speaker: "Rabbi Yochanan",
            text: "The dispute is about divorce, but in betrothal all agree that it is her father and not she.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l19",
                vilnaLine: 21,
                note: "Rabbi Yochanan"
              }
            ]
          },
          {
            id: "step-07",
            type: "reason",
            label: "Into his authority or out of it",
            speaker: "Rabbi Yosei son of Rabbi Chanina",
            text: "What is Rabbi Yochanan's reason according to the Rabbis? By divorce she brings herself into her father's authority, so either she or her father may receive it. By betrothal she removes herself from her father's authority, so it is her father and not she.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l22",
                vilnaLine: 24,
                note: "Divorce"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l22",
                vilnaLine: 25,
                note: "Betrothal"
              }
            ]
          },
          {
            id: "step-08",
            type: "objection",
            label: "What about ma'amar?",
            speaker: "Gemara",
            text: "In ma'amar she removes herself from her father's authority, and we learned a source about it. The source is quoted on the next amud.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l26",
                vilnaLine: 27,
                note: "Ma'amar"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Rabbi Yochanan holds that a young woman cannot receive her own bill of divorce.",
            correction: "According to Rabbi Yochanan, the dispute about divorce remains, and according to the Rabbis either she or her father may receive it. It is in betrothal that he says all agree that it is her father and not she."
          }
        ],
        relatedSugyot: [
          {
            daf: "44a",
            sugyaId: "kiddushin-044a-s01",
            reason: "It quotes the source about ma'amar and revises the reason given here."
          },
          {
            daf: "44b",
            sugyaId: "kiddushin-044b-s01",
            reason: "It asks whether a young woman can appoint an agent to receive her bill of divorce."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "A young woman returning to her father's house through divorce, beside a young woman leaving his authority through betrothal"
          }
        ],
        quizSeeds: [
          {
            question: "What does Rabbi Yehuda say about a betrothed young woman's bill of divorce?",
            answer: "Two hands do not acquire as one; her father receives it.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l14",
                vilnaLine: 17,
                note: "Two hands"
              }
            ]
          },
          {
            question: "How does Rabbi Yosei son of Rabbi Chanina distinguish betrothal from divorce, according to the Rabbis?",
            answer: "By divorce she brings herself into her father's authority, and by betrothal she removes herself from it.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l22",
                vilnaLine: 24,
                note: "Divorce"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-043b-l22",
                vilnaLine: 25,
                note: "Betrothal"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "intermediate",
        alternateAngles: [],
        topicTags: [
          "naarah",
          "betrothal",
          "divorce",
          "fathers-authority",
          "maamar",
          "rabbi-yehuda",
          "reish-lakish",
          "rabbi-yochanan"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "נוגעים בעדות",
        translit: "nog'im be'edut",
        en: "Affected by their testimony: people who have a stake in what they testify."
      },
      {
        he: "שבועת היסת",
        translit: "shevuat heset",
        en: "An oath instituted by the Sages. Rashi: they imposed it even on one who does not admit part of the claim."
      },
      {
        he: "נערה המאורסה",
        translit: "na'arah hame'orasah",
        en: "A betrothed young woman who is not yet married."
      },
      {
        he: "גט",
        translit: "get",
        en: "A bill of divorce."
      },
      {
        he: "מאמר",
        translit: "ma'amar",
        en: "Rashi: the betrothal by which a yavam betroths his yevama."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-043b-001",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 1,
        he: "וכן בדיני ממונות. אם שלח חוב למלוה ע\"י שנים: דלמיסרה קאתי.",
        en: "\"And so in monetary law\" - if he sent a debt to the lender through two people. \"They come to make her forbidden\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l01a",
          "kiddushin-043b-l01b"
        ]
      },
      {
        id: "rashi-kiddushin-043b-002",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 2,
        he: "הלכך מה להם לאוסרה עליהם ועל כל העולם בשקר: דאיתתא לבי",
        en: "so why would they make her forbidden to them and to the whole world by a lie? \"For a woman is not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l01b",
          "kiddushin-043b-l03"
        ]
      },
      {
        id: "rashi-kiddushin-043b-003",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 3,
        he: "תרי לא חזיא. וכיון דתרי נינהו לא משקרי: מאי קסבר. ר\"נ",
        en: "fit for two\" - and since they are two, they do not lie. \"What does he hold\" - Rav Nachman,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l03",
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-004",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 4,
        he: "דאמר וכן בדיני ממונות: אי קסבר המלוה את חבירו בעדים צריך",
        en: "who said \"and so in monetary law\". \"If he holds that one who lends to another before witnesses must",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-005",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 5,
        he: "לפורעו בעדים. ואין נאמן לומר",
        en: "be repaid before witnesses\" - and [the borrower] is not believed when he says",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-006",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 6,
        he: "פרעתי היכי מהימני לומר נתננום",
        en: "\"I repaid\", how are [the agents] believed when they say \"we gave it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-007",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 7,
        he: "למלוה הרי נוגעים בעדותם הן:",
        en: "to the lender\"? They are affected by their own testimony:",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-008",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 8,
        he: "דאי לא. שאם לא יאמרו מעידין",
        en: "\"For if not\" - for if they do not say \"we testify",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-009",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 9,
        he: "אנו שקבלם המלוה אמר להן לוה",
        en: "that the lender received it\", the borrower says to them,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-010",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 10,
        he: "פרעוני מה שמסרתי לכם דפעמים",
        en: "\"repay me what I handed to you\", for sometimes",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-043b-011",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 11,
        he: "שמסרו להם בעדים: אהדרינהו",
        en: "he handed it to them before witnesses. \"We returned it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l06",
          "kiddushin-043b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-043b-012",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 12,
        he: "ללוה. למשלח ואין עליהם אפי'",
        en: "to the borrower\" - to the one who sent them, and they do not even have",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-043b-013",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 13,
        he: "שבועה שהרי אין הודאה במקצת כאן:",
        en: "an oath to take, for there is no partial admission here.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-043b-014",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 14,
        he: "יכלי למימר. נמי יהיב יהבינא למלוה",
        en: "\"They can say\" - as well: \"we gave it to the lender\",",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-043b-015",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 15,
        he: "ודבריהן קיימין ובתורת עדות",
        en: "and their words stand, and as testimony,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l09"
        ]
      },
      {
        id: "rashi-kiddushin-043b-016",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 16,
        he: "שאינם נוגעין בעדותן: והשתא",
        en: "since they are not affected by their testimony. \"And now",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l09",
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-017",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 17,
        he: "דתקון רבנן שבועת היסת. שאפילו",
        en: "that the Sages instituted the oath of heset\" - for even",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-018",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 18,
        he: "מי שאינו מודה במקצת הטילו עליו",
        en: "on one who does not admit part of the claim they imposed",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-019",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 19,
        he: "שבועה מהשתא אפי' סבירא לן",
        en: "an oath: from now on, even if we hold",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-020",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 20,
        he: "המלוה את חבירו בעדים אין צריך",
        en: "that one who lends to another before witnesses need not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-021",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 21,
        he: "לפורעו בעדים אפ\"ה נוגעין בעדותן",
        en: "be repaid before witnesses, even so they are affected by their testimony,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-022",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 22,
        he: "דאי אמרי אהדרינהו ניהלך בעי",
        en: "for if they say \"we returned it to you\", they would have",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-023",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 23,
        he: "אשתבועי לפיכך הן מעידין שקבל",
        en: "to swear. Therefore they testify that the lender received",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-024",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 24,
        he: "מלוה מידם כדי שיפטרו מן השבועה",
        en: "it from their hand, so as to be free of the oath;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-025",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 25,
        he: "ונוח הוא להם להפסיד הממון למלוה",
        en: "and it is easier for them to make the lender lose the money",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-026",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 26,
        he: "מלהשבע בשקר דאע\"ג דחשידי",
        en: "than to swear falsely, for even though they are suspected",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-027",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 27,
        he: "אממונא לא חשידי אשבועתא הילכך",
        en: "about money, they are not suspected about an oath. Therefore",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-028",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 28,
        he: "בממון לא אמרינן הן הן עדיו וכיון",
        en: "in money we do not say \"they themselves are his witnesses\"; and since",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-029",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 29,
        he: "דעדים לא הוו הרי הדין הזה כדין",
        en: "they are not witnesses, this law is like the law",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-030",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 30,
        he: "הקצוב בשבועות (דף מד:) גבי חנוני",
        en: "set out in Shevuot (44b) about a shopkeeper",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-031",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 31,
        he: "על פנקסו משתבעי אינהו דיהבו",
        en: "with his ledger: they swear that they gave",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-032",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 32,
        he: "להו למלוה ונפטרין מן השולח דהוא",
        en: "it to the lender, and are free of the one who sent them, for he",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-033",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 33,
        he: "האמינן בשבועה שמסר להן מעותיו",
        en: "trusted them by oath when he handed them his money;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-034",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 34,
        he: "אבל מלוה אומר שאין נאמנין לו",
        en: "but the lender says that they are not trusted by him",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-035",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 35,
        he: "בשבועה ומשתבע דלא שקיל מידייהו",
        en: "by an oath, and he swears that he did not take it from them,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12"
        ]
      },
      {
        id: "rashi-kiddushin-043b-036",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 36,
        he: "ופרע לוה למלוה: נערה המאורסה.",
        en: "and the borrower pays the lender. \"A betrothed na'arah\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l12",
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-037",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 37,
        he: "ה\"ה לקטנה והאי דפליגי בנערה",
        en: "the same is so for a minor, and the reason they dispute about a na'arah",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-038",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 38,
        he: "להודיעך כחו דר' יהודה: היא ואביה. או היא או אביה היא",
        en: "is to show you how far Rabbi Yehuda goes. \"She and her father\" - either she or her father: she,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-039",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 39,
        he: "שהרי גדולה היא ויש לה יד ואמרה תורה (דברים כד) ונתן בידה",
        en: "because she is grown and has a hand, and the Torah said \"and he gives it in her hand\" [Deuteronomy 24:1];",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-040",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 40,
        he: "ואביה שהתורה זיכתה לו לקבל קידושיה ואיתקש יציאה להוייה",
        en: "and her father, because the Torah gave him the right to receive her betrothal, and her going out is compared to her becoming [a wife];",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-041",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 41,
        he: "ודוקא נערה אבל קטנה אביה ולא היא ודוקא מן האירוסין אבל",
        en: "and specifically a na'arah, but for a minor, her father and not she; and specifically from betrothal, but",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-042",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 42,
        he: "מן הנישואין היא ולא אביה דמשנשאת אין לאביה רשות בה: אין",
        en: "from marriage, she and not her father, for once she is married her father has no authority over her. \"There are not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-043",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 43,
        he: "שתי ידים זוכות כאחד. בגוף אחד: וכל שאינה יכולה לשמור את",
        en: "two hands that acquire as one\" - in one body. \"And anyone who cannot guard",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-044",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 44,
        he: "גיטה אינה יכולה להתגרש. אפילו על ידי אביה דהא שוטה היא",
        en: "her bill of divorce cannot be divorced\" - even through her father, for she is a woman lacking competence,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-045",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 45,
        he: "וא\"ר יצחק ושלחה מביתו (שם) מי שמשלחה ואינה חוזרת יצתה זו",
        en: "and Rabbi Yitzchak said: \"and he sends her from his house\" [Deuteronomy 24:1] - one whom he sends away and she does not return; this excludes one",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14"
        ]
      },
      {
        id: "rashi-kiddushin-043b-046",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 46,
        he: "שמשלחה וחוזרת במסכת יבמות פ' חרש שנשא (דף קיג:): כך",
        en: "whom he sends away and she returns; in tractate Yevamot, in the chapter \"A deaf-mute who married\" (113b). \"So is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l14",
          "kiddushin-043b-l19"
        ]
      },
      {
        id: "rashi-kiddushin-043b-047",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 47,
        he: "מחלוקת בקידושין. מגירושין נשמע לקידושין דלרבנן אם קדשה",
        en: "the dispute about betrothal\" - from divorce we learn about betrothal, that for the Rabbis, if she betrothed",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l19"
        ]
      },
      {
        id: "rashi-kiddushin-043b-048",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 48,
        he: "עצמה מקודשת ולר' יהודה אינה מקודשת: מ\"ט דר' יוחנן אליבא",
        en: "herself she is betrothed, and for Rabbi Yehuda she is not betrothed. \"What is Rabbi Yochanan's reason according to",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l19",
          "kiddushin-043b-l22"
        ]
      },
      {
        id: "rashi-kiddushin-043b-049",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 49,
        he: "דרבנן. דשני ליה בין קידושין לגירושין: גירושין דמכנסת עצמה.",
        en: "the Rabbis\" - for he distinguishes between betrothal and divorce. \"Divorce, by which she brings herself in\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l22"
        ]
      },
      {
        id: "rashi-kiddushin-043b-050",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 50,
        he: "בקבלת גיטה לרשות אביה אמרינן דאביה נמי ניחא ליה שתקבל",
        en: "by receiving her bill of divorce, to her father's authority: we say that her father, too, is content that she receive it,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l22"
        ]
      },
      {
        id: "rashi-kiddushin-043b-051",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 51,
        he: "היא והוי גיטא: מאמר. קידושי יבם ביבמתו קרויה מאמר:",
        en: "and it is a bill of divorce. \"Ma'amar\" - a yavam's betrothal of his yevama is called ma'amar.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l22",
          "kiddushin-043b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-043b-052",
        sourceType: "rashi",
        daf: "43b",
        vilnaLine: 52,
        he: "קטנה",
        en: "Catchword: 'A minor' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-043b-l28"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
  // KIDDUSHIN 44a
  "44a": {
    canonicalRef: "Kiddushin 44a",
    daf: "44a",
    summary: "The amud opens with the source about ma'amar that is raised as an objection: with a minor it needs her father's consent, and with a young woman either hers or her father's. The Gemara restates the reason for Rabbi Yochanan's view, and explains that the source speaks of ma'amar against her will and follows Rabbi, who disputes the Sages about this. The source's closing words, \"which is not so in betrothal\", support Rabbi Yochanan, and Reish Lakish answers that they follow Rabbi Yehuda. The mishna \"a man betroths his daughter\" is then raised against Reish Lakish. After examining a clause that follows Rabbi Shimon, the Gemara says that the whole mishna is Rabbi Shimon's and that he agrees with Rabbi Yehuda about agency. The amud closes with a report from the study hall, where the whole group sided with Rabbi Yochanan while Reish Lakish cried out from a verse, and with the opening words of a question that Rava asked Rav Nachman.",
    sugyot: [
      {
        id: "kiddushin-044a-s01",
        canonicalRef: "Kiddushin 44a",
        daf: "44a",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-044a-l01",
          endLineId: "kiddushin-044a-l25",
          startVilnaLine: 1,
          endVilnaLine: 28
        },
        display: {
          title: "Ma'amar, consent, and the reason behind Rabbi Yochanan",
          whats: "The source teaches that ma'amar with a minor from betrothal needs her father's consent, and with a young woman it is either with her own consent or with her father's. The Gemara restates the reason given for Rabbi Yochanan: betrothal needs consent, so it is her father and not she; divorce can be against her will, so either may receive it. But ma'amar also needs consent. The Gemara answers that the source speaks of ma'amar against her will, following Rabbi, who says that such ma'amar takes effect, while the Sages say that it does not. The closing words, \"which is not so in betrothal\", fit Rabbi Yochanan. Reish Lakish can say that the source follows Rabbi Yehuda, and that ma'amar is different because she is already bound to the yavam. The Gemara ends by saying that this same difference would also have answered the objection to Rabbi Yochanan's first reason.",
          hint: "If ma'amar is also a kind of betrothal, why could a young woman accept it herself?"
        },
        learning: {
          learnerQuestion: "Does the rule for ma'amar show that a young woman can accept her own betrothal?",
          coreTension: "Rabbi Yochanan's view, according to the Rabbis, is that betrothal is through her father and not through her. The source about ma'amar says that either her consent or her father's is enough.",
          coreMove: "The Gemara answers that the source means ma'amar against her will, which is like divorce and not like betrothal.",
          resolution: "The source fits Rabbi Yochanan, whether because it speaks of ma'amar against her will or because she is already bound to the yavam. Reish Lakish can say that the source follows Rabbi Yehuda.",
          takeaway: {
            type: "conceptual",
            text: "An act that needs consent and an act that can be done without it need not follow the same rule, even when both concern the same woman."
          },
          ahaMoment: "The Gemara reaches its last answer while defending Reish Lakish, and then says that the same answer would have removed the first objection to Rabbi Yochanan.",
          learningBlocker: "Two disputes meet here. Rabbi and the Sages differ on ma'amar against her will, while Reish Lakish and Rabbi Yochanan differ on whether a young woman can accept her own betrothal.",
          memoryAnchor: "Already bound: the yevama stands bound to the yavam before he does anything."
        },
        lines: [
          { id: "kiddushin-044a-l01", kind: "gemara", he: "קְטַנָּה מִן הָאֵירוּסִין – אֵין עוֹשִׂים בָּהּ מַאֲמָר\nאֶלָּא מִדַּעַת אָבִיהָ. וְהַנַּעֲרָה – בֵּין מִדַּעַת עַצְמָהּ\nבֵּין מִדַּעַת אָבִיהָ, (מַה שֶּׁאֵין כֵּן בְּקִידּוּשִׁין).",
            vilna_line: 1, en: "If <b>a minor girl</b> was widowed <b>after</b> her <b>betrothal,</b> a surviving brother of her betrothed <b>can perform levirate betrothal only with the consent of her father. And</b> in the case of <b>a young woman,</b> he can do so <b>either with her consent [<i>mida’at atzmah</i>] or with the consent of her father, unlike</b> the <i>halakha</i> <b>with regard to</b> standard <b>betrothal.</b> This indicates that a young woman can accept levirate betrothal on her own, despite the fact that it removes her from her father’s authority.", en_lit: "a minor girl after betrothal, can perform levirate betrothal only with the consent of her father. And a young woman, either with her consent [mida’at atzmah] or with the consent of her father, unlike with regard to betrothal.",
            sefaria_ref: "Kiddushin.44a.1", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l04", kind: "gemara", he: "אֶלָּא אִי אִיתְּמַר, הָכִי אִיתְּמַר: אָמַר רַבִּי יוֹסֵי\nבְּרַבִּי חֲנִינָא: מַאי טַעְמֵיהּ דְּרַבִּי יוֹחָנָן אַלִּיבָּא\nדְּרַבָּנַן? קִידּוּשִׁין, דְּמִדַּעְתַּהּ – אָבִיהָ וְלָא הִיא.\nגֵּירוּשִׁין, דִּבְעַל כֻּרְחַהּ – בֵּין הִיא בֵּין אָבִיהָ.",
            vilna_line: 4, en: "<b>Rather, if</b> it <b>was stated, it was stated like this: Rabbi Yosei, son of Rabbi Ḥanina, says: What is</b> the <b>reason of Rabbi Yoḥanan, in accordance with</b> the opinion of <b>the Rabbis?</b> With regard to <b>betrothal, which</b> takes effect only <b>with</b> the <b>consent</b> of the one who accepts the betrothal, <b>her father</b> can accept it <b>but not her,</b> since betrothal requires his approval. With regard to a bill of <b>divorce,</b> which can be given <b>without her consent, either she or her father</b> can receive it.", en_lit: "Rather, if was stated, it was stated like this: Rabbi Yosei, son of Rabbi Ḥanina, says: What is reason of Rabbi Yoḥanan, in accordance with the Rabbis? betrothal, which with consent her father but not her, divorce, without her consent, either she or her father",
            sefaria_ref: "Kiddushin.44a.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l07", kind: "gemara", he: "הֲרֵי\nמַאֲמָר, דְּמִדַּעְתַּהּ, וְקָתָנֵי: בֵּין הִיא וּבֵין אָבִיהָ!\nהָתָם בְּמַאֲמָר דִּבְעַל כֻּרְחַהּ, וְרַבִּי הִיא.\nדְּתַנְיָא: הָעוֹשֶׂה מַאֲמָר בִּיבִמְתּוֹ שֶׁלֹּא מִדַּעְתָּהּ,\nרַבִּי אוֹמֵר: קָנָה, וַחֲכָמִים אוֹמְרִים לֹא קָנָה.",
            vilna_line: 7, en: "The Gemara asks: <b>But isn’t levirate betrothal</b> valid only <b>with her consent,</b> like other betrothals, <b>and</b> yet <b>it teaches</b> in the <i>baraita</i> that <b>either she or her father</b> can accept it? The Gemara answers: <b>There</b> it is referring <b>to levirate betrothal that is</b> performed <b>against her will, and it is</b> in accordance with the opinion of <b>Rabbi</b> Yehuda HaNasi. <b>As it is taught</b> in a <i>baraita</i>: If a <i>yavam</i> <b>performs levirate betrothal with his <i>yevama</i> without her consent, Rabbi</b> Yehuda HaNasi <b>says:</b> The <i>yavam</i> <b>acquires</b> her. <b>And the Rabbis say: He does not acquire</b> her.", en_lit: "But isn’t levirate betrothal with her consent, and it teaches either she or her father There to levirate betrothal that is against her will, and it is Rabbi As it is taught performs levirate betrothal with his yevama without her consent, Rabbi says: acquires And the Rabbis say: He does not acquire",
            sefaria_ref: "Kiddushin.44a.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l11", kind: "gemara", he: "מַאי טַעְמֵיהּ\nדְּרַבִּי? גָּמַר מִבִּיאָה דִיבָמָה, מָה בִּיאָה דִיבָמָה\nבְּעַל כֻּרְחַהּ – אַף הָכָא נָמֵי בְּעַל כֻּרְחַהּ. וְרַבָּנַן סָבְרִי:\nיָלְפִינַן מִקִּידּוּשִׁין, מָה קִידּוּשִׁין דְּמִדַּעְתַּהּ – אַף\nהָכָא נָמֵי דְּמִדַּעְתַּהּ.",
            vilna_line: 11, en: "The Gemara clarifies: <b>What is the reason of Rabbi</b> Yehuda HaNasi? <b>He derives</b> the <i>halakha</i> of levirate betrothal <b>from</b> the <i>halakha</i> of <b>sexual intercourse that</b> a <i>yavam</i> engages in with <b>a <i>yevama</i>: Just as intercourse with</b> the <b><i>yevama</i></b> renders her acquired even if it is done <b>against her will, so too here,</b> in the case of levirate betrothal, the <i>yavam</i> can betroth her <b>against her will. And the Rabbis hold</b> that <b>we derive</b> the <i>halakha</i> of levirate betrothal <b>from</b> standard <b>betrothal: Just as betrothal</b> can be performed only <b>with her consent, so too here,</b> levirate betrothal can be performed only <b>with her consent.</b>", en_lit: "What is the reason of Rabbi He derives from sexual intercourse that a yevama: Just as intercourse with yevama against her will, so too here, against her will. And the Rabbis hold we derive from betrothal: Just as betrothal with her consent, so too here, with her consent.",
            sefaria_ref: "Kiddushin.44a.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l15", kind: "gemara", he: "בְּמַאי קָמִיפַּלְגִי? רַבִּי סָבַר: מִילֵּי\nדִיבָמָה מִיבָמָה הֲוָה לֵיהּ לְמֵילַף. וְרַבָּנַן סָבְרִי:\nקִידּוּשִׁין מִקִּידּוּשִׁין הֲוָה לֵיהּ לְמֵילַף.",
            vilna_line: 15, en: "The Gemara clarifies: <b>With regard to what do they disagree? Rabbi</b> Yehuda HaNasi <b>holds</b> that <b>one should derive matters</b> involving <b>a <i>yevama</i> from</b> other matters involving <b>a <i>yevama</i>,</b> and the marriage between a <i>yevama</i> and a <i>yavam</i> can be formalized against her will. <b>And the Rabbis hold</b> that <b>one should derive</b> matters involving <b>betrothal from</b> the <i>halakhot</i> of <b>betrothal,</b> as levirate betrothal is structured like standard betrothal in other respects.", en_lit: "With regard to what do they disagree? Rabbi holds one should derive matters a yevama from a yevama, And the Rabbis hold one should derive betrothal from betrothal,",
            sefaria_ref: "Kiddushin.44a.5", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l17", kind: "gemara", he: "הָכִי נָמֵי\nמִסְתַּבְּרָא כִּדְקָא מְתָרֵץ רַבִּי יוֹחָנָן, מִדְּקָתָנֵי\nסֵיפָא: ״מַה שֶּׁאֵין כֵּן בְּקִידּוּשִׁין״. אֶלָּא נֵימָא\nתֶּיהְוֵי תְּיוּבְתָּא דְּרֵישׁ לָקִישׁ? אָמַר לָךְ רֵישׁ לָקִישׁ: הָא מַנִּי –\nרַבִּי יְהוּדָה הִיא, דְּאָמַר: אֵין שְׁתֵּי יָדַיִם זוֹכוֹת\nכְּאַחַת.",
            vilna_line: 17, en: "The Gemara comments: <b>So too, it is reasonable</b> to rule with regard to betrothal <b>as Rabbi Yoḥanan explains,</b> that only the father can accept betrothal, <b>from</b> the fact <b>that it teaches</b> in the <b>latter clause</b> of the <i>baraita</i> that with regard to levirate betrothal, in the case of <b>a young woman,</b> the <i>yavam</i> can perform it either with her consent or with the consent of her father, <b>unlike</b> the <i>halakha</i> <b>with regard to</b> standard <b>betrothal.</b> This indicates that she can be betrothed in standard betrothal only with her father’s agreement. The Gemara asks: <b>Then shall we say</b> that <b>this should be a conclusive refutation of</b> the opinion of <b>Reish Lakish,</b> who holds that according to the Rabbis a young woman can also accept her own betrothal? The Gemara answers: <b>Reish Lakish</b> could have <b>said to you:</b> In accordance with <b>whose</b> opinion <b>is this</b> <i>baraita</i>? <b>It is</b> in accordance with the opinion of <b>Rabbi Yehuda, who says: Two hands do not acquire</b> an item <b>as one.</b>", en_lit: "So too, it is reasonable as Rabbi Yoḥanan explains, from that it teaches latter clause a young woman, unlike with regard to betrothal. Then shall we say this should be a conclusive refutation of Reish Lakish, Reish Lakish said to you: whose is this It is Rabbi Yehuda, who says: Two hands do not acquire as one.",
            sefaria_ref: "Kiddushin.44a.6", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l22", kind: "gemara", he: "אִי רַבִּי יְהוּדָה, מַה שֶּׁאֵין כֵּן בְּקִידּוּשִׁין?!\nמַה שֶּׁאֵין כֵּן בְּגֵירוּשִׁין מִיבְּעֵי לֵיהּ! אִין הָכִי נָמֵי,\nאַיְּידֵי דִּתְנָא מַאֲמָר דְּדָמֵי לְקִידּוּשִׁין, תְּנָא נָמֵי:\nמַה שֶּׁאֵין כֵּן בְּקִידּוּשִׁין.",
            vilna_line: 22, en: "The Gemara asks: <b>If</b> it is in accordance with the opinion of <b>Rabbi Yehuda,</b> why does the <i>baraita</i> state: <b>Unlike</b> the <i>halakha</i> <b>with regard to</b> standard <b>betrothal? It should</b> have stated: <b>Unlike</b> the <i>halakha</i> <b>with regard to divorce,</b> as Rabbi Yehuda stated his opinion in the mishna with regard to divorce, not betrothal. The Gemara answers: <b>Yes, it is indeed so,</b> it should have referred to divorce, but <b>since it taught</b> the <i>halakha</i> of <b>levirate betrothal, which</b> is <b>similar to betrothal, it also taught: Unlike</b> the <i>halakha</i> <b>with regard to</b> standard <b>betrothal.</b>", en_lit: "If Rabbi Yehuda, Unlike with regard to betrothal? It should Unlike with regard to divorce, Yes, it is indeed so, since it taught levirate betrothal, which similar to betrothal, it also taught: Unlike with regard to betrothal.",
            sefaria_ref: "Kiddushin.44a.7", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l25", kind: "gemara", he: "וְרַבִּי יְהוּדָה, מַאי שְׁנָא\nמַאֲמָר? הוֹאִיל וּזְקוּקָה וְעוֹמֶדֶת. הַשְׁתָּא דְּאָתֵית\nלְהָכִי, רַבִּי יוֹחָנָן נָמֵי לָא תִּיקְשֵׁי לָךְ מֵעִיקָּרָא:\nשָׁאנֵי מַאֲמָר, הוֹאִיל וּזְקוּקָה וְעוֹמֶדֶת.",
            vilna_line: 25, en: "The Gemara asks: <b>And</b> according to the opinion of <b>Rabbi Yehuda,</b> in <b>what</b> way <b>is levirate betrothal different from</b> divorce? Why can a young woman accept the former but not receive a bill of divorce, when both levirate betrothal and divorce can be performed without her consent? The Gemara answers: The <i>halakha</i> of levirate betrothal is different. <b>Since she is bonded</b> to the <i>yavam</i> <b>and standing</b> in wait for him, acceptance of the betrothal money by the <i>yevama</i> suffices to effect the levirate betrothal. The Gemara comments: <b>Now that you have arrived at this</b> explanation, the statement of <b>Rabbi Yoḥanan also should not pose a difficulty for you from the outset.</b> One cannot question his statement with regard to the Rabbis’ opinion in the case of betrothal. <b>Levirate betrothal is different, since</b> the <i>yevama</i> <b>is bonded</b> to the <i>yavam</i> <b>and standing</b> in wait for him.", en_lit: "And Rabbi Yehuda, what is levirate betrothal different from Since she is bonded and standing Now that you have arrived at this Rabbi Yoḥanan also should not pose a difficulty for you from the outset. Levirate betrothal is different, since is bonded and standing",
            sefaria_ref: "Kiddushin.44a.8", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "quotation",
            label: "Ma'amar with a minor and with a young woman",
            speaker: "Tannaitic source (continued from 43b)",
            text: "With a minor from betrothal, ma'amar is done only with her father's consent. With a young woman, it is either with her own consent or with her father's consent, which is not so in betrothal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l01",
                vilnaLine: 1,
                note: "A minor"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l01",
                vilnaLine: 2,
                note: "A young woman"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l01",
                vilnaLine: 3,
                note: "Not so in betrothal"
              }
            ]
          },
          {
            id: "step-02",
            type: "clarification",
            label: "The reason restated",
            speaker: "Rabbi Yosei son of Rabbi Chanina, as restated by the Gemara",
            text: "Rather, if it was said, it was said like this: what is Rabbi Yochanan's reason according to the Rabbis? Betrothal, which is with her consent: her father and not she. Divorce, which is against her will: either she or her father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l04",
                vilnaLine: 4,
                note: "If it was said, it was said like this"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l04",
                vilnaLine: 6,
                note: "With consent"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l04",
                vilnaLine: 7,
                note: "Against her will"
              }
            ]
          },
          {
            id: "step-03",
            type: "objection",
            label: "Ma'amar is with her consent",
            speaker: "Gemara",
            text: "But ma'amar is with her consent, and the source teaches: either she or her father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l07",
                vilnaLine: 8,
                note: "Ma'amar is with her consent"
              }
            ]
          },
          {
            id: "step-04",
            type: "answer",
            label: "Ma'amar against her will",
            speaker: "Gemara, citing a baraita",
            text: "There it speaks of ma'amar against her will, and it follows Rabbi. For a baraita teaches: one who does ma'amar with his yevama without her consent, Rabbi says that he acquired, and the Sages say that he did not acquire.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l07",
                vilnaLine: 9,
                note: "Against her will, and it is Rabbi"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l07",
                vilnaLine: 11,
                note: "Rabbi and the Sages"
              }
            ]
          },
          {
            id: "step-05",
            type: "reason",
            label: "Why they differ",
            speaker: "Gemara",
            text: "Rabbi learns from relations with a yevama: just as those can be against her will, so can this. The Sages learn from betrothal: just as betrothal is with her consent, so is this.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l11",
                vilnaLine: 12,
                note: "Rabbi's source"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l11",
                vilnaLine: 14,
                note: "The Sages' source"
              }
            ]
          },
          {
            id: "step-06",
            type: "explanation",
            label: "What to compare it to",
            speaker: "Gemara",
            text: "Rabbi holds that one should learn matters of a yevama from a yevama. The Sages hold that one should learn betrothal from betrothal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l15",
                vilnaLine: 16,
                note: "A yevama from a yevama"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l15",
                vilnaLine: 17,
                note: "Betrothal from betrothal"
              }
            ]
          },
          {
            id: "step-07",
            type: "support",
            label: "\"Which is not so in betrothal\"",
            speaker: "Gemara",
            text: "It also stands to reason as Rabbi Yochanan explains, since the last clause teaches \"which is not so in betrothal\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l17",
                vilnaLine: 18,
                note: "It stands to reason"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l17",
                vilnaLine: 19,
                note: "The last clause"
              }
            ]
          },
          {
            id: "step-08",
            type: "answer",
            label: "Reish Lakish: it is Rabbi Yehuda",
            speaker: "Gemara, for Reish Lakish",
            text: "Is this a refutation of Reish Lakish? Reish Lakish can say to you: whose view is this? It is Rabbi Yehuda, who says that two hands do not acquire as one.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l17",
                vilnaLine: 20,
                note: "A refutation of Reish Lakish?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l17",
                vilnaLine: 21,
                note: "It is Rabbi Yehuda"
              }
            ]
          },
          {
            id: "step-09",
            type: "objection",
            label: "It should have said divorce",
            speaker: "Gemara",
            text: "If it is Rabbi Yehuda, why \"which is not so in betrothal\"? It should have said \"which is not so in divorce\". Yes, it is so; but since it taught ma'amar, which is like betrothal, it also taught \"which is not so in betrothal\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l22",
                vilnaLine: 23,
                note: "It should have said divorce"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l22",
                vilnaLine: 24,
                note: "Ma'amar is like betrothal"
              }
            ]
          },
          {
            id: "step-10",
            type: "distinction",
            label: "She is already bound",
            speaker: "Gemara",
            text: "Why is ma'amar different, according to Rabbi Yehuda? Because she is already bound.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l25",
                vilnaLine: 26,
                note: "Already bound"
              }
            ]
          },
          {
            id: "step-11",
            type: "resolution",
            label: "This answers for Rabbi Yochanan too",
            speaker: "Gemara",
            text: "Now that you have come to this, there is no difficulty for Rabbi Yochanan from the start either: ma'amar is different, because she is already bound.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l25",
                vilnaLine: 27,
                note: "Rabbi Yochanan too"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043b-s02"
        ],
        prerequisiteKnowledge: [
          "Background from the previous amud (43b): Reish Lakish says that the dispute between Rabbi Yehuda and the Rabbis applies to betrothal as well as divorce. Rabbi Yochanan says that in betrothal all agree that it is her father and not she. A reason was given: by divorce she brings herself into her father's authority, and by betrothal she removes herself from it. The Gemara objected from ma'amar."
        ],
        misconceptions: [
          {
            misconception: "All agree that ma'amar without the yevama's consent takes effect.",
            correction: "Rabbi says that he acquired, but the Sages say that he did not acquire."
          }
        ],
        relatedSugyot: [
          {
            daf: "43b",
            sugyaId: "kiddushin-043b-s02",
            reason: "It presents the dispute between Reish Lakish and Rabbi Yochanan."
          },
          {
            daf: "44a",
            sugyaId: "kiddushin-044a-s02",
            reason: "It raises another source against Reish Lakish."
          }
        ],
        visualizableElements: [
          {
            type: "comparison",
            item: "Betrothal, divorce and ma'amar set side by side: with her consent, against her will, and already bound"
          }
        ],
        quizSeeds: [
          {
            question: "What do Rabbi and the Sages say about ma'amar done without the yevama's consent?",
            answer: "Rabbi says that he acquired, and the Sages say that he did not acquire.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l07",
                vilnaLine: 11,
                note: "Rabbi and the Sages"
              }
            ]
          },
          {
            question: "Why is ma'amar different, according to Rabbi Yehuda?",
            answer: "Because she is already bound.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l25",
                vilnaLine: 26,
                note: "Already bound"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "maamar",
          "yevama",
          "consent",
          "betrothal",
          "divorce",
          "naarah",
          "rabbi-yochanan",
          "reish-lakish",
          "rabbi-yehuda"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-044a-s02",
        canonicalRef: "Kiddushin 44a",
        daf: "44a",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-044a-l28",
          endLineId: "kiddushin-044a-l39",
          startVilnaLine: 28,
          endVilnaLine: 40
        },
        display: {
          title: "Whose view is the mishna \"a man betroths his daughter\"?",
          whats: "The mishna says that a man betroths his daughter when she is a young woman, himself or through his agent. From this it follows that she cannot do so herself or through her agent, which seems to refute Reish Lakish. He answers that this mishna, too, is Rabbi Yehuda's. The Gemara objects that a later clause, about one who says \"be betrothed to me with this date, be betrothed to me with this one\", was identified by Rabba as Rabbi Shimon's view. It asks whether Rabbi Yehuda could agree with Rabbi Shimon on that point, and a baraita about oaths shows that he does not. The Gemara concludes that the whole mishna is Rabbi Shimon's, and that about agency he agrees with Rabbi Yehuda.",
          hint: "How can a mishna that follows Rabbi Shimon in one clause still fit Reish Lakish's explanation of another clause?"
        },
        learning: {
          learnerQuestion: "Does the mishna's wording show that a young woman cannot accept her own betrothal?",
          coreTension: "Reish Lakish needs the mishna to follow Rabbi Yehuda. But another clause in it follows Rabbi Shimon, and Rabbi Yehuda disagrees with Rabbi Shimon on that very point.",
          coreMove: "The Gemara turns the attribution around: the mishna is not Rabbi Yehuda's with a point taken from Rabbi Shimon, but Rabbi Shimon's with a point shared with Rabbi Yehuda.",
          resolution: "The whole mishna is Rabbi Shimon's, and about agency he holds like Rabbi Yehuda. Rashi explains this point: her father and not she.",
          takeaway: {
            type: "logical_principle",
            text: "To say that a source follows one sage, every clause of it must fit that sage. When one does not, the attribution has to be revised."
          },
          ahaMoment: "A clause about two dates decides whose mishna this is, by way of a baraita about someone who swears to several people.",
          learningBlocker: "The dates and the oaths can look like a change of subject. Both turn on the same point: whether words said once cover several things together or each one separately.",
          memoryAnchor: "\"Be betrothed with this, be betrothed with this\": the words are repeated for each date."
        },
        lines: [
          { id: "kiddushin-044a-l28", kind: "gemara", he: "תְּנַן:\nהָאִישׁ מְקַדֵּשׁ אֶת בִּתּוֹ כְּשֶׁהִיא נַעֲרָה, בּוֹ\nוּבִשְׁלוּחוֹ. בּוֹ וּבִשְׁלוּחוֹ – אִין, בָּהּ וּבִשְׁלוּחָהּ – לָא,\nתְּיוּבְתָּא דְּרֵישׁ לָקִישׁ! אָמַר לָךְ רֵישׁ לָקִישׁ: הָא נָמֵי רַבִּי יְהוּדָה הִיא.",
            vilna_line: 28, en: "<b>We learned</b> in the mishna that <b>a man can betroth his daughter</b> to a man <b>when she is a young woman, by himself or by</b> means of <b>his agent.</b> The Gemara analyzes this: <b>Yes,</b> he can betroth her <b>by himself or by</b> means of <b>his agent, but no,</b> she cannot become betrothed <b>by herself or by</b> means of <b>her agent.</b> This is <b>a conclusive refutation of Reish Lakish,</b> who holds that according to the opinion of the Rabbis a young woman can accept her own betrothal. The Gemara answers: <b>Reish Lakish</b> could have <b>said to you: This</b> mishna <b>too is</b> in accordance with the opinion of <b>Rabbi Yehuda.</b>", en_lit: "We learned a man can betroth his daughter when she is a young woman, by himself or by his agent. Yes, by himself or by his agent, but no, by herself or by her agent. a conclusive refutation of Reish Lakish, Reish Lakish said to you: This too is Rabbi Yehuda.",
            sefaria_ref: "Kiddushin.44a.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l31", kind: "gemara", he: "וּמִי מָצֵית\nמוֹקְמַתְּ לַהּ כְּרַבִּי יְהוּדָה? וְהָקָתָנֵי סֵיפָא: הָאוֹמֵר לְאִשָּׁה: ״הִתְקַדְּשִׁי לִי\nבִּתְמָרָה זוֹ״, ״הִתְקַדְּשִׁי לִי בָּזוֹ״ וְאָמְרִינַן: מַאן תַּנָּא ״הִתְקַדְּשִׁי״ ״הִתְקַדְּשִׁי״?",
            vilna_line: 31, en: "The Gemara asks: <b>But can you establish this</b> mishna <b>in accordance with</b> the opinion of <b>Rabbi Yehuda? But the last clause,</b> in the following mishna (46b), <b>teaches:</b> In the case of <b>one who says to a woman: Be betrothed to me with this date</b> and adds: <b>Be betrothed to me with that</b> date, she is betrothed only if one of them is worth one <i>peruta</i> on its own. <b>And we say: Who</b> is the <i>tanna</i> who <b>taught</b> that the two dates are valued separately only if he said: <b>Become betrothed</b> and: <b>Become betrothed,</b> in a separate statement when giving each date, but that if he said: Become betrothed, only once, the value of the two dates are added together?", en_lit: "But can you establish this in accordance with Rabbi Yehuda? But the last clause, teaches: one who says to a woman: Be betrothed to me with this date Be betrothed to me with that And we say: Who taught Become betrothed Become betrothed,",
            sefaria_ref: "Kiddushin.44a.10", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l33", kind: "gemara", he: "וְאָמַר\nרַבָּה: רַבִּי שִׁמְעוֹן הִיא, דְּאָמַר: עַד שֶׁיֹּאמַר שְׁבוּעָה לְכׇל אֶחָד וְאֶחָד!",
            vilna_line: 33, en: "<b>And Rabba said: It is Rabbi Shimon, who says</b> that one is not liable to bring multiple offerings for taking false oaths to multiple people in the same utterance. For example, if one says: I take an oath that I do not have your item, nor yours, nor yours, he brings a single offering. This is the <i>halakha</i> <b>unless one states</b> an expression of <b>an oath to each and every one</b> of the plaintiffs, by stating: I take an oath I do not have yours; I take an oath I do not have yours, in which case he brings multiple offerings. Consequently, the <i>tanna</i> of this mishna is Rabbi Shimon, not Rabbi Yehuda.", en_lit: "And Rabba said: It is Rabbi Shimon, who says unless one states an oath to each and every one",
            sefaria_ref: "Kiddushin.44a.11", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l34", kind: "gemara", he: "וְכִי תֵּימָא כּוּלַּהּ\nרַבִּי יְהוּדָה, וּבִפְרָטֵי סָבַר לַהּ כְּרַבִּי שִׁמְעוֹן, וּמִי סָבַר לַהּ?",
            vilna_line: 34, en: "<b>And if you would say</b> that the <i>tanna</i> of the <b>entire</b> mishna concerning betrothal is <b>Rabbi Yehuda, and</b> that <b>with regard to the specification</b> of separate oaths <b>he holds in accordance with</b> the opinion of <b>Rabbi Shimon,</b> this cannot be. <b>But does he</b> in fact <b>hold in accordance</b> with the opinion of Rabbi Shimon with regard to the specification of separate oaths?", en_lit: "And if you would say entire Rabbi Yehuda, and with regard to the specification he holds in accordance with Rabbi Shimon, But does he hold in accordance",
            sefaria_ref: "Kiddushin.44a.12", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l35", kind: "gemara", he: "וְהָתַנְיָא: זֶה הַכְּלָל: כָּלַל – אֵינוֹ\nחַיָּיב אֶלָּא אַחַת, פָּרַט – חַיָּיב עַל כׇּל אַחַת וְאַחַת, דִּבְרֵי רַבִּי מֵאִיר. רַבִּי יְהוּדָה אוֹמֵר:\n״שְׁבוּעָה לֹא לָךְ, לֹא לָךְ, לֹא לָךְ״ – חַיָּיב עַל כׇּל אַחַת וְאַחַת. רַבִּי אֱלִיעֶזֶר אוֹמֵר: ״לֹא לָךְ, לֹא לָךְ,\nלֹא לָךְ וְלֹא לָךְ שְׁבוּעָה״ – חַיָּיב עַל כׇּל אַחַת וְאַחַת. רַבִּי שִׁמְעוֹן אוֹמֵר: לְעוֹלָם אֵינוֹ\nחַיָּיב עַד שֶׁיֹּאמַר שְׁבוּעָה לְכׇל אֶחָד וְאֶחָד.",
            vilna_line: 35, en: "<b>But isn’t it taught</b> in a <i>baraita</i>: <b>This is the principle</b> with regard to one’s liability to bring offerings for a false oath: If he <b>included</b> all the statements in one oath <b>he is liable</b> for <b>only one</b> oath, but if he <b>specified</b> them, <b>he is liable for each and every one;</b> this is <b>the statement of Rabbi Meir. Rabbi Yehuda says:</b> If one said: I take <b>an oath</b> that I do not have your deposit, <b>nor yours, nor yours, nor yours,</b> and he was found to have taken a false oath, <b>he is liable</b> to bring an offering <b>for each and every one. Rabbi Eliezer says:</b> If he said: I do <b>not</b> have <b>yours, nor yours, nor yours, and nor yours,</b> I take <b>an oath,</b> then <b>he is liable for each and every one.</b> Since he stated the oath at the end, it refers back to each element of his statement. <b>Rabbi Shimon says: He is liable</b> to bring more than one offering <b>only if</b> he <b>states</b> an expression of <b>an oath for each and every one.</b> This indicates that Rabbi Yehuda disagrees with Rabbi Shimon with regard to the question of when oaths are considered distinct.", en_lit: "But isn’t it taught This is the principle included he is liable only one specified he is liable for each and every one; the statement of Rabbi Meir. Rabbi Yehuda says: an oath nor yours, nor yours, nor yours, he is liable for each and every one. Rabbi Eliezer says: not yours, nor yours, nor yours, and nor yours, an oath, he is liable for each and every one. Rabbi Shimon says: He is liable only if states an oath for each and every one.",
            sefaria_ref: "Kiddushin.44a.13", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l39", kind: "gemara", he: "אֶלָּא: כּוּלַּהּ רַבִּי שִׁמְעוֹן הִיא, וּבִשְׁלִיחוּת\nסָבַר לַהּ כְּרַבִּי יְהוּדָה.",
            vilna_line: 39, en: "<b>Rather,</b> the Gemara explains in the opposite manner: The <i>tanna</i> of the <b>entire</b> mishna concerning betrothal is <b>Rabbi Shimon, and with regard to</b> the <i>halakha</i> of <b>agency he holds in accordance with</b> the opinion of <b>Rabbi Yehuda,</b> that only the father of a young woman can appoint an agent to accept her betrothal or receive her bill of divorce.", en_lit: "Rather, entire Rabbi Shimon, and with regard to agency he holds in accordance with Rabbi Yehuda,",
            sefaria_ref: "Kiddushin.44a.14", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "objection",
            label: "He and not she",
            speaker: "Gemara, citing the Mishnah",
            text: "We learned: a man betroths his daughter when she is a young woman, himself or through his agent. Himself or through his agent, yes; by herself or through her agent, no. This is a refutation of Reish Lakish.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l28",
                vilnaLine: 29,
                note: "Himself or through his agent"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l28",
                vilnaLine: 30,
                note: "By herself, no"
              }
            ]
          },
          {
            id: "step-02",
            type: "answer",
            label: "This too is Rabbi Yehuda",
            speaker: "Gemara, for Reish Lakish",
            text: "Reish Lakish can say to you: this, too, is Rabbi Yehuda.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l28",
                vilnaLine: 31,
                note: "This too is Rabbi Yehuda"
              }
            ]
          },
          {
            id: "step-03",
            type: "objection",
            label: "The clause about the dates",
            speaker: "Gemara, citing the Mishnah",
            text: "Can you explain it as Rabbi Yehuda? The last clause teaches: one who says to a woman, \"be betrothed to me with this date, be betrothed to me with this one\". And we say: who is the tanna who requires \"be betrothed, be betrothed\"?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l31",
                vilnaLine: 32,
                note: "With this date"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l31",
                vilnaLine: 33,
                note: "Who is the tanna?"
              }
            ]
          },
          {
            id: "step-04",
            type: "identification",
            label: "It is Rabbi Shimon",
            speaker: "Rabba",
            text: "It is Rabbi Shimon, who says: not until he says \"an oath\" to each and every one.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l33",
                vilnaLine: 34,
                note: "Rabbi Shimon: to each one"
              }
            ]
          },
          {
            id: "step-05",
            type: "proposal",
            label: "Rabbi Yehuda who agrees with Rabbi Shimon",
            speaker: "Gemara",
            text: "Perhaps the whole mishna is Rabbi Yehuda's, and about separate statements he holds like Rabbi Shimon. But does he hold this?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l34",
                vilnaLine: 35,
                note: "Does he hold this?"
              }
            ]
          },
          {
            id: "step-06",
            type: "rejection",
            label: "A baraita shows that he does not",
            speaker: "Gemara, citing a baraita",
            text: "This is the rule: if he spoke generally, he is liable for only one; if he spoke separately, he is liable for each and every one. This is Rabbi Meir's view. Rabbi Yehuda says: \"An oath: not yours, not yours, not yours\" makes him liable for each and every one. Rabbi Eliezer says: \"Not yours, not yours, not yours and not yours, an oath\" makes him liable for each and every one. Rabbi Shimon says: he is never liable for more until he says \"an oath\" to each and every one.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l35",
                vilnaLine: 36,
                note: "Rabbi Meir and Rabbi Yehuda"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l35",
                vilnaLine: 37,
                note: "Rabbi Eliezer"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l35",
                vilnaLine: 38,
                note: "Rabbi Shimon"
              }
            ]
          },
          {
            id: "step-07",
            type: "resolution",
            label: "The whole mishna is Rabbi Shimon's",
            speaker: "Gemara",
            text: "Rather, the whole mishna is Rabbi Shimon's, and about agency he holds like Rabbi Yehuda.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l39",
                vilnaLine: 39,
                note: "It is all Rabbi Shimon"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043b-s02",
          "kiddushin-044a-s01"
        ],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "The Gemara concludes that the mishna is Rabbi Yehuda's.",
            correction: "Reish Lakish's first answer is that it is Rabbi Yehuda's, but the conclusion is that the whole mishna is Rabbi Shimon's, and he holds like Rabbi Yehuda about agency."
          }
        ],
        relatedSugyot: [
          {
            daf: "43b",
            sugyaId: "kiddushin-043b-s02",
            reason: "It cites the mishna in which Rabbi Yehuda says that two hands do not acquire as one."
          },
          {
            daf: "44a",
            sugyaId: "kiddushin-044a-s03",
            reason: "It reports how the study hall sided in the same dispute."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "One statement that covers several people together, beside a separate statement made to each one"
          }
        ],
        quizSeeds: [
          {
            question: "What in the mishna's wording seems to refute Reish Lakish?",
            answer: "It says that the father betroths her himself or through his agent, which implies that she does not do so herself or through her agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l28",
                vilnaLine: 29,
                note: "Himself or through his agent"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l28",
                vilnaLine: 30,
                note: "By herself, no"
              }
            ]
          },
          {
            question: "When, according to Rabbi Shimon, is one who denies the claims of several people liable for each one?",
            answer: "Only when he says \"an oath\" to each and every one.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l35",
                vilnaLine: 38,
                note: "Rabbi Shimon"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "mishna-attribution",
          "rabbi-shimon",
          "rabbi-yehuda",
          "oaths",
          "betrothal",
          "naarah",
          "agency",
          "reish-lakish"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-044a-s03",
        canonicalRef: "Kiddushin 44a",
        daf: "44a",
        sugyaNumber: 3,
        lineRange: {
          startLineId: "kiddushin-044a-l40",
          endLineId: "kiddushin-044a-l47",
          startVilnaLine: 40,
          endVilnaLine: 47
        },
        display: {
          title: "The report from the study hall",
          whats: "Rabbi Asi did not go to the study hall and asked Rabbi Zeira what was said there. Rabbi Zeira had not gone either, but he passed on what Rabbi Avin had reported: the whole group sided with Rabbi Yochanan, and Reish Lakish cried out like a crane, \"and she goes out, and she becomes\", and no one paid attention to him. Rabbi Asi asked whether Rabbi Avin can be relied on, and Rabbi Zeira answered that it was like from the sea to the frying pan. Rav Nachman bar Yitzchak said that he reports it from Rabbi Avin with no further name, and the Gemara explains why this matters. The amud ends with the opening words of a question that Rava asked Rav Nachman.",
          hint: "What does a fish going from the sea to the frying pan say about how reliable a report is?"
        },
        learning: {
          learnerQuestion: "How did the study hall side in the dispute, and how reliable is the report?",
          coreTension: "The report comes through someone who was not there himself. Before relying on it, Rabbi Asi asks about the man who brought it.",
          coreMove: "Rabbi Zeira answers with an image, and Rashi explains it: there was no time in between to forget, because Rabbi Avin told him as soon as he left the study hall.",
          resolution: "The report is that the whole group sided with Rabbi Yochanan. The question that Rava asked Rav Nachman continues on the next amud.",
          takeaway: {
            type: "conceptual",
            text: "A report is weighed by who brought it, how soon it was told, and the exact name it is told in."
          },
          ahaMoment: "Reish Lakish's argument rests on two words that the Torah uses in one verse, \"and she goes out\" and \"and she becomes\". Rashi explains it: just as divorce is either by her or by her father, so is betrothal.",
          learningBlocker: "\"No one paid attention to him\" reports what happened. The Gemara does not give an answer here to Reish Lakish's verse.",
          memoryAnchor: "From the sea to the frying pan: told at once, with no time to forget."
        },
        lines: [
          { id: "kiddushin-044a-l40", kind: "gemara", he: "רַבִּי אַסִּי לָא עָל לְבֵי מִדְרְשָׁא. אַשְׁכְּחֵיהּ לְרַבִּי זֵירָא, אֲמַר\nלֵיהּ: מַאי אֲמוּר הָאִידָּנָא בֵּי מִדְרְשָׁא? אֲמַר לֵיהּ: אַף אֲנָא לָא עֲיַילִ[י], רַבִּי\nאָבִין הוּא דְּעָיֵיל וַאֲמַר: חַבְרוּתָא כּוּלַּהּ כְּרַבִּי יוֹחָנָן. וּצְוַוח רֵישׁ לָקִישׁ כִּי\nכְרוּכְיָא: ״וְיָצְאָה. וְהָיְתָה״, וְלֵיכָּא דְּאַשְׁגַּח בֵּיהּ. אֲמַר לֵיהּ: רַבִּי אָבִין בַּר סַמְכָא\nהוּא? אֲמַר לֵיהּ: אִין, כְּמִין יַמָּא לְטִיגְנֵי הוּא.",
            vilna_line: 40, en: "The Gemara relates: One day <b>Rabbi Asi did not go to the study hall. He found Rabbi Zeira</b> and <b>said to him: What was said today in the study hall?</b> Rabbi Zeira <b>said to him: I too did not go,</b> but <b>Rabbi Avin is the one who went, and he said: The entire coterie</b> sided <b>with</b> the opinion of <b>Rabbi Yoḥanan</b> that there is a difference between betrothal and divorce in the case of a young woman. <b>And Reish Lakish screamed</b> at them <b>like a crane:</b> Doesn’t the verse state: <b>“And she departs</b> out of his house <b>and</b> goes and <b>becomes</b> another man’s wife” (Deuteronomy 24:2), juxtaposing the <i>halakhot</i> of divorce and betrothal? <b>But no one paid any attention to him.</b> Rabbi Asi <b>said to him:</b> Is <b>Rabbi Avin reliable?</b> Can one be sure that he transmitted an accurate report? Rabbi Zeira <b>said to him: Yes,</b> in this case he can be trusted, since the elapsed time <b>was</b> only <b>like</b> the interval between catching a fish <b>from the sea</b> and bringing it <b>to a frying pan [<i>tignei</i>].</b>", en_lit: "Rabbi Asi did not go to the study hall. He found Rabbi Zeira said to him: What was said today in the study hall? said to him: I too did not go, Rabbi Avin is the one who went, and he said: The entire coterie with Rabbi Yoḥanan And Reish Lakish screamed like a crane: “And she departs and becomes But no one paid any attention to him. said to him: Rabbi Avin reliable? said to him: Yes, was like from the sea to a frying pan [tignei].",
            sefaria_ref: "Kiddushin.44a.15", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l44", kind: "gemara", he: "אָמַר רַב נַחְמָן בַּר יִצְחָק: אֲנָא,\nלָא רַבִּי אָבִין בְּרַבִּי חִיָּיא, וְלָא רַבִּי אָבִין בַּר כָּהֲנָא, אֶלָּא רַבִּי אָבִין סְתָם.\nלְמַאי נָפְקָא מִינַּהּ? לְמִירְמֵא דִּידֵיהּ אַדִּידֵיהּ.",
            vilna_line: 44, en: "<b>Rav Naḥman bar Yitzḥak says:</b> When <b>I</b> quote this statement, I do <b>not</b> state it in the name of <b>Rabbi Avin, son of Rabbi Ḥiyya, nor Rabbi Avin bar Kahana, but</b> in the name of <b>Rabbi Avin, without specification.</b> The Gemara asks: <b>What difference is there?</b> Why does it matter which Rabbi Avin is cited as the source of this statement? The Gemara answers: It would matter if one were <b>to raise a contradiction between</b> one of <b>his</b> rulings and another one of <b>his</b> rulings. If there were to be a conflicting opinion attributed to a specific Rabbi Avin, e.g., Rabbi Avin, son of Rabbi Ḥiyya, it would not be a true contradiction, as this statement might have been issued by a different Rabbi Avin.", en_lit: "Rav Naḥman bar Yitzḥak says: I not Rabbi Avin, son of Rabbi Ḥiyya, nor Rabbi Avin bar Kahana, but Rabbi Avin, without specification. What difference is there? to raise a contradiction between his his",
            sefaria_ref: "Kiddushin.44a.16", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l46", kind: "gemara", he: "בְּעָא מִינֵּיהּ רָבָא מֵרַב נַחְמָן:",
            vilna_line: 46, en: "<b>Rava asked Rav Naḥman:</b>", en_lit: "Rava asked Rav Naḥman:",
            sefaria_ref: "Kiddushin.44a.17", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044a-l47", kind: "gemara", he: "נערה",
            vilna_line: 47, en: "",
            sefaria_ref: "Kiddushin.44a.18", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "narrative",
            label: "What was said in the study hall?",
            speaker: "Rabbi Asi and Rabbi Zeira",
            text: "Rabbi Asi did not go to the study hall. He met Rabbi Zeira and asked him what had been said there today. Rabbi Zeira said that he had not gone either, and that it was Rabbi Avin who had gone.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 40,
                note: "Rabbi Asi did not go"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 41,
                note: "Rabbi Avin was there"
              }
            ]
          },
          {
            id: "step-02",
            type: "narrative",
            label: "The group sided with Rabbi Yochanan",
            speaker: "Rabbi Avin, reported by Rabbi Zeira",
            text: "The whole group is like Rabbi Yochanan. Reish Lakish cried out like a crane, \"and she goes out, and she becomes\", and no one paid attention to him.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 42,
                note: "The whole group"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 43,
                note: "Like a crane"
              }
            ]
          },
          {
            id: "step-03",
            type: "question",
            label: "Can he be relied on?",
            speaker: "Rabbi Asi",
            text: "Is Rabbi Avin a man to rely on?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 43,
                note: "A man to rely on?"
              }
            ]
          },
          {
            id: "step-04",
            type: "answer",
            label: "From the sea to the frying pan",
            speaker: "Rabbi Zeira",
            text: "Yes, it was like from the sea to the frying pan. Rashi explains that there was no time in between to forget.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 44,
                note: "From the sea to the frying pan"
              }
            ]
          },
          {
            id: "step-05",
            type: "clarification",
            label: "Which Rabbi Avin?",
            speaker: "Rav Nachman bar Yitzchak",
            text: "I report it neither from Rabbi Avin son of Rabbi Chiyya nor from Rabbi Avin bar Kahana, but from Rabbi Avin with no further name.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l44",
                vilnaLine: 44,
                note: "Which Rabbi Avin"
              }
            ]
          },
          {
            id: "step-06",
            type: "explanation",
            label: "Why the name matters",
            speaker: "Gemara",
            text: "What difference does it make? For setting one statement of his against another statement of his.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l44",
                vilnaLine: 46,
                note: "One statement against another"
              }
            ]
          },
          {
            id: "step-07",
            type: "transition",
            label: "A question begins",
            speaker: "Rava",
            text: "Rava asked Rav Nachman a question. The question itself is on the next amud.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l46",
                vilnaLine: 46,
                note: "Rava asked Rav Nachman"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043b-s02"
        ],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Rabbi Zeira was in the study hall and heard the discussion himself.",
            correction: "He says that he did not go either, and that he is passing on what Rabbi Avin said."
          }
        ],
        relatedSugyot: [
          {
            daf: "43b",
            sugyaId: "kiddushin-043b-s02",
            reason: "It presents the dispute between Reish Lakish and Rabbi Yochanan."
          },
          {
            daf: "44b",
            sugyaId: "kiddushin-044b-s01",
            reason: "It gives the question that Rava asks Rav Nachman."
          }
        ],
        visualizableElements: [
          {
            type: "action",
            item: "Reish Lakish crying out like a crane in the study hall while no one pays attention to him"
          },
          {
            type: "object",
            item: "A fish drawn from the sea and put straight into a frying pan"
          }
        ],
        quizSeeds: [
          {
            question: "Which words of the Torah did Reish Lakish cry out?",
            answer: "\"And she goes out, and she becomes\".",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 43,
                note: "Like a crane"
              }
            ]
          },
          {
            question: "According to Rashi, what does \"from the sea to the frying pan\" say about Rabbi Avin's report?",
            answer: "There was no time in between to forget, because he told it as soon as he left the study hall.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044a-l40",
                vilnaLine: 44,
                note: "From the sea to the frying pan"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "intermediate",
        alternateAngles: [],
        topicTags: [
          "study-hall",
          "transmission",
          "rabbi-asi",
          "rabbi-zeira",
          "rabbi-avin",
          "reish-lakish",
          "rabbi-yochanan"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "מאמר",
        translit: "ma'amar",
        en: "The betrothal by which a yavam betroths his yevama."
      },
      {
        he: "זקוקה ועומדת",
        translit: "zekukah ve'omedet",
        en: "Already bound: she is bound to the yavam before he does anything."
      },
      {
        he: "יבמה",
        translit: "yevama",
        en: "A widow who is bound to her late husband's brother, the yavam."
      },
      {
        he: "כרוכיא",
        translit: "kerukhya",
        en: "A crane, to whose cry Reish Lakish's shouting is compared."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-044a-001",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 1,
        he: "קטנה. שהיא שומרת יבם מן האירוסין דעדיין רשות אביה עליה",
        en: "\"A minor\" - who is awaiting a yavam, from betrothal, for her father's authority is still over her",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l01"
        ]
      },
      {
        id: "rashi-kiddushin-044a-002",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 2,
        he: "כל זמן שלא השיאה: והנערה בין מדעת אביה וכו'. אלמא היכא",
        en: "as long as he has not married her off. \"And a na'arah, either with her father's consent\", etc. - this shows that where",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l01"
        ]
      },
      {
        id: "rashi-kiddushin-044a-003",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 3,
        he: "דמפקעת עצמה מרשות אב קיימי נמי רבנן במילתייהו: קידושין",
        en: "she removes herself from her father's authority, too, the Rabbis hold to their words. \"Betrothal,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l01",
          "kiddushin-044a-l04"
        ]
      },
      {
        id: "rashi-kiddushin-044a-004",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 4,
        he: "דמדעתה. דבעינן דעת המקנה : אביה ולא היא. שהתורה זיכתה",
        en: "which is with her consent\" - for we need the consent of the one who transfers. \"Her father and not she\" - for the Torah gave the right",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l04"
        ]
      },
      {
        id: "rashi-kiddushin-044a-005",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 5,
        he: "לו אבל גירושין שישנה בעל כרחה",
        en: "to him; but divorce, which can be against her will:",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l04"
        ]
      },
      {
        id: "rashi-kiddushin-044a-006",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 6,
        he: "בין היא בין אביה דמה לנו לדעתו",
        en: "\"either she or her father\", for why should we need his consent?",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l04"
        ]
      },
      {
        id: "rashi-kiddushin-044a-007",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 7,
        he: "כי מקבל ליה איהו נמי על כרחיה",
        en: "When he receives it, he too receives it against his will.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l04"
        ]
      },
      {
        id: "rashi-kiddushin-044a-008",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 8,
        he: "הוא: ורבי היא. דאמר מאמר",
        en: "\"And it is Rabbi\" - who says that ma'amar",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l04",
          "kiddushin-044a-l07"
        ]
      },
      {
        id: "rashi-kiddushin-044a-009",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 9,
        he: "תופס ביבמה בעל כרחה אם זרק",
        en: "takes hold of a yevama against her will, if he threw",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l07"
        ]
      },
      {
        id: "rashi-kiddushin-044a-010",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 10,
        he: "לה כסף ואמר לה הרי את מקודשת",
        en: "her money and said to her, \"you are betrothed",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l07"
        ]
      },
      {
        id: "rashi-kiddushin-044a-011",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 11,
        he: "לי: רבי אמר קנה. כשאר מאמר",
        en: "to me\". \"Rabbi says: he acquired\" - like any other ma'amar,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l07"
        ]
      },
      {
        id: "rashi-kiddushin-044a-012",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 12,
        he: "להיות צריכה גט למאמר זה אם בא",
        en: "so that she needs a bill of divorce for this ma'amar if he comes",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l07"
        ]
      },
      {
        id: "rashi-kiddushin-044a-013",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 13,
        he: "לחלוץ לה: ביאה דיבמה קניא לה",
        en: "to release her by chalitzah. \"Relations with a yevama\" - acquire her",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l07",
          "kiddushin-044a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-044a-014",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 14,
        he: "בעל כרחה דנפקא לן מויבמה בפ\"ק",
        en: "against her will, as we learn from \"and he performs levirate marriage with her\" [Deuteronomy 25:5], in the first chapter",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l11"
        ]
      },
      {
        id: "rashi-kiddushin-044a-015",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 15,
        he: "דיבמות (דף ח:): וה\"נ מסתברא.",
        en: "of Yevamot (8b). \"So too it stands to reason\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l11",
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-016",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 16,
        he: "דהא דקתני גבי מאמר בין היא בין",
        en: "that what it teaches about ma'amar, \"either she or",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-017",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 17,
        he: "אביה במאמר על כרחה קאי אבל",
        en: "her father\", refers to ma'amar against her will, but",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-018",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 18,
        he: "בשאר קידושין אביה ולא היא כר'",
        en: "in other betrothal, her father and not she, like Rabbi",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-019",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 19,
        he: "יוחנן: מדקתני סיפא. בההיא",
        en: "Yochanan. \"Since the last clause teaches\" - in that",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-020",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 20,
        he: "והנערה בין מדעת אביה בין מדעת",
        en: "[source of] \"and a na'arah, either with her father's consent or with",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-021",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 21,
        he: "עצמה מה שאין כן בקידושין: ההיא",
        en: "her own consent, which is not so in betrothal\". \"This one",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-022",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 22,
        he: "ר' יהודה היא. וא\"ת במאמר מ\"ט",
        en: "is Rabbi Yehuda\" - and if you say: in ma'amar, what is the reason",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-023",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 23,
        he: "מודה ומ\"ש מאמר מגירושין הרי",
        en: "he concedes, and how is ma'amar different from divorce, since",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-024",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 24,
        he: "שניהם על כרחה לקמיה פריך לה",
        en: "both are against her will? Further on the Gemara asks this,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17"
        ]
      },
      {
        id: "rashi-kiddushin-044a-025",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 25,
        he: "ומשני שכן זקוקה ועומדת: מה שאין",
        en: "and answers: because she is bound and standing. \"Which is not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l17",
          "kiddushin-044a-l22"
        ]
      },
      {
        id: "rashi-kiddushin-044a-026",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 26,
        he: "כן בגירושין מיבעי ליה. ואפילו",
        en: "so in divorce, it should have said\" - for even",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l22"
        ]
      },
      {
        id: "rashi-kiddushin-044a-027",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 27,
        he: "בגירושין דאיתנהו בעל כרחה פליג",
        en: "in divorce, which can be against her will,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l22"
        ]
      },
      {
        id: "rashi-kiddushin-044a-028",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 28,
        he: "ר' יהודה נמי ואמר אין שתי ידים",
        en: "Rabbi Yehuda disagrees as well and says that two hands do not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l22"
        ]
      },
      {
        id: "rashi-kiddushin-044a-029",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 29,
        he: "זוכות כאחת: מ\"ש מאמר. כיון",
        en: "acquire as one. \"How is ma'amar different\" - since",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l22",
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-030",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 30,
        he: "דבגירושין פליג דאיתנייהו בעל",
        en: "he disagrees about divorce, which can be against",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-031",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 31,
        he: "כרחה ומ\"ש מאמר דמודה בה:",
        en: "her will; and how is ma'amar different, that he concedes about it?",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-032",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 32,
        he: "הואיל וזקוקה ועומדת. לפיכך תופס",
        en: "\"Because she is bound and standing\" - therefore it takes hold",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-033",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 33,
        he: "בה בכל דהו: השתא דאתית להכי.",
        en: "of her with anything at all. \"Now that you have come to this\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-034",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 34,
        he: "דתלית טעמא משום דזקוקה ועומדת",
        en: "that you make the reason depend on her being bound and standing,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-035",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 35,
        he: "לרבי יוחנן נמי לטעמיה קמא דיהיב",
        en: "for Rabbi Yochanan too, for the first reason that",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-036",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 36,
        he: "רבי יוחנן למלתייהו דרבנן דגירושין",
        en: "Rabbi Yochanan gave for the words of the Rabbis, that by divorce",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-037",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 37,
        he: "מכנסת עצמה לרשות אביה וקידושין",
        en: "she brings herself into her father's authority and by betrothal",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-038",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 38,
        he: "מפקעת עצמה ואותיבנא ממאמר",
        en: "she removes herself, and we objected from ma'amar,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-039",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 39,
        he: "דמפקעת עצמה לא תיקשי דאיכא",
        en: "by which she removes herself, there is no difficulty, for one can",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-040",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 40,
        he: "לשנויי נמי שאני מאמר הואיל וזקוקה",
        en: "answer as well: ma'amar is different, because she is bound",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25"
        ]
      },
      {
        id: "rashi-kiddushin-044a-041",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 41,
        he: "ועומדת: בה ובשלוחה לא. אלמא",
        en: "and standing. \"By herself or through her agent, no\" - this shows",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l25",
          "kiddushin-044a-l28"
        ]
      },
      {
        id: "rashi-kiddushin-044a-042",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 42,
        he: "נערה שיש לה אב לא מקדשה עצמה",
        en: "that a na'arah who has a father does not betroth herself,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l28"
        ]
      },
      {
        id: "rashi-kiddushin-044a-043",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 43,
        he: "וקס\"ד דברי הכל היא: התקדשי לי",
        en: "and we think at this point that this is everyone's view. \"Be betrothed to me\",",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l28",
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-044",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 44,
        he: "כו'. אם יש באחת מהן שוה פרוטה",
        en: "etc. - if one of them is worth a perutah,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-045",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 45,
        he: "מקודשת ואם לאו אין מצטרפין לש\"פ",
        en: "she is betrothed, and if not, they do not combine to the worth of a perutah,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-046",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 46,
        he: "דכיון דאמר בכל חדא התקדשי כל",
        en: "for since he said \"be betrothed\" about each one, each",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-047",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 47,
        he: "חדא הוו קידושין באפי נפשייהו: מאן",
        en: "one is a betrothal in its own right. \"Who is the",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-048",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 48,
        he: "תנא. דבעינן התקדשי התקדשי ואי",
        en: "tanna\" - that we need \"be betrothed, be betrothed\", and if",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-049",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 49,
        he: "לא אמר התקדשי לכל חדא אלא",
        en: "he did not say \"be betrothed\" about each one, but",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-050",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 50,
        he: "התקדשי לי בזו ובזו הוו מצטרפי",
        en: "\"be betrothed to me with this and with this\", they would combine",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31"
        ]
      },
      {
        id: "rashi-kiddushin-044a-051",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 51,
        he: "לפרוטה: ר\"ש היא דאמר. גבי חמשה",
        en: "to a perutah. \"It is Rabbi Shimon, who says\" - about five",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l31",
          "kiddushin-044a-l33"
        ]
      },
      {
        id: "rashi-kiddushin-044a-052",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 52,
        he: "תובעין אותו תן לנו פקדון שיש",
        en: "who claim from him, \"give us the deposit that is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l33"
        ]
      },
      {
        id: "rashi-kiddushin-044a-053",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 53,
        he: "בידך ואמר שבועה שאין לך בידי",
        en: "in your hand\", and he said, \"an oath that you have nothing in my hand,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l33"
        ]
      },
      {
        id: "rashi-kiddushin-044a-054",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 54,
        he: "לא לך ולא לך אינו חייב אלא אחת",
        en: "not yours and not yours\", he is liable for only one,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l33"
        ]
      },
      {
        id: "rashi-kiddushin-044a-055",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 55,
        he: "עד שיאמר שבועה לכל אחד ואחד:",
        en: "until he says \"an oath\" to each and every one.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l33"
        ]
      },
      {
        id: "rashi-kiddushin-044a-056",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 56,
        he: "ובפרטי סבר לה כר\"ש. דלא חשיב",
        en: "\"And about separate statements he holds like Rabbi Shimon\" - that it does not count",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l34"
        ]
      },
      {
        id: "rashi-kiddushin-044a-057",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 57,
        he: "פרטא עד שיאמר לכל אחד ואחד",
        en: "as a separate statement until he says to each and every one,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l34"
        ]
      },
      {
        id: "rashi-kiddushin-044a-058",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 58,
        he: "שבועה: כלל אינו חייב אלא אחת.",
        en: "\"an oath\". \"If he spoke generally, he is liable for only one\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l34",
          "kiddushin-044a-l35"
        ]
      },
      {
        id: "rashi-kiddushin-044a-059",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 59,
        he: "ובשבועות מפרש איזהו כללו של ר\"מ ופרטו: שבועה. שאין לך בידי ולא לך ולא לך ולא לך: חייב. אשם גזילות: לא לך לא",
        en: "and in Shevuot it explains which is Rabbi Meir's general statement and which his separate one. \"An oath\" - that you have nothing in my hand, and not yours, and not yours, and not yours. \"Liable\" - a guilt-offering for robbery. \"Not yours, not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l35"
        ]
      },
      {
        id: "rashi-kiddushin-044a-060",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 60,
        he: "לך. דוקא בלא וי\"ו אבל ולא לך ולא לך כללא הוי: לא לך ולא לך שבועה. דבעינן שבועה באחרונה אבל אם הזכיר",
        en: "yours\" - specifically without \"and\", but \"and not yours and not yours\" is a general statement. \"Not yours and not yours, an oath\" - that we need the oath at the end; but if he mentioned",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l35"
        ]
      },
      {
        id: "rashi-kiddushin-044a-061",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 61,
        he: "שבועה תחלה לא שדינן אכולהו וכללא הוי: אלא. מתני' דהתקדשי התקדשי ר\"ש היא: ובשליחות סבר לה כרבי יהודה. דאביה",
        en: "the oath first, we do not apply it to all of them, and it is a general statement. \"Rather\" - our mishna of \"be betrothed, be betrothed\" is Rabbi Shimon. \"And about agency he holds like Rabbi Yehuda\" - that it is her father",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l35",
          "kiddushin-044a-l39"
        ]
      },
      {
        id: "rashi-kiddushin-044a-062",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 62,
        he: "ולא היא: אנא נמי לא הואי בי מדרשא אבל רבי אבין הוה בבי מדרשא. והוא אמר לי לאחר שיצא שחברו כל חבורות",
        en: "and not she. \"I too was not in the study hall, but Rabbi Avin was in the study hall\" - and he told me, after he came out, that all the groups",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l39",
          "kiddushin-044a-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044a-063",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 63,
        he: "של בית המדרש ונמנו וגמרו כרבי יוחנן דבקידושין אביה ולא היא: כי כרוכיא. תרגום של עגור גרוא\"ה בלע\"ז: ויצאה",
        en: "of the study hall joined together, and they were counted and concluded like Rabbi Yochanan, that in betrothal it is her father and not she. \"Like a crane\" - it is the Targum's word for agur [a crane], gru'a in Old French. \"And she goes out",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044a-064",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 64,
        he: "והיתה. כך היה צועק הא כתיב ויצאה והיתה הויה כיציאה מה גירושין בין היא בין אביה אף קידושין בין היא בין אביה: אמר",
        en: "and she becomes\" - this is what he was shouting: it is written \"and she goes out and she becomes\" [Deuteronomy 24:2]: becoming is like going out; just as divorce is either by her or by her father, so betrothal is either by her or by her father. \"He said",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044a-065",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 65,
        he: "ליה ואבין בר סמכא הוא. בלשון שאילה קאמר ליה ובקי אתה ברבי אבין זה שיש לסמוך על דבריו שמדקדק בשמועתו שאינו משכח: כמין",
        en: "to him: and is Avin a man to rely on\" - he says it to him as a question: do you know this Rabbi Avin well, that one can rely on his words, that he is exact in what he heard and does not forget? \"Like",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044a-066",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 66,
        he: "ימא לטגני. לא היתה לו שהות שכחה בנתים שכשיצא מבית המדרש אמרה לי מיד כשולה דג מן הים והמחבת נתונה על האור",
        en: "from the sea to the frying pan\" - he had no time in between for forgetting, for when he came out of the study hall he told it to me at once, like one who draws a fish from the sea while the pan is set on the fire",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044a-067",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 67,
        he: "לתתו בתוכו בשמן לטגנו טגני פריזר\"א בלע\"ז: אנא לא ר' אבין ברבי חייא. בשמועה זו של ר' אבין לא שמעתי איזה אבין הוא:",
        en: "to put it in, in oil, to fry it; tignei: to fry, in Old French. \"I, not Rabbi Avin son of Rabbi Chiyya\" - in this teaching of Rabbi Avin, I did not hear which Avin he is.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l40",
          "kiddushin-044a-l44"
        ]
      },
      {
        id: "rashi-kiddushin-044a-068",
        sourceType: "rashi",
        daf: "44a",
        vilnaLine: 68,
        he: "נערה",
        en: "Catchword: 'A na'arah' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044a-l47"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
  // KIDDUSHIN 44b
  "44b": {
    canonicalRef: "Kiddushin 44b",
    daf: "44b",
    summary: "The amud opens with a question about whether a young woman can appoint an agent to receive her bill of divorce. The Gemara weighs whether she is like her father's hand or like his courtyard, and explains that the question is really whether her hand is as strong as her father's. The answer is that she does not appoint an agent, and a mishna that seems to say otherwise is explained as speaking of one who has no father. The second topic is a minor who was betrothed without her father's knowledge. Shmuel says that she needs both a bill of divorce and refusal, Karna is puzzled by this, and Rav agrees with it. A reason is given for each requirement, and Rav Nachman limits the ruling. Ulla says that she does not need even refusal, and Rav Kahana and Rav Hamnuna raise objections against him. The second objection is left unfinished at the foot of the amud.",
    sugyot: [
      {
        id: "kiddushin-044b-s01",
        canonicalRef: "Kiddushin 44b",
        daf: "44b",
        sugyaNumber: 1,
        lineRange: {
          startLineId: "kiddushin-044b-l01",
          endLineId: "kiddushin-044b-l18",
          startVilnaLine: 1,
          endVilnaLine: 25
        },
        display: {
          title: "Can a young woman appoint an agent to receive her bill of divorce?",
          whats: "The Gemara asks whether a young woman can appoint an agent to receive her bill of divorce from her husband. If she is like her father's hand, she can appoint an agent as he can. If she is like her father's courtyard, she is not divorced until the bill of divorce reaches her hand. The Gemara objects that Rava himself ruled about a bill of divorce placed in the hand of a slave, and that ruling shows that she cannot be like her father's courtyard. So she is like her father's hand, and the question is whether her hand is as strong as his. The answer is that she does not appoint an agent. A mishna that implies that a young woman can do so is explained as speaking of one who has no father, and its words are filled in to say this.",
          hint: "If a young woman can receive her own bill of divorce, does it follow that she can send someone else to receive it?"
        },
        learning: {
          learnerQuestion: "Is the ability to receive a bill of divorce the same as the ability to appoint someone to receive it?",
          coreTension: "A young woman's own hand can receive her bill of divorce. Appointing an agent takes more, and it is not clear that her hand is as strong as her father's.",
          coreMove: "The Gemara rules out the comparison to a courtyard. If she were like her father's courtyard, even a bill of divorce that reached her own hand would not divorce her, since she is not guarded with her father's knowledge.",
          resolution: "She does not appoint an agent. The mishna that implies otherwise speaks of a young woman who has no father.",
          takeaway: {
            type: "legal_principle",
            text: "Being able to receive something does not always include being able to appoint an agent to receive it."
          },
          ahaMoment: "Rava's ruling about a sleeping slave settles half of the question. It shows that she is like her father's hand, and leaves open only how strong that hand is.",
          learningBlocker: "The slave in Rava's case is not an agent. He is treated as a courtyard, and what matters is whether he is guarded with the woman's knowledge.",
          memoryAnchor: "A sleeping slave whom she guards is her courtyard. When he is awake, he is not guarded with her knowledge."
        },
        lines: [
          { id: "kiddushin-044b-l01", kind: "gemara", he: "נַעֲרָה, מַהוּ שֶׁתַּעֲשֶׂה שָׁלִיחַ לְקַבֵּל גִּיטָּהּ מִיַּד\nבַּעְלָהּ? כְּיַד אָבִיהָ דָּמְיָא, אוֹ כַּחֲצַר אָבִיהָ דָּמְיָא?\nכְּיַד אָבִיהָ דָּמְיָא, מָה אֲבִיָּה מְשַׁוֵּי שָׁלִיחַ – אַף\nהִיא נָמֵי מְשַׁוְּיָא שָׁלִיחַ. אוֹ דִילְמָא כַּחֲצַר אָבִיהָ\nדָּמְיָא, וְעַד דְּמָטֵיא גִּיטָּא לִידַהּ לָא מִיגָּרְשָׁה.",
            vilna_line: 1, en: "According to the Rabbis, who hold that a young woman can accept her own bill of divorce, <b>what is</b> the <i>halakha</i> with regard to the ability of <b>a young woman to appoint an agent to receive her bill of divorce from the hand of her husband?</b> The Gemara explains the two sides of this question: Since a young woman is under her father’s jurisdiction, is she, with regard to acquisitions, <b>considered like</b> an extension of <b>her father’s hand, or</b> is she <b>considered like her father’s courtyard?</b> The Gemara clarifies: She might be <b>considered like her father’s hand,</b> and <b>just as her father can appoint an agent, so too she can appoint an agent. Or perhaps</b> she is <b>considered like her father’s courtyard, and</b> therefore <b>she is not divorced until the bill of divorce</b> actually <b>reaches her possession,</b> as a courtyard cannot appoint an agent, but it can receive a bill of divorce, in the sense that a bill of divorce thrown in his courtyard is considered to be in his possession.", en_lit: "what is a young woman to appoint an agent to receive her bill of divorce from the hand of her husband? considered like her father’s hand, or considered like her father’s courtyard? considered like her father’s hand, just as her father can appoint an agent, so too she can appoint an agent. Or perhaps considered like her father’s courtyard, and she is not divorced until the bill of divorce reaches her possession,",
            sefaria_ref: "Kiddushin.44b.1", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l06", kind: "gemara", he: "וּמִי מְסַפְּקָא לֵיהּ לְרָבָא הָא? וְהָאָמַר רָבָא:\nכָּתַב גֵּט וּנְתָנוֹ בְּיַד עַבְדָּהּ יָשֵׁן וּמְשַׁמַּרְתּוֹ – הֲרֵי זֶה\nגֵּט. נֵיעוֹר – אֵינוֹ גֵּט. נֵיעוֹר אַמַּאי אֵינוֹ גֵּט – דְּהָוְיָא\nלַהּ חָצֵר מִשְׁתַּמֶּרֶת שֶׁלֹּא לְדַעְתָּהּ. וְאִי סָלְקָא דַעְתָּךְ\nכַּחֲצַר אָבִיהָ דָּמְיָא, כִּי מְטָא גִּיטַּהּ לִידַהּ נָמֵי לָא\nתִּיגָּרַשׁ, דְּהָוְיָא לַהּ חָצֵר הַמִּשְׁתַּמֶּרֶת שֶׁלֹּא\nלְדַעַת אָבִיהָ!",
            vilna_line: 6, en: "The Gemara asks: <b>And is Rava uncertain</b> about <b>this</b> matter? <b>But doesn’t Rava say:</b> If one <b>wrote a bill of divorce and placed it in the hand of</b> his wife’s <b>slave,</b> who is <b>sleeping, but</b> she <b>is guarding him,</b> then <b>it is</b> a valid <b>bill of divorce.</b> If the slave was <b>awake,</b> then <b>it is not</b> a valid <b>bill of divorce. Why is it not</b> a valid <b>bill of divorce</b> if he is <b>awake?</b> It is because the slave is <b>for her a courtyard that is not consciously secured by her,</b> i.e., when the slave is awake, he is not fully controlled by her. <b>And if it enters your mind</b> that a young woman is <b>considered like her father’s courtyard,</b> then <b>even when the bill of divorce reaches her possession she should not be divorced, since she is</b> like <b>a courtyard that is not consciously secured by her father.</b>", en_lit: "And is Rava uncertain this But doesn’t Rava say: wrote a bill of divorce and placed it in the hand of slave, sleeping, but is guarding him, it is bill of divorce. awake, it is not bill of divorce. Why is it not bill of divorce awake? for her a courtyard that is not consciously secured by her, And if it enters your mind considered like her father’s courtyard, even when the bill of divorce reaches her possession she should not be divorced, since she is a courtyard that is not consciously secured by her father.",
            sefaria_ref: "Kiddushin.44b.2", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l12", kind: "gemara", he: "אֶלָּא לְעוֹלָם פְּשִׁיטָא לֵיהּ דְּכִי יַד\nאָבִיהָ דָּמְיָא, וְהָכִי קָמִיבַּעְיָא לֵיהּ: מִי אַלִּימָא\nכְּיַד אָבִיהָ לְשַׁוּוֹיֵי אִיהִי שָׁלִיחַ, אוֹ לָא? אֲמַר לֵיהּ: אֵין\nעוֹשָׂה שָׁלִיחַ.",
            vilna_line: 12, en: "<b>Rather, it is actually obvious to</b> Rava <b>that</b> a young woman <b>is considered like her father’s hand</b> and not like his courtyard, <b>and this is what he was asking: Is</b> she just <b>as strong as her father’s hand,</b> to the extent <b>that she can appoint an agent, or not?</b> Rav Naḥman <b>said to him: She cannot appoint an agent.</b>", en_lit: "Rather, it is actually obvious to that is considered like her father’s hand and this is what he was asking: Is as strong as her father’s hand, that she can appoint an agent, or not? said to him: She cannot appoint an agent.",
            sefaria_ref: "Kiddushin.44b.3", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l15", kind: "gemara", he: "אֵיתִיבֵיהּ: קְטַנָּה שֶׁאָמְרָה:\n״הִתְקַבֵּל לִי גִּיטִּי״ – אֵינוֹ גֵּט עַד שֶׁיַּגִּיעַ גֵּט לְיָדָהּ.\nהָא נַעֲרָה – הֲרֵי זֶה גֵּט! הָכָא בְּמַאי עָסְקִינַן – בְּשֶׁאֵין\nלַהּ אָב.",
            vilna_line: 15, en: "Rava <b>raised an objection to him</b> from a mishna (<i>Gittin</i> 65a): In the case of <b>a minor girl who said</b> to an agent: <b>Receive my bill of divorce for me, it is not</b> a <b>valid bill of divorce until the bill of divorce reaches her possession,</b> since a minor is not considered halakhically competent and cannot appoint an agent. Rava inferred from this: <b>But</b> in the case of <b>a young woman, it is a bill of divorce,</b> which indicates that a young woman can appoint an agent. The Gemara answers: <b>With what are we dealing here?</b> With a situation <b>where she does not have a father,</b> and she can appoint an agent since she is of age and is under her own authority. But a betrothed young woman whose father is still alive is under his authority and cannot appoint an agent.", en_lit: "raised an objection to him a minor girl who said Receive my bill of divorce for me, it is not valid bill of divorce until the bill of divorce reaches her possession, But a young woman, it is a bill of divorce, With what are we dealing here? where she does not have a father,",
            sefaria_ref: "Kiddushin.44b.4", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l18", kind: "gemara", he: "הָא מִדְּקָתָנֵי סֵיפָא: אִם אָמַר אָבִיהָ:\n״צֵא וְקַבֵּל גֵּט לְבִתִּי״, אִם רָצָה בַּעַל לַחֲזוֹר בּוֹ – לֹא\nיַחְזוֹר. מִכְּלָל דְּרֵישָׁא בִּדְיֵשׁ לָהּ אָב עָסְקִינַן!\nחַסּוֹרֵי מִיחַסְּרָא וְהָכִי קָתָנֵי: קְטַנָּה שֶׁאָמְרָה:\n״הִתְקַבֵּל לִי גִּיטִּי״ – אֵינוֹ גֵּט, עַד שֶׁיַּגִּיעַ גֵּט לְיָדָהּ.\nהָא נַעֲרָה – הֲרֵי זֶה גֵּט. בַּמֶּה דְּבָרִים אֲמוּרִים – כְּשֶׁאֵין\nלָהּ אָב, אֲבָל יֵשׁ לָהּ אָב וְאָמַר אָבִיהָ: ״צֵא וְקַבֵּל\nלְבִתִּי גִּיטָּהּ״, וְרוֹצֶה בַּעַל לַחְזוֹר – לֹא יַחְזוֹר.",
            vilna_line: 18, en: "The Gemara asks: <b>But from</b> the fact <b>that the latter</b> clause of that same mishna <b>teaches: If her father said</b> to an agent: <b>Go out and receive a bill of divorce for my daughter,</b> then <b>if the husband seeks to retract</b> his decision after he has given the bill of divorce to the agent <b>he cannot retract</b> it, since it is as though the bill of divorce reached her possession, <b>by inference,</b> one can say <b>that</b> in <b>the first</b> clause <b>we are dealing with</b> a case <b>where she has a father.</b> The Gemara answers: The mishna <b>is incomplete and this is what it is teaching:</b> In the case of <b>a minor girl who said: Receive my bill of divorce for me, it is not a bill of divorce until the bill of divorce reaches her possession. But</b> in the case of <b>a young woman, it is a bill of divorce</b> as soon as it reaches her agent’s possession. <b>In what</b> case <b>is this statement said?</b> It is said <b>when she does not have a father. But</b> if <b>she has a father, and her father said</b> to an agent: <b>Go out and receive my daughter’s bill of divorce on</b> her behalf, <b>and the husband seeks to retract</b> his decision, <b>he cannot retract</b> it.", en_lit: "But from that the latter teaches: If her father said Go out and receive a bill of divorce for my daughter, if the husband seeks to retract he cannot retract by inference, that the first we are dealing with where she has a father. is incomplete and this is what it is teaching: a minor girl who said: Receive my bill of divorce for me, it is not a bill of divorce until the bill of divorce reaches her possession. But a young woman, it is a bill of divorce In what is this statement said? when she does not have a father. But she has a father, and her father said Go out and receive my daughter’s bill of divorce on and the husband seeks to retract he cannot retract",
            sefaria_ref: "Kiddushin.44b.5", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "question",
            label: "Can she appoint an agent?",
            speaker: "Rava (continued from 44a)",
            text: "Can a young woman appoint an agent to receive her bill of divorce from the hand of her husband? Is she like her father's hand or like her father's courtyard?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l01",
                vilnaLine: 1,
                note: "Can she appoint an agent?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l01",
                vilnaLine: 2,
                note: "Hand or courtyard"
              }
            ]
          },
          {
            id: "step-02",
            type: "explanation",
            label: "The two sides",
            speaker: "Rava",
            text: "If she is like her father's hand, then just as her father appoints an agent, she too appoints an agent. Or perhaps she is like her father's courtyard, and she is not divorced until the bill of divorce reaches her hand.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l01",
                vilnaLine: 3,
                note: "Like her father's hand"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l01",
                vilnaLine: 5,
                note: "Until it reaches her hand"
              }
            ]
          },
          {
            id: "step-03",
            type: "challenge",
            label: "Rava's own ruling",
            speaker: "Gemara, citing Rava",
            text: "Is Rava in doubt about this? Rava said: if he wrote a bill of divorce and put it in the hand of her slave, who is asleep and she guards him, it is a bill of divorce. If the slave is awake, it is not, because he is a courtyard that is not guarded with her knowledge.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l06",
                vilnaLine: 7,
                note: "In the hand of her slave"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l06",
                vilnaLine: 8,
                note: "Asleep or awake"
              }
            ]
          },
          {
            id: "step-04",
            type: "proof",
            label: "She cannot be like a courtyard",
            speaker: "Gemara",
            text: "If she were like her father's courtyard, then even when the bill of divorce reached her hand she would not be divorced, because she would be a courtyard that is not guarded with her father's knowledge.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l06",
                vilnaLine: 10,
                note: "Like a courtyard"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l06",
                vilnaLine: 10,
                note: "Even when it reaches her hand"
              }
            ]
          },
          {
            id: "step-05",
            type: "clarification",
            label: "How strong is her hand?",
            speaker: "Gemara",
            text: "Rather, it is clear to him that she is like her father's hand, and this is his question: is she as strong as her father's hand, so that she can appoint an agent, or not?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l12",
                vilnaLine: 13,
                note: "As strong as her father's hand?"
              }
            ]
          },
          {
            id: "step-06",
            type: "answer",
            label: "She does not appoint an agent",
            speaker: "Rav Nachman (continued from 44a)",
            text: "He said to him: she does not appoint an agent.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l12",
                vilnaLine: 14,
                note: "He said to him"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l12",
                vilnaLine: 15,
                note: "She does not appoint an agent"
              }
            ]
          },
          {
            id: "step-07",
            type: "objection",
            label: "A minor who said \"receive it for me\"",
            speaker: "Rava, citing a mishna",
            text: "A minor who said \"receive my bill of divorce for me\": it is not a bill of divorce until it reaches her hand. This implies that for a young woman it is a bill of divorce.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l15",
                vilnaLine: 16,
                note: "\"Receive my bill of divorce\""
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l15",
                vilnaLine: 17,
                note: "This implies: a young woman"
              }
            ]
          },
          {
            id: "step-08",
            type: "answer",
            label: "She has no father",
            speaker: "Gemara",
            text: "What are we dealing with here? With one who has no father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l15",
                vilnaLine: 18,
                note: "She has no father"
              }
            ]
          },
          {
            id: "step-09",
            type: "objection",
            label: "The last clause speaks of a father",
            speaker: "Gemara, citing the same mishna",
            text: "The last clause teaches: if her father said to him, \"go and receive my daughter's bill of divorce\", and the husband wants to take it back, he may not. It follows that the first clause is about one who has a father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 19,
                note: "\"Go and receive it\""
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 20,
                note: "It follows"
              }
            ]
          },
          {
            id: "step-10",
            type: "resolution",
            label: "The mishna with words filled in",
            speaker: "Gemara",
            text: "Something is missing, and this is what it teaches: for a minor it is not a bill of divorce until it reaches her hand, but for a young woman it is. When is this said? When she has no father. But if she has a father and he said, \"go and receive my daughter's bill of divorce for her\", and the husband wants to take it back, he may not.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 21,
                note: "Something is missing"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 23,
                note: "When she has no father"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 25,
                note: "He may not take it back"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-043b-s02"
        ],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Since a young woman can receive her own bill of divorce, she can also appoint an agent to receive it.",
            correction: "The answer given is that she does not appoint an agent, and the mishna that implies otherwise is explained as speaking of one who has no father."
          }
        ],
        relatedSugyot: [
          {
            daf: "43b",
            sugyaId: "kiddushin-043b-s02",
            reason: "It cites the mishna that a betrothed young woman and her father may receive her bill of divorce."
          },
          {
            daf: "44a",
            sugyaId: "kiddushin-044a-s03",
            reason: "It ends with the words that introduce this question."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "A sleeping slave guarded by the woman, who is like her courtyard, beside a slave who is awake"
          }
        ],
        quizSeeds: [
          {
            question: "Why is it not a bill of divorce when the slave is awake?",
            answer: "Because he is a courtyard that is not guarded with her knowledge.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l06",
                vilnaLine: 8,
                note: "Asleep or awake"
              }
            ]
          },
          {
            question: "How does the Gemara explain the mishna that implies that a young woman can appoint an agent?",
            answer: "It speaks of a young woman who has no father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l15",
                vilnaLine: 18,
                note: "She has no father"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l18",
                vilnaLine: 23,
                note: "When she has no father"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "naarah",
          "agency",
          "bill-of-divorce",
          "fathers-hand",
          "courtyard",
          "rava",
          "minor"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-044b-s02",
        canonicalRef: "Kiddushin 44b",
        daf: "44b",
        sugyaNumber: 2,
        lineRange: {
          startLineId: "kiddushin-044b-l26",
          endLineId: "kiddushin-044b-l37",
          startVilnaLine: 26,
          endVilnaLine: 39
        },
        display: {
          title: "A minor betrothed without her father's knowledge",
          whats: "Shmuel says that a minor who was betrothed without her father's knowledge needs a bill of divorce and also needs refusal. Karna finds this puzzling: if she needs a bill of divorce, why refusal, and if refusal, why a bill of divorce? They told him that Mar Ukva and his court are in Kafri. They switched the names and sent the question to Rav, who swore that she needs both, and said that the son of Abba bar Abba would never say such a thing. Rav Acha son of Rav Ika gives the reason: a bill of divorce in case the father was content with the betrothal, and refusal in case he was not, so that people will not say that betrothal does not take hold with her sister. Rav Nachman limits this to a case where they arranged the match. Ulla says that she does not need even refusal, and the Gemara gives two versions of his statement.",
          hint: "Why would the same girl need two ways out of one betrothal, when each seems to make the other unnecessary?"
        },
        learning: {
          learnerQuestion: "If a minor was betrothed without her father's knowledge, is there a betrothal at all?",
          coreTension: "A bill of divorce suggests a real betrothal, and refusal suggests that it was not one. Shmuel requires both.",
          coreMove: "Rav Acha son of Rav Ika ties each requirement to a different possibility about the father: perhaps he was content, and perhaps he was not.",
          resolution: "Shmuel and Rav require both a bill of divorce and refusal, because of the doubt about the father, and Rav Nachman says that this is when they arranged the match. Ulla disagrees and says that she does not need even refusal.",
          takeaway: {
            type: "conceptual",
            text: "When it is not known which of two situations is true, a ruling may require what each of them would need."
          },
          ahaMoment: "They switched the names before asking Rav. Rashi explains that Rav was Shmuel's friend, and by switching the names they wanted to see whether he would agree with Karna.",
          learningBlocker: "Refusal here is not a second divorce. The reason given is what people would say about her sister if they saw only a bill of divorce.",
          memoryAnchor: "Perhaps he was content, perhaps he was not: a bill of divorce for the first, refusal for the second."
        },
        lines: [
          { id: "kiddushin-044b-l26", kind: "gemara", he: "אִיתְּמַר: קְטַנָּה שֶׁנִּתְקַדְּשָׁה שֶׁלֹּא לְדַעַת אָבִיהָ,\nאָמַר שְׁמוּאֵל: צְרִיכָה גֵּט, וּצְרִיכָה מֵיאוּן. אָמַר\nקַרְנָא: דְּבָרִים בְּגוֹ: אִם גֵּט, לָמָּה מֵיאוּן? אִם\nמֵיאוּן, לָמָּה גֵּט?",
            vilna_line: 26, en: "§ <b>It was stated</b> that <i>amora’im</i> disagreed in the case of <b>a minor who became betrothed without her father’s consent. Shmuel says:</b> If her husband seeks to divorce her <b>she requires a bill of divorce</b> to sever the marriage, <b>and she</b> also <b>requires refusal,</b> which annuls a betrothal that is valid by rabbinic law but not by Torah law. <b>Karna says:</b> There are puzzling <b>matters</b> included <b>within</b> this statement, since it is self-contradictory: <b>If</b> she needs <b>a bill of divorce,</b> and the betrothal is evidently treated as a proper betrothal, <b>why</b> does she require <b>refusal?</b> Conversely, <b>if</b> she requires <b>refusal,</b> indicating that her betrothal was of no consequence by Torah law, <b>why</b> does she require <b>a bill of divorce?</b>", en_lit: "It was stated a minor who became betrothed without her father’s consent. Shmuel says: she requires a bill of divorce and she requires refusal, Karna says: matters within If a bill of divorce, why refusal? if refusal, why a bill of divorce?",
            sefaria_ref: "Kiddushin.44b.6", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l29", kind: "gemara", he: "אֲמַרוּ לֵיהּ: הָא מָר עוּקְבָא וּבֵי\nדִינֵיהּ בְּכַפְרִי. אַפְכוּהָ, שַׁדְּרוּהָ לְקַמֵּיהּ דְּרַב. אֲמַר\nלְהוּ: הָאֱלֹהִים! צְרִיכָה גֵּט, וּצְרִיכָה מֵיאוּן. וְחַס\nלֵיהּ לְזַרְעֵיהּ דְּאַבָּא בַּר אַבָּא, דְּנֵימָא הָכִי.",
            vilna_line: 29, en: "The Sages <b>said to him: Now</b> that <b>Mar Ukva and his court are in</b> the town of <b>Kafrei,</b> let us pose the question to them. Furthermore, <b>they reversed</b> the names of the respective opinions of Shmuel and Karna and <b>sent</b> the question <b>before Rav.</b> He <b>said to</b> the messengers in the form of an oath: <b>By God! She requires a bill of divorce and she requires refusal. And</b> God <b>forbid that the seed of Abba bar Abba,</b> i.e., Shmuel, should <b>say such</b> a thing, that she does not require both.", en_lit: "said to him: Now Mar Ukva and his court are in Kafrei, they reversed sent before Rav. said to By God! She requires a bill of divorce and she requires refusal. And forbid that the seed of Abba bar Abba, say such",
            sefaria_ref: "Kiddushin.44b.7", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l32", kind: "gemara", he: "וְטַעְמָא\nמַאי? אָמַר רַב אַחָא בְּרֵיהּ דְּרַב אִיקָא: צְרִיכָה גֵּט –\nשֶׁמָּא נִתְרַצָּה הָאָב בְּקִידּוּשִׁין, צְרִיכָה מֵיאוּן –\nשֶׁמָּא לֹא נִתְרַצָּה הָאָב בְּקִידּוּשִׁין, וְיֹאמְרוּ אֵין\nקִידּוּשִׁין תּוֹפְסִין בַּאֲחוֹתָהּ.",
            vilna_line: 32, en: "The Gemara asks: <b>And what is the reason</b> that there is a need for both a bill of divorce and refusal? <b>Rav Aḥa, son of Rav Ika, said: She requires a bill of divorce</b> because <b>perhaps the father desired the betrothal,</b> which would mean it would take effect retroactively. <b>She</b> also <b>requires refusal</b> because <b>perhaps the father did not desire the betrothal,</b> and it did not take effect. If she receives only a bill of divorce, <b>and</b> her former husband proceeds to betroth her sister, people <b>will say</b> that the <b>betrothal does not take effect with her sister.</b> The <i>halakha</i> is that betrothal can take effect with the sister of one’s wife or former wife only after the first wife has died. She is therefore required to perform refusal, to indicate that the validity of her betrothal was uncertain. If he later betroths her sister, he would be required to divorce her due to the uncertainty if this second betrothal took effect.", en_lit: "And what is the reason Rav Aḥa, son of Rav Ika, said: She requires a bill of divorce perhaps the father desired the betrothal, She requires refusal perhaps the father did not desire the betrothal, and will say betrothal does not take effect with her sister.",
            sefaria_ref: "Kiddushin.44b.8", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l36", kind: "gemara", he: "אָמַר רַב נַחְמָן: וְהוּא\nשֶׁשִּׁדְּכוּ.",
            vilna_line: 36, en: "<b>Rav Naḥman said: And this</b> concern that the father of a minor might later state that he desired her betrothal is relevant only <b>when they arranged</b> the match before she betrothed herself, as in that case it is likely that the father desired the betrothal.", en_lit: "Rav Naḥman said: And this when they arranged",
            sefaria_ref: "Kiddushin.44b.9", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l37", kind: "gemara", he: "עוּלָּא אָמַר: אֲפִילּוּ מֵיאוּן אֵינָהּ צְרִיכָה. אַף עַל גַּב דְּשִׁידְּכוּ? מַאן דְּמַתְנֵי הָא, לָא\nמַתְנֵי הָא. אִיכָּא דְּאָמְרִי אָמַר עוּלָּא: קְטַנָּה שֶׁנִּתְקַדְּשָׁה שֶׁלֹּא לְדַעַת אָבִיהָ – אֲפִילּוּ\nמֵיאוּן אֵינָהּ צְרִיכָה.",
            vilna_line: 37, en: "The Gemara quotes another opinion. <b>Ulla said:</b> If a minor accepted betrothal without her father’s consent, her betrothal does not take effect, and <b>she does not even require refusal.</b> The Gemara asks: Does Ulla’s statement apply <b>even though they arranged</b> the match? The Gemara answers: <b>He who teaches this does not teach that.</b> The one who cited Ulla’s statement does not hold that Shmuel’s ruling applies only in the case of an arranged match, rather it applies in all cases. According to this opinion, Ulla stated his <i>halakha</i> only in a case where the match was not arranged. <b>There are</b> those <b>who say</b> that <b>Ulla says:</b> If <b>a minor became betrothed without her father’s consent, she does not even require refusal,</b> including a case where the match was arranged.", en_lit: "Ulla said: she does not even require refusal. even though they arranged He who teaches this does not teach that. There are who say Ulla says: a minor became betrothed without her father’s consent, she does not even require refusal,",
            sefaria_ref: "Kiddushin.44b.10", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "ruling",
            label: "Both a bill of divorce and refusal",
            speaker: "Shmuel",
            text: "A minor who was betrothed without her father's knowledge needs a bill of divorce and needs refusal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l26",
                vilnaLine: 27,
                note: "Shmuel: both"
              }
            ]
          },
          {
            id: "step-02",
            type: "challenge",
            label: "Something puzzling inside",
            speaker: "Karna",
            text: "There are things inside this. If a bill of divorce, why refusal? If refusal, why a bill of divorce?",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l26",
                vilnaLine: 28,
                note: "Karna's question"
              }
            ]
          },
          {
            id: "step-03",
            type: "narrative",
            label: "The question is sent to Rav",
            speaker: "Gemara",
            text: "They said to him: Mar Ukva and his court are in Kafri. They switched it and sent it before Rav. Rashi explains that they gave Karna's opinion in Shmuel's name and Shmuel's in Karna's name.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l29",
                vilnaLine: 29,
                note: "Mar Ukva and his court"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l29",
                vilnaLine: 30,
                note: "They switched it"
              }
            ]
          },
          {
            id: "step-04",
            type: "ruling",
            label: "Rav requires both",
            speaker: "Rav",
            text: "He said to them: by God! She needs a bill of divorce and needs refusal, and Heaven forbid that the offspring of Abba bar Abba should say such a thing. Rashi explains that Abba bar Abba was Shmuel's father.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l29",
                vilnaLine: 31,
                note: "She needs both"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l29",
                vilnaLine: 32,
                note: "Abba bar Abba"
              }
            ]
          },
          {
            id: "step-05",
            type: "reason",
            label: "The doubt about the father",
            speaker: "Rav Acha son of Rav Ika",
            text: "She needs a bill of divorce, perhaps the father was content with the betrothal. She needs refusal, perhaps the father was not content with the betrothal, and people will say that betrothal does not take hold with her sister.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l32",
                vilnaLine: 34,
                note: "Perhaps he was content"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l32",
                vilnaLine: 35,
                note: "Perhaps he was not"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l32",
                vilnaLine: 36,
                note: "Her sister"
              }
            ]
          },
          {
            id: "step-06",
            type: "qualification",
            label: "When they arranged the match",
            speaker: "Rav Nachman",
            text: "This is when they arranged the match.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l36",
                vilnaLine: 37,
                note: "They arranged the match"
              }
            ]
          },
          {
            id: "step-07",
            type: "dispute",
            label: "Not even refusal",
            speaker: "Ulla",
            text: "She does not need even refusal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l37",
                vilnaLine: 37,
                note: "Ulla: not even refusal"
              }
            ]
          },
          {
            id: "step-08",
            type: "clarification",
            label: "Even when they arranged the match?",
            speaker: "Gemara",
            text: "Even though they arranged the match? The one who teaches this does not teach that.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l37",
                vilnaLine: 37,
                note: "Does it apply even then?"
              }
            ]
          },
          {
            id: "step-09",
            type: "alternative",
            label: "Another version of Ulla",
            speaker: "Gemara, in the name of Ulla",
            text: "Some say that Ulla said: a minor who was betrothed without her father's knowledge does not need even refusal. Rashi explains that in this version Ulla speaks without distinguishing whether they arranged the match or not.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l37",
                vilnaLine: 38,
                note: "Some say"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "Shmuel requires both because the minor was betrothed twice.",
            correction: "There was one betrothal. The two requirements come from the doubt whether the father was content with it."
          }
        ],
        relatedSugyot: [
          {
            daf: "44b",
            sugyaId: "kiddushin-044b-s03",
            reason: "It brings objections to Ulla."
          }
        ],
        visualizableElements: [
          {
            type: "contrast",
            item: "Two possibilities side by side: a father who was content with the betrothal, and a father who was not"
          }
        ],
        quizSeeds: [
          {
            question: "Why does she need a bill of divorce, according to Rav Acha son of Rav Ika?",
            answer: "Perhaps the father was content with the betrothal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l32",
                vilnaLine: 34,
                note: "Perhaps he was content"
              }
            ]
          },
          {
            question: "What does Rav Nachman add to the ruling?",
            answer: "That it applies when they arranged the match.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l36",
                vilnaLine: 37,
                note: "They arranged the match"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "minor",
          "betrothal",
          "refusal",
          "bill-of-divorce",
          "fathers-consent",
          "shmuel",
          "rav",
          "karna",
          "ulla"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      },
      {
        id: "kiddushin-044b-s03",
        canonicalRef: "Kiddushin 44b",
        daf: "44b",
        sugyaNumber: 3,
        lineRange: {
          startLineId: "kiddushin-044b-l39",
          endLineId: "kiddushin-044b-l44",
          startVilnaLine: 39,
          endVilnaLine: 44
        },
        display: {
          title: "Two objections to Ulla",
          whats: "Rav Kahana objects from a mishna: if any of these women died, or refused, or were divorced, or were found to be an ailonit, their co-wives are permitted. Who betrothed the one who refused? If it was her father, refusal would not be enough, and she would need a proper bill of divorce. So she must have betrothed herself, and still the mishna says that she needs refusal. Rav Kahana answers his own objection: it was a case where she had become an orphan in her father's lifetime. Rav Hamnuna objects from a teaching that a father may not sell his daughter to relatives, while in the name of Rabbi Elazar they said that he may. The amud ends before the objection is complete.",
          hint: "Can a girl whose father is alive be treated as if she were an orphan?"
        },
        learning: {
          learnerQuestion: "If a minor's own betrothal needs refusal in the mishna, how can Ulla say that she does not need even refusal?",
          coreTension: "The mishna speaks of a minor who refused. Refusal would not be enough if her father had betrothed her, so she seems to have betrothed herself, and yet refusal was needed.",
          coreMove: "Rav Kahana asks who betrothed her and rules out the father. He then finds a case in which her father is alive but she is treated as an orphan.",
          resolution: "Rav Kahana resolves his own objection: she had become an orphan in her father's lifetime. Rav Hamnuna's objection continues on the next amud.",
          takeaway: {
            type: "logical_principle",
            text: "A source that seems to contradict a ruling may be speaking of a special case, so the first step is to ask exactly what case it describes."
          },
          ahaMoment: "Rav Kahana both raises the objection and resolves it.",
          learningBlocker: "\"An orphan in her father's lifetime\" does not mean that her father died. Rashi explains that her father married her to another man and she was widowed or divorced while still a minor, so her father no longer has authority over her.",
          memoryAnchor: "An orphan whose father is alive."
        },
        lines: [
          { id: "kiddushin-044b-l39", kind: "gemara", he: "מֵתִיב רַב כָּהֲנָא: וְכוּלָּן, אִם מֵתוּ, אוֹ מֵיאֲנוּ, אוֹ נִתְגָּרְשׁוּ, אוֹ\nשֶׁנִּמְצְאוּ אַיְילוֹנִיּוֹת – צָרוֹתֵיהֶן מוּתָּרוֹת.",
            vilna_line: 39, en: "<b>Rav Kahana raises an objection:</b> The mishna in <i>Yevamot</i> (2a) teaches that if a potential <i>yevama</i> is in one of the fifteen categories of women forbidden to the <i>yavam</i> as a relative, not only is she forbidden to him, but he also may not perform levirate marriage with any of her rival wives. The Sages then clarified this <i>halakha</i>: <b>And if,</b> before the husband had died, <b>any of</b> those forbidden women <b>had died, or had performed refusal; or had been divorced; or had been found</b> to be <b>a sexually underdeveloped woman [<i>ailonit</i>],</b> who is incapable of bearing children, then <b>her rival wives are permitted</b> to the <i>yavam</i>.", en_lit: "Rav Kahana raises an objection: And if, any of had died, or had performed refusal; or had been divorced; or had been found a sexually underdeveloped woman [ailonit], her rival wives are permitted",
            sefaria_ref: "Kiddushin.44b.11", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l40", kind: "gemara", he: "דְּקַדְּשַׁהּ מַאן? אִילֵימָא דְּקַדְּשַׁהּ אָבִיהָ, בְּמֵיאוּן\nסַגִּי לַהּ?! גֵּט מְעַלְּיָא בָּעֲיָא! אֶלָּא לָאו דְּקַדִּשָׁה אִיהִי נַפְשַׁהּ, וְקָתָנֵי דְּבָעֲיָא מֵיאוּן!",
            vilna_line: 40, en: "Rav Kahana focuses on the case of one who performed refusal: With regard to this refusal that she performed, what type of betrothal did it follow? <b>When she was betrothed by whom? If we say</b> that <b>her father betrothed her</b> to the brother who died, is <b>refusal</b> alone <b>enough for her</b> to dissolve the marriage? Doesn’t she <b>require a proper bill of divorce? Rather, is it not</b> referring to a case <b>where she betrothed herself</b> when she was a minor, <b>and</b> the mishna nevertheless <b>teaches that she requires refusal.</b> This presents a difficulty for Ulla, who holds that she does not need even refusal.", en_lit: "When she was betrothed by whom? If we say her father betrothed her refusal enough for her require a proper bill of divorce? Rather, is it not where she betrothed herself and teaches that she requires refusal.",
            sefaria_ref: "Kiddushin.44b.12", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l41", kind: "gemara", he: "הוּא\nמוֹתֵיב לַהּ וְהוּא מְפָרֵק לַהּ: כְּגוֹן שֶׁנַּעֲשָׂה לָהּ מַעֲשֵׂה יְתוֹמָה בְּחַיֵּי הָאָב.",
            vilna_line: 41, en: "The Gemara comments: Rav Kahana <b>raised the objection and he resolved it:</b> The mishna refers to a case <b>where she became</b> like <b>an orphan in her father’s lifetime,</b> i.e., her father betrothed her to a man, and she was subsequently widowed or divorced while still a minor. In that case, the same <i>halakha</i> as that of an orphan applies to her, in that her father does not have the right to betroth her again, although he is still alive. If she then would betroth herself, her betrothal is not effective by Torah law, because she is still a minor. It does take effect by rabbinic law, and she can annul that marriage by performing refusal. This would not be a question for Ulla, as he stated his ruling in a case where it was the first betrothal of the minor.", en_lit: "raised the objection and he resolved it: where she became an orphan in her father’s lifetime,",
            sefaria_ref: "Kiddushin.44b.13", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l42", kind: "gemara", he: "מֵתִיב\nרַב הַמְנוּנָא: אֵין מוֹכְרָהּ לִקְרוֹבִים. מִשּׁוּם רַבִּי אֶלְעָזָר אָמְרוּ: מוֹכְרָהּ לִקְרוֹבִים.",
            vilna_line: 42, en: "<b>Rav Hamnuna raises an objection:</b> It is taught in a <i>baraita</i> with regard to a Hebrew maidservant: A father <b>cannot sell</b> his minor daughter as a Hebrew maidservant <b>to</b> her <b>relatives</b> because the Torah requires that the one who purchases a maidservant be able to marry her. The Sages <b>said in the name of Rabbi Elazar:</b> He can <b>sell her</b> even <b>to</b> her <b>relatives,</b> as sometimes a Hebrew maidservant serves only in that capacity, without marrying the master.", en_lit: "Rav Hamnuna raises an objection: cannot sell to relatives said in the name of Rabbi Elazar: sell her to relatives,",
            sefaria_ref: "Kiddushin.44b.14", commentaries: { rashi: [], tosafot: [] } },
          { id: "kiddushin-044b-l44", kind: "gemara", he: "ושוין",
            vilna_line: 44, en: "",
            sefaria_ref: "Kiddushin.44b.15", commentaries: { rashi: [], tosafot: [] } }
        ],
        argumentFlow: [
          {
            id: "step-01",
            type: "objection",
            label: "The mishna about co-wives",
            speaker: "Rav Kahana, citing a mishna",
            text: "And all of them, if they died, or refused, or were divorced, or were found to be an ailonit, their co-wives are permitted.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l39",
                vilnaLine: 39,
                note: "And all of them"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l39",
                vilnaLine: 40,
                note: "Their co-wives are permitted"
              }
            ]
          },
          {
            id: "step-02",
            type: "inference",
            label: "Who betrothed her?",
            speaker: "Rav Kahana",
            text: "If her father betrothed her, is refusal enough for her? She needs a proper bill of divorce. Rather, she betrothed herself, and it teaches that she needs refusal.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l40",
                vilnaLine: 40,
                note: "Who betrothed her?"
              },
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l40",
                vilnaLine: 41,
                note: "She betrothed herself"
              }
            ]
          },
          {
            id: "step-03",
            type: "answer",
            label: "An orphan in her father's lifetime",
            speaker: "Rav Kahana",
            text: "He raised it and he resolved it: for example, where she had become an orphan in her father's lifetime.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l41",
                vilnaLine: 42,
                note: "An orphan in her father's lifetime"
              }
            ]
          },
          {
            id: "step-04",
            type: "objection",
            label: "Selling a daughter to relatives",
            speaker: "Rav Hamnuna, citing a tannaitic teaching",
            text: "He may not sell her to relatives. In the name of Rabbi Elazar they said: he may sell her to relatives. The amud ends here, before the point of the objection.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l42",
                vilnaLine: 43,
                note: "Selling to relatives"
              }
            ]
          }
        ],
        conceptRefs: [],
        requiresUnderstanding: [
          "kiddushin-044b-s02"
        ],
        prerequisiteKnowledge: [],
        misconceptions: [
          {
            misconception: "An orphan in her father's lifetime is a girl whose father has died.",
            correction: "Rashi explains that her father is alive, but she was married by him and then widowed or divorced as a minor, so he has no authority over her."
          }
        ],
        relatedSugyot: [
          {
            daf: "44b",
            sugyaId: "kiddushin-044b-s02",
            reason: "It gives the statement of Ulla that is questioned here."
          }
        ],
        visualizableElements: [
          {
            type: "sequence",
            item: "A father marries off his minor daughter, she is widowed or divorced, and then she betroths herself while her father is alive"
          }
        ],
        quizSeeds: [
          {
            question: "Why does Rav Kahana say that the father could not have betrothed the girl who refused?",
            answer: "Because then refusal would not be enough, and she would need a proper bill of divorce.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l40",
                vilnaLine: 40,
                note: "Who betrothed her?"
              }
            ]
          },
          {
            question: "How does Rav Kahana resolve his own objection?",
            answer: "She had become an orphan in her father's lifetime.",
            sourceRefs: [
              {
                sourceType: "gemara",
                lineId: "kiddushin-044b-l41",
                vilnaLine: 42,
                note: "An orphan in her father's lifetime"
              }
            ]
          }
        ],
        finalRuling: "",
        difficulty: "advanced",
        alternateAngles: [],
        topicTags: [
          "refusal",
          "minor",
          "co-wives",
          "orphan-in-fathers-lifetime",
          "rav-kahana",
          "rav-hamnuna",
          "ulla",
          "selling-a-daughter"
        ],
        review: {
          content: "ai_generated",
          sourceRefs: "ai_generated"
        }
      }
    ],
    glossary: [
      {
        he: "חצר המשתמרת לדעתה",
        translit: "chatzer hamishtameret leda'atah",
        en: "A courtyard that is guarded with her knowledge."
      },
      {
        he: "מיאון",
        translit: "mi'un",
        en: "Refusal, by which a minor leaves a betrothal that was not made by her father. The Gemara here discusses when it is needed."
      },
      {
        he: "חסורי מיחסרא",
        translit: "chasorei michasra",
        en: "Something is missing: the Gemara reads the mishna with words filled in."
      },
      {
        he: "שידכו",
        translit: "shidechu",
        en: "They arranged the match. Rashi: he arranged it with her father before the betrothal."
      },
      {
        he: "אילונית",
        translit: "ailonit",
        en: "A woman found to be incapable of bearing children."
      },
      {
        he: "צרות",
        translit: "tzarot",
        en: "Co-wives: other wives of the same husband."
      }
    ],
    rashiLines: [
      {
        id: "rashi-kiddushin-044b-001",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 1,
        he: "נערה. לרבנן דאמרי מקבלת את גיטה מהו שתעשה אחר שליח לקבל",
        en: "\"A na'arah\" - according to the Rabbis, who say that she receives her bill of divorce, can she appoint another person as an agent to receive",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l01"
        ]
      },
      {
        id: "rashi-kiddushin-044b-002",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 2,
        he: "את גיטה בחיי אביה: כיד אביה כו'. הא דאמרי רבנן דהיא עצמה",
        en: "her bill of divorce in her father's lifetime? \"Like her father's hand\", etc. - what the Rabbis said, that she herself",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l01"
        ]
      },
      {
        id: "rashi-kiddushin-044b-003",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 3,
        he: "מקבלת מאי סבירא להו ליד אביה מדמו לה או לחצר אביה מדמו לה:",
        en: "receives it, what do they hold: do they compare her to her father's hand, or do they compare her to her father's courtyard?",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l01"
        ]
      },
      {
        id: "rashi-kiddushin-044b-004",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 4,
        he: "ומי מספקא ליה לרבא. שיהא על אדם בן דעת תורת חצר כשהוא",
        en: "\"And is Rava in doubt\" - whether a person of understanding has the law of a courtyard when he is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-005",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 5,
        he: "ניעור: ישן והיא משמרתו הרי זה",
        en: "awake? \"Asleep and she guards him, this is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-006",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 6,
        he: "גט. דהויא לה חצר המשתמרת",
        en: "a bill of divorce\" - for he is for her a courtyard that is guarded",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-007",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 7,
        he: "לדעתה על ידה: ניעור אינו גט.",
        en: "with her knowledge, by her. \"Awake, it is not a bill of divorce\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-008",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 8,
        he: "דהויא חצר המשתמרת לדעת העבד",
        en: "for he is a courtyard guarded with the knowledge of the slave",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-009",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 9,
        he: "עצמו ואינו דומה לחצר גמורה דכי",
        en: "himself, and he is not like a full courtyard, for when",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-010",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 10,
        he: "אתרבאי חצירה משום דסתם חצר",
        en: "her courtyard was included, it was because an ordinary courtyard",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-011",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 11,
        he: "משתמרת על פי הבעלים שגדרה",
        en: "is guarded by its owner, who fences it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06"
        ]
      },
      {
        id: "rashi-kiddushin-044b-012",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 12,
        he: "סביב ופותח ונועל: אינו גט עד",
        en: "around and opens and locks it. \"It is not a bill of divorce until",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l06",
          "kiddushin-044b-l15"
        ]
      },
      {
        id: "rashi-kiddushin-044b-013",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 13,
        he: "שיגיע גט לידה. דאין שליחות לקטן",
        en: "it reaches her hand\" - for there is no agency for a minor;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l15"
        ]
      },
      {
        id: "rashi-kiddushin-044b-014",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 14,
        he: "הילכך המביאו לה יהא שלוחו של",
        en: "therefore the one who brings it to her is to be the husband's agent",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l15"
        ]
      },
      {
        id: "rashi-kiddushin-044b-015",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 15,
        he: "בעל להולכה ויתננו לה: אם אמר לו",
        en: "for delivery, and he gives it to her. \"If her father",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l15",
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-016",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 16,
        he: "אביה. של קטנה: אם רצה הבעל",
        en: "said to him\" - of a minor. \"If the husband wants",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-017",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 17,
        he: "לחזור בו. משנמסרו לו: לא יחזור.",
        en: "to take it back\" - after he handed it to him. \"He may not take it back\" -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-018",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 18,
        he: "דשליח לקבלה הויא הוא ומשבא גט",
        en: "for he is an agent for receiving, and once the bill of divorce comes",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-019",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 19,
        he: "לידו נתגרשה ואפילו נשרף הגט",
        en: "to his hand she is divorced, even if the bill of divorce is burned",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-020",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 20,
        he: "מיד: במה דברים אמורים. דקטנה",
        en: "immediately. \"When is this said\" - that for a minor",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-021",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 21,
        he: "לא שייך בה שליחות כשאין לה אב",
        en: "there is no agency: when she has no father;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-022",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 22,
        he: "אבל יש לה אב ואמר ליה אביה כו'",
        en: "\"but if she has a father and her father said to him\", etc. -",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-023",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 23,
        he: "כלומר אבל יש לה אב שייך בה",
        en: "that is to say, but if she has a father, she does have",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-024",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 24,
        he: "שליחות ע\"פ אביה אפי' נערה שאם",
        en: "agency by her father's word, even a na'arah; for if",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-025",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 25,
        he: "אמר לו אביה בין של קטנה בין של",
        en: "her father said to him, whether of a minor or of",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-026",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 26,
        he: "נערה התקבל לבתי כו' ומהשתא לא",
        en: "a na'arah, \"receive it for my daughter\", etc. And now there is no",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-027",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 27,
        he: "תקשי דיוקא דרישא דהא בשאין לה",
        en: "difficulty from the inference from the first clause, for it is about one who has no",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18"
        ]
      },
      {
        id: "rashi-kiddushin-044b-028",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 28,
        he: "אב קאי: קטנה שנתקדשה שלא",
        en: "father. \"A minor who was betrothed without",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l18",
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-029",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 29,
        he: "לדעת אביה. לא אמר לה אביה",
        en: "her father's knowledge\" - her father did not tell her",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-030",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 30,
        he: "לקבלם ולא ידע ובקטנה הכל מודים",
        en: "to accept it and did not know; and about a minor all concede",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-031",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 31,
        he: "שאין קידושיה קידושין שלא לדעתו:",
        en: "that her betrothal is not a betrothal without his knowledge.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-032",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 32,
        he: "צריכה גט וצריכה מיאון. כדאמר",
        en: "\"She needs a bill of divorce and needs refusal\" - as it gives",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-033",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 33,
        he: "טעמא לקמיה: אמר קרנא דברים",
        en: "the reason further on. \"Karna said: there are things",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-034",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 34,
        he: "בגו. כך אמר קרנא יש דברים בתוך",
        en: "inside\" - this is what Karna said: there are things within",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-035",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 35,
        he: "דבר זה כלומר יש תשובה ותימה",
        en: "this matter, that is to say, there is an objection and a wonder",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26"
        ]
      },
      {
        id: "rashi-kiddushin-044b-036",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 36,
        he: "בדברי שמואל: אמרו ליה. בני בית",
        en: "about Shmuel's words. \"They said to him\" - the members of the study",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l26",
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-037",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 37,
        he: "המדרש לקרנא: הא מר עוקבא",
        en: "hall, to Karna. \"Mar Ukva",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-038",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 38,
        he: "ובית דינו בכפרי. שם מקום סמוך",
        en: "and his court are in Kafri\" - the name of a place near",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-039",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 39,
        he: "לנו אם נהרדעא ששמואל שם רחוק",
        en: "to us; if Neharde'a, where Shmuel is, is far",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-040",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 40,
        he: "ממנו בא ונשאל למר עוקבא והוא",
        en: "from us, come and let us ask Mar Ukva; and he",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-041",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 41,
        he: "היה אב ב\"ד בימי שמואל כדאמר",
        en: "was the head of the court in Shmuel's days, as it says",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-042",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 42,
        he: "במו\"ק (דף טז:): אפכוה ושדרוה",
        en: "in Mo'ed Katan (16b). \"They switched it and sent it",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-043",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 43,
        he: "לקמיה דרב. בשם קרנא צריכה",
        en: "before Rav\" - in Karna's name: she needs",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-044",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 44,
        he: "גט ומיאון ובשם שמואל דברים בגו",
        en: "a bill of divorce and refusal; and in Shmuel's name: there are things inside;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-045",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 45,
        he: "ושדרוה לקמיה דרב לידע אם יודה",
        en: "and they sent it before Rav to know whether he would concede",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-046",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 46,
        he: "לדברי שמואל שהיה חלוק על הדבר",
        en: "to the words of Shmuel, who disagreed about the matter;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-047",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 47,
        he: "ומשום דרב אוהבו של שמואל היה",
        en: "and because Rav was Shmuel's friend",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-048",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 48,
        he: "אפכוה אולי יודה לדברי קרנא שאמרו",
        en: "they switched it: perhaps he would concede to Karna's words, which they said",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-049",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 49,
        he: "בשם שמואל: אבא בר אבא. אבוה",
        en: "in Shmuel's name. \"Abba bar Abba\" - he was the father",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29"
        ]
      },
      {
        id: "rashi-kiddushin-044b-050",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 50,
        he: "דשמואל הוה: וצריכה מיאון שמא",
        en: "of Shmuel. \"And she needs refusal: perhaps",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l29",
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-051",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 51,
        he: "לא נתרצה האב בקידושיה ויאמרו",
        en: "the father was not content with her betrothal, and they will say\",",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-052",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 52,
        he: "כו'. הרואה שהצרכנוה גט סבור",
        en: "etc. - one who sees that we required a bill of divorce for her thinks",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-053",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 53,
        he: "שנתרצה האב בקידושיה והוה ליה",
        en: "that the father was content with her betrothal, and she is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-054",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 54,
        he: "גרושתו מעליא ושוב אין קידושין",
        en: "his full divorcee, and betrothal no longer takes",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-055",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 55,
        he: "תופסין לו באחותה שאחות גרושתו",
        en: "hold for him with her sister, for the sister of his divorcee",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32"
        ]
      },
      {
        id: "rashi-kiddushin-044b-056",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 56,
        he: "בכרת דכתיב (ויקרא יח) בחייה כל שבחייה ואי קדיש אחותה אתי לאפוקה בלא גט: והוא ששידכו. הא דאמר צריכה גט כששידך בה",
        en: "is under karet, as it is written \"in her lifetime\" [Leviticus 18:18]: all that is in her lifetime; and if he betroths her sister, they will come to let her go without a bill of divorce. \"And this is when they arranged the match\" - what was said, that she needs a bill of divorce, is when he arranged the match for her",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l32",
          "kiddushin-044b-l36"
        ]
      },
      {
        id: "rashi-kiddushin-044b-057",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 57,
        he: "לאביה קודם קידושין דאיכא לספוקי שמא נתרצה כששמע והוו להו קידושין למפרע: אפי' מיאון אינה צריכה. שאין מעשה קטנה",
        en: "with her father before the betrothal, for one may be in doubt that perhaps he was content when he heard, and it became a betrothal from the start. \"She does not need even refusal\" - for the act of a minor",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l36",
          "kiddushin-044b-l37"
        ]
      },
      {
        id: "rashi-kiddushin-044b-058",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 58,
        he: "כלום בחיי אביה: ומתמה גמרא אפילו שידכו אמר עולא דאף מיאון אינה צריכה: ומשני דמתני הא לא מתני הא. מאן דמתני פלוגתא",
        en: "is nothing in her father's lifetime. And the Gemara wonders: even if they arranged the match, did Ulla say that she does not need even refusal? And it answers that the one who teaches this does not teach that: the one who teaches the dispute",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l37"
        ]
      },
      {
        id: "rashi-kiddushin-044b-059",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 59,
        he: "דעולא אדשמואל לא מתני אדשמואל האי פירושא דפריש בה ר\"נ והוא ששידכו: איכא דאמרי אמר עולא. מילתא באפיה נפשיה הוא",
        en: "of Ulla about Shmuel does not teach about Shmuel this explanation that Rav Nachman gave, \"and this is when they arranged the match\". \"Some say that Ulla said\" - as a matter in its own right",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l37"
        ]
      },
      {
        id: "rashi-kiddushin-044b-060",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 60,
        he: "מתני לה ולא אדרב ושמואל וסתמא קאמר ליה ולא שנא שידכו ולא שנא לא שידכו: וכולן. ט\"ו עריות ששנינו ביבמות שפוטרות",
        en: "he teaches it, and not about Rav and Shmuel, and he says it without qualification, no matter whether they arranged the match or did not arrange it. \"And all of them\" - the fifteen forbidden women that we learned in Yevamot, who exempt",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l37",
          "kiddushin-044b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-044b-061",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 61,
        he: "צרותיהן וצרות צרותיהן מן החליצה ומן היבום ויליף לה מקרא שהערוה הנופלת ליבום לפני קרוב שהיא עליו בכרת פטורה ופוטרת",
        en: "their co-wives, and the co-wives of their co-wives, from chalitzah and from levirate marriage; and it learns this from a verse, that a forbidden woman who comes for levirate marriage before a relative to whom she is forbidden under karet is exempt, and exempts",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-044b-062",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 62,
        he: "צרתה וכולן העריות אם מתו קודם שמת הבעל או מיאנו בבעל או נתגרשו (קודם מיאון) דכשמתה ונפלה הצרה לפני היבם לא",
        en: "her co-wife. And all these forbidden women, if they died before the husband died, or refused the husband, or were divorced (before refusal): when she died and the co-wife came before the yavam, she was not",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-044b-063",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 63,
        he: "צרת ערוה היתה ולא פטרה ערוה צרותיה ומותרות ליבם וקתני בתו באותן ט\"ו וקאמר דאם מיאנה בחיי אחי אביה שהוא",
        en: "the co-wife of a forbidden woman, and the forbidden woman did not exempt her co-wives, and they are permitted for levirate marriage. And it teaches his daughter among those fifteen, and it says that if she refused in the lifetime of her father's brother, who is",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l39"
        ]
      },
      {
        id: "rashi-kiddushin-044b-064",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 64,
        he: "בעלה ומת לאחר מיאון צרתה מתייבמת לאביה אלמא יש לנו בתו ממאנת בחיי אביה והיכי דמי: אי דקדשה אביה לאחיו",
        en: "her husband, and he died after the refusal, her co-wife is taken in levirate marriage by her father. This shows that we have his daughter refusing in her father's lifetime; and what is the case? \"If her father betrothed her\" - to his brother,",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l39",
          "kiddushin-044b-l40"
        ]
      },
      {
        id: "rashi-kiddushin-044b-065",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 65,
        he: "במיאון סגי לה. בתמיה והלא זיכתה תורה לאב בקידושי בתו: דקדשה איהי נפשה. שלא לדעת אביה: מעשה יתומה בחיי",
        en: "\"is refusal enough for her\" - in astonishment: but the Torah gave the father the right to his daughter's betrothal! \"She betrothed herself\" - without her father's knowledge. \"The act of an orphan in the lifetime",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l40",
          "kiddushin-044b-l41"
        ]
      },
      {
        id: "rashi-kiddushin-044b-066",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 66,
        he: "האב. כגון שהשיאה אביה לאחר ונתארמלה או נתגרשה בקטנותה שהרי היא בחיי אביה כיתומה דכיון שהשיאה אין לאביה רשות בה",
        en: "of the father\" - for example, where her father married her to another man and she was widowed or divorced while a minor, for she is like an orphan in her father's lifetime, since once he married her off her father has no authority over her;",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l41"
        ]
      },
      {
        id: "rashi-kiddushin-044b-067",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 67,
        he: "ואחרי כן קדשה היא את עצמה לאחי אביה דהני קידושין בעו מיאון שלא היה לה להמתין את דעת אביה ובמיאון סגי להו דאין מעשה",
        en: "and afterward she betrothed herself to her father's brother: this betrothal needs refusal, since she did not have to wait for her father's consent, and refusal is enough for it, because the act of",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l41"
        ]
      },
      {
        id: "rashi-kiddushin-044b-068",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 68,
        he: "קטנה כלום אלא מדרבנן דתקון נישואין לקטנה שאין לה אב שלא ינהגו בה מנהג הפקר: אין מוכרה. לבתו לקרובים שאין להם",
        en: "a minor is nothing except by the Sages' law, who instituted marriage for a minor who has no father so that people would not treat her as ownerless. \"He may not sell her\" - his daughter - to relatives, who have no",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l41",
          "kiddushin-044b-l42"
        ]
      },
      {
        id: "rashi-kiddushin-044b-069",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 69,
        he: "קידושין בה דבעינן ראויה לייעוד: מוכרה לקרובים. כדילפינן בפ\"ק (לעיל דף יט:) בתו לאמה פעמים שאינה נמכרת אלא לאמהות:",
        en: "betrothal with her, for we need her to be fit for designation [as a wife]. \"He may sell her to relatives\" - as we learn in the first chapter (above, 19b): \"his daughter as a maidservant\" [Exodus 21:7]: sometimes she is sold only as a maidservant.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l42"
        ]
      },
      {
        id: "rashi-kiddushin-044b-070",
        sourceType: "rashi",
        daf: "44b",
        vilnaLine: 70,
        he: "ושוין",
        en: "Catchword: 'And they agree' - printed at the foot of the page to show how the next amud begins; it is not a comment of its own.",
        enSource: "ai_helper_translation",
        source: "talmud.dev",
        confidence: "helper",
        linkedGemaraLineIds: [
          "kiddushin-044b-l44"
        ]
      }
    ],
    review: {
      learning: "ai_generated",
      argumentFlow: "ai_generated",
      sourceRefs: "ai_generated"
    }
  },
};
