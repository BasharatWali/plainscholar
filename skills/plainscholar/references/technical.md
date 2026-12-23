# Technical documentation and engineering reports

Read this before writing or editing a README, guide, tutorial, API reference, runbook, design document, lab report or engineering report. Numbers in brackets point to `sources.md`. The examples are invented.

Contents: 1 What gives AI documentation away, 2 Decide what kind of page it is, 3 Instructions, 4 READMEs, 5 Reference and API docs, 6 Design documents, 7 Engineering and lab reports, 8 Release notes and commits, 9 What to check

A team's own style guide outranks this file.

## 1. What gives AI documentation away

In a comparison of 39 human-written software guides with 39 written by GPT-4o mini, the AI guides repeated more fixed phrases, announced the purpose of the guide more often, and gave instructions with little context. The human guides said more about where things are and what they look like [9]. It is one small study with one model, but the habits are easy to recognize:

- "This comprehensive guide will walk you through..." Start with the first useful fact.
- Every section with the same intro sentence, list and closing sentence.
- A step without a place or a result: "Configure the settings".
  - After: In `config.toml`, set `port` to a free port, such as 8081. The log then shows `listening on 8081`.
- Features listed as virtues: "powerful, flexible and easy to use". Say what it does, and at what size or speed if that was measured.
- Sections that the project doesn't need: a roadmap nobody planned, a contributing section for a private tool, troubleshooting for errors nobody has seen.

## 2. Decide what kind of page it is

Diátaxis separates four kinds [10]. Mixing them is a common reason why a page feels generated.

| Kind | The reader wants to | Write |
|---|---|---|
| Tutorial | learn by doing | a lesson that always works, with little explanation |
| How-to guide | get one thing done | steps only, and links for the rest |
| Reference | look something up | neutral facts in a fixed order |
| Explanation | understand why | reasons, alternatives and opinions |

## 3. Instructions

From the Google and Microsoft guides [11, 12]:

- One action per step, starting with a verb. Say where before what: "On the **Keys** tab, click **Create**."
- Put the condition first: "If the build fails, delete `cache/`."
- Present tense and "you". "The server returns 404", not "will return".
- Give the one best way. Don't list three.
- Leave out "simply", "just", "easily" and "quickly". They don't help a stuck reader. Leave out "please" and "please note".
- Avoid words that expire: currently, new, latest, soon. Name the version instead.
- Show the command, and then what the reader should see.
- Contractions are fine here, unlike in papers. So is bold for interface labels.

Never invent a command, option, path, version, error message or output. Take them from the code, or ask.

## 4. READMEs

In this order, leaving out what doesn't apply: what it does (one sentence, no adjectives), an example or result, requirements, install, use, limits, license. Say what it can't do. Numbers come from the project's own files, with how they were measured.

Before: A robust and scalable solution that leverages modern techniques to streamline log analysis.
After: Reads nginx logs and prints the ten slowest URLs. Tested on files up to 2 GB.

(Write "tested on" only if it was.)

## 5. Reference and API docs

State facts. No advice, no selling, no story. Give every entry the same shape: what it is, type, default, range, error, example. Repeated structure is correct here and isn't an AI sign. Don't vary the wording of parallel entries for style.

## 6. Design documents

Start with the decision or the question. Give the constraint that forced it, the options that were really considered, why each lost, and what would change the decision. A list of balanced pros and cons with no choice is a typical AI page. If the draft has no reason for a choice, ask for it.

## 7. Engineering and lab reports

- Summary first: what was tested, the result with its unit and uncertainty, and the recommendation if the report was asked for one.
- Report what was done in the past tense, with instrument models, settings and sample sizes.
- Give failed runs and deviations from the plan.
- Keep result and interpretation apart.
- Numbers and units follow the house style. NIST, for one, never puts a hyphen between number and unit symbol: "0.25 cm thick plate" [13].
- Figures and tables are cited in the text, and the text says what to look at.

## 8. Release notes and commits

Say what changed for the user, then what they have to do. "Fixed a crash when the file is empty" is better than "Improved stability and robustness". Commit subjects are one short line. Wikipedia's editors find that AI change notes follow a formula, so leave out its parts: what the change preserves, retains or avoids; assurances that it follows a guideline or style; a claim that sources are verified or reliable; every parameter name with its markup; and the obvious reason ("to address review feedback"). Name the review comment or issue number instead when there is one.

## 9. What to check

```bash
python3 scripts/scan.py --docs README.md
python3 scripts/compare.py before.md after.md
```

Run every command you kept or changed, if you can. If you can't, say which ones weren't run.
