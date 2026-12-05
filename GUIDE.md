# Talent Angels web app: run it and work with it (on your own Mac)

## Start

1. Open Docker (Docker Desktop or whatever runs your containers).
2. In a terminal:

   ```bash
   ~/Developer/github.com/AmanSarraf/TA-workspace/scripts/start-web.sh
   ```

3. Wait for `Local: http://localhost:5173/`, then open <http://localhost:5173>.

One terminal runs everything: the graph database, the engine and the app.

## Stop

Press **Ctrl+C** in that terminal. Don't use **Ctrl+Z**: it only pauses, and the app stays stuck.
The graph database keeps running; `docker stop ta-neo4j` stops it too.

## First run

You are asked **who is using Talent Angels**. Choose **Add profile**, type a name, **Add**.
Each profile has its own chats, memory and uploads. There is no password.

## The screen

| Where | What |
|---|---|
| Top left | Hide or show the sidebar |
| Top right | Light or dark, and show or hide the right pane |
| Sidebar | New chat, search (⌘K), your past chats |
| Under the message box | Map, Path, What comes next, What comes before, Market list, Tag a file |
| Menu (bottom left) | Your memory, Taxonomies, Settings, Switch profile |

## Things to try

| Type or do | You get |
|---|---|
| `what does a data analyst need to know?` | An answer with the skills |
| `/map use object-oriented programming` | A 3D map; **Scope** changes depth and breadth |
| `what comes before use object-oriented programming` | The earlier steps |
| `path from web developer to software developer` | Gap, routes and learning order |
| `connect these: SQL, Python, statistics` | How a list connects (three items or more) |
| Paperclip, then an `.xlsx`, `.csv`, `.json` or `.txt` file | Tagging, an editable table, downloads |

A sample file to upload: `docs/plans/samples/sample-curriculum.xlsx`.

## Delete a chat or your memory

| To delete | Do this |
|---|---|
| The open chat | Click the trash icon next to it in the sidebar, then **Delete?** |
| Another chat | Point at it, click the trash icon, then **Delete?** |
| Any chat, on a narrow window | **Menu → Your memory → Your conversations → Delete** |
| One remembered fact | **Menu → Your memory → Forget** |
| Everything for your profile | **Menu → Your memory → Erase everything**, then type your profile id (shown in the box) |

Deleting can't be undone. Files you downloaded stay where you saved them.

The terminal tool (`talent-angels`) keeps its own memory, separate from web profiles. Clear that one
with `/reset-all` inside the terminal tool.

## If something goes wrong

| You see | Do this |
|---|---|
| `Port … is already in use` | Run the `kill` line it prints, then start again |
| `Could not start Neo4j. Is Docker running?` | Open Docker, wait a moment, start again |
| `The engine stopped` | Read the lines above it; a missing setting in `TA-agents/.env` is the usual cause |
| A **Sample data** label at the top | Click it and switch **Use sample data** off |
| "Cannot reach the API" | The engine isn't running: stop with Ctrl+C and start again |
| A dot that isn't green next to "taxonomies" | The graph is still starting; wait a minute and reload |

## Good to know

- Tagging uses your model and costs model calls. The 8-row sample takes about a minute.
- The first market list after starting can take about a minute.
- By default your data is under `TA-agents/.ta-agents/`. Never commit that folder or any `.env` file.

## Working on the code

| Folder | What | Branch with this work |
|---|---|---|
| `TA-app` | The web app (React) | `feature/platform-ui` |
| `TA-agents` | The engine (Python) | `feature/web-chat` |
| this folder | Docs and the start script | `docs/adr-0010-frontend-stack` |

The app reloads by itself when you edit it. Restart the script after editing the engine.

Check your changes:

```bash
# in TA-app
npm run build && npm run lint && npx vitest run && npx playwright test

# in TA-agents
uv run pytest --ignore=tests/integration -q && uv run ruff check && uv run ruff format --check && uv run mypy src
```

Commit with `git commit -s` inside the folder you changed. Nothing has been pushed yet.

The longer checklist is in `docs/plans/ta-app-run-and-test.md`.
