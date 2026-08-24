---
name: ta-setup
description: Bring a Talent Angels checkout to a state where you can ask the assistant a real question — Neo4j in Docker, a taxonomy graph loaded, the venv wired, and a first query answered. Use when the user says "set up", "install", "get this running", "why does everything return not_found", or is starting on the project.
---

# /ta-setup

Get from a fresh clone to a working assistant, and **prove it works** by asking
it something. Do not report success until a query has returned a real node.

## What "working" means here

Three pieces have to line up, and each fails in a way that looks like a
different problem:

| piece | fails as |
|---|---|
| Neo4j running and reachable | `ServiceUnavailable`, or a hang with no output |
| a taxonomy graph loaded | every question returns `not_found` |
| `ta_taxonomies` installed in the venv | `ModuleNotFoundError` at import |

The second is the cruel one: nothing is broken, the answers are simply empty.
A new contributor reads that as a broken assistant.

## Before you touch anything

Read `CLAUDE.md` (or `AGENTS.md`) at the workspace root, then the target
repo's own. Check which repos exist next to you — `TA-agents` is the runtime,
`TA-taxonomies` is the suite library, and the second is a **separate git
repo**, not a folder.

## 1. Neo4j

```bash
docker run -d --name ta-neo4j \
  -p 7687:7687 -p 7474:7474 \
  -e NEO4J_AUTH=neo4j/<a password of 8+ characters> \
  -e NEO4J_server_memory_heap_max__size=512m \
  -v ta-neo4j-data:/data \
  neo4j:5-community
```

Plain image, no plugins: the schema only creates uniqueness constraints and
indexes, and the queries are ordinary Cypher. The volume is what lets you load
once and reuse.

Wait for it to accept Bolt before continuing — the container reports as up
several seconds before the database answers.

## 2. Environment

Copy `.env.example` to `.env` in **both** repos and set `NEO4J_PASSWORD` to
what you just chose.

Two traps worth knowing:

- **`NEO4J_URI` depends on who is connecting.** From your laptop it is
  `bolt://localhost:7687`; from another container in the same compose it is
  the service name.
- The connection code reads **`NEO4J_USER`**. If you write `NEO4J_USERNAME`
  it is ignored silently — and it happens to work anyway, because the default
  is already `neo4j`.

## 3. The Python environment

From `TA-agents`:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install -e ../TA-taxonomies     # the sibling repo
```

That second line is the one people miss. Without it the runtime imports fine —
by design, the concrete suite is loaded lazily — and then every live query
fails.

## 4. A graph to query

The committed fixture is an **ICT subset**: 6 occupations, 51 skills, all
computing. It is enough to run the tests and nothing else. `nurse`,
`carpenter` and `teacher` return `not_found` on it, correctly.

```bash
.venv/bin/python -m ta_taxonomies.suites.esco.load --mode fixture
```

> ⚠️ **That command with no arguments deletes the ESCO labels first.** The
> default mode is `fixture` and the default is to wipe. Never run it against a
> database whose contents you want, and always pass `--mode` explicitly.

For anything resembling real evaluation, load the full classification —
`TA-agents/docs/esco-full-load.md` has the procedure. It is a plain download,
about 45 MB on disk, and it changes 6 occupations into roughly 3,000.

## 5. Prove it

```bash
.venv/bin/python -m talent_angels.cli locate "software developer"
```

A working setup returns a node id and a confidence. **Confidence is not a
probability** — it says how the text matched: `0.95` means you typed the
official name, `0.70` means it only appeared as a substring and the answer may
not be what you meant.

If `--help` lists a `ta-agent` entry point, run it for the interactive
session.

## When something is wrong

- `ModuleNotFoundError: ta_taxonomies` — step 3, second line.
- Everything returns `not_found` — the graph is empty, or you loaded the
  fixture and are asking about a non-computing occupation.
- The terminal hangs with no output — a provider call with no timeout. Check
  whether a model provider is configured at all; the assistant answers Locate
  and Connect without one.
- `ServiceUnavailable` — Neo4j is not up yet, or the password does not match
  `.env`.

## Finish by reporting

Say which graph is loaded and how big it is, which model provider is
configured (if any), and paste the answer to the query you ran. A setup that
was never queried is not a setup that works.
