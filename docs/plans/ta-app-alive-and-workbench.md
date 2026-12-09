# TA-app: a living graph, exports, and the tag workbench

Status: approved 2026-12-05 (the user asked to close every gap; the mockup is treated as approved,
no comments on the look). Built and tested; see "Status" at the end. Planned 2026-12-05.
Supersedes phases 3 and 4 of `ta-app-workspace-redesign.md` (phases 1 and 2 are done, TA-app
`c12a1be`). Branches: TA-app `feature/platform-ui`, TA-agents `feature/web-chat` (local only).

## What the user asked for

1. The graph must look interesting and alive, not like a textbook diagram. Maps and market lists
   become **3D**. Paths and "What comes next" stay **directed flows**, drawn much better.
2. Anything long the user reviews and touches up can be **exported** in useful formats. A tagged
   Excel upload gives back an Excel file.
3. The user can **edit the tag table in the app** (accept, reject, change tags) before downloading.
4. The whole UI must look deliberate. It must **not look like AI slop**.

## 1. Design direction

### Idea: a navigator's chart, read at night or by day

The app keeps its chart identity (paper, ink, deep water) and drops the generic SaaS layer on
top of it. The graph is drawn as an **armillary**: the start node sits at the centre, and each
ring shows one more step away from it. The rings explain the layout, so the motion means
something. Ink marks attention. Colour shows only node kind.

### Tokens

| Token | Light | Dark ("night chart") | Use |
|---|---|---|---|
| `--paper` | `#EDF2F1` | `#121D27` | page background |
| `--sheet` | `#F7FAF9` | `#18252F` | panels, table |
| `--ink` | `#17283A` | `#DCE6EA` | text, selection rings, route strokes |
| `--ink-2` | `#55687A` | `#93A6B3` | secondary text |
| `--rule` | `#C9D6D6` | `#2A3A46` | hairlines |
| `--water` | `#1D6A73` | `#5FB3B5` | the one primary action, links |
| `--k-occupation` | `#1D6A73` | `#5FB3B5` | node kind |
| `--k-skill` | `#B07A1E` | `#E0B05A` | node kind |
| `--k-group` | `#6A7684` | `#8E9BA8` | node kind (hollow ring) |
| `--k-task` | `#86497A` | `#C98BBE` | node kind |
| `--k-software` | `#3A6EA5` | `#7FA8D6` | node kind |
| `--v-accepted` | `#2F7D4F` | `#6CC08F` | tag verdicts |
| `--v-review` | `#A8641A` | `#E2A05A` | tag verdicts |
| `--v-gap` | `#A3423A` | `#E0857C` | tag verdicts |

These hex values are reference values. Put them into `src/index.css` as the existing oklch tokens.
Check each text/background pair for WCAG AA contrast (4.5:1 for text, 3:1 for node marks).

**Type.** Two families, with clearly different jobs:
- **Instrument Sans** (installed) for the interface: buttons, labels, table cells, numbers.
- **Source Serif 4** (`@fontsource-variable/source-serif-4`, new; about 60 KB for Latin) for
  *reading*: answer text, node titles in the details panel, and source text in the workbench.
  Serif reading text is what makes GitaViśva feel calm. Line height 1.55, measure ≤ 68ch.
- Drop Bricolage Grotesque. A tool does not need a display face.
- Scale (px): 12 / 13 / 15 / 17 / 21 / 28. Numbers use `font-variant-numeric: tabular-nums`.
  Labels are sentence case. No all-caps eyebrows.

**Layout.** The rail, conversation and canvas stay as they are (phase 1). The canvas puts the
graph **first and edge to edge**. Controls float on the graph as small text buttons. The details
panel slides over the right edge only when something is selected.
- At 720–999 px the conversation is a sheet that slides in from the left (`Chat` button).
- At ≥ 1000 px the three columns show. At ≥ 1280 px the rail shows labels.

**Motion.** One orchestrated moment and a few responses to the user, no more:
- *Assemble* (the only motion the user does not trigger): when a map opens, nodes travel out from
  the start node to their rings (900 ms, ease-out, staggered by ring). Then the graph turns slowly,
  one turn about every 100 s.
- Turning pauses while the pointer is over the graph or the user is dragging. It resumes 6 s later.
- Clicking a node turns that node to face the viewer and moves in (700 ms). Nodes outside its
  neighbourhood fade to 10 %.
- The details panel slides in (transform, 200 ms). Table edits briefly show the change (a
  150 ms background fade on the changed cell).
- With `prefers-reduced-motion: reduce`: no assemble, no turning, the camera jumps, and
  nothing fades.

### What looks generic today, and what replaces it

Checked against the current screenshots (`redesign-p2-*.png`):

| # | Generic today | Replace with |
|---|---|---|
| 1 | Every pill is solid teal (canvas tab, "ESCO: Found", active segment), so everything shouts equally | Teal only on the one primary action of a view. Tabs are text with an ink underline. Status is plain text. |
| 2 | Chat reply = bordered card > pills "map → no model call", "From the graph" > another bordered card | The reply is plain serif text on the paper. A margin mark in the left gutter shows where it came from: a small node glyph + "From ESCO" for graph facts, a pen glyph + "Written by the model" for model text. The artifact is one line with a 48 px live thumbnail. |
| 3 | "Files on the server: map.json, map.html", "Usage" disclosures | Remove them. The export menu replaces them. Usage moves into a `?` popover on the turn. |
| 4 | Depth / Breadth / Re-run / Advanced form above the graph | A `Scope` text button on the graph opens a popover with these controls. |
| 5 | Five "O*NET: Not searched" chips | One line: "Searched ESCO. Not searched: O*NET, SFIA, BLS, JobTech. Change". |
| 6 | Same-size dots, 8 px labels, a dashed arrow on every edge, a textbook concentric layout | 3D armillary. Node size = how connected it is. Labels show only for the start node, ring 1, the hovered node and the focused neighbourhood. Labels have a paper-coloured halo, as on maps. Edges are thin lines: essential solid, optional faint. Direction is written out in the details panel ("needed by"), not drawn as arrowheads. |
| 7 | "Step 1" cards with bullet lists | Flow columns: from → step 1 → step 2 → step 3 → to, with curved connectors. Stated edges are solid, Talent Angels rule (policy) edges are dashed, with a key. |
| 8 | An empty dashed box "Select a node to see its details." | No box. A one-line hint in the graph toolbar until the first click. |
| 9 | Dark mode = the same teal blocks, inverted | A night chart: deep blue paper, pale ink, lighter kind colours. No glow, no gradients. |
| 10 | Composer chips as bordered boxes | Text buttons in `--ink-2`, with a `/` hint in the placeholder. |
| 11 | A solid teal rail like an admin template | The rail is on the paper, with a hairline rule. The active conversation has an ink bar. |

Banned in this round: gradients, glows and neon, drop shadows other than one popover shadow,
glassmorphism, emoji in the UI, `→` added to button text, "AI" sparkles, and identical rounded cards.

## 2. 3D graph (maps and market lists)

### Library: `3d-force-graph` (vanilla), lazy-loaded

- `3d-force-graph` (three.js + d3-force-3d) by the same author as react-force-graph. Use the
  **vanilla** package through a `ref`, the same way `graph-view.tsx` wraps Cytoscape today, so
  React re-renders never touch the scene. Checked in context7 docs: per-node `fx/fy/fz` pinning,
  `warmupTicks`, `cooldownTicks`, `cameraPosition(pos, lookAt, ms)`, `pauseAnimation()`.
  `nodeThreeObject`, `controlType: 'orbit'` with `controls().autoRotate`, `rendererConfig`,
  `extraRenderers` and `d3Force(name, force)` are also documented. The implementer checks the exact
  signatures in context7 again before coding.
- Labels: three.js `CSS2DRenderer` passed as `extraRenderers`. The labels are DOM text, so they
  are crisp, use our font and follow the theme. Show at most about 14 labels at once.
- Layout: let d3-force-3d run, plus a `forceRadial` per ring (`radius = 70 × level`; the start
  node is pinned at the origin). Market list: the user's items sit on the outer ring and the
  connectors are inside it (like GitaViśva's chapter ring).
- **Bundle:** three.js and 3d-force-graph together add roughly 200–250 KB gzip (measure it with
  `vite build`). Load them **only** in `graph-3d.tsx` through `React.lazy`. Chat, flows and the
  workbench never load them. Removing Cytoscape (about 110 KB gzip) after phase 3 pays some of
  this back.
- No WebGL (checked once with `canvas.getContext('webgl2')`): show the node list view with the
  message "3D view needs WebGL; showing the list".

### Pinning on Expand (why ADR-0010's objection no longer holds)

1. Before merging, set `fx/fy/fz = x/y/z` on every node already on screen.
2. Add the new nodes at the expanded node's position plus about 8 units of jitter, so they appear
   to come out of it.
3. Reheat with `cooldownTicks(80)`. Only the new nodes move.
4. In `onEngineStop`, pin the new nodes too. Dragging a node pins it where it is dropped.
5. A `Tidy` button removes all pins and lays the graph out again. The user starts that, never the app.

This logic lives in a pure function in `lib/graph-layout.ts`
(`mergeExpansion(prev, next, anchorId) → nodes`) with a unit test: existing coordinates are
unchanged, and new nodes are placed within 10 units of the anchor.

### Interaction (the same as GitaViśva where it fits)

- Drag turns the graph, the wheel zooms, right-drag pans. Clicking a node focuses it: the camera
  flies there, only its neighbourhood stays visible ("C#: 12 of 50 links"), a `Focus` /
  `Whole map` toggle appears, and the details panel opens.
- The legend shows kinds with counts. Clicking a kind hides or shows it (`aria-pressed`).
  It also says: "Size shows how connected a node is. Each ring is one step from the start."
- Details panel: the kind and the taxonomy as plain words ("Skill in ESCO"), the label in serif,
  connections grouped by relation and strength, a source link (`cite`), and the actions
  Expand from here, Path from here, Ask about this, and Copy link.
- **Keyboard and screen readers.** The 3D canvas is `aria-hidden`. Next to it, a `Nodes`
  toggle opens a list (a `listbox`, grouped by ring). Arrow keys move the selection, Enter focuses
  the node in 3D, and Esc returns to the whole map. With focus on the graph, `[` and `]` step
  through nodes. A live region announces "C#, skill, 12 links". This replaces the
  `<details>` list view.
- Honesty: graph facts show their source. Policy edges (`successors` `policy`, route stops)
  are dashed in flows and named "Talent Angels rule" in the details panel. Model text
  never appears inside the graph.

### Flows (path and What comes next): SVG, no library

`components/flow-view.tsx` + `lib/flow-layout.ts`: columns by `step`/`depth`, rows sorted by
label, cubic connectors, from/to endpoints as ink nodes. Stated = solid, policy = dashed, with a
key under the flow. "+2 more" opens the column inline. The flow is plain SVG, so it exports as SVG
directly. After this phase, delete `graph-view.tsx` and the `cytoscape` dependencies.

### ADR-0010 amendment (text to add under Decision 2, status stays Proposed)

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

## 3. Exports

One `Export` menu on every canvas tab and on long chat answers. Graph artifacts are exported **in
the browser** from data the app already has, so they need no endpoint. Tagging files come from
the server.

| Artifact | Formats | Notes |
|---|---|---|
| Chat answer | Copy as Markdown | Citations become links. Model text keeps its "Written by the model" line. |
| Map | PNG (current view, 2×), CSV (one row per link: from, from id, relation, strength, to, to id, source), JSON (the API response) | The PNG gets a caption strip: title, taxonomies, date, "Sample data" when mocked. WebGL needs `rendererConfig: { preserveDrawingBuffer: true }`, or a capture right after a render. |
| Market list | PNG, CSV (links + connectors, one sheet-like CSV with a `section` column), JSON | |
| Path | SVG, PNG, Markdown checklist (steps with `[ ]`), CSV (step, skill, id, stated/policy), JSON | |
| What comes next | SVG, PNG, Markdown, CSV, JSON | |
| Node card | Copy link, JSON | |
| Tagging | **Your file, unchanged**; **your file + tag columns**; **review workbook**; **gaps CSV**; **table as CSV** (current filter) | See section 4. |

`lib/export.ts`: `toCsv(rows)` prefixes `'` to any cell that starts with `= + - @ \t \r` (CSV
injection), uses CRLF and a UTF-8 BOM so Excel opens accents correctly. `download(blob, name)` uses
an object URL, and file names are slugged from the title. No PDF in this round: browser print
covers it. No GraphML: nobody asked for it.

## 4. Tag workbench

### Flow

Composer 📎 → upload → project created → start the `tag` job (existing `POST /v1/jobs`) → a
canvas tab "Tagging: curriculum.xlsx". The table fills in while the job runs. The user filters,
accepts, rejects or changes tags, presses **Save decisions**, and downloads.

### Editing scope

In scope (all of these already exist as review actions in `tagging/review.py`, so the app adds no
new tagging semantics):

| In the app | `ReviewAction` | Needs a model? |
|---|---|---|
| Accept (a row's proposed tags, or a proposed gap) | `approve` | no |
| Use alternative 2–4 | `use_alt` | no |
| Mark as gap | `mark_gap` | no |
| Use my tag (search box: locate in that taxonomy, pick a node) | `use_my_tag` (id in `hint`) | no (graph search) |
| Search again, with an optional hint | `retry` (and `reject` = retry without a hint) | **yes**: runs in the rebuild job, only if the server allows model jobs (`TA_JOBS_ALLOW_MODEL=1`); otherwise the button is disabled and says why |

- Filters: taxonomy, verdict (Needs review / Accepted / Partial / Gap / Changed by you), and text
  search. Bulk action: "Accept all shown" on the current filter, with a confirm that shows the count.
- Keyboard: `j`/`k` move between rows, `a` accept, `2`–`4` alternative, `g` gap, `/` search,
  `u` undo the last staged edit.
- Edits are **staged in the browser** first: the changed cell is marked, a "3 unsaved decisions"
  bar shows, and Undo works. **Save decisions** sends them all at once. After a save, change a row by
  making a new decision. The ledger keeps every decision, and the latest one wins.
- Out of scope: editing source text, adding, deleting or reordering rows, editing the user's
  original columns, several people editing the same project, comments, and decisions in bulk
  across taxonomies in one click.

### Server storage: reuse the ledger, add no new store

A decision is a `ReviewDecision` (`unit_key`, `suite`, `action`, `alt_index`, `hint`, `base_fp`).
`source_sha` is `"app"`. The endpoint calls the existing `review.apply_decisions(...)`, which
writes `ledger.jsonl` + `reviews.jsonl`, rejects stale edits through `base_fp`, and refuses
conflicting decisions. The table therefore updates at once, from the same records the CLI uses.
Then it starts a **rebuild** `tag` job on the same project. The runner reuses cached records,
runs pending retries, and writes `out/` again. Downloads show "Updating…" until that job ends.

*Spike first (half a day):* time a rebuild of 100 rows that are all cached. If it takes more than
10 s, extract `write_outputs(project, ledger)` from `runner.py` and call it directly for saves
that need no retry.

### Endpoints (TA-agents; all require `TA_JOBS_ENABLED=1`, as today)

| Endpoint | Does |
|---|---|
| `POST /v1/tag/projects?filename=curriculum.xlsx` | The body is the raw file bytes (`application/octet-stream`), so **python-multipart is not needed**. Creates `TA_TAG_ROOT/<owner or "shared">/<project id>/inputs/input.<ext>` and `project.json` (`owner`, original filename, size, sha256, created). Returns `{id, filename, kind, sheets, columns, rows, losses}` and the `path` for `POST /v1/jobs`. |
| `GET /v1/tag/projects/{id}/rows?offset&limit&suite&verdict&q` | Table rows: document row (row id, source text, parent) + per taxonomy the latest `TagRecord` (`verdict`, `tags`, `alternatives`, `covers`, `fingerprint` as `base_fp`, `changed_by_you` from `reviews.jsonl`). Works while the job runs. |
| `POST /v1/tag/projects/{id}/decisions` | `{decisions: [...]}` with at most 500 items → `apply_decisions` → `{applied, warnings, rows}`. Then it starts the rebuild job. 409 if a job is already running on the project. |
| `GET /v1/tag/projects/{id}/files` | The available downloads: `original`, `tagged`, `review`, `gaps`, each with size, time, `stale` (older than the newest decision), and `notes` (for example "Charts are not copied into the tagged file"). |
| `GET /v1/tag/projects/{id}/files/{kind}` | `kind` ∈ {`original`, `tagged`, `review`, `gaps`} only. The server maps it to a fixed path. A client never sends a path. |

The old plan's `GET /v1/jobs/{id}/outputs/{name}` and `/preview` are replaced by these, because
project-scoped routes survive a job ending or the server restarting. Verified 2026-12-05: none of
the old three endpoints exist yet (`api/app.py` has only `jobs`, `jobs/{id}`, `jobs/{id}/cancel`).

### Security

- **Owner isolation:** `project.json.owner == current_user()`, or else **404** (the same rule as
  `engine/jobs.py:286`). Projects are stored under the owner's folder.
- **Path traversal:** the project id matches `^[a-z0-9]{12}$` (generated server-side). File kinds
  come from an allowlist. Stored names are fixed (`input.xlsx`). The user's filename is used only
  as a display name and is sanitised in `Content-Disposition` (RFC 6266 `filename*`). All paths go
  through the existing `_inside_root` check, which also covers symlinks.
- **Size and type:** at most 10 MB, read in chunks and stopped early. Extension ∈ {.xlsx, .csv,
  .json}, checked against the content:
  - xlsx is a zip with `[Content_Types].xml` and `xl/workbook.xml`. It is refused if it contains
    `xl/vbaProject.bin` (macros), has more than 2,000 entries, or unpacks to more than 100 MB (zip
    bombs).
  - csv must decode as UTF-8 (or UTF-8 with BOM, or cp1252 with a warning) and be at most 50,000 rows.
  - json must parse.
- **Formula injection:** every string we write goes through the existing `_write_cell`
  (`writers/xlsx.py:157`), which stores text starting with `=` as a string. CSV writers prefix `'`
  to the same set of characters. The user's own cells are copied as they are, never re-typed.
- **Responses:** `X-Content-Type-Options: nosniff`, `Content-Disposition: attachment`, and the
  correct MIME type. Job and project ids are never derived from user text.

### "Your file + tag columns": what we can and cannot keep

- **xlsx:** `openpyxl.load_workbook(path)` (without `data_only` and without `read_only`), on the
  sheet the reader used. Per taxonomy we add **Tag**, **Tag id**, **Status** columns to the right of
  the last used column. Their headers get a light fill and a cell note ("Added by Talent Angels on
  <date>"). Status is one of Accepted, **Accepted by you**, **Changed by you**, Needs review,
  Partial, Gap, **Gap (you)**. Edits made in the app are always visible this way. All other cells,
  sheets, styles, widths, merged cells, data validation, conditional formatting and formulas stay.
  **openpyxl drops:** charts, images, shapes and text boxes, form controls, slicers,
  sparklines, threaded comments, and pivot-table caches (sometimes the whole pivot). It also
  **drops formulas' cached values**: Excel recalculates them on open, but quick-look previews may
  show blanks. Before writing, we list the zip parts (`xl/charts/`, `xl/drawings/`,
  `xl/media/`, `xl/pivotTables/`, `xl/threadedComments/`, `xl/slicers/`) and report every loss in
  `losses` at upload time and in the download menu. The **original is always offered unchanged**.
- **Row mapping:** `readers/table.py` skips blank rows, so a row's index is not its sheet row.
  Add `source_row: int | None` to `SourceRow`. Fill it in `_read_xlsx_rows` / `_read_csv_rows`
  (keep the sheet row number of every non-empty row) and write tags to that row. Add a test with
  blank rows in between.
- **csv:** the original rows plus the same appended columns. The delimiter and encoding stay the same
  (the existing sniffer). Quoting may change where the original quoted cells that did not need it.
  The download menu says so.
- **json:** there is no "your file + tags" (its structure is free-form). JSON uploads get the
  original, the review workbook and the gaps CSV. The table CSV gives tags by row id.

## 5. Phases (in order; each is one signed-off local commit per repo, never pushed)

**Phase 0: approve the design.** The user approves or rejects `ta-app-design-direction.html`.
Nothing below starts before that.

**Phase 1: the look (TA-app).**
Files: `src/index.css` (tokens, Source Serif 4, drop Bricolage), `app-shell.tsx`,
`workspace.tsx`, `pages/chat.tsx`, `artifacts/summary-card.tsx`, `tab-list.tsx`,
`artifact-panel.tsx`, `thread-list.tsx`, `profile-menu.tsx`, plus the `ui/` variants that the
generic list touches. Rows 1–5 and 8–11 of the table above.
Tests: vitest is green. Update the Playwright e2e selectors. Add one e2e test: a graph turn shows
"From ESCO" and no "no model call" text.
Done when: screenshots of chat + map canvas, light and dark, match the mockup's chrome. No
`.badge` remains in chat turns.

**Phase 2: the 3D graph (TA-app).**
Files: new `components/graph-3d.tsx` (lazy), `components/node-list.tsx`,
`components/graph-legend.tsx` (replaces `kind-legend.tsx`), `lib/graph-layout.ts` (+ test),
`artifacts/map-panel.tsx`, `artifacts/discover-panel.tsx`, `node-panel.tsx` (details panel),
`package.json` (`3d-force-graph`, `three`).
Tests: unit tests for `mergeExpansion`, ring assignment and degree sizing. e2e: open the map →
`Nodes` list → choose "C#" → the details panel shows "C#" and "12 of 50 links" → `Whole map`.
An e2e run with reduced motion checks that `autoRotate` is false (the component exposes
`data-rotating`). A build check checks that the main chunk does not contain `three`.
Done when: the assemble motion, turning, focus, legend toggles, Expand pinning (check by
hand: nothing already on screen moves) and the keyboard list all work. The no-WebGL fallback
shows the list.

**Phase 3: flows (TA-app).**
Files: new `components/flow-view.tsx`, `lib/flow-layout.ts` (+ test), `artifacts/path-panel.tsx`,
`artifacts/successors-panel.tsx`. Delete `graph-view.tsx`, `cytoscape` and `@types/cytoscape`.
Tests: layout unit tests (columns, no overlapping rows). e2e: a path shows 3 step columns with
dashed policy connectors and the key.
Done when: `grep -r cytoscape src` is empty and the bundle report is in the commit message.

**Phase 4: exports for graph artifacts (TA-app).**
Files: new `lib/export.ts` (+ test), `components/export-menu.tsx`, and the menu wired into each
panel and into long chat answers.
Tests: CSV escaping (formula prefixes, quotes, newlines, BOM), Markdown for a path, and file names.
e2e: Export → CSV on the map produces a download named `map-use-object-oriented-programming.csv`.
Done when: each row of the export matrix except Tagging works.

**Phase 5: tag projects API (TA-agents).**
Files: new `api/tag_projects.py` (routes), `tagging/projects.py` (storage, owner, checks,
losses), `tagging/writers/tagged_original.py`, `readers/table.py` (`source_row`), `models.py`,
`runner.py` (write the tagged original next to the workbook), tests under `tests/api/` and
`tests/tagging/`. Start with the half-day rebuild spike.
Tests: upload → rows → decisions → files on a 5-row xlsx with a blank row and a chart (the chart
is reported in `losses`). Traversal (`../`, an encoded `%2e%2e`, an absolute path, a symlink out),
a kind outside the allowlist, 10 MB + 1 byte, a renamed `.xlsm`, a zip bomb, a non-UTF-8 csv,
another owner's project → 404, a cell `=HYPERLINK(...)` in our columns stays text, and a stale
`base_fp` → warning, not applied.
Done when: `uv run pytest --ignore=tests/integration`, `ruff check`, `ruff format --check` and
`mypy src` are green.

**Phase 6: the workbench UI (TA-app).**
Files: new `components/artifacts/tag-workbench.tsx`, `components/tag-row.tsx`,
`components/attach-button.tsx`, `api/client.ts` (5 calls), `api/types.ts`, `api/mock.ts` and a
`fixtures/tag-rows.json` (sample), `pages/tagging.tsx` deleted, its parts moved.
Tests: vitest for the staging reducer (stage, undo, save clears it, a stale warning keeps the row
marked). e2e (mocked): attach an xlsx → the table fills → accept, alternative, gap → the unsaved
bar shows 3 → Save → the download menu lists 4 files, with "Charts are not copied" shown.
Done when: the flow works against mocks and the keyboard shortcuts work.

**Phase 7: review and live test.** The old plan's phase 4 definition of done applies, plus: a live
upload of a real curriculum `.xlsx` (scratch `TA_TAG_ROOT`), three decisions saved in the app, the
tagged original opened in Excel or Numbers with the edits visible as "Changed by you", and
screenshots of every canvas view in light and dark at 1440 and 760 px.

## 6. Risks

- **3D can hurt readability.** Mitigations: the labelling rules, the rings, focus mode and the
  list. If the user still finds a map hard to read, `Flat` (`numDimensions(2)`) is one setting
  away. Do not build it unless asked.
- **WebGL in CI.** Headless Chromium uses SwiftShader, so it is slow but works. Keep the e2e
  checks on the list and the panel, not on pixels.
- **Rebuild latency** after each save (see the spike). Also, one running job per process means a
  save during another user's tag job waits; the save returns 409 with a clear message.
- **openpyxl losses** in the tagged copy. Mitigated by detecting and reporting them and by always
  offering the original. See the open question.
- **Mobile is still out of scope.** The minimum supported width is 720 px.

## 7. Open question for the user

1. If an uploaded workbook has **charts, images or pivot tables**, the "your file + tag columns"
   copy loses them (the original download stays intact, and the app says so before you download).
   Is that acceptable for now? The alternative is writing the tag columns straight into the
   workbook's XML so nothing is lost. That is about two to three extra days and needs more
   testing across Excel, Numbers and LibreOffice.

Assumptions taken without asking: added columns go to the right with "Accepted by you" or
"Changed by you" status words (the user did not object to marking edits); JSON uploads get no
"your file + tags" copy; "Search again" in the app uses the model only when the operator allows
model jobs.

## 8. Added 2026-12-05 (after approval)

Decisions settled: 3D for maps and market lists; paths, "What comes next" and "What comes before"
as directed flows. Tagging downloads: the upload unchanged, a copy of the original with tag columns,
the review workbook and the gaps CSV. Live editing of the tag table, saved server-side. Charts,
images and pivots lost in the tagged copy: accepted, warned about (no XML-level writer).

**A. "What comes before" (predecessors), TA-agents + TA-app.** The mirror of successors
(`skills/roadmap/successors.py`, policy learn-order-v1, TA-agents ADR-0013):
- ESCO: *stated* parents are the skills ESCO says this skill needs (essential `RELATED_TO` edges
  pointing out of it); *policy* parents are its broader skill (BROADER_THAN read upward) and related
  skills of an *earlier* reuse level. SFIA: the previous level of the skill, stated. Other
  taxonomies: `no_order_data`. Same caps (depth 1–4, breadth 1–10, max_nodes), hubs not expanded,
  no node repeated, no model call. Never invent an order.
- Surfaces: engine registry capability `predecessors` (CLI `predecessors`, slash `/predecessors`,
  MCP tool, `POST /v1/capabilities/predecessors`), plain phrases "what comes before X" and
  "what do I need before X", a chip and a flow view (stated solid, policy dashed) in the app.
- Policy written down as an amendment to TA-agents ADR-0013 and a short note in
  `TA-workspace/docs/decisions/0011-what-comes-before.md`.

**B. Depth and breadth on every graph tab.** A `Scope` popover (depth 1–4, breadth 1–10, re-run)
on map, what comes next, what comes before and market list. Re-run sends the same command with
the new values and replaces the tab's data.

**C. Market list depth/breadth from chat.** Bug: "connect these: SQL, Python, statistics, depth 3,
breadth 6" made "depth 3" and "breadth 6" list items (`session/route.py`). Fix at the root: strip
walk options from the item list before splitting; tests.

**D. Leftovers.** `api/chat.py` `REFUSED_FILES` points to the attach button instead of a deleted
"Market list screen". `e2e/live.spec.ts` is rewritten for the canvas.

**E.** The ADR-0010 amendment text in section 2 is applied to `docs/decisions/0010-frontend-stack.md`.

### Work order

| Track | Phase | Content |
|---|---|---|
| TA-agents | A1 | predecessors (A), route fix (C), REFUSED_FILES (D) |
| TA-agents | A2 | plan phase 5: tag projects API |
| TA-app | B1 | plan phase 1: the look |
| TA-app | B2 | plan phase 2: the 3D graph + Scope popover on map and market list |
| TA-app | B3 | plan phase 3: flows (path, next, before) + Scope on next/before |
| TA-app | B4 | plan phase 4: exports |
| TA-app | B5 | plan phase 6: workbench, live e2e rewrite |
| all | B6 | plan phase 7: review and live test, run-and-test guide |

## Status

| Phase | Repo | Commit | State |
|---|---|---|---|
| A1 | TA-agents | `18b5d71` | done: 1972 passed, ruff/format/mypy clean; predecessors checked on the live graph |
| A2 | TA-agents | `eba0fbb` | done: 1997 passed, ruff/format/mypy clean; rebuild spike 0.17 s for 100 cached rows (no `write_outputs` extraction); live smoke with the sample workbook |
| B1 | TA-app | `0bca54f` | done: build ok, lint 0 errors, vitest 61, Playwright 42 passed / 14 skipped (live) |
| B2 | TA-app | `8a8b27d` | done: vitest 70, Playwright 45 passed / 14 skipped (live); 3D chunk 242.7 kB gzip, main 316.8 kB; three.js kept out of main/chat (build check) |
| B3 | TA-app | `a38192a` | done: vitest 85, Playwright 47 passed / 14 skipped (live); Cytoscape removed; main 170.9 kB, chat 41.5 kB, lazy 3D 234.0 kB gzip |
| B4 | TA-app | `6a55632` | done: vitest 96, Playwright 52 passed / 13 skipped (live); PNG/SVG/CSV/Markdown/JSON per artifact, Copy as Markdown on answers |
| B5 | TA-app | `82337bd` | done: attach, tag workbench, downloads, live e2e rewrite; vitest 107, Playwright 55 passed |
| B6 | TA-app | `093638f` | done: polish (settings, memory, node actions, thread titles, internal notes hidden), live profiles test; build ok, lint 0 errors / 13 warnings, vitest 109, Playwright 55 passed / 6 skipped; live 4/4 + profiles 1/1 |
| B6 | TA-agents | `5a24083`, `4049ad2` | done: "path from X to Y" opens the Path tab; no server paths in web replies; 1999 passed, ruff/format/mypy clean |
| B6 | TA-workspace | this commit | run-and-test guide, sample workbook, ADR-0010 amendment, ADR-0011 |

Not tested: "Search again" and model-backed tagging (the test server did not allow model jobs); opening the
tagged copy in Excel or Numbers (checked with openpyxl only); Safari, Firefox, a screen reader, a real GPU;
the profiles test ran before the last polish commit. The 15 model-turn budget for live tests was
exceeded (about 25 across all runs; each full live run uses 3).

## Final pass (2026-12-05, later)

Real model, model jobs allowed: live suite 4/4, profiles 1/1, "Search again", Stop and the Settings
model test checked. Fixed: node ids and a folder command in web replies, the map subtitle, crowded
side panels (TA-app `59254bf`; TA-agents `7a93652`, `f9a5ebe`). Offline: pytest 2001, vitest 109,
Playwright 55 passed / 6 skipped.
