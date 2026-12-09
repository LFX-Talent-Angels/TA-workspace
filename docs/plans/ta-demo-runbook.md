# Demo runbook: Talent Angels in about 15 minutes

Everything below was run on 2026-12-06 against the real graph and the real model.
Order: the terminal (what the engine is), then the web app (how a person uses it), then the API.

Last full test: [`ta-regression-report-2026-12-06.md`](ta-regression-report-2026-12-06.md) (37 of 38 browser steps pass, 1 harmless warning).

## Before you record (5 min)

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace
scripts/start-web.sh        # Neo4j + engine (profiles on) + app; open http://localhost:5173
```

Warm up once, so nothing is slow on camera (the first market list after the engine starts takes ~40 s):
ask `chef`, run the sample market list below, then start a **new chat**.
Use a fresh profile name (for example "Demo") so the conversation list starts empty.
If a port is busy, `start-web.sh` prints the `kill` line to run.

## Part 1: terminal (3 min)

In a second tab (a scratch home keeps your own memory clean):

```bash
cd ~/Developer/github.com/AmanSarraf/TA-workspace/TA-agents
export TA_AGENTS_HOME=/tmp/ta-demo/clihome
ta() { uv run --quiet ta-agent "$@"; }
ta capabilities                                   # the 9 capabilities and where each is available
ta roadmap "data analyst" "data scientist" > /tmp/a.json
ta roadmap "data analyst" "data scientist" > /tmp/b.json
cmp /tmp/a.json /tmp/b.json && echo identical     # same input, same result
ta discover ../docs/plans/samples/market-needs-uca.csv --out /tmp/ta-demo/uca   # ~40 s
mkdir -p /tmp/ta-demo/tagdir && cp ../docs/plans/samples/sample-curriculum.xlsx /tmp/ta-demo/tagdir/
ta tag /tmp/ta-demo/tagdir --profile generic --rows 1-3    # ~30 s, writes out/sample-curriculum-tagged.xlsx
```

Say: "Every fact comes from the graph. The model only understands the question and writes sentences."
The discover line reports `4 confirmed, 8 indirect, 1 not in graph` for the sample.
(Terminal chat is `ta`; older click-by-click notes are in `~/Documents/DEMO-TA/CHEATSHEET.md`.)

## The three agents, one after the other (4 min, the spine of the web demo)

Talent Angels is one assistant with three map-work skills. Show them in this order and name each one out loud.

| Agent | What it does | Do this in the web app | Say |
|---|---|---|---|
| **Locator** (resolve) | Finds the exact skill, task or job in each taxonomy, with a confidence. | `chef`, or Cmd/Ctrl+K and search `data analyst`. | "Five taxonomies, one name. Where the name is unclear it asks, and SFIA says it has no chef. It never guesses." |
| **Connector** (reveal) | Lists what sits directly before or after a place. | `what comes after marketing principles`, then `/map use object-oriented programming` and **Expand from here**. | "Only links the taxonomy states, plus labelled Talent Angels rules you can switch off." |
| **Pathfinder** (compose) | Traces a route between two places. | Click **Path**: Start `data analyst`, End `data scientist`, Taxonomy **ESCO**, **Find path**. Then repeat with **All taxonomies**. | "ESCO knows both names, so it gives the learning order. O\*NET, BLS and JobTech list several matches for 'data analyst'; click one and you get that taxonomy's path." |

If a taxonomy says "several matches", pick one in that tab. The pick runs the path in that taxonomy only.
For a clean full result with no choices, use exact titles, for example start `Business Intelligence Analysts`, end `Data Scientists`, Taxonomy **O\*NET**.

## Part 2: the web app (9 min)

| # | Do | Say / point at |
|---|---|---|
| 1 | Type `hi`, then `what can you do?` | The model reads the message, decides it is conversation, and answers in 2–3 s from a short fact sheet about Talent Angels. Labelled "From Talent Angels" because it is not graph data. No taxonomy lookup. Try `hola` too. |
| 2 | `chef` | One name, five taxonomies. SFIA says "No match", BLS and JobTech ask which one. It never guesses. |
| 3 | `what is the pay and outlook for software developers in BLS?` | Wage and outlook with the source. The line under the answer says which taxonomies the facts came from. |
| 4 | `/map use object-oriented programming`, pick a node, **Expand from here** | 3D map. Nodes come from the graph only. |
| 5 | `path from web developer to software developer` | Learning order, Gap, Routes. Solid = stated by ESCO, dashed = Talent Angels rule. (Alfonso's labelling question.) |
| 6 | `/successors marketing principles`, untick "Show Talent Angels rule" | What comes next. Only stated links remain. |
| 7 | `what comes before use object-oriented programming` | The recursive prerequisite view. O*NET, BLS, JobTech say "no order data". |
| 8 | New chat, **Try this: attach a sample list of needs**, **Check our assumptions** (~40 s) | Enmanuel's flow. Confirmed, indirect and **Not in the graph**; Unexpected connections; Gaps; Groupings. |
| 9 | Export, **Excel** | Workbook with Items, Links, Connectors, Routes, Orphans, Clusters, Guesses, Gaps. |
| 10 | Paperclip, `TA-workspace/docs/plans/samples/sample-curriculum.xlsx`, **Tag against taxonomies** (~1 min) | ESCO and O*NET tags with status. Accept one, mark one as a gap, Save, Export "Your file + tag columns". |
| 11 | Menu, **Taxonomies**, then **Settings** | Five taxonomies with licences, a way to propose one, and the model setting (no key is ever shown). |
| 12 | Toggle dark mode | Night chart. |

## Part 3: API and MCP (1 min)

```bash
curl -s localhost:8000/v1/health
curl -s -X POST localhost:8000/v1/chat -H 'content-type: application/json' -H 'X-TA-User: demo' -d '{"text":"what comes after marketing principles"}' | head -c 400
```

Say: "Same engine through chat, terminal, HTTP and MCP (tools for coding agents and Claude Desktop)."

## Honest limits to say out loud

- Many skills have no order data; ESCO and O*NET are not linked to each other; SFIA has no occupations.
- It does not design courses. It maps, links, orders and tags; the people decide.
- A learning path needs a current job: "I know SQL and want to move into data science" saves SQL and asks which job you mean.
- Every message that is not a command or a clearly structured request is read by the model first (about 2–3 s). Set `LLM_MODEL_INTENT` to a small fast model to make that quicker.
- One Spanish question in the 40-question set uses 5 model calls (limit 3); everything else passes (39/40).

## If something goes wrong

| Problem | Fix |
|---|---|
| Banner: graph not reachable | `docker restart ta-neo4j`, wait for healthy, Try again |
| Start script says a port is busy | Run the `kill` line it prints |
| A model call is slow or fails | Say "it asks or refuses rather than guessing"; use a command (`/map`, `/successors`), which needs no model |
| Chat shows "Retry" | Press it; nothing was saved from the failed turn |
