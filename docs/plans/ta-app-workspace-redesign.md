# TA-app workspace redesign — chat-first, with a canvas

Status: plan, ready to implement. Owner: Aman Sarraf. Planned 2026-12-05.
Implements on top of: TA-app `feature/platform-ui`, TA-agents `feature/web-chat`
(both local-only, never pushed). Builds on ADR-0010.

## Problem

The sidebar lists every capability as its own page (Search, Map, Path, What comes
next, Market list, Tagging). They are all things you *ask Talent Angels to do*,
so they belong in one conversation, not nine pages. Taxonomy status repeats on
many screens (header chip, Settings, suite checkboxes on every form).

## Target: a desktop "harness" layout (like Claude Code / T3 Code)

```
┌──────────────┬───────────────────────────────┬──────────────────────────────┐
│ Rail         │ Conversation                  │ Canvas (resizable, closable) │
│ + New chat   │  messages, inline summaries   │  tabs: [Map: OOP] [Tag #12]  │
│ ⌕ filter     │                               │  live artifact view          │
│ Conversations│                               │  (graph / path / market /    │
│  · today     │                               │   tag preview / node card)   │
│  · earlier   │ ┌───────────────────────────┐ │  ⤢ focus   ⬇ export          │
│              │ │ chips: Map Path Next List │ │                              │
│ ─────────────│ │ 📎 Ask or type /…     Stop │ │                              │
│ ◉ Profile ▾  │ └───────────────────────────┘ │                              │
└──────────────┴───────────────────────────────┴──────────────────────────────┘
```

- **Rail:** New chat, filter, conversation list for the current profile, and the
  profile menu at the bottom (Your memory, Taxonomies, Settings, theme). Nothing else.
- **Conversation (center):** the only place you act. Slash commands (exist),
  action chips above the composer that insert a command template (Map, Path,
  What comes next, Market list, Tag), a 📎 attach button, Stop.
- **Canvas (right):** opens automatically when a turn produces an artifact.
  One tab per artifact in this conversation. Each tab reuses the existing feature
  component in a `panel` variant. "Focus" expands it to full width; Esc returns.
  Closing the canvas never loses the artifact (it stays in the conversation).
- **Chat about the artifact:** the active canvas tab is the turn's context.
  Graph artifacts: sending a turn binds the artifact's start node (kernel already
  supports bindings). Clicking a node/row offers "Ask about this" which fills the
  composer with the label and id. Free-form questions about *tag rows* are limited
  to what the kernel knows about those nodes — say so in the UI; no fake answers.

### What happens to today's pages

| Today | After |
|---|---|
| Home / landing | Empty state of a new chat: one-line promise + example cards that start a chat |
| Chat | The whole app |
| Search | ⌘K palette only (nodes, conversations, commands). Node card opens as a canvas tab |
| Map, Path, What comes next | Canvas artifacts from `/map`, `/roadmap`, path questions, `/successors` or chips |
| Market list | Attach a list (or paste) → "Map how these connect" → discover artifact |
| Tagging | Attach a file → "Tag against taxonomies" → tag canvas (see below) |
| Settings | Profile menu → Settings (Model, Data source). Taxonomies moves out |
| Your memory | Profile menu → Your memory |

Keep deep links working: `/c/:sessionId` opens a conversation;
`/c/:sessionId?a=<artifactId>` opens it with that canvas tab. Old routes
(`/map?start=…` etc.) redirect to a new chat that runs the equivalent command.

## Taxonomies: stated once

- One **Taxonomies** sheet (profile menu, and clicking the header status dot):
  the five defaults (ESCO, O*NET, SFIA structure-only, BLS, JobTech), each with
  what it adds, license, and live reachability from `/v1/health`.
- A single **default scope** (all five) stored per profile; forms and chips use it.
  Per-command override stays possible via `--suites` and an "Advanced" disclosure
  on the artifact, never a checkbox row on every screen.
- The header shows one compact dot: green "5 taxonomies", amber "4/5", red "offline".
- **Propose a taxonomy:** a form (name, URL, owner/publisher, license, what gap it
  fills, sample data link) that opens a prefilled GitHub issue in
  `https://github.com/LFX-Talent-Angels/TA-taxonomies/issues/new` in a new tab.
  No backend, no token. Mention licensing is reviewed before anything is loaded
  (ADR-0006, "pointer, not payload").

## Attachments and the tag canvas

Backend (TA-agents, `feature/web-chat`), all respecting the profile's home when
`TA_AUTH_MODE=local`:

1. `POST /v1/tag/projects` — multipart, one file (`.csv`, `.xlsx`, `.json`),
   max 10 MB, server-chosen file name, saved under
   `TA_TAG_ROOT/<profile or shared>/<project-id>/inputs/`. Returns `{project}`.
   Requires `TA_JOBS_ENABLED=1`.
2. `GET /v1/jobs/{id}/outputs/{name}` — serves files from that job's project
   `out/` only (no path traversal; owner check).
3. `GET /v1/jobs/{id}/preview?offset&limit` — rows built from
   `<project>/.ta-tag/ledger.jsonl` (`TagRecord`: `row_id`, `clean_text`,
   `suite`, `candidates`, `verdict`, `choice`) for that job's run, grouped by row.
   Works while the job is running so the preview fills in live.

Frontend:

- 📎 in the composer. A `.txt`/single-column `.csv` is read in the browser as a
  list and offers chips: **Map how these connect** (discover) or **Tag against
  taxonomies**. `.xlsx`/`.json`/multi-column `.csv` go straight to tagging.
- **Tag canvas:** left = the conversation (progress messages, summary, Stop);
  right = preview table: row text, per-suite tags as chips coloured by verdict
  (accepted / adjacent / review), filters (suite, verdict, search), row → "Ask
  about this row". Progress bar from the job `step`. Download tagged `.xlsx` and
  gaps `.csv` when done. Polls `preview` every ~2 s while running; stops on end.

## Motion (smooth, cheap, respectful)

- CSS transitions + the View Transitions API; **no animation library**.
- Canvas slides in (transform, 200 ms ease-out); tabs cross-fade.
- New messages fade + rise 6 px (150 ms); a shimmer line while a turn runs.
- Graph: new nodes fade in on expand; layout animates only for ≤ 150 nodes.
- Skeletons instead of spinners for canvas loads.
- Everything off under `prefers-reduced-motion: reduce`.
- Only animate `transform`/`opacity`; no layout thrash.

## Build phases (each = one local commit per repo, signed off)

1. **Shell:** rail + conversation + canvas layout, routes and redirects, profile
   menu, Taxonomies sheet + Propose form, single status dot, remove duplicated
   suite checkboxes (use default scope), motion tokens.
2. **Artifacts:** canvas tabs from chat outputs (map, successors, roadmap/path,
   discover, node card), panel variants of existing components, chips, "Ask about
   this", context binding, persistence in history.
3. **Attachments + tag canvas:** the three TA-agents endpoints with pytest, then
   📎, list detection, discover-from-file, live tag preview, downloads.
4. **Review + test:** see below.

## Definition of done

- TA-agents: full `uv run pytest --ignore=tests/integration`, `ruff check`,
  `ruff format --check`, `mypy src` green; new endpoint tests incl. traversal,
  size/type rejection, owner isolation.
- TA-app: build, lint (0 errors), vitest, mocked Playwright green. New e2e:
  new chat → chip → canvas opens; attach list → discover canvas; attach file →
  tag canvas fills → download buttons; ⌘K node → canvas tab; Taxonomies sheet +
  Propose opens a correctly prefilled issue URL; reduced-motion has no animation.
- Live (`TA_LIVE=1`, real `.env` model, scratch `TA_AGENTS_HOME` and tag root,
  ≤ 15 model turns): compare, `/map`, path → canvas, market list from an attached
  file shows links 3→4 / connectors 10→17 after picks, tag `uca-curriculum` rows
  15–17 via attachment shows preview rows.
- Accessibility: canvas and rail keyboard reachable, focus moves to the canvas on
  open and back on close, tabs follow the WAI-ARIA tabs pattern, ⌘\ toggles canvas.
- Screenshots: empty state, chat+map canvas, tag canvas, taxonomies sheet, dark.

## Rules for the implementer

- Read `TA-workspace/CLAUDE.md`, `TA-app/AGENTS.md`, ADR-0010, this plan.
- Local only: `git commit -s`, never push. Never commit `.env*` or secrets; never
  print key values. Use a scratch `TA_AGENTS_HOME`; never touch `~/Documents/DEMO-TA`.
- Don't edit `TA-taxonomies`. Leave TA-agents' untracked `node_modules/`,
  `package*.json` alone.
- Reuse existing components and the API client; delete pages that become dead.
- Only graph data is shown as fact; model text stays labelled.
