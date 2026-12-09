# ADR-0010: The TA-app frontend stack

- **Status:** Proposed
- **Date:** 2026-12-02
- **Deciders:** Alberto Ceballos (mentor); proposed by Aman Sarraf
- **Builds on:** ADR-0003 (assistant + skills), ADR-0004 (repo topology), ADR-0005 (stack)
- **Input:** `TA-memory/proposals/frontend-brief.md`
- **Mirrors:** `TA-memory/decisions/0010-frontend-stack.md` (on acceptance)

## Context

`TA-app` is a placeholder, and its `AGENTS.md` blocks any scaffolding until a
stack ADR is merged. The UI is built around **what Talent Angels does**: its
capabilities, as listed by `GET /v1/capabilities`. It borrows a few interaction
ideas from GitaViśva (a Ctrl K search, an explore graph, step-by-step chains),
but not its features. User accounts and a mobile app are out of v1.

### Features (v1, in build order)

| # | Feature | What the user does | API | Ready today? |
| - | --- | --- | --- | --- |
| 1 | **Chat** | Asks anything and gets an answer that cites taxonomy nodes, with model text labeled. Conversations can be continued and erased. | `POST /v1/query`, `/v1/sessions…` | Yes |
| 2 | **Search + node card** | Ctrl K to resolve a job or skill in each taxonomy, with confidence. The card shows the source, published facts (e.g. BLS wage and outlook) and direct links. | `locate`, `connect` | Yes |
| 3 | **Map** | Explores the neighbourhood of a skill or job as a graph and clicks to expand it. | `map` | Yes |
| 4 | **Path: job A → job B** | Sees the skill gap (essential / optional / software), the routes and a learning order as steps, with a "show on map" option. | `pathfind`, `roadmap`, `map` (route mode) | Yes |
| 5 | **What comes next** | Picks a skill and sees what it leads to, as a tree. | `successors` | Yes |
| 6 | **Market list (Discover)** | Pastes or uploads a list of market needs (roles, tasks, skills) and sees how they connect: links, shared connectors, clusters, gaps, and items that are not in any taxonomy. Picks a match for each unclear item and runs again, and can widen the breadth. | `discover` (`items`, `picks`, `breadth`) | Yes. Tested on the 7-item demo list: 3 links and 10 connectors, or 4 and 17 with picks, in 10–16 s. |
| 7 | **Tagging** | Runs a batch tag job over documents, follows its progress, and can cancel it. | `POST /v1/jobs` (`tag`), `GET /v1/jobs/{id}`, `cancel` | **Yes, except file transfer.** Starting a job, the progress bar (`step`), cancelling and the summary (`result`) work today, with `TA_JOBS_ENABLED=1`. Uploading the input file and downloading the tagged `.xlsx` and gaps `.csv` need two small endpoints (Decision 6). |
| 8 | **Settings** | Configures Talent Angels for this user: their own model (provider, model, key) and the taxonomies to search. Shows whether each taxonomy and the model are connected. | `GET /v1/health` (status) | **Status only.** The model and Neo4j are set in the server's environment today. Per-user model keys need a TA-agents change (Decision 6). |
| 9 | **Landing page** | An intro and entry points into features 1–6. | none | Polish, last |

The app talks only to the TA-agents FastAPI edge
(`TA-agents/src/talent_angels/api/app.py`), never to Neo4j or `ta_taxonomies`.
Prototypes come from Lovable, which outputs React + Vite + Tailwind + shadcn/ui,
and Claude Code does the API wiring. Choosing the same stack means a prototype
can be merged as it is, without a rewrite.

### What the API returns (the brief's open question)

We read the endpoints the screens use. Two of them return graph-shaped data the
view can draw directly. Path and roadmap return ordered steps, not a graph.

| Endpoint | Shape | Draw directly? |
| --- | --- | --- |
| `POST /v1/capabilities/map` | `nodes[]` (`id`, `label`, `kind`, `suite`, `level`, `cite`, `on_route`, `stop`) and `edges[]` (`from_id`, `to_id`, `relation`, `strength`). Bounded by `depth`, `breadth` and `max_nodes`. `start` accepts a node ID. | **Yes.** It is the explorer's data source. Expanding a node is `map` with `start = node.id, depth = 1`, merged into the view. |
| `POST /v1/capabilities/connect` | A chat turn (`QueryResponse`). `result.nodes[]` are `NodeRef`s and `result.edges[]` are `EdgeRef`s (`source_node_id`, `target_node_id`, `type`). | **Yes,** but it takes free text and may call the model. Use it from chat, not for clicking around the graph. |
| `POST /v1/capabilities/pathfind` | Per suite: `routes[]` of `node_ids` + `labels` + `score`, plus `gap` and `learning_order` steps. It has no `edges[]` and no node `kind`. | **No.** It is a sequence. The path view shows it as steps. Drawing it as a graph means joining consecutive IDs with an edge that has no type. |
| `POST /v1/capabilities/roadmap` | `steps[]` of items with `cite`, `reasons` and `levels`. | **No.** It is a list of steps, which is what the path view needs. |
| `POST /v1/capabilities/map` (`route_from` / `route_to`) | Same graph shape, with `on_route` and `stop` marking the route. | **Yes.** It is the path view's "show on graph" option. |

Two consequences for the frontend:

1. **Two edge shapes.** `map` uses `from_id`/`to_id`/`relation`, while the chat
   contract (`EdgeRef`) uses `source_node_id`/`target_node_id`/`type`. The app
   gets one small adapter that converts both into the graph library's element format.
2. **The engine routes have no OpenAPI response types.** `map`, `pathfind`,
   `roadmap` and `discover` are declared as `dict[str, Any]`, so running
   `openapi-typescript` on `/openapi.json` produces `Record<string, unknown>`
   for them. Their real JSON Schemas are published by `GET /v1/capabilities`
   (`output_schema` per capability). `query`, `locate` and `connect` do have
   full types (`QueryResponse`).

## Decision

**1. App stack: React + Vite + TypeScript + Tailwind CSS + shadcn/ui.**
It is a client-rendered single-page app with no server rendering, because all
the reasoning happens in FastAPI. The app keeps the screen state in the URL
(for example `?node=esco:…`), so links can be shared without user accounts.

**2. Graph library: Cytoscape.js.**
The explorer draws small typed neighbourhoods (tens of nodes) that grow when
the user clicks a node. Cytoscape.js supports that directly:
- styles chosen by node `kind` and edge `relation`/`strength`;
- fixed layouts, such as concentric by `level` or breadthfirst for routes, so
  nodes already on screen stay where they are during an expansion;
- `add()` merges new elements into the graph. Cytoscape rejects duplicate IDs,
  so the app skips IDs that are already on screen before calling it.

It is used through a thin React wrapper (a `ref`, or `react-cytoscapejs`). The
view shows a bounded neighbourhood only and never loads the whole taxonomy.

> **Amendment (2026-12-05): maps and market lists in 3D.** After review, the user found the
> Cytoscape map read like a textbook diagram and asked for a living graph. Maps and market lists
> use `3d-force-graph` (three.js), lazy-loaded so only these views pay its cost (~200–250 KB
> gzip). The original objection, that a force layout moves every node on expansion, is handled
> by pinning. Nodes already on screen get fixed coordinates (`fx/fy/fz`) before new nodes are
> merged, new nodes start at the expanded node, and they are pinned when the layout cools. Only
> the user's `Tidy` action lays everything out again. A radial force per ring keeps the layout
> meaningful: each ring is one step from the start. Paths and "What comes next" stay directed
> flows, drawn as plain SVG, so Cytoscape is removed. 3D has a full keyboard and screen-reader
> alternative (a node list linked to the scene), and it honours `prefers-reduced-motion`.
> react-force-graph (the React wrapper) is still not used. The vanilla package behind a ref keeps
> the scene outside React re-renders.

**3. API types come from two sources.**
- `openapi-typescript` on `/openapi.json` for `query`, `locate`, `connect`,
  `sessions` and `health`.
- `json-schema-to-typescript` on each `output_schema` from `GET /v1/capabilities`,
  for `map`, `pathfind` and `roadmap`.

Both are generated by a script that runs against a local API, and the output is
committed. A later TA-agents change can add `responses=` schemas to those
routes, after which a single source is enough (see Consequences).

**4. Tests: Playwright, one smoke test per screen.** The tests use recorded
API responses (fixtures captured from a real run), so CI needs neither Neo4j
nor an LLM key.

**5. Hosting: the frontend on Vercel, and FastAPI on a host that can reach
Neo4j** (Fly or Render). The API already reads allowed origins from
`TA_CORS_ORIGINS`. The demo host and its origin list are decided at deploy
time, not here.

**6. Settings and Tagging, the two features that need TA-agents work.**
- **Settings:** the plan is a shared team server (over Tailscale) where **each
  user brings their own model key**. So settings are split between two people:
  - **Operator (server environment, not in the UI):** Neo4j, the loaded
    taxonomies, CORS, and whether jobs are on.
  - **User (the Settings screen):** their model provider, model and key, kept in
    the browser and sent with each request in a header. TA-agents builds that
    request's model client from the header, uses the server default when the
    header is absent, and never logs or stores the key. That is one TA-agents PR.

  Until then the screen shows the status from `/v1/health`. Everything except
  chat wording and model tagging works with no model.
- **Tagging:** two TA-agents endpoints, both available only when `TA_JOBS_ENABLED=1`:
  - `POST /v1/tag/projects` uploads one `.xlsx` or `.csv` file into a new
    project under `TA_TAG_ROOT/<id>/inputs/` and returns the path to start the
    job with. It checks the file type and size and chooses the file name itself.
  - `GET /v1/jobs/{id}/outputs/{name}` serves files by name from that job's
    project `out/` folder only, which rules out path traversal. `result.outputs`
    lists absolute server paths and leaves out the gaps `.csv`, so it can't be
    used as the list of allowed files.

  The input file can be `.csv`, `.xlsx` or `.json`, because the demo curriculum
  is `.json`. Tested over HTTP: a 3-row `tag` job ran, reported its progress and
  finished with per-taxonomy counts.

  UI flow: drop a file → upload → start the job → progress → summary → download.
  Until these endpoints exist, the UI starts a job on a folder already on the
  server and shows its progress and summary.

**7. "Which one do you mean?" is a core component.** TA never guesses. Locate
returns `ambiguous` or `not_found` per taxonomy (e.g. "chef" is ambiguous in BLS
and JobTech, and absent from SFIA), Discover returns `unclear` items, and
Pathfind returns candidates for each side. One shared picker shows the
candidates and sends back the chosen node ID (`picks` for Discover, the ID as
the input elsewhere). Slow calls (Discover takes 10–16 s) show progress. Large
results (Discover returned 128–184 nodes) open on the links and connectors,
and the full graph is shown on request.

**8. Honesty rules carry into the UI.** `successors` edges are `stated` (the
taxonomy says so) or `policy` (TA's own labelled rule), and the UI shows that
difference. Nodes and edges from graph data show
their `cite`/source. Text written by the model is labeled as such. Licensed
source text is fetched through the API and never bundled or cached in the app
(pointer, not payload).

## Alternatives considered

- **react-force-graph** — React-first and lively, with a canvas/WebGL renderer.
  The force layout moves every node on each expansion, which makes small typed
  neighbourhoods hard to read. Its 3D/VR support is more than we need.
- **React Flow (xyflow)** — every node is a React component, so shadcn cards
  can go inside nodes, which suits step views. It has no automatic layout
  (it needs dagre or elkjs), and growing an exploratory graph takes more manual
  work. The path view is a list of steps anyway.
- **Next.js instead of Vite** — server rendering and routing are not needed,
  because the backend is FastAPI, and it would differ from Lovable's output.
- **Hand-written API types** — they drift silently. The manifest already
  publishes schemas, and the engine tests check the real outputs against them.

## Consequences

- Lovable prototypes and the production app share one stack, so they can be
  merged instead of rewritten.
- Cytoscape.js is not React-native. Its wrapper must keep the graph instance
  outside React re-renders. It is the only place in the app that is not
  "just React".
- The edge adapter (`map` edges and `EdgeRef` → Cytoscape elements) is the one
  piece of shared logic. It gets a unit test.
- **Follow-up (TA-agents, small):** declare the response schemas of the engine
  routes in OpenAPI (`responses=` with the existing output models, without
  `response_model`, so the bytes stay the same). The app can then use
  `openapi-typescript` alone.
- **Follow-up (TA-agents):** a per-request user model key, plus tag upload and
  results download (Decision 6).
- **Follow-up (open):** the demo API host and its CORS origins.
- **Smallest first step after acceptance:** scaffold `TA-app` with the stack
  above and build the **Chat** screen against `POST /v1/query`, with one
  Playwright smoke test. One PR against `dev`.
