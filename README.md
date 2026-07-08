# claude-playground

A personal sandbox for building with [Claude Code](https://claude.ai/code).

## Install as a plugin

```
/plugin marketplace add pithy-name/claude-playground
/plugin install claude-playground@claude-playground
```

> **Caveat:** the GitHub-path install above is **documented but untested** until this repo (currently on branch `feat/plugin-manifest`) is pushed. It's been QA'd end-to-end via the local-path install below, which resolves through the identical marketplace-root code path per the plugin docs — but the GitHub path itself hasn't been separately exercised yet.

For local testing before push (or if you've cloned the repo), add the marketplace by path instead:

```
/plugin marketplace add /path/to/claude-playground
/plugin install claude-playground@claude-playground
```

### What installing this does

Installing this plugin registers all 7 skills below **and** activates two sets of hooks **globally** — not scoped to one project, but firing in every project you open in Claude Code afterward:

- **A `SessionStart` hook** that creates (and, on resume, reuses) a Session Log file under `~/.claude/session-logs/<repo-slug>/` for **every repo you work in**, writing to disk automatically at the start of each session.
- **`PreToolUse` hooks** that fire on **every** `Write`/`Edit` tool call (injecting the current timestamp into context) and on **every** `AskUserQuestion` call (checking the call against the `breakdown-to-decide` decision contract).

None of this sends data anywhere — it's local file writes and in-context nudges — but it does mean installing the plugin changes Claude Code's behavior outside of any single project, for as long as it stays installed. Uninstall with `/plugin uninstall claude-playground@claude-playground` to remove the hooks.

> `.claude-plugin/plugin.json` doesn't list skills or hooks explicitly — Claude Code wires them up via directory-convention auto-discovery (`skills/` + `hooks/hooks.json`), deliberately, so adding a new skill or hook doesn't require touching the manifest. See `hooks/README.md` for hook details.

## Skills

**Ready to use:**

| Skill                                                | Invocation                    | Maturity   | Description                                                                                                                                                                                         |
| ---------------------------------------------------- | ----------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`session-log`](skills/session-log/)                 | Automatic                     | v1.0       | Per-session Session Log — what happened / decided / went wrong / learned — stored centrally outside any repo. Ships SessionStart + PreToolUse hooks (set up per its README) and a governance check. |
| [`breakdown-to-decide`](skills/breakdown-to-decide/) | `/breakdown-to-decide` + auto | v1.0       | Walks decisions one at a time — issue / why / options + trade-offs / recommendation — via `AskUserQuestion`. Ships a soft PreToolUse contract hook (set up per its README).                         |
| [`meetgeek-to-md`](skills/meetgeek-to-md/)           | `/meetgeek-to-md <path>`      | v0.1 (MVP) | Converts a MeetGeek DOCX transcript to clean markdown with corrected speaker attribution and Key Takeaways. Early — assumes MeetGeek's exact export format.                                         |

**Experimental — playground, not ready to rely on:**

| Skill | Invocation | Maturity | Description |
|-------|------------|----------|-------------|
| [`gitignore-init`](skills/gitignore-init/) | Automatic | 🧪 experimental | Creates a `.gitignore` if none exists when first exploring a repo. |
| [`gitignore-checker`](skills/gitignore-checker/) | Automatic | 🧪 experimental | Ensures `.DS_Store` and `.env` are in every `.gitignore`, silently. |
| [`session-report`](skills/session-report/) | `/session-report` | 🧪 experimental | Project-scoped override of the `session-report` plugin — redirects output to a configurable directory. |
| [`session-journal`](skills/session-journal/) | Automatic | 🧪 experimental — unmaintained | Per-session journal entry. Superseded by `session-log`. |

## Tools

| Tool | Description |
|------|-------------|
| [`claude-code-timeline`](tools/claude-code-timeline/) | Interactive timeline viewer for Claude Code session `.jsonl` transcripts. Download and open locally — no server needed. Source: simonw/tools (Apache-2.0). |
