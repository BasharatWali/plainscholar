# Papers, theses and proposals

Read this before writing or editing a research paper, abstract, thesis chapter, literature review, proposal, response to reviewers or LaTeX file. `human-writing.md` covers sentences, paragraphs and claims; this file covers the genres. Numbers in brackets point to `sources.md`.

Contents: 1 Order of authority, 2 Before you start, 3 What to protect, 4 Claims, 5 Papers section by section, 6 Other academic genres, 7 IEEE two-column papers, 8 Other formats, 9 Checks before delivering, 10 AI disclosure

## 1. Order of authority

The venue's template and author guide come first, then the author's terms and notation, then the rules in `SKILL.md`. Several of those rules give way in a paper:

| Rule in SKILL.md | In a paper |
|---|---|
| Sentence-case headings | Use the template's case. IEEE uses title case for section headings. |
| No em dashes | Keep those the template prints ("Abstract" and "Index Terms" in IEEE). Remove the ones used for effect. |
| Straight quotes | LaTeX needs ``` ``...'' ```. Leave them. |
| Prose before lists | A list of contributions is normal. Remove the bold labels. |
| No two-row tables | Leave data tables alone. |
| No bold | Bold for the best result in a table is normal. |
| Contractions are fine | Most journals ban them. IEEE says to write "do not" and "cannot". |
| Name who did it | The passive is normal in Methods when the actor doesn't matter. |

## 2. Before you start

1. Find the venue or class file (`\documentclass`), and read any author guide the user has.
2. Read the whole paper once. Note the main claim, the evidence for it, the limits, and the name used for each thing.
3. Keep a copy of the original for the comparison in step 9.
4. Edit a long document one section at a time, with that list of names and claims at hand. Then read the abstract, introduction and conclusion together, because that is where the same sentence tends to come back three times.

## 3. What to protect

Leave these exactly as they are: equations, inline math, symbols, units, table contents, figures and drawing code, `\label`, `\ref`, `\cite` keys, the preamble, the title, the author block, the bibliography and quotations. Cited titles may contain words on the avoid list. Leave them.

Keep each citation attached to the claim it supports. When you split or merge sentences, the citation moves with its claim and never to a neighbouring one. Don't widen a citation's meaning: "[4] removed traffic noise" must not become "[4] solved noise removal".

Keep technical terms, even those on the avoid list: robust PCA, key and value matrices, loss landscape, speech enhancement, feature importance, data augmentation. If the paper uses a technical label before explaining it, and explains it somewhere, move the explanation to the first use. Don't vary a term for style. If the paper calls it "the network" in one place and "the framework" in another, choose the author's most specific name.

## 4. Claims

Style edits must not change what the paper claims.

- Keep hedges that carry real uncertainty (may, suggests, is consistent with). Cut only stacked ones ("may potentially suggest").
- A correlation stays a correlation. Don't write "because", "leads to" or "affects" where the paper reports an association.
- "Significant" means a statistical test. If no test supports it, give the numbers and tell the author.
- "Outperforms all baselines", "robust", "generalizes", "efficient", "real-time", "state-of-the-art", "novel" and "first" need evidence in the paper. Remove the word if it is decoration. If the authors appear to mean it as a claim, keep it with its hedge and its scope ("to our knowledge"), and list it in your reply. Cutting a qualifier can make such a claim broader: "the first to explore X in detail" is narrower than "the first study of X".
- Narrow an overclaim to what the paper's own results support, and keep the point in its place. "Schools should adopt this everywhere" after one small trial becomes a statement of what the trial does support, using the paper's own limits. Tell the author what you narrowed. Don't turn the correction into a new argument: a sentence that begins "Nor can we say that..." and then gives reasons is yours, not the author's. If a nearby sentence already says it is uncertain, cutting the inflated one is enough. A design goal ("for use on handheld devices") can stay as a goal when it was never tested.
- When you cut an inflated ending that holds no fact, stop there. Don't fill the space with a new reason, recommendation, interpretation or motive. Typical slips are "so results should be reported per group" and "a size chosen for edge devices", when the paper says neither.
- A caveat travels with its result. If you move a number into the abstract or conclusion, bring its qualifiers along: "mean", "unplanned", "not powered for it", the group or direction it applies to.
- A non-significant difference is not an "advantage", "gain" or "trend", and it isn't "no effect" either. Give the numbers and say that it was not significant.
- Replace praise of the authors' own design with the bare fact about the design. Add what it achieves only if the draft says so.
- Don't work out new numbers (differences, ratios, percentages) or compare results that the paper doesn't compare. A new comparison is a new finding, even when the arithmetic is right. Offer it in your reply.
- References are the easiest thing to fake. Invented ones are now found in published papers at scale [21], so open every reference you add, and check that the title, authors, year and DOI belong together. Never add a result, reference, dataset detail or limitation. If the text has a gap, ask about it in your reply.

## 5. Papers section by section

Abstract: one paragraph. A common order is the background in a sentence or two, the problem, the main result, what it changes, and the wider context [16]. Say what was done, on what data, the main numbers and the main limit. The first sentence should be about this problem, not about the importance of the field. IEEE asks for 150 to 250 words with no citations, footnotes or numbered equations. If cutting filler takes it below the minimum, fill the space with facts the paper already gives: the method's steps, the size of the data, how it was split, the second most useful result, the limits. If it is still short, say so; don't pad it. When the abstract gives group sizes and results, give the number who finished too if it differs, and say in words when a main comparison was not significant. End on the main finding with its limit. Don't copy whole sentences from Results. If the main result has a cost or a side effect, give its full range, including the worst value.

Introduction: start at the problem. Cut the history of the field, "in recent years", "has garnered significant attention" and "with the rapid development of". Say what earlier work can't do, with its citation, and then what this paper does. "To bridge this gap" can go, because the previous sentence already gave the gap.

Contributions: one sentence each, starting with the thing done. No bold labels. If the third item only promises insights, cut it or say what was found.

Related work: say what each cited work did and how it bears on this paper. Cut praise ("remarkable performance"). Check each group label against its members: if one of the "deep learning methods" is something else, use a label that fits all of them and tell the author. Group works by what they found or where they disagree, so that each sentence doesn't open with "The authors of [x] proposed". When you cut a stock opener, the paragraph still needs a first sentence with its point, taken from what the cited works say ("Earlier tests found both gains and losses"). Keep the sentence that links the gap to this study.

Methods: give the exact steps in past tense. Passive is fine. Don't explain why common tools are good.

Results: lead with the number, and name the comparison. One statement per result, without a comment on what it shows. Don't repeat the whole table in prose.

Discussion: when you write one, open with the main finding in a sentence or two [4]. When you edit one, don't add a recap that the author left out. Either way, end on what the study supports, so that a list of limits isn't the last thing read. The ending comes from the author's own closing points, narrowed where needed. Explain what the results mean and how sure that is. Put each limitation next to the claim it limits, with its number. Cut "Despite its promising performance, the framework faces several challenges".

Conclusion: two to four sentences with the answer and its main limit, both already stated earlier in the paper. Prefer the numbers that answer the question over general words. A limit belongs beside its claim and, if it is the main one, in the abstract; don't repeat the whole list of limits here. Don't paste the abstract. No "In conclusion" under a heading that says Conclusion. Keep the future work the authors named, such as a larger sample, a longer follow-up or another sensor, in one plain sentence. Cut only the hope around it.

Captions: say what the figure or table shows. "Overview of the proposed framework" is empty if the caption can name the steps.

## 6. Other academic genres

Literature review. Summarize and synthesize [15]: each paragraph makes one point about the field, and the sources are its evidence. A list of "Lee (2018) found... Park (2019) found..." is a summary only. Say who agrees, who doesn't, and what differs between them (sample, method, period), using only what the draft or the sources say. The writer's own view stays in front. Never state a disagreement or a gap that you can't point to.

  Before: Lee (2018) studied 40 pupils. Park (2019) also studied pupils. These studies highlight the importance of sleep.
  After: Two small studies link sleep to test scores, but they measured it differently: Lee (2018) used diaries and Park (2019) wrist sensors.

  (The measures would have to be in the draft or in the papers themselves.)

Thesis. Examiners may read chapters separately, so a short reminder of context is fine. Keep "I" where the author uses it, and keep the reasons for choices, because the examiner will ask about them. Cut the paragraph at the end of each chapter that announces the next one in general terms. Keep a chapter overview if the department expects one.

Proposal. Say what you will do, how you will know whether it worked, and what could go wrong. Future tense is right here. Replace "this project will revolutionize" with the first concrete result. Follow the funder's headings and limits exactly.

Response to reviewers. Quote the comment, answer it in the first sentence, then give the change and its location. One thank-you at the top is enough; "We thank the reviewer for this insightful comment" before every answer is padding. Disagree plainly, with evidence. Never claim a change that isn't in the manuscript.

Student essays and lab reports. The text has to stay the student's own work. Edit what is there and point out gaps, and don't write the missing argument. Course rules on AI use come first.

Posters and slides. Findings as short full sentences. Keep the units and the sample size.

## 7. IEEE two-column papers

- Contractions aren't used in technical text. "Don't care" as a logic term, "best-case" and "worst-case" are allowed.
- Use en dashes for ranges and pairs: 10--20 cm, input--output, pp. 10--15. With "from", write "from 5 to 50". Never replace these with hyphens or commas.
- Headings: primary ones in capitals with Roman numerals, secondary ones in title case with letters. The class file numbers them, so don't type the numbers. It is "Acknowledgment" and "Conclusion", both singular.
- Refer to "Section II-A", never "Subsection A". Write "Fig. 1", "Table I" and "(1)".
- "Data" is plural. Repeat the percent sign in ranges, and write dates as 4 June 2002. Leave the number formatting alone otherwise.
- Index Terms are in alphabetical order. Only the first one is capitalized.
- The columns are about 3.5 inches wide. An edit can create an overfull line or move a float, so compile the file and look at the pages. Check the page limit too, since the text usually gets shorter.
- Don't hand-edit line breaks, `\vspace` or float positions to make the text fit.

Text copied out of a two-column PDF has broken lines, split words and columns in the wrong order. Ask for the source file. If there is none, repair the reading order first and say that you did. Scan such text with `--paper`.

## 8. Other formats

ACM, Springer, Elsevier and APA differ in headings, tense and citation form. Follow the template in the file and don't carry IEEE habits over. A thesis can repeat some context from chapter to chapter, because examiners may read chapters separately. In Word files, edit the text runs only, so that styles, fields, captions and cross-references survive, and use tracked changes when someone else has to approve them.

## 9. Checks before delivering

Run both scripts from the skill's folder:

```bash
python3 scripts/scan.py after.tex
python3 scripts/compare.py before.tex after.tex
```

`compare.py` lists numbers, citations, equations, tables and quotations that were lost or added. Explain or undo every LOST and NEW line. Then compile, if a compiler is available, and compare the warnings with those of the original.

The scripts don't check terms either. Search the file for every other name of the main things ("keep-alive" and "ping" beside "heartbeat", "false positive" beside "false alarm") and settle on one, in the abstract, captions and table headings too. In an IEEE paper, look at the order of the Index Terms.

Neither script can see a changed meaning. So for each sentence that holds a number or a citation, read the old and the new version side by side.

In your reply, be brief. List the mistakes you noticed but didn't change (a citation that doesn't fit its sentence, numbers that disagree), the claims that the paper's own evidence doesn't support, anything you cut that the author may want back, and any gap you couldn't fill.

## 10. AI disclosure

Publishers allow AI help with language but many want it declared. The rules below were read in December 2026, and `sources.md` has the links. They change, so check the venue's page.

- IEEE: AI-generated content must be disclosed in the acknowledgments, with the system named and the sections identified. Editing and grammar help is "generally outside the intent" of the policy, and disclosure is recommended.
- IEEE Access: sections that use AI-generated text must also cite the AI system.
- Elsevier: spelling and grammar checks need no disclosure. Substantive changes to sentence structure or organization should be declared in a statement before the references.
- ICMJE (medical journals): disclose which tool was used and for what. Editing is named as one of the stages, and no exemption is given.
- ACM, as its FAccT 2027 conference describes it: generative AI that creates content must be fully disclosed in the work. Spelling, grammar and translation tools are generally exempt, though FAccT itself asks for them too.
- NeurIPS 2025: use for writing, editing or formatting needs no declaration.

When the venue gives wording for the statement, use it, including any sentence about the authors checking the output and taking responsibility for it. Otherwise name the tool, its version if known, and what it did, in one or two plain sentences. Leave out an explanation of what the tool is: Claude's drafts tend to write "Claude (Anthropic's AI assistant)", and Wikipedia's editors list that as a sign of AI text.

After rewriting a paper, tell the author in one line that the venue may want this declared. Never remove or weaken a disclosure that is already there, and never help to hide one.
