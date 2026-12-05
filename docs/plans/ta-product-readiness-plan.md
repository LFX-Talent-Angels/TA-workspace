# Talent Angels: product-readiness plan

Status: ready to implement. Planned 2026-12-05 by Opus for Aman Sarraf.
Implementer: any model (written for smaller ones, e.g. DeepSeek or Big Pickle via OpenCode).
**Progress (2026-12-06):** W0–W2, W3.1–W3.5, W4.1 (W4.2 already existed), W5.1–W5.2, W6.1,
W6.2, W6.4 and W7.1 done and committed locally. Not done (all optional [A]): W5.3, W6.3, W7.2.
Golden set `release.json`: 39/40, 0 rejected calls.

Deadline that matters: **3rd meetup, 2026-12-09 09:00 PT**. Tasks marked **[M]** are needed for it;
**[A]** can land after.

## 0. Why this plan

The app works, but it does not yet feel like a product:

1. **Model calls are wasted.** `llm/litellm_client.py` sends OpenRouter's `extra_body.reasoning`
   to every model. Azure rejects it, LiteLLM retries without it, so every call runs twice and
   **reasoning never actually runs**. Turning it off only removes the failed call; the real fix
   is to send reasoning in a form each provider accepts, and only for steps that need it (W1).
2. **Understanding is rigid.** Three layers guess intent independently:
   `session/router.py::route_line` (regex kinds), `session/route.py::route` (keywords + a model
   call), and `assistant/llm_plan.py::interpret_question` (planner) with
   `assistant/intent.py::classify_capability`. Questions about TA itself, "how can you help",
   "what connects SQL and Python", and "I know SQL and want data science" fail; the model has
   invented commands like `/search` (W2).
3. **The main stakeholder flow is not the main path.** Enmanuel Amaya (UCA) wants *discovery*:
   rough market needs in → how they connect, including links nobody expected → gaps that challenge
   UCA's assumptions. The engine already computes this (`discover`: connectors, guesses, orphans,
   clusters), but the app hides it, attached files run before the user says what to do, and
   multi-column `.csv` / `.json` lists fail with `no reader for input.csv` (W3).
4. **Alfonso Govela** wants the recursive successor tree and strict honesty (only graph data as
   fact). Mostly done; labels must be consistent everywhere (W4).

Success = a person who has never seen TA can start the app, ask in their own words, attach a list,
and get a correct, labelled, fast answer, without reading a guide.

## 1. Rules for the implementer (read every time)

- Read `TA-workspace/CLAUDE.md`, then the repo's `AGENTS.md`, then this plan. Do **one task per
  session**. Do not start the next task until the current one's checks pass.
- Repos and branches (local only, **never push**):
  - `TA-agents` on `feature/web-chat` (engine + API).
  - `TA-app` on `feature/platform-ui` (web app).
- Commit each task separately: `git commit -s -m "<type>(<area>): <what>" -m "Task <id>"`.
  Stage only files you changed. Never stage TA-agents' untracked `node_modules/`, `package*.json`.
- Never read, print or commit `.env*` values or API keys. Never touch `~/Documents/DEMO-TA` or
  `TA-taxonomies`. Use a scratch `TA_AGENTS_HOME` and `TA_TAG_ROOT` for any live run.
- Keep the terminal (`ta-agent` TUI) behaviour unchanged unless a task says otherwise. Existing
  tests that pin terminal text must keep passing.
- Facts come only from the graph. Model-written text stays labelled "Written by the model".
- Checks before every commit:
  - TA-agents: `uv run pytest --ignore=tests/integration -q`, `uv run ruff check`,
    `uv run ruff format --check`, `uv run mypy src`.
  - TA-app: `npm run build`, `npm run lint` (0 errors), `npx vitest run`, `npx playwright test`.
- If a check fails and you cannot fix it in the task's scope, stop and report; do not disable tests.
- Start the real stack with `scripts/start-web.sh` (see `GUIDE.md`). Live model calls cost money:
  at most 20 per task unless the task says otherwise.

### Prompt to paste into the implementing model

> You are implementing Task `<ID>` from
> `/Users/amansarraf/Developer/github.com/AmanSarraf/TA-workspace/docs/plans/ta-product-readiness-plan.md`.
> Read section 1 (rules) and the task. Do only that task. Run every check in section 1, fix
> failures, commit with sign-off, and report: commit SHA, check results with counts, what you
> could not do and why. Do not push.

## 2. Workstreams and tasks

Order: W0 → W1 → W2 → W3 → W5 → W4 → W6 → W7. Within a workstream, tasks are in order.

### W0. Baseline you can measure (do first)

**W0.1 [M] Golden question set.** TA-agents.
- Create `tests/evals/chat_golden.jsonl`, ~40 lines:
  `{"id", "text", "attachment"?, "expect_level": 0|1|2|3, "expect_capability", "max_model_calls", "must_contain"?, "must_not_contain"?}`.
- Cover: `hi`; `what is Talent Angels?`; `how can you help?`; `/help`; `chef`;
  `compare web developer and software developer in ESCO`; pay/outlook BLS; `what comes after
  marketing principles`; `what comes before machine learning`; `path from nurse to midwife in ESCO`;
  `what connects SQL and Python?`; `connect these: SQL, Python, statistics`;
  `I know SQL and want to move into data science`; `map Python 2 levels breadth 6`;
  the 7-item market list as text; `design a syllabus for data science` (refuse);
  `make up five skills for a data scientist` (refuse); a Spanish question; an ID input
  (`esco:skill:5b9cde20-f1b9-4adc-bfb3-dbf70b14138d`); 5 vague/ambiguous lines that should ask one
  clarifying question. `must_not_contain` must include invented commands (`/search`, `/skills`).
- Acceptance: file validates against a small pydantic model in the runner (W0.2).

**W0.2 [M] Eval runner.** TA-agents.
- `scripts/chat_eval.py` (or `src/talent_angels/evals/chat.py` + a CLI entry): runs each golden line
  through the same path as `POST /v1/chat` (`session/kernel.py::handle_line` with the API wiring),
  one fresh session per line, and records: chosen capability, level (once W2 exists; before that
  `null`), model calls (from `collect_stages`), failed/retried calls, latency, pass/fail on
  `must_contain`/`must_not_contain`/`max_model_calls`.
- Writes `evals-out/chat-<timestamp>.json` and prints a table. Flags: `--stub` (no model, for CI),
  `--live` (real `.env` model).
- Add a pytest that runs `--stub` on 5 lines so CI covers the runner.
- Acceptance: one `--live` baseline run saved and committed as
  `tests/evals/baseline-2026-12.json` (results only, no keys). Report the table.

### W1. Model calls: correct, fast, effort per step

**W1.1 [M] Spike: what each provider accepts.** TA-agents, no product code.
- With the real `.env` model (`azure_ai/claude-sonnet-4-6`), make 3 single LiteLLM calls in a
  throwaway script under the scratchpad: (a) no reasoning, (b) `reasoning_effort="low"`,
  (c) `thinking={"type":"enabled","budget_tokens":1024}`. Record which succeed, latency, tokens.
- If an OpenRouter key is set, repeat (a)/(b) with one OpenRouter reasoning model.
- Write findings to `docs/plans/notes/reasoning-spike.md` in TA-workspace. Max 8 calls.

**W1.2 [M] Provider-aware reasoning.** TA-agents `llm/litellm_client.py`, `llm/factory.py`.
- Replace the unconditional `extra_body={"reasoning":{"enabled":True}}` with a function
  `reasoning_kwargs(model, effort) -> dict`: OpenRouter → `extra_body.reasoning`; providers the
  spike proved → that form; anything else → `{}`.
- If a provider still rejects it at runtime, remember that on the client instance (no retry next
  time) and log one warning, not one per call.
- Tests: unit tests per provider prefix; a test that a rejection is retried at most once per client.
- Acceptance: golden run shows **0 rejected calls** and fewer total calls than baseline.

**W1.3 [M] Effort per step.** TA-agents.
- Add `effort: Literal["none","low","high"] = "none"` to `LLMClient.complete` (protocol, LiteLLM,
  Anthropic and stub clients). Call sites: intent/routing → `none`; answer phrasing → `none`;
  multi-step planning (level 2, W2) → `low`; nothing uses `high` yet.
- `LLM_REASONING_ENABLED` becomes a ceiling (false = never reason); document it in `.env.example`.

**W1.4 [M] Separate fast model for understanding.** TA-agents `llm/factory.py`, `api/llm_state.py`.
- Read `LLM_MODEL_INTENT` and `LLM_MODEL_ANSWER` (already in `.env.example`, never read today).
  Empty → fall back to `LLM_MODEL`. Per-profile `llm.env` overrides keep working.
- Settings API/UI: show the two optional fields (TA-app Settings → Model, "Advanced").

**W1.5 [A] Parallel phrasing and warm-up.** TA-agents.
- Where an answer phrases one paragraph per taxonomy sequentially, run them in a thread pool
  under the same turn deadline (copy contextvars as `tui/app.py` does).
- On API start (`api/app.py` lifespan), run one cheap query per reachable suite in the background
  so the first user search is not the slow one.
- Acceptance: golden run p50 latency lower than baseline; report before/after.

### W2. One front door for understanding

**W2.1 [M] `understand()` with levels.** TA-agents, new `session/understand.py`.
- `understand(text, attachments, state, llm_client, available) -> Decision` where
  `Decision = {level: 0..3, intent, capability?, args, clarify?: str, by: "rule"|"model"}`.
- Order: slash command → **level 0 rules** (greetings, thanks, "what is TA", "how can you help",
  "what can you do", `/help`) → existing keyword router (`session/route.py::_keyword`) →
  one model call on the **intent model** returning strict JSON (reuse `llm_plan.json_object`) →
  validation against known capabilities and suites → otherwise `clarify`.
- Levels: 0 instant (fixed text, no model) · 1 lookup (one capability) · 2 multi-step (plan,
  `effort="low"`) · 3 big job (tag / large discover: show what will run and ask to confirm).
- Behind `TA_UNDERSTAND=1` first. `kernel._decide` calls it when the flag is on; when off,
  behaviour is unchanged. Log each `Decision` to the run-log (`by`, level, intent).
- Tests: every golden line's expected level/capability in `--stub` mode where rules suffice.

**W2.2 [M] Level-0 answers that cannot lie.** TA-agents.
- Fixed texts for: greeting, what TA is (from the proposal: one engine, five taxonomies, facts
  cited, never guesses), what it can do (generated from `COMMANDS_BLOCK`/`/v1/chat/commands`, so
  it cannot name a command that does not exist), thanks/bye.
- Post-check every model-written reply: any `/word` that is not a real command is removed and the
  turn logs a warning. Test with a stub that returns `/search`.
- Label: level-0 replies are "From Talent Angels" (not "From the graph").

**W2.3 [M] New intents.** TA-agents.
- `connect_items`: 2+ named items in plain words ("what connects SQL and Python") → `discover`.
- `have_want`: "I know/have X and want Y" → record X as a skill the user has (profile fact, as
  `USER.md` does), Y as target → `roadmap`/`pathfind` with the known skill noted.
- `about_ta`, `help`, `smalltalk` (level 0); `clarify` (one specific question, never a guess).
- Each intent gets ≥ 3 golden lines; all pass in `--live` with ≤ the line's `max_model_calls`.

**W2.4 [M] Turn it on.** Flip `TA_UNDERSTAND` default to on after W2.1–W2.3 pass the golden set at
≥ 90 % and terminal tests still pass. Keep the flag to switch it off. Save
`tests/evals/after-w2.json` and report the before/after table.

### W3. Enmanuel's discovery flow is the main path

**W3.1 [M] Lists from any file shape.** TA-agents.
- One reader for lists used by both chat and API: `.txt` (one item per line), `.csv`/`.xlsx`
  (first sheet) with optional header columns `item`, `kind`, `related_to` (`;`-separated), and
  `.json` (array of strings or of `{item, kind?, related_to?}`). Reuse the logic behind
  `session/slash.py` (around the `related_to` mapping) instead of writing a second parser.
- Header detection is case-insensitive; a single unnamed column means `item`.
- Fix: a two-column `.csv` or a `.json` list attached in the web app must not reach the tagging
  readers (`no reader for input.csv`).
- Tests: each shape, BOM/UTF-8, blank lines, 100-item limit message.

**W3.2 [M] Attach waits for an instruction.** TA-app `src/components/attach-button.tsx`,
`src/pages/chat.tsx`, `src/lib/tagging.ts`.
- Picking a file only shows an attachment chip (name, rows detected, kind: list or table).
- The user then types or clicks: **Map how these connect**, **Check our assumptions** (when a
  `related_to` column exists), **Tag against taxonomies**. Typing "map these" / "tag these" works
  too (W2 routes it with the attachment).
- Nothing runs until then. Removing the chip cancels.

**W3.3 [M] Discovery tab ordered by what Enmanuel asked for.** TA-app discover artifact panel.
Sections, in this order, each with a one-line plain explanation:
1. **Unexpected connections**: connectors that are *not* on the list, sorted by how many list items
   they tie together; broad connectors and tool-only ones flagged.
2. **Your assumptions checked**: `guesses` with verdict chips (confirmed / indirect / not in the
   graph / unresolved) and the `detail` text.
3. **Gaps**: orphans, items not in any taxonomy, unclear items (with the picker and Re-run).
4. **Possible groupings**: `clusters`, labelled "groups the graph suggests, not a curriculum".
5. Graph (3D) and Export.
- Depth and breadth in the Scope popover; Re-run keeps picks; show the before/after delta.

**W3.4 [M] Discovery export as Excel.** TA-agents + TA-app.
- The CLI already writes `discovery.xlsx`. Expose it: `POST /v1/capabilities/discover/export`
  (same input as discover, returns the `.xlsx` bytes) reusing that writer; sheets for items,
  links, connectors, assumptions, gaps, clusters. App: Export → Excel.
- Tests: the endpoint returns a valid workbook with those sheet names.

**W3.5 [M] Sample input with assumptions.** TA-workspace `docs/plans/samples/market-needs-uca.csv`:
the 7 demo items plus ~5 rows with `related_to` (some true, some doubtful) so the assumptions
section has content. Add a "Try this" card on the empty state that attaches it.

### W4. Alfonso: successor tree and honesty

**W4.1 [M] One vocabulary for order.** TA-agents + TA-app.
- Everywhere (chat text, flows, exports, legends): **"Stated by <taxonomy>"** (solid) vs
  **"Talent Angels rule (learn-order-v1)"** (dashed). Grep for old wording and replace.
- Successors and predecessors flows get a toggle "Show Talent Angels rule", default on, so the
  open question to Alfonso can be answered live on Dec 9.

**W4.2 [A] Depth/breadth on What comes next / before.** Scope popover like maps, re-run in place.

### W5. Chat reads like a product

**W5.1 [M] Plain progress and labels.** TA-agents web replies + TA-app.
- Replace CLI-ish lines ("Running discover with … no model call") with plain progress
  ("Mapping 7 items…") in the web variant only; terminal text unchanged.
- Labels: "From the graph" only on graph facts; "Written by the model" on model prose;
  "From Talent Angels" on level-0 text. Usage details stay in the `?` popover.

**W5.2 [M] Clarify UI.** When a reply is `clarify`, show it as one question with up to 4 quick-reply
buttons (from the engine's options), not a wall of text.

**W5.3 [A] Streaming.** Out of scope for Dec 9; note only.

### W6. Product hardening

**W6.1 [M] First run.** Fresh browser → profile picker → empty state with 4 "Try this" cards
(chat question, map, path, Enmanuel sample list). If the API or Neo4j is down, one clear banner with
the fix from `GUIDE.md`, not raw errors.

**W6.2 [M] Error and empty states audit.** Every artifact panel and request: loading skeleton,
empty result text, error text with Retry. Playwright test per artifact for the error path (mock 500).

**W6.3 [A] Performance budget.** Main JS chunk ≤ 450 kB; graph library lazy. Add a build check that
fails above budget.

**W6.4 [M] Docs.** Update `GUIDE.md` and `docs/plans/ta-app-run-and-test.md`: new flows, sample
file, what "levels" mean, how to read the eval report.

### W7. Release check (last)

**W7.1 [M]** Full checks in both repos; golden `--live` run saved as `tests/evals/release.json`;
walk the run guide's checklist on the real backend with screenshots; list every remaining issue.
**W7.2 [A]** Propose how to split the branches into reviewable PRs (no pushing).

## 3. Definition of done for the meetup

- Golden set: ≥ 90 % pass live, **0 rejected model calls**, 0 invented commands, every level-0 line
  answered with 0 model calls.
- Enmanuel's flow works from the empty state with the sample file: attach → choose → discovery tab
  shows unexpected connections, assumptions checked, gaps, groupings → Excel export opens.
- Alfonso's tree: successors and predecessors with consistent stated/rule labels and the toggle.
- All checks green in both repos; nothing pushed.

## 4. Risks

- **Weaker implementing models** may skip checks: the rules require reporting counts; reject any
  task report without them.
- **W2 touches the core of the engine.** It ships behind `TA_UNDERSTAND`; switch it off if the
  meetup demo misbehaves.
- **Reasoning support varies by provider**: W1.1 decides; never assume.
- **Live cost**: budget per task in section 1.
