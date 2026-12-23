# plainscholar

A writing skill for AI assistants that makes academic and technical text read like careful human work, without changing what it claims. It works on research papers (including LaTeX and IEEE two-column), theses, literature reviews, proposals, engineering reports, READMEs and documentation.

Created by [Basharat Ali](https://github.com/BasharatWali).

There are packages for web chats (Claude, ChatGPT and Gemini), a plugin for Claude Code and Codex, and an installer for seven coding tools. In any other assistant you can paste [one prompt](web/prompt.md).

Most tools of this kind swap out words like "delve". That is the smaller problem. In the abstracts of 44,946 machine learning papers, cautious words such as "may" and "suggests" were 23% rarer after ChatGPT's release ([Jang et al., 2026](https://arxiv.org/abs/2603.16131)), and AI summaries of studies had nearly five times the odds of a broad generalization, compared with summaries by experts ([Peters and Chin-Yee, 2025](https://arxiv.org/abs/2504.00025)). So this skill protects the claims first and fixes the style second.

## Example

From a made-up literature review, [before](examples/literature-review/before.md):

> The results suggested that irrigated roofs may stay cooler than dry ones, although the authors only measured for three weeks. [...] Overall, these findings collectively demonstrate the vital importance of plant selection, paving the way for greener, smarter, and more resilient cities.

And [after](examples/literature-review/after.md), as rewritten by Claude Code with the skill:

> The results suggested that irrigated roofs may stay cooler than dry ones, although the authors only measured for three weeks.

The cautious sentence came back word for word, and the empty one is gone. The whole section went from 368 words to 287 with every number and citation in place.

There are two more made-up pairs: a two-column IEEE paper ([before](examples/ieee/before.tex), [after](examples/ieee/after.tex)) and a README ([before](examples/readme/before.md), [after](examples/readme/after.md)).

## Install

### Web chats

| Assistant | What to do |
|---|---|
| Claude | Download [plainscholar-skill.zip](dist/plainscholar-skill.zip). Go to Plugins > Add > Upload plugin, and choose the file. Code execution has to be on in your settings. |
| ChatGPT | Download [plainscholar-plugin.zip](dist/plainscholar-plugin.zip). Open Plugins, select Add ZIP file, and choose the file. Your plan or workspace may not allow uploads. |
| Gemini | Download this repository. Go to Customize > Skills > Create > Upload, and choose the folder `skills/plainscholar`. |
| Any other chat | Paste the text of [web/prompt.md](web/prompt.md) into the custom instructions of a project, or at the top of a chat. |

The pasted prompt has the main rules only. It can't run the two checking scripts.

### Claude Code and Codex, as a plugin

In Claude Code:

```text
/plugin marketplace add BasharatWali/plainscholar
/plugin install plainscholar@plainscholar
```

In Codex, run this and then pick the plugin under `/plugins`:

```bash
codex plugin marketplace add BasharatWali/plainscholar
```

### Coding tools, as a skill

You need Python 3.8 or newer. There are no packages to install.

```bash
git clone https://github.com/BasharatWali/plainscholar.git
cd plainscholar
python3 install.py claude
```

Replace `claude` with your tool, or name several at once (`python3 install.py codex cursor`). Then restart the tool so it picks up the skill. In Claude Code, use the plugin or this installer, not both.

| Tool | Name for `install.py` | User folder | Project folder |
|---|---|---|---|
| Claude Code | `claude` | `~/.claude/skills` | `.claude/skills` |
| Codex | `codex` | `~/.agents/skills` | `.agents/skills` |
| Cursor | `cursor` | `~/.agents/skills` | `.agents/skills` |
| Gemini CLI | `gemini` | `~/.agents/skills` | `.agents/skills` |
| GitHub Copilot | `copilot` | `~/.copilot/skills` | `.github/skills` |
| OpenCode | `opencode` | `~/.config/opencode/skills` | `.opencode/skills` |
| Windsurf | `windsurf` | `~/.codeium/windsurf/skills` | `.windsurf/skills` |

The default is the user folder, which covers all your projects. To install in a single project, add `--project path/to/project`. `--dry-run` shows the folders without touching them.

To update, run `git pull` and the same install command again. To remove it, add `--uninstall`. Codex, Cursor and Gemini CLI share one folder, so removing it for one removes it for all three.

## Use

Ask in your own words. The agent should load the skill by itself:

```text
this is my IEEE paper, it reads like AI wrote it. humanize it and save it as after.tex
tighten the literature review in chapter2.md, keep my citations
write a README for this project
check methods.tex for AI tells, don't change anything
```

To be sure it loads, call it by name. In Claude Code, Cursor and Copilot, type `/plainscholar` before the request (`/plainscholar:plainscholar` if you installed the plugin); in Codex, type `$plainscholar`. In the other tools, write "use the plainscholar skill". [docs/always-on.md](docs/always-on.md) explains how to apply it every time, and how to use it in tools without skill support.

### What it does with each kind of text

| Text | Main rules |
|---|---|
| Papers and theses | The template comes first. Equations, tables, citations and quotations stay as they are. Hedges, past-tense results and sample sizes stay too. |
| Literature reviews | Sources are grouped by what they found, not listed author by author. |
| Guides and READMEs | Steps with a place and a result. No sales words, no "this guide will walk you through". |
| API reference | Neutral facts in a fixed shape. Repetition is fine here. |

The full rules are in [skills/plainscholar/references](skills/plainscholar/references), and the [references](#references) are at the end of this page.

### Match your own style

Put a few things you wrote yourself in `~/.config/plainscholar/voice.md`, or paste them in the chat and ask the agent to save them there. The skill reads that file first, and your habits win over its style rules. Without samples the result is plain academic prose, but it won't sound like you in particular.

### Check that a rewrite kept the claims

```bash
python3 skills/plainscholar/scripts/compare.py before.md after.md
```

```text
after.md: 1 lost or new, 3 to read
  LOST citation: Lee 2018
  NOTE hedge gone: every sentence citing Park 2019 was cautious, and now one isn't
  NOTE hedges: 1 before, 0 now; check that no claim got stronger
  NOTE recommendations: 0 before, 1 now; check that no claim got stronger
```

It lists numbers, citations, quotations, links and code that were lost or added. In `.tex` files it also checks labels, equations, tables and the bibliography. The notes point at claims that may have grown.

### Scan for AI patterns

```bash
python3 skills/plainscholar/scripts/scan.py paper.tex
python3 skills/plainscholar/scripts/scan.py --paper chapter2.md
python3 skills/plainscholar/scripts/scan.py --docs README.md
```

FIX means the text breaks a rule. CHECK means the phrase has honest uses, so read the sentence and decide. It skips math, tables, code, links and the bibliography. `--json` gives output for other scripts, and the exit code is 1 when there is something to fix.

## Limitations

- The evidence that it helps is thin. I ran it in Claude Code on eight made-up texts, and no number, citation, equation or table was lost. Plain Claude did about as well on the README. On the literature review it added an uncited claim and its own verdict on the evidence, which the skill version didn't.
- It isn't far ahead of other academic writing skills. I compared it with two of them on papers it hadn't been tuned on, and AI judges scored the results without knowing which was which. The first versions came last or close to it. After I changed the rules, the last round put it ahead of the stronger rival on both papers, by 37.2 to 36.7 out of 40 on average. No human editor has graded it yet.
- I have only run it in Claude Code, where the plugin also installs. The steps for the web chats and the other tools come from their documentation, their source code or the [skills CLI](https://github.com/vercel-labs/skills), so please open an issue if one is wrong.
- IEEE is the only publisher format I have tested. API references, proposals, replies to reviewers and Word files have rules but no test yet.
- It edits prose and doesn't check your science. It may point out a claim that your own text doesn't support, but it won't find every one.
- The scripts match patterns and don't understand the text. The scanner flags some good sentences and misses vague ones. `compare.py` can't see every changed meaning, so read the result against your original before you submit it.
- It can't promise that a text will pass an AI detector, and it isn't built for that. Detectors are unreliable: seven of them wrongly flagged 61% of 91 essays written by people whose first language isn't English, on average ([Liang et al., 2023](https://arxiv.org/abs/2304.02819)).
- Several of the studies behind the rules are preprints, and most cover one field or a few models. Some 2026 counts come from Graphite, a marketing firm, and Pangram, which sells a detector; neither is peer reviewed. AI habits also change with each model.
- The rules and word lists are for English.
- In a PDF, two columns can come out in the wrong order when the text is copied. Use the source file.

Where you have to say that you used AI (a journal, a course, a client), you still have to. The skill never removes such a statement and it reminds you to check what your venue asks for.

## Project structure

```text
plainscholar/
├── skills/plainscholar/
│   ├── SKILL.md                      # the rules the assistant follows
│   ├── references/human-writing.md   # sentences, paragraphs, claims, voice
│   ├── references/papers.md          # papers, theses, reviews, proposals, IEEE
│   ├── references/technical.md       # docs, READMEs, reports
│   ├── references/patterns.md        # AI patterns in any kind of text
│   ├── references/sources.md         # what each rule is based on
│   ├── scripts/scan.py               # finds AI patterns
│   └── scripts/compare.py            # finds lost facts and stronger claims
├── web/prompt.md                     # the main rules as one prompt
├── dist/                             # ZIP files to upload to web chats
├── build_packages.py                 # makes the ZIP files
├── plugin.json                       # plugin manifest for Codex and ChatGPT
├── .claude-plugin/                   # plugin and marketplace manifests for Claude
├── docs/always-on.md                 # apply the rules to everything
├── examples/                         # made-up texts with their rewrites
├── tests/
├── install.py
├── CITATION.cff
├── LICENSE                           # MIT, for the code
├── LICENSE-CC-BY-SA-4.0.txt          # for the rules and other text
├── NOTICE                            # which license covers which file
└── README.md
```

Run the tests with `python3 -m unittest discover tests`. After changing the skill, run `python3 build_packages.py` so that the ZIP files match it.

## Author

Basharat Ali ([BasharatWali](https://github.com/BasharatWali)). To cite the tool, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.

## License

There are two licenses, because part of the text comes from Wikipedia and has to keep Wikipedia's license.

| Part | License | What it asks of you |
|---|---|---|
| Code: scripts, installer, tests, manifests | [MIT](LICENSE) | Keep the copyright notice |
| Writing rules, prompt, examples, documentation | [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.txt) | Give credit, say what you changed, and share your version under the same license |

Text that you write or edit with the skill is yours, and neither license applies to it. [NOTICE](NOTICE) has the details and the credit to Wikipedia's contributors.

## References

### Papers

- Abdulhai, M., White, I., Wan, Y., Qureshi, I., Leibo, J. Z., Kleiman-Weiner, M., & Jaques, N. (2026). How LLMs distort our written language. *arXiv*. [arXiv:2603.18161](https://arxiv.org/abs/2603.18161)
- Chakrabarty, T., Laban, P., & Wu, C.-S. (2025). Can AI writing be salvaged? Mitigating idiosyncrasies and improving human-AI alignment in the writing process through edits. *Proceedings of the 2025 CHI Conference on Human Factors in Computing Systems*. [doi:10.1145/3706598.3713559](https://doi.org/10.1145/3706598.3713559)
- Clark, T. H., Martin, M. B., & Mahowald, K. (2026). Why is AI-generated language so hard to understand? *arXiv*. [arXiv:2610.29162](https://arxiv.org/abs/2610.29162)
- Gopen, G. D., & Swan, J. A. (1990). The science of scientific writing. *American Scientist, 78*, 550-558. [Text](https://www.cs.tufts.edu/~nr/cs257/archive/george-gopen/sci.html)
- Jang, H., Lee, J., & Choi, K. S. (2026). SciZoom: A large-scale benchmark for hierarchical scientific summarization across the LLM era. *arXiv*. [arXiv:2603.16131](https://arxiv.org/abs/2603.16131)
- Ju, D., Blix, H., & Williams, A. (2025). Domain regeneration: How well do LLMs match syntactic properties of text domains? *Findings of the Association for Computational Linguistics: ACL 2025*. [doi:10.18653/v1/2025.findings-acl.120](https://doi.org/10.18653/v1/2025.findings-acl.120)
- Juzek, T. S., & Ward, Z. B. (2025). Why does ChatGPT "delve" so much? Exploring the sources of lexical overrepresentation in large language models. *Proceedings of COLING 2025*. [arXiv:2412.11385](https://arxiv.org/abs/2412.11385)
- Kobak, D., González-Márquez, R., Horvát, E.-Á., & Lause, J. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances, 11*(27), eadt3813. [doi:10.1126/sciadv.adt3813](https://doi.org/10.1126/sciadv.adt3813)
- Liang, W., Yuksekgonul, M., Mao, Y., Wu, E., & Zou, J. (2023). GPT detectors are biased against non-native English writers. *Patterns, 4*(7), 100779. [doi:10.1016/j.patter.2023.100779](https://doi.org/10.1016/j.patter.2023.100779)
- Liu, A., & Zhu, S. (2026). The cost of perfect English: Pragmatic flattening and the erasure of authorial voice in L2 writing supported by GenAI. *arXiv*. [arXiv:2605.13055](https://arxiv.org/abs/2605.13055)
- Manner, A. (2025). *Comparative analysis of lexical bundles in AI-generated vs. human-written external software documentation* [Master's thesis, University of Jyväskylä]. [PDF](https://jyx.jyu.fi/bitstreams/a1b9aa42-50fe-4630-912b-e81a7d67a446/download)
- Mensh, B., & Kording, K. (2017). Ten simple rules for structuring papers. *PLOS Computational Biology, 13*(9), e1005619. [doi:10.1371/journal.pcbi.1005619](https://doi.org/10.1371/journal.pcbi.1005619)
- Miletić, F., & Falk, N. (2026). What are LLMs doing to scientific communication? Measuring changes in writing practices and reading experience. *arXiv*. [arXiv:2605.19936](https://arxiv.org/abs/2605.19936)
- Park, H., Jeong, G., & Kim, B. (2026). Style as a confound: False positives in AI detection of non-native academic writing. *arXiv*. [arXiv:2608.26710](https://arxiv.org/abs/2608.26710)
- Peters, U., & Chin-Yee, B. (2025). Generalization bias in large language model summarization of scientific research. *Royal Society Open Science, 12*(4), 241776. [doi:10.1098/rsos.241776](https://doi.org/10.1098/rsos.241776)
- Reinhart, A., Markey, B., Laudenbach, M., Pantusen, K., Yurko, R., Weinberg, G., & Brown, D. W. (2025). Do LLMs write like humans? Variation in grammatical and rhetorical styles. *Proceedings of the National Academy of Sciences, 122*(8), e2422455122. [doi:10.1073/pnas.2422455122](https://doi.org/10.1073/pnas.2422455122)
- Russell, J., Karpinska, M., & Iyyer, M. (2025). People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text. *Proceedings of ACL 2025*. [doi:10.18653/v1/2025.acl-long.267](https://doi.org/10.18653/v1/2025.acl-long.267)
- Shaib, C., Chakrabarty, T., Garcia-Olano, D., & Wallace, B. C. (2025). Measuring AI "slop" in text. *arXiv*. [arXiv:2509.19163](https://arxiv.org/abs/2509.19163)
- Sun, M., Yin, Y., Xu, Z., Kolter, J. Z., & Liu, Z. (2025). Idiosyncrasies in large language models. *Proceedings of ICML 2025*. [arXiv:2502.12150](https://arxiv.org/abs/2502.12150)
- Zamaraeva, O., Gude, A., Santos-Ríos, R., & Gómez-Rodríguez, C. (2026). I would rather quit NLP than read another paper like this: The rise of antithesis in NLP papers. *arXiv*. [arXiv:2610.10092](https://arxiv.org/abs/2610.10092)
- Zhao, Z., Wang, Y., Stuart, T., De Vaan, M., Ginsparg, P., & Yin, Y. (2026). LLM hallucinations in the wild: Large-scale evidence from non-existent citations. *arXiv*. [arXiv:2605.07723](https://arxiv.org/abs/2605.07723)

### Style guides and writing resources

- Digital.gov. *Plain language guide: Writing*. [digital.gov/guides/plain-language/writing](https://digital.gov/guides/plain-language/writing)
- Duke Graduate School. *Scientific Writing Resource*. [sites.duke.edu/scientificwriting](https://sites.duke.edu/scientificwriting/)
- Google. *Google developer documentation style guide*. [developers.google.com/style](https://developers.google.com/style/highlights)
- IEEE. *IEEE Editorial Style Manual for Authors*, 29 July 2024. [journals.ieeeauthorcenter.ieee.org](https://journals.ieeeauthorcenter.ieee.org/your-role-in-article-production/ieee-editorial-style-manual/)
- Microsoft. *Microsoft Writing Style Guide*. [learn.microsoft.com/style-guide](https://learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice)
- Nature. *How to construct a Nature summary paragraph*. [PDF](https://www.nature.com/documents/nature-summary-paragraph.pdf)
- NIST. *NIST Technical Series Publications: Author Instructions*. [nist.gov](https://www.nist.gov/nist-research-library/nist-technical-series-publications-author-instructions)
- Procida, D. *Diátaxis*. [diataxis.fr](https://diataxis.fr/)
- University of Manchester. *Academic Phrasebank: Being cautious*. [phrasebank.manchester.ac.uk](https://www.phrasebank.manchester.ac.uk/using-cautious-language/)
- UNC Writing Center. *Literature Reviews*. [writingcenter.unc.edu](https://writingcenter.unc.edu/tips-and-tools/literature-reviews/)
- Wikipedia contributors. *Wikipedia:Signs of AI writing*. [en.wikipedia.org](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), read 15 and 23 December 2026.
- Wikipedia contributors. *Wikipedia:Signs of AI use in comments*. [en.wikipedia.org](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_use_in_comments), read 23 December 2026.

### AI developers and industry analyses

- Anthropic. Prompting guides for Claude Fable 5.1, Claude Fable 5.2 and Claude Opus 5. [platform.claude.com](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1), read 23 December 2026.
- Anthropic. *Claude.ai system prompt for Claude Opus 5.6*, 21 December 2026. [platform.claude.com](https://platform.claude.com/docs/en/release-notes/system-prompts/claude-opus-5-6)
- Druck, G., Paredes, J. L., & Smith, E. (2026). *AI tells*, 16 September 2026, and *AI tells: Opus 5.5 update*, 1 October 2026. Graphite. [graphite.io](https://graphite.io/five-percent/research/ai-tells)
- OpenAI. *Model Spec*, version of 18 December 2025. [model-spec.openai.com](https://model-spec.openai.com/2025-12-18.html)
- Pangram Labs. *9 signs of AI writing*, updated November 2026. [pangram.com](https://www.pangram.com/signs-of-ai-writing)
