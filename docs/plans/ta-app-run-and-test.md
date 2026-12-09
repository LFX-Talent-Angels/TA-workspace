# Run and test the Talent Angels web app yourself

Short guide: [`GUIDE.md`](../../GUIDE.md).

## The easy way: one command

```bash
~/Developer/github.com/AmanSarraf/TA-workspace/scripts/start-web.sh
```

It starts Neo4j, the engine (with model tagging on) and the app. Open http://localhost:5173.
Stop with **Ctrl+C** (not Ctrl+Z, which only pauses it and keeps the port busy). If it says a port
is in use, run the `kill` line it prints, then start again. You don't need `VITE_TA_MOCK=1`: that is
sample data, and the header then shows a "Sample data" label.

### Stop it, then run it again

```bash
# stop: in the terminal where it runs, press Ctrl+C. Then, only if a port is still busy:
lsof -tiTCP:8000 -sTCP:LISTEN | xargs kill -9 2>/dev/null; lsof -tiTCP:5173 -sTCP:LISTEN | xargs kill -9 2>/dev/null

# run again (picks up every code change; Neo4j keeps running)
~/Developer/github.com/AmanSarraf/TA-workspace/scripts/start-web.sh
```

Then reload the browser page. A new engine is needed after any change in `TA-agents`; the app (`TA-app`)
reloads by itself. For a clean, empty memory, start with
`TA_AGENTS_HOME=/tmp/ta-fresh scripts/start-web.sh` (a new folder every time you want a fresh one).

The rest of this page is the same thing by hand, plus sample mode. Two ways to run it:

- **A. Sample data:** no backend. It is the quickest way to look at every screen. Answers come from recorded real API runs.
- **B. Real backend:** your Neo4j with the five taxonomies and the TA-agents API. Use this for live answers and the tagging workflow.

Branches: TA-app `feature/platform-ui`, TA-agents `feature/web-chat` (both local).
Every command below was run successfully on this machine on 2026-12-05. Start from a fresh terminal.

## A. Sample data (no backend)

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace/TA-app
npm install                      # first time only
VITE_TA_MOCK=1 npm run dev       # http://localhost:5173
```

Open http://localhost:5173. The header says sample data. Tagging uses a made-up 12-row table.
"What comes before" uses a real recorded answer for "align software with system architectures".

## B. Real backend

### 1. Neo4j (terminal 1)

```bash
docker start ta-neo4j
docker ps --format '{{.Names}} {{.Status}}'   # wait for: ta-neo4j Up … (healthy)
```

### 2. The API (terminal 2)

Your model and Neo4j settings come from `TA-agents/.env` (already set up; it is never committed).

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace/TA-agents
TA_JOBS_ENABLED=1 TA_JOBS_ALLOW_MODEL=1 TA_SETTINGS_ENABLED=1 \
TA_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173 \
uv run uvicorn talent_angels.api.app:app --port 8000
```

`TA_JOBS_ALLOW_MODEL=1` lets tagging use your model. It gives much better tags and costs model calls;
leave it out to tag by search only.

Check it: `curl -s http://127.0.0.1:8000/v1/health` should show five suites `"reachable": true`,
`"jobs_enabled": true`, `"jobs_allow_model": true`.

To keep the test away from your real memory, add `TA_AGENTS_HOME=/tmp/ta-try/home TA_TAG_ROOT=/tmp/ta-try/tag`
in front of `uv run`. That is how this guide was tested.

### 3. The app (terminal 3)

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace/TA-app
npm run dev                      # http://localhost:5173, talks to http://127.0.0.1:8000
```

(Another API address: `VITE_TA_API_URL=http://host:port npm run dev`.)

### Switches on the API

Set these before `uv run uvicorn …`:

| Variable | Turns on |
|---|---|
| `TA_JOBS_ENABLED=1` | The paperclip, upload, tagging jobs, the tag table, decisions and downloads. Without it the paperclip is hidden. |
| `TA_JOBS_ALLOW_MODEL=1` | "Search again" in the tag table and model-backed tagging runs. Without it tagging is search-only and "Search again" is disabled with the reason. |
| `TA_SETTINGS_ENABLED=1` | Settings → Model: pick and test a model, saved on the server. It works only from the same machine (loopback). |
| `TA_AUTH_MODE=local` | Profiles: the app asks who is using it, and each profile has its own conversations, memory and uploads ("Your memory" in the menu). |
| `TA_TAG_ROOT=/path` | Where uploads are kept. The default is `<TA home>/tag`. |
| `TA_AGENTS_HOME=/path` | Where memory, sessions and settings are kept. |

Profiles example (run it in place of step 2):

```bash
TA_AUTH_MODE=local TA_JOBS_ENABLED=1 TA_JOBS_ALLOW_MODEL=1 TA_SETTINGS_ENABLED=1 \
TA_CORS_ORIGINS=http://localhost:5173 uv run uvicorn talent_angels.api.app:app --port 8000
```

## Sample file to upload

[`samples/sample-curriculum.xlsx`](samples/sample-curriculum.xlsx) contains made-up learning outcomes:
8 rows with the columns ID, Module, Description and Hours, and one blank row between rows 3 and 4.
On the real backend, tagging it takes about 55 s with the model and 15 s without.

## Test checklist (what you should see)

Use the real backend (B) unless the step says sample data works too (A).

| # | Do this | You should see |
|---|---|---|
| 1 | Open the app | Rail on the left, chat in the middle, and the header showing "5 taxonomies" with a green dot. A new chat shows example questions. |
| 2 | Ask `chef` | Answers per taxonomy. Where a name is ambiguous (BLS, JobTech), a "Which one do you mean?" list appears. Pick one, and the next answer uses it. |
| 3 | Ask `compare web developer and software developer`, then `what is the pay for software developers?` and `what is the job outlook for software developers?` | The comparison, and the BLS median wage and employment change, each with its source and period. Each answer shows where its facts came from, for example "From BLS". |
| 4 | Type `/` in the composer | The command list: /map, /roadmap, /successors, /predecessors, /discover, /tag, help. |
| 5 | Press ⌘K (Ctrl+K), type `software developer`, press Enter, pick the BLS "Software Developers" | A node card tab: label, kind, taxonomy, wage and outlook, links, and the actions What comes next, What comes before, Ask about this. |
| 6 | Click the Map chip, or send `/map use object-oriented programming` | A 3D map tab. Nodes fly out to their rings, then the graph turns slowly. Drag turns it and the wheel zooms. The legend lists kinds with counts; click a kind to hide it. |
| 7 | On the map: Nodes → choose "C#" | The camera flies to C#. "C#: N of M links" with Focus / Whole map. The details panel shows connections grouped by relation, the source, and actions (Expand from here, Path from here, What comes next, What comes before, Ask about this, Copy link). |
| 8 | Expand from here, then Tidy | New nodes come out of C# and nothing already on screen moves. Tidy lays everything out again. |
| 9 | Scope (on the map) → depth 2, breadth 6 → Re-run | The same tab refills with more nodes. |
| 10 | `map the route from web developer to software developer` | A route map tab. |
| 11 | Path chip (opens the "Find a path" form: Start, End, Taxonomy), or `path from web developer to software developer` | A Path tab with the sub-tabs Learning order, Gap and Routes. The flow reads You are → Step 1 → Step 2 → Step 3 → Goal. Solid lines are stated by the taxonomy; dashed lines follow the Talent Angels rule, explained in the key. Gap lists essential, optional and software skills. |
| 12 | `what comes next after use object-oriented programming` or `/successors marketing principles` | A "What comes next" flow from left to right. Taxonomies with no order data are named in one plain line. |
| 13 | `what comes before use object-oriented programming` or `/predecessors align software with system architectures` | A "What comes before" flow. The skill is on the right and the earliest step on the left. Stated links are solid, rule links dashed. O*NET, BLS and JobTech say "no order data"; nothing is made up. |
| 14 | Scope on a "next" or "before" tab → depth 3 → Re-run | The same tab refills, one step deeper. |
| 15 | `connect these: SQL, Python, statistics, depth 3, breadth 6` | A "Market list: 3 items" tab: a 3D graph with your three items on the outer ring and the connectors inside. The items table lists exactly SQL, Python and statistics, never "depth 3". Scope shows depth 3 and breadth 6. |
| 16 | On the market list (`connect these: chef, SQL, developer`): scroll down, open "developer unclear in …", pick a candidate, then "Re-run with 1 pick" | The counts update and your picks are kept. |
| 17 | Close the canvas (×), then reopen it from a summary row in the chat. Use Focus (⤢), then Esc. Reload the page. | Tabs are never lost. Focus fills the screen. After reload the same conversation and the same tabs come back. |
| 18 | Rail: New chat, then go back to the first conversation | The conversation list has readable titles, and each conversation keeps its own tabs. |
| 19 | Ask something long, then press Stop while it runs | The turn stops with "Stopped", and nothing from it is saved. |
| 20 | Menu → Taxonomies | The five taxonomies, what each adds, the licence and whether it is reachable. "Propose a taxonomy" opens a form that opens a prefilled GitHub issue in a new tab (nothing is sent until you submit it there). |
| 21 | Menu → Settings (with `TA_SETTINGS_ENABLED=1`) | Connection and graph status, and the current model (provider/model). Test and Save work. No key is ever shown. |
| 22 | With `TA_AUTH_MODE=local`: add a profile, chat, then Switch profile and add another | Each profile sees only its own conversations. Menu → Your memory lists what was remembered, with Forget per fact and Erase everything (needs the typed id). |
| 23 | Export on each tab | Map and market list: PNG with a caption, CSV, JSON. Path, next and before: SVG, PNG, Markdown checklist, CSV, JSON. Node card: Copy link, JSON. Each chat answer has "Copy as Markdown". |
| 24 | Paperclip → `samples/sample-curriculum.xlsx` | A "Tagging: sample-curriculum.xlsx" tab with progress (step, done/total), then 8 rows with an ESCO tag and an O*NET tag each, status words and alternatives. |
| 25 | In the table: click a tag → Accept; another → Use alternative 2; another → Mark as gap; another → Use my tag (search "SQL", pick it). Keys `j` and `k` move between rows, and `a`, `2`–`4`, `g` and `u` act on the selected one. | Changed cells are marked, a bar says "4 unsaved decisions", and Undo works. Filters (taxonomy, Needs review, Accepted, Gap, Changed by you) and the search box narrow the rows. |
| 26 | Save decisions | The bar clears and the rows show "Accepted by you", "Changed by you" or "Gap (you)". Downloads say "Updating…" for about a second. |
| 27 | Export (on the tagging tab) | Five downloads: Your file, unchanged; Your file + tag columns; Review workbook; Gaps CSV; Table as CSV. Notes appear when the workbook had charts or images. |
| 28 | Open "Your file + tag columns" in Excel or Numbers | Your sheet unchanged, with the blank row kept, plus ESCO Tag / Tag id / Status and O*NET Tag / Tag id / Status columns on the right. Your edits read "Changed by you", "Accepted by you" or "Gap (you)". |
| 29 | Paperclip → a `.txt` file with one item per line | A chip "list · N items" in the composer; nothing runs. Click "Map how these connect" or type `map these`. |
| 30 | Toggle light and dark (top right), hide and show the sidebar (top left); set the system to reduce motion | Dark mode is a night chart (deep blue paper, pale ink). With reduce motion there is no fly-out, no turning and no fades. |

| 31 | New chat → "Try this: attach a sample list of needs" → "Check our assumptions" | A chip "list · 12 items · with your assumptions". The Market list tab opens at "Your assumptions checked": confirmed, indirect and "Not in the graph" rows. Above it, "Unexpected connections"; below, Gaps, Possible groupings, Graph. |
| 32 | Export → Excel (on that tab) | "Preparing…", then a workbook with Items, Links, Connectors, Routes, Orphans, Clusters, Guesses and Gaps sheets. |
| 33 | `hi`, then `what can you do?`, then `skills` | Short replies in 2–3 s, written by the model from a fact sheet and labelled "From Talent Angels" (they are not graph data); `skills` asks one question with quick-reply buttons. |
| 34 | `/successors marketing principles`, then untick "Show Talent Angels rule" | Only links stated by the taxonomy stay (key: "Stated by ESCO"). |
| 35 | Stop the graph (`docker stop ta-neo4j`), reload | One banner: the graph is not reachable, with `docker restart ta-neo4j` and Try again. |
| 36 | `chef` (leave the picker open), then `what comes after marketing principles` | The second question is answered (a What comes next tab). An open picker only takes replies to it, not new explicit questions. |
| 37 | Start a chat by attaching a file (the sample list, or a spreadsheet to tag) | The rail names the conversation after what you did ("Check our assumptions (market-needs-uca.csv)"). Chats where nothing was said are not listed. |

| 38 | Click **Path**. Start `data analyst`, End `data scientist`, Taxonomy "All taxonomies", Find path | A Path tab. ESCO has the learning order. O\*NET, BLS and JobTech say "Several matches". |
| 39 | Open the O\*NET tab, pick one of the jobs listed | The path runs in O\*NET only and shows a result (learning order, gap, routes). It does not ask again, unless the other end is unclear too; then pick that one. |
| 40 | `I am a nurse and want to become a midwife`, then `I work as a web developer and I want to be a software developer` | Both are treated as path questions (a Path tab, or a "Which nurse do you mean?" list first), not as a lookup of only the target job. |
| 41 | `I know SQL and want to move into data science` | Still a lookup: it notes SQL and asks which "data science" job you mean. |

## How a message is understood

The engine picks one of four levels before running anything:

| Level | Example | What runs |
|---|---|---|
| 0 conversation | `hi`, `what can you do?`, `design a syllabus` | The model decides and words a short reply from a fact sheet (it refuses what is out of scope). Fixed patterns answer only if the model fails or none is set up |
| 1 lookup | `chef`, `/map`, `what connects SQL and Python?` | One capability. Commands and clearly structured requests ("what comes after X", "connect these: …") skip the model's routing call; everything else, even `chef`, is read by the model first |
| 2 multi-step | `I know SQL and want to move into data science` | A short plan; it asks which job you mean. A current job plus a wanted job (`I am a nurse and want to become a midwife`) is a path question instead |
| 3 big job | tagging with the model, a typed list over 20 items | Says what will run and asks you to reply yes |

`TA_UNDERSTAND=0` turns this front door off and returns to the old routing.

## The question set (`tests/evals`)

`uv run python scripts/chat_eval.py --live --out tests/evals/<name>.json` (in `TA-agents`) asks 40
questions through `POST /v1/chat` with your model. Each line records level, model calls, rejected
calls, time and pass/fail. `release.json` (this release): **39/40**, 0 rejected calls. The one
miss is a Spanish question that takes 5 model calls (limit 3). It does not check which capability
ran.

Steps 1–18, 20 and 23–35 also work in sample-data mode (A), with recorded answers. Step 21 there shows the sample settings.

## Real-user regression (live, about 16 minutes, about 30 model turns)

`TA-app/scripts/regress-live.mjs` clicks through the whole app like a person, on the real graph and the
real model, with profiles on: conversation, every canvas, exports, tagging, profiles and memory, error
states. It writes one screenshot per step and a table to the folder you give it. The last step stops
and restarts the `ta-neo4j` container.

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace
mkdir -p /tmp/ta-try/home /tmp/ta-try/tag
TA_AGENTS_HOME=/tmp/ta-try/home TA_TAG_ROOT=/tmp/ta-try/tag scripts/start-web.sh     # terminal 1
cd TA-app && node scripts/regress-live.mjs /tmp/ta-regress                             # terminal 2
cat /tmp/ta-regress/results.md
```

Results of the last run: [`ta-regression-report-2026-12-06.md`](ta-regression-report-2026-12-06.md).

## Automated checks

```bash
# TA-agents
cd ~/Developer/github.com/AmanSarraf/TA-workspace/TA-agents
uv run pytest --ignore=tests/integration -q && uv run ruff check && uv run ruff format --check && uv run mypy src

# TA-app (mocked; no backend needed)
cd ../TA-app
npm run build && npm run lint && npx vitest run && npx playwright test

# TA-app live, with the API from B.2 running (no profiles), about 1 minute, 3 model turns:
TA_LIVE=1 npx playwright test -c playwright.live.config.ts
# live profiles test, with the API started with TA_AUTH_MODE=local:
TA_LIVE=1 TA_LIVE_PROFILES=1 npx playwright test -c playwright.live.config.ts
```

The live run uploads `samples/sample-curriculum.xlsx` into the API's tag root, so start the API
with a scratch `TA_TAG_ROOT` if you don't want test uploads next to your own.

## Known limits

- Tag rows show their tags when the tagging job ends, not row by row during the run (the sample takes about 55 s with the model).
- The first market list after the API starts can take about a minute.
- A learning path needs a current *job*. "I know SQL and want to move into data science" records SQL and asks which target job you mean.
- Excel export of a market list runs the list again (about as long as the first run).
- "Your file + tag columns" is written with openpyxl. Charts, images, shapes, pivot tables, slicers and threaded comments are not copied exactly; the app warns about this before download. "Your file, unchanged" is always there.
- Tagging without the model is search-only, so many rows are "Needs review". With `TA_JOBS_ALLOW_MODEL=1` and a model, the run and "Search again" use the model.
- Exported SVGs use the app's fonts by name. On a machine without Source Serif 4 they fall back to another serif.
- Minimum width is 720 px. Phones are not supported yet. Below 1000 px the chat is a sheet over the canvas; close it to see the graph.
- Some chat replies still read like the terminal. The canvas shows names.
- Switching profile while a conversation of the other profile is open logs one harmless 404 in the browser console (that conversation is not yours, so it is correctly refused).
- A conversation with nothing said in it (a stopped first turn, a page opened and left) is not listed in the rail.
- The first page load is about 605 kB of JavaScript (the plan's budget was 450 kB, not done).
