# AGENTS.md

Authoritative project policy for **Talent Angels**, a mentorship project of
**LF Decentralized Trust (LFDT)** — Learning Tokens Lab.

This file is the source of truth for humans and for every AI coding agent
(Claude Code, Codex, Cursor, Antigravity, Gemini, Aider, and any other).
`CLAUDE.md` is a one-line import of this file, so there is a single copy of the
rules and nothing to keep in sync.

`TA-workspace` is the **meta-repo**: an umbrella that coordinates documentation,
decisions, onboarding, and cross-repo rules. Product code, educational content,
and project memory live in the first-level subrepos, each with its own git
history. **No application code is written in this repo.**

## What we are building

A suite of **AI Graph Agents** that reason over global skill/task/occupation
taxonomies (O*NET, BLS, ESCO, SFIA structure-only, Sweden JobTech — ADR-0006)
through a natural-language chat interface, backed by Graph-RAG. Architecturally
this is **one main assistant** that owns the user's goal, dispatching four
map-work capabilities implemented as skills + tools (see ADR-0003):

- **Locator** *(Resolve)* — pinpoints skills, tasks, occupations; attaches confidence.
- **Connector** *(Reveal)* — lists the nodes directly preceding/succeeding a location.
- **Pathfinder** *(Compose)* — traces routes connecting two locations (learning journeys).
- **Evaluator** *(Rank)* — scores routes under explicit policy; advanced from
  "future agent" to candidate skill.

See `docs/architecture/SYSTEM.md` for the high-level architecture.

## Read first

Before making changes, read local instructions in this order:

1. `AGENTS.md` in this repo (this file).
2. `docs/architecture/SYSTEM.md` — cross-repo architecture and naming.
3. The target subrepo's `AGENTS.md`.
4. `CONTRIBUTING.md` before opening any PR.

## Meta-repo rules

- Do **not** write application code here. Root changes are docs, coordination,
  scripts, or workspace configuration.
- Every first-level folder with `.git/` is a **separate repo**. The root git
  repo does not own subrepo changes. The `.gitignore` excludes the subrepos.
- When editing a subrepo, run git from inside that subrepo and check its status
  first.
- The `Mentees/` folder (CVs, cover letters, personal data) lives **outside**
  this workspace and must **never** be committed to any repo.

## Subrepo inventory

| Folder           | Repo             | Purpose                                             | License      |
| ---------------- | ---------------- | --------------------------------------------------- | ------------ |
| `TA-agents`      | `TA-agents`      | Main project: assistant runtime, skills, evals, API | Apache-2.0   |
| `TA-taxonomies`  | `TA-taxonomies`  | Taxonomy suites: ingestion, graph schemas, contract | Apache-2.0   |
| `TA-resources`   | `TA-resources`   | Shared educational resources for all contributors   | CC-BY-4.0    |
| `TA-memory`      | `TA-memory`      | Project memory: proposal, decisions, notes, log     | CC-BY-4.0    |
| `TA-lab`         | `TA-lab`         | Practice & experiments sandbox (exercises, spikes)  | Apache-2.0   |
| `TA-app`         | `TA-app`         | Chat frontend (placeholder; stack TBD via ADR)      | Apache-2.0   |

The original project proposal lives in `TA-memory/proposals/original-proposal.md`.

## Branches and pull requests

`TA-agents`, `TA-taxonomies`, `TA-site` and `TA-app` use two long-lived branches.
Everything else in this section applies to every repo.

| Branch  | What it is             | To merge into it                        |
| ------- | ---------------------- | --------------------------------------- |
| `dev`   | Integration trunk      | 1 approval from any contributor + green CI |
| `main`  | What we publish        | 1 approval **from a code owner** + green CI |

- **Open every pull request against `dev`.** `main` only receives promotions
  from `dev`. A pull request opened against `main` by mistake is retargeted.
- Never push directly to `dev` or `main`. Both branches reject direct pushes,
  force pushes, and deletion.
- Branch naming: `feature/<short-desc>`, `fix/<short-desc>`, `docs/<short-desc>`.
- **Every commit must be signed off (DCO)** with `git commit -s`, adding a
  `Signed-off-by: Name <email>` line. Pull requests without DCO are blocked.
- Keep pull requests small and focused; one logical change per pull request.
- If the user asks for a local commit, commit locally only. Push or open a pull
  request only when explicitly requested.

### Two ways to contribute

The rules above are identical either way. Only the location of your branch
differs.

- **Without write access** (external contributors, and anyone new): fork the
  repo, push the branch to your fork, and open the pull request against `dev`.
- **With write access** (the mentee team): push the branch to the org repo
  directly, no fork. This is also what makes stacked pull requests possible.

### Stacked pull requests

When one change depends on another, use GitHub's native stacked pull requests
rather than hand-written "do not merge before X" notes:

```bash
gh extension install github/gh-stack
gh stack init --trunk dev
gh stack view
gh stack submit
```

Every branch of a stack must live in the same repository, so this path needs
write access. Cross-fork stacks are not supported by GitHub. Submit two or
three layers and wait for review before building further: a change to the
bottom layer moves every layer above it.

## Secrets

- Never **commit** `.env*` files or secrets. A local `.env` (gitignored) is fine
  for running things; only `.env.example`, with placeholder values, is committed.
- API keys (LLM providers, Neo4j, Supabase, taxonomy APIs) are configured
  locally and via repo/org secrets in CI — never in source.

## Agent-driven development

This project is **agent-driven**, not just AI-assisted. Coding agents do the
bulk of implementation; mentees direct them, review the output, and own what
they submit. See [ADR-0002](docs/decisions/0002-agent-driven-outcome-based.md).

Because agents make writing code cheap, the bottleneck moves upstream. **The
high-value work is setup, stack/framework definition, and clear specs** — which
is why the early sprints prioritize foundations and choosing the stack (see
`ROADMAP.md`).

- The agent must read this file and the target subrepo's `AGENTS.md` before
  acting.
- You are accountable for what you submit: review it, test it, and sign off the
  commit yourself (`git commit -s`). An agent wrote it ≠ you're off the hook.
- Document non-obvious decisions and learnings in `TA-memory`.

## Project skills

Our workflows live as plain-markdown skills in `skills/<name>/SKILL.md`
(`ta-ship`, `ta-define`, `ta-skill`, …). Claude Code runs them as `/ta-*`. Any
other agent should **read the relevant `SKILL.md` and follow it as workflow
intent** — there is no special runtime, just the steps.
`bin/setup-workspace.sh` links them into each repo's `.claude/skills/`.

Start with `/ta-setup` on a fresh clone: it brings up Neo4j, loads a graph and
proves the assistant answers, which is where most first days are lost.

Add your own skill by following `skills/ta-skill/`.

## Agent-agnostic behavior

- Interpret slash-command references (`/ta-ship`, `/review`, `/browse`, …) as
  **workflow intent**: read the matching `SKILL.md` and follow it, or perform
  the equivalent steps manually when no equivalent exists.
- Prefer existing repo commands and conventions over inventing new workflows.
- Keep meta-repo docs and subrepo implementation docs in sync when a change
  crosses repo boundaries.

## gstack (optional, Claude Code skills)

If a mentee has gstack installed, workflow skills (`/review`, `/ship`, `/qa`,
`/browse`, `/investigate`, …) are available. gstack is **optional** — the
project does not depend on it.
