# Real-user regression report, 2026-12-06

**Verdict: ready to record.** 37 of 38 browser steps pass, 1 warning, 0 failures. API: 19 of 19. Questions: 39 of 40. Engine tests, ruff and mypy are clean.

Tested on the real graph (ESCO, O*NET, SFIA, BLS, JobTech) and the real model (`azure_ai/claude-sonnet-4-6` for every
role), with profiles on, like the demo. Local commits only; nothing pushed.

## What was tested

| Layer | How | Result |
|---|---|---|
| Browser, as a user | `TA-app/scripts/regress-live.mjs` (38 steps, about 16 min, about 30 model turns) | 37 pass, 1 warn, 0 fail |
| HTTP API | 19 calls: health, commands, every capability, chat, upload limits, profiles, settings, traversal | 19 pass |
| Terminal | `ta-agent` chat (hi, chef, what can you do, what comes after), `capabilities`, `roadmap` twice (identical), `discover` on the UCA sample, `tag` | all work |
| 40-question set | `scripts/chat_eval.py --live` | 39 of 40 (the one miss: a Spanish question needs 5 model calls, limit 3) |
| Engine | pytest, ruff, mypy | 2039 pass, clean |
| App | vitest, mocked Playwright, build, lint | 116 pass, 67 pass, clean |

## Problems found, and what was done

| # | A user would see | Cause | Fixed |
|---|---|---|---|
| 1 | Type `chef`, leave the picker open, then ask `what comes after marketing principles`: it looks it up as a title instead | An open picker treated every new message as a reply to it | Yes. An explicit request (what comes after X, map X, path A to B, compare, discover, tag) is answered; replies like `1` or a name still go to the picker. Test added. |
| 2 | The conversation list fills with "New conversation", and chats that began with a file (market list, tagging) all carry that name | Sessions with nothing said were listed; file chats never pass through chat, so they had no first line | Yes. Empty chats are hidden; a file chat is named after what you did ("Check our assumptions (market-needs-uca.csv)"), through a new `PUT /v1/sessions/{id}/title`. Test added. |
| 3 | A console warning "two children with the same key" when a map node is selected | A neighbour joined by two links was listed twice | Yes, listed once. Test added. |
| 4 | (Earlier today) `good morning team` was looked up as a job; "Written by the model" on every reply; picker hints like "reply with 4-13" in the browser; lowercase `esco ok` | Hard-coded rules and terminal wording | Yes: the model reads and words conversation; label removed; web wording cleaned. |

## Still true (not blocking)

- Conversation messages (`hi`, `what can you do?`, refusals) take 3 to 5 s, because the model now reads them. Setting `LLM_MODEL_INTENT` to a small fast model would cut it (your Azure only has Sonnet 4.6 and Opus 4.6).
- The first market list is slow: about 60 s for the sample (`depth 3, breadth 6` took 64 s), tagging the 8-row sample about 57 s, the 12-item sample about 67 s. Warm these up before recording.
- Switching profile while the other profile's chat is open logs one harmless 404 in the browser console. It is the isolation working.
- The Spanish question `¿qué habilidades necesita un desarrollador de software?` uses 5 model calls (one answer per taxonomy). Correct but slow.
- "I know SQL and want to move into data science" saves SQL and asks which job you mean, because a path needs a current job.

## Browser steps

| Step | What a user does | Result | Time | Note |
|---|---|---|---|---|
| 01-profile | Open the app, add a profile | PASS | 0.4s |  |
| 02-landing | Landing: promise, 4 examples, 5 taxonomies, no sample data | PASS | 0.0s |  |
| 03-hi | Chat: "hi" answered as conversation, no taxonomy lookup | PASS | 4.2s | Copy as Markdown  Hello! Welcome to Talent Angels. I can hel |
| 04-hola | Chat: Spanish greeting answered in Spanish | PASS | 3.3s |  |
| 05-help | Chat: "what can you do?" names real commands | PASS | 3.5s |  |
| 06-refuse | Refuses to write a syllabus, offers what it can do | PASS | 4.1s |  |
| 07-offtopic | Off-topic ("weather in Paris") is declined, not mapped | PASS | 3.3s |  |
| 08-privacy | Privacy question: no invented claim about data handling | PASS | 2.8s |  |
| 09-chef | chef: five taxonomies, picker for BLS, pick one | PASS | 15.2s |  |
| 09b-open-picker | A new explicit question while a picker is still open is answered, not swallowed | PASS | 4.8s |  |
| 10-compare | compare web developer and software developer | PASS | 3.7s |  |
| 11-pay | BLS pay and outlook with numbers | PASS | 2.4s |  |
| 12-slash | Typing "/" lists the commands | PASS | 0.6s |  |
| 13-search | Cmd/Ctrl+K search opens a node card (BLS Software Developers) | PASS | 4.1s |  |
| 14-map | /map: 3D map, node details, Expand, Tidy, Scope re-run | PASS | 11.2s | after expand: 8 nodes, 8 links from ESCO, 1 step out. Scope |
| 15-route | map the route from web developer to software developer | PASS | 6.3s |  |
| 16-path | Path tab: Learning order, Gap, Routes | PASS | 5.4s |  |
| 17-next | What comes next + hide Talent Angels rule | PASS | 0.8s |  |
| 18-before | What comes before + depth 3 re-run | PASS | 1.4s |  |
| 19-market | Market list: 3 items, options not treated as items | PASS | 64.2s |  |
| 20-picks | Market list: unclear item, pick a candidate, re-run keeps pick | PASS | 7.3s |  |
| 21-canvas | Canvas: close, reopen, focus, Esc, reload keeps tabs | PASS | 0.9s | 8 tabs kept |
| 22-newchat | New chat starts empty; the first chat keeps its own tabs; no "New conversation" clutter | PASS | 0.6s | 2 conversations in rail |
| 23-stop | Stop a running turn: nothing saved | PASS | 5.4s |  |
| 24-have-want | "I know SQL and want to move into data science" records SQL, asks which job | PASS | 2.2s |  |
| 25-spanish | Spanish question answered in Spanish | PASS | 6.6s |  |
| 26-exports | Export menu on every kind of tab; CSV says where each link comes from | PASS | 2.3s | walk: 5 items; path: 5 items (re-run after fixing the check) |
| 27-taxonomies | Taxonomies sheet: five with licences; Propose opens a prefilled GitHub issue | PASS | 1.1s | (re-run after fixing the check) |
| 28-settings | Settings: model shown, no key ever shown | PASS | 1.4s |  |
| 29-memory | Your memory lists SQL; Forget works | PASS | 0.2s |  |
| 30-attach-list | Attach a .txt list: chip shows items, nothing runs; Map starts the market list | PASS | 7.1s |  |
| 31-tag | Tag the sample curriculum: decide, save, download tagged copy | PASS | 57.0s | sample-curriculum-tagged.xlsx |
| 32-market-sample | Sample market needs: assumptions checked; Excel export has all sheets | PASS | 67.4s |  |
| 33-theme | Dark mode, sidebar toggle, reduced motion | PASS | 0.9s |  |
| 34-narrow | Narrow windows (1000 px, 720 px): no horizontal scroll | PASS | 1.0s |  |
| 35-isolation | A second profile sees none of the first one's chats or memory | WARN | 0.6s | / 404 GET /v1/chat/81d391708316/turns |
| 36-delete-filter | Back to Reg1: filter and delete a conversation | PASS | 1.3s |  |
| 37-graph-down | Graph stopped: one clear banner, then recovery | PASS | 7.8s |  |

Steps 26 and 27 were first marked FAIL because the check was wrong (the Export menu was still open; the GitHub issue link is
wrapped in a login redirect, so its address is encoded twice). The app was right. They pass with the corrected check.

## API steps

| Check | Result |
|---|---|
| health: 5 taxonomies reachable, model named, no key | PASS |
| no profile header is refused (profile mode) | PASS |
| commands list | PASS |
| /v1/capabilities/map answers | PASS |
| /v1/capabilities/roadmap answers | PASS |
| /v1/capabilities/successors answers | PASS |
| /v1/capabilities/predecessors answers | PASS |
| /v1/capabilities/discover answers | PASS |
| chat hi: level 0, model decides, labelled | PASS |
| chat /map returns a map output | PASS |
| chat rejects an over-long message | PASS |
| unknown slash command is refused politely | PASS |
| discover/parse reads a list | PASS |
| upload over 10 MB refused | PASS |
| profiles endpoint | PASS |
| sessions list for profile | PASS |
| settings/llm never returns a key value | PASS |
| job output path traversal refused | PASS |
| unknown tag project is 404 not 500 | PASS |

## How to run it again

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace
mkdir -p /tmp/ta-try/home /tmp/ta-try/tag
TA_AGENTS_HOME=/tmp/ta-try/home TA_TAG_ROOT=/tmp/ta-try/tag scripts/start-web.sh     # terminal 1
cd TA-app && node scripts/regress-live.mjs /tmp/ta-regress                             # terminal 2, about 16 min
node scripts/regress-live.mjs /tmp/ta-regress --only 26,27                             # just some steps (some need earlier ones)
cat /tmp/ta-regress/results.md
python3 ../docs/plans/regression-2026-12-06/api_regress.py                              # the 19 API checks (engine on :8000, profiles on)
```

Screenshots of every step are saved in the output folder. The last step stops and restarts the `ta-neo4j` container.
Step list and what each should show: [`ta-app-run-and-test.md`](ta-app-run-and-test.md). The recording script: [`ta-demo-runbook.md`](ta-demo-runbook.md).
