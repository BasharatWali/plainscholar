# Making the rules always apply

Agents decide for themselves when to load a skill, and they sometimes skip it for short requests. To make it load every time, add this paragraph to the instruction file your tool reads at the start of each session:

```markdown
Before writing or editing papers, theses, reports, READMEs, docs or commit
messages, load the plainscholar skill and follow it.
```

| Tool | Instruction file |
|---|---|
| Claude Code | `CLAUDE.md` in the project, or `~/.claude/CLAUDE.md` for every project |
| Codex | `AGENTS.md` in the project, or `~/.codex/AGENTS.md` for every project |
| Cursor | `AGENTS.md` in the project, or a User Rule in Cursor's settings |
| Gemini CLI | `GEMINI.md` in the project, or `~/.gemini/GEMINI.md` for every project |

## Tools without skill support

Copy `skills/plainscholar/` into your project and point the tool at it from its instruction file:

```markdown
Before writing any prose, read skills/plainscholar/SKILL.md and follow it.
```

In a chat app with no file access, paste the text of [web/prompt.md](../web/prompt.md) into the custom instructions or at the top of the chat. The model can't run the scanner there, so run it yourself on the result.
