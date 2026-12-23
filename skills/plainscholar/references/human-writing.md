# How careful academic and technical writers write

Removing AI phrases leaves flat text unless something better replaces them. This file describes what to aim for. Numbers in brackets point to `sources.md`. The examples are invented.

Contents: 1 Sentences, 2 Paragraphs, 3 Claims and scope, 4 The author in the text, 5 Word choice, 6 Variety

## 1. Sentences

Readers expect certain things in certain places [1]. Use that.

- Open with what the reader already knows, and end with the new thing. The end of a sentence gets the emphasis, so don't waste it on "in this context" or "for various applications".
  - Before: A drop of 12% in yield was caused by the late frost, according to the field records.
  - After: According to the field records, the late frost cut yield by 12%.
- Link each sentence to the one before by picking up its last idea, instead of adding "Furthermore".
  - Before: The sensor drifts with temperature. Furthermore, calibration is performed hourly.
  - After: The sensor drifts with temperature. To correct the drift, we calibrate it hourly.
- Put the verb soon after its subject. Move a long interruption to its own sentence.
- Put the action in the verb. "We analyzed the samples", not "an analysis of the samples was conducted". Models turn verbs into nouns 1.5 to 2 times as often as people [2].
- Give the verb to whoever acts. "The data tells us" and "the code wants a path" hand human verbs to things. All nine current models in one 2026 study did this more often than people, and most also stacked nouns ("sensor drift correction model output"); both make text harder to read [34]. The field's usual forms, such as "the results show" or "Table 2 lists", are fine.
- Let the subject be the thing the paragraph is about. The passive is right when it keeps that subject in place, as it often does in Methods. People use the passive more than GPT-4o does, about twice as often [2], so don't hunt it.
- Parentheses are normal. In one study of NLP papers, people used more brackets and models used more commas [3]. An aside, unit or definition can sit in brackets.

These are expectations and not laws. Break one when the sentence reads better for it.

## 2. Paragraphs

- One point each. The first sentence gives the topic or the question, the middle gives the evidence, and the last says what the evidence amounts to [4]. That last sentence must answer the question. If it only praises the result or repeats the opening, cut it.
- Keep related material together. If a topic comes up in three places, merge it [4].
- Use the same sentence shape for parallel ideas, and the same word for the same thing.
- Paragraph lengths differ in real papers, because some points need more evidence than others.
- Cut a sentence that explains what the reader has already understood. When professional writers edited AI drafts, 18% of their edits removed such exposition; awkward word choice (28%), poor sentence structure (20%) and cliché (17%) made up most of the rest [33]. That study used literary writing.

## 3. Claims and scope

This is where AI editing does the most damage, because the result reads well.

- Keep the hedge. In the abstracts of 44,946 machine learning papers, hedging words were 23% rarer after ChatGPT's release, while assertive words stayed level [5]. "May", "suggests" and "is likely to" are part of the claim.
- Place the hedge exactly. One per claim is enough, on the part that is uncertain: "The effect may depend on temperature", not "It could potentially be suggested that".
- Keep the tense. "The drug reduced pain" reports this sample. "The drug reduces pain" claims it for everyone.
- Keep the quantity and the group. "31 of 40 students" must not become "students".
- Don't turn a finding into advice. "Scores rose after tutoring" must not become "schools should offer tutoring".

  The last three are the ways in which models overgeneralized when they summarized papers. Their summaries had nearly 5 times the odds of a broad generalization, compared with summaries by experts [6].
- Say where a claim comes from: your data, a cited source or your reasoning. "We found", "Lee (2019) found" and "we suspect" are three different things.
- State a limit as a fact with its number, beside the claim it limits.
- Use "rather than" or "not X" to reject a view that someone in the field holds. In ACL-style arXiv papers from 2026, "rather than" ran at seven times its 2019 rate, and readers were most annoyed when the rejected option was something no competent author would defend [35].

Usual tenses: past for what was done and found, present for what the paper says and what is generally accepted, and present perfect for a body of work ("several groups have tested").

## 4. The author in the text

- Keep "we" and "I". Models cut pronouns by 31 to 56% even when asked for minimal edits to student essays [7]. If the author wrote "we chose the smaller model because it fit on the device", don't make it "the smaller model was selected".
- Give the reasons for choices, if the author gives them. "We dropped two sites because their logs were incomplete" is the kind of sentence that only someone who did the work can write. If a choice has no reason in the draft, ask about it and don't supply one.
- Keep things that went wrong, odd results and doubts. They are evidence, and models tend to smooth them away.
- Keep the reader in view where the field does so: "note that", "recall", a real question that the next paragraph answers. In one study of student essays, four models cut words addressed to the reader from 17 to between 2 and 5 per 1,000 words [8].
- Change as little as you can. A sentence that is already plain should come back unchanged. Asked only for grammar edits, models still shifted the meaning of essays [7].

## 5. Word choice

Plain words are the academic norm. After 2022, NLP papers moved from "use" to "utilize", "good" to "comprehensive" and "then" to "subsequently" [3]. Go back:

| Inflated | Plain |
|---|---|
| utilize, leverage, employ | use |
| comprehensive | say what it covers |
| subsequently | then |
| demonstrate (for a small result) | show |
| it is evident that | (cut) |
| provides valuable insight into | shows that, with the finding |
| the paper is structured as follows | the paper is organized as follows, or cut |
| comprehend | understand |
| surpass | beat, exceed, or give the margin |
| realm | field, area |
| a novel framework that | a method that |
| extensive experiments across | experiments on (number) datasets |
| existing methods often | (name them and cite them) |
| recent advancements in | (name the advance and cite it) |

The last four phrases became 8 to 10 times as common in machine learning abstracts, in a corpus that grew less than 2 times [5]. In PubMed abstracts from 2020 to 2024, "surpassing" rose 667% and "realm" 381% [36].

Repeat the reporting verb. People write "said" or "found" again and again, while models rotate "notes", "explains", "emphasizes" and "highlights"; frequent ChatGPT users pointed to this when they spotted AI text [31].

Keep the author's spelling and reading level. When Llama models rewrote Wikipedia text, they changed British "-ise" to American "-ize" and raised the Flesch-Kincaid grade from 10.8 to 12.4 [32].

Keep technical terms, even long ones. Precision beats plainness when they conflict.

## 6. Variety

Real papers are uneven. Methods are dense, a discussion may wander toward a doubt, and one sentence runs to 45 words because the condition needs it while the next has six. Don't even this out, and don't fake it either: never add an error, a slang word or a random short sentence to look human. Sentence length varies much less in AI writing than in human writing, and AI articles use a wider vocabulary within each article [26], so uneven lengths and a repeated word are both normal.
