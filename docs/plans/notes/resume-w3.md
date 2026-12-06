# Product-Readiness Plan: Resume Checkpoint (Before W3.1)

Saved: 2026-12-05 18:53 IST (`2026-12-05T13:23Z`).
Plan: [`docs/plans/ta-product-readiness-plan.md`](../ta-product-readiness-plan.md)
Main thread: `[Define TA-app Frontend Stack ADR](t3-thread://v2/bfdf17f2-1569-4e84-b8d4-2260fba7d3b6/eec4ed09-a868-4f07-a353-ee25b4c17ef6)` (was running turn 47 / exploring W3.1 when paused).

## 1. Git state at checkpoint

| Repo | Branch | HEAD | Uncommitted state at pause |
| --- | --- | --- | --- |
| `TA-workspace` | `docs/adr-0010-frontend-stack` | `6b60d2c` | Untracked: `docs/plans/ta-product-readiness-plan.md`, `docs/plans/notes/resume-w3.md` (and `node_modules/`, `package*.json`) |
| `TA-agents` | `feature/web-chat` | `66be479` | Clean before W3.1 edits (verify `git -C TA-agents status` when resuming in case run 47 wrote files after 13:23Z) |
| `TA-app` | `feature/platform-ui` | `6295b8a` | Clean |

## 2. Task progress

### Completed and committed
- **W0.1 [M]** (`TA-agents` `d3591df`): 40-question golden set (`tests/evals/chat_golden.jsonl`).
- **W0.2 [M]** (`TA-agents` `4b216d2`): eval runner (`scripts/chat_eval.py`) + `--live` baseline (`tests/evals/baseline-2026-12.json`).
- **W1.1 [M]** (`TA-workspace` `6b60d2c`): provider reasoning spike (`docs/plans/notes/reasoning-spike.md`).
- **W1.2 [M]** (`TA-agents` `7dbf02e`): provider-aware reasoning kwargs + per-client rejection caching.
- **W1.3 [M]** (`TA-agents` `efbf570`): per-step `effort` parameter and `LLM_REASONING_ENABLED` ceiling.
- **W1.4 [M]** (`TA-agents` `84e508e`, `TA-app` `6295b8a`): `LLM_MODEL_INTENT` & `LLM_MODEL_ANSWER` + Settings Advanced UI.
- **W1.5 [A]** (`TA-agents` `c39ed8d`): parallel per-suite phrasing + startup suite warm-up.
- **W2.1 [M]** (`TA-agents` `76690c0`): unified `understand()` front door with levels 0–3 (`TA_UNDERSTAND`).
- **W2.2 [M]** (`TA-agents` `1a531fb`): fixed level-0 texts, `"From Talent Angels"` label, invented slash-command sanitizer.
- **W2.3 [M]** (`TA-agents` `de1d70d`): `connect_items` and `have_want` intents + `USER.md` skill recording.
- **W2.4 [M]** (`TA-agents` `66be479`): `TA_UNDERSTAND` enabled by default + `tests/evals/after-w2.json`.

### Live eval snapshot (`baseline-2026-12.json` → `after-w2.json`)
- Pass rate: **25/40 (62.5%) → 39/40 (97.5%)** (only remaining failure: `es_skills` had `model_calls 5 > 3`)
- Failed/rejected provider calls: **37 → 0**
- Total model calls (40 prompts): **37 (74 provider calls w/ retries) → 16 (16 provider calls)**
- Median latency (`p50`): **2891.6 ms → 42.5 ms** (`p95`: 11021.0 ms → 8702.6 ms)

### Remaining (start here)
Order from the plan: **W3 → W5 → W4 → W6 → W7**.
- **W3.1 [M]** Lists from any file shape (`TA-agents`) — *main thread was reading files for this at pause time*.
- **W3.2 [M]** Attach waits for an instruction (`TA-app`)
- **W3.3 [M]** Discovery tab ordered by what Enmanuel asked for (`TA-app`)
- **W3.4 [M]** Discovery export as Excel (`TA-agents` + `TA-app`)
- **W3.5 [M]** Sample input with assumptions (`TA-workspace` `docs/plans/samples/market-needs-uca.csv` + `TA-app` Try-this card)
- **W5.1 [M]**, **W5.2 [M]**, **W5.3 [A]** (out of scope for Dec 9)
- **W4.1 [M]**, **W4.2 [A]**
- **W6.1 [M]**, **W6.2 [M]**, **W6.3 [A]**, **W6.4 [M]**
- **W7.1 [M]**, **W7.2 [A]**

## 3. How to resume cleanly

1. Check git status in `TA-agents` and `TA-app` before starting:
   - `git -C TA-agents status -s && git -C TA-agents log -n 3 --oneline`
   - `git -C TA-app status -s && git -C TA-app log -n 3 --oneline`
   - If W3.1 already finished and committed before you stopped, start at **W3.2**.
   - If W3.1 left partial uncommitted edits in `TA-agents`, inspect `git -C TA-agents diff` (either finish it or `git -C TA-agents checkout -- .` / `clean` only the W3.1 edits, keeping `node_modules/`/`package*.json` untouched).
2. Paste this prompt into the same thread or a new session (one task at a time):

> You are implementing Task `W3.1` from `/Users/amansarraf/Developer/github.com/AmanSarraf/TA-workspace/docs/plans/ta-product-readiness-plan.md`.
> Context checkpoint: Tasks W0.1–W2.4 are already committed on `TA-agents` (`feature/web-chat` at `66be479`) and `TA-app` (`feature/platform-ui` at `6295b8a`). Do not redo W0–W2.
> Read section 1 (rules) and Task `W3.1` in the plan, plus `/Users/amansarraf/Developer/github.com/AmanSarraf/TA-workspace/docs/plans/notes/resume-w3.md`. Check `git status` first, do only Task `W3.1`, run every check in section 1, fix failures, commit with `git commit -s`, and report: commit SHA, check results with counts, and anything blocked. Do not push.
