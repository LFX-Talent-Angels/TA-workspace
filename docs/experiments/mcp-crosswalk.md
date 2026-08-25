# Experiment: four taxonomies in one graph, reachable over MCP

Run this to get a local graph carrying ESCO, O*NET, BLS and SFIA together, with
the ESCO-to-O*NET crosswalk on top, and to ask it questions from any MCP client.

This is an **experiment branch**, not a release. It sits on
`experimental/mcp-crosswalk` in three repos and is deliberately not opened as a
pull request against `dev`. The `experimental/` prefix is not in `AGENTS.md`
(`feature/`, `fix/`, `docs/`); the exception is intentional, and the branch
naming rule has not changed for normal work.

| repo | what its branch carries |
|---|---|
| `TA-taxonomies` | the four suite loaders and the crosswalk |
| `TA-agents` | how to navigate the combined graph |
| `TA-workspace` | this runbook |

The MCP server itself is already on `dev` in `TA-agents`.

## What you get

```
41,189 nodes    427,134 edges

  ESCO   18,237      O*NET  20,839      BLS  1,820      SFIA  154
  crosswalk: 8,487 correspondences, 97.4% of ESCO occupations covered
```

## Before you start

**Docker with at least 4 GB.** One container holds all four suites. Do not run
one container per suite: five Neo4j instances on an 8 GB Docker will be killed
for memory, and there is no reason to, because each loader deletes only its own
label and they coexist.

**Python 3.11 or newer**, and about 250 MB of disk for the source data.

## Step 1: the container

```bash
docker run -d --name ta-neo4j-all -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/all-suites-dev \
  -e NEO4J_server_memory_heap_max__size=2G \
  -e NEO4J_server_memory_pagecache_size=1G \
  neo4j:5
```

It needs about 40 seconds before it accepts connections. Neo4j 5 has native
full-text and vector indexes, so no plugins are required.

## Step 2: the code

```bash
git clone https://github.com/LFX-Talent-Angels/TA-taxonomies.git
cd TA-taxonomies
git checkout experimental/mcp-crosswalk
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -q --ignore=tests/integration
```

Expect 351 passed and 103 skipped. The skips are the cases that need a live
Neo4j; they name their reason.

Every loader reads `NEO4J_URI` and `NEO4J_PASSWORD`, and each also accepts a
suite-specific override (`ESCO_NEO4J_URI`, `ONET_NEO4J_*`, `BLS_NEO4J_*`,
`SFIA_NEO4J_*`) so you can load one suite somewhere else without moving the
others.

```bash
export NEO4J_URI=bolt://localhost:7687
export NEO4J_PASSWORD=all-suites-dev
```

## Step 3: the data

Three of the four fetch themselves. **ESCO does not, and SFIA needs your own
licence.** Read this section before starting; it is where the time goes.

### ESCO — manual download, no registration

There is no fetch module. The download portal is a web form with no direct
file URL, so a browser step is unavoidable:

1. Open https://esco.ec.europa.eu/en/use-esco/download
2. Choose the **English** classification in **xlsx**
3. Unpack it so the `DATABASE` folder lands at `data/esco/raw/DATABASE`

### O*NET — a direct download, CC BY 4.0

13 MB, unauthenticated, no registration:

```bash
curl -O https://www.onetcenter.org/dl_files/database/db_30_3_text.zip
unzip db_30_3_text.zip -d data/onet/raw/
```

The licence requires attribution when you publish anything derived from it:

> This work includes information from the O*NET 30.3 Database by the U.S.
> Department of Labor, Employment and Training Administration (USDOL/ETA).
> Used under the CC BY 4.0 license. O*NET is a trademark of USDOL/ETA.

### BLS — reproducible, no registration

```bash
.venv/bin/python -m ta_taxonomies.suites.bls.fetch --out data/bls/raw
```

This is a module rather than a line of `curl` because `www.bls.gov` refuses
automated clients outright; `download.bls.gov` does not.

### SFIA — your own licence

SFIA's free licence covers personal and internal use, and there is no public
bulk download. You obtain your own copy under your own licence:

```bash
.venv/bin/python -m ta_taxonomies.suites.sfia.fetch --data-dir data/sfia/raw
```

The loader stores **structure only**: skill codes, level numbers, and the
relations between them. No level names and no descriptions, because that text
is not ours to redistribute. The guardrail runs at load time.

The other three suites work without SFIA. Skip it if you would rather not deal
with the licence today.

## Step 4: load, in this order

Order matters at the end: the crosswalk resolves against ESCO and O*NET, so
both must already be in the graph.

```bash
ESCO_DATA_DIR=data/esco/raw/DATABASE \
  .venv/bin/python -m ta_taxonomies.suites.esco.load --mode full
.venv/bin/python -m ta_taxonomies.suites.onet.load --mode full --data-dir data/onet/raw/db_30_3_text
.venv/bin/python -m ta_taxonomies.suites.bls.load  --mode full --data-dir data/bls/raw
.venv/bin/python -m ta_taxonomies.suites.sfia.load --mode full --data-dir data/sfia/raw
.venv/bin/python -m ta_taxonomies.crosswalks.load  --mode full --source esco_onet_2019
```

Each prints a JSON validation block with its counts. Every loader starts by
deleting its own label and nothing else, so re-running one is safe and does not
disturb the others.

`--mode fixture` runs any of them against the small committed sample instead.
Use it to check the plumbing before spending time on downloads.

Watch the `--data-dir` for O*NET: the archive unpacks a level deeper than the
directory you fetched into.

## Step 5: check what you loaded

```bash
docker exec ta-neo4j-all cypher-shell -u neo4j -p all-suites-dev \
  "MATCH (n) WHERE n.id IS NOT NULL
   RETURN split(n.id,':')[0] AS suite, count(*) AS nodes ORDER BY nodes DESC"
```

Do this rather than trusting a loader's own report. A suite that validates only
against itself cannot see that another one is missing, and a graph that was
reported as carrying all four turned out to carry two, with nothing failing.

## Step 6: talk to it

The MCP server is on `dev` in `TA-agents`:

```bash
git clone https://github.com/LFX-Talent-Angels/TA-agents.git
cd TA-agents && git checkout dev
python -m venv .venv && .venv/bin/pip install -e .
```

Register it with your client. For Claude Code, a `.mcp.json` beside where you
start the session:

```json
{
  "mcpServers": {
    "ta-taxonomy": {
      "command": "/absolute/path/to/TA-agents/.venv/bin/ta-mcp",
      "args": [],
      "env": {
        "NEO4J_URI": "bolt://localhost:7687",
        "NEO4J_USER": "neo4j",
        "NEO4J_PASSWORD": "all-suites-dev",
        "NEO4J_DATABASE": "neo4j"
      }
    }
  }
}
```

For Codex, the same server in `config.toml` under `[mcp_servers.ta-taxonomy]`.
Codex blocks MCP calls under its default approval policy and the model then
reports the block as an empty result, so run it with `--approve-for-me`.

Then read `docs/navigating-the-combined-graph.md` in `TA-agents`, or give it to
your client. The server teaches how to read each tool honestly; it does not
teach navigation, and a client without that file behaves noticeably worse.

## Known limits

**The MCP exposes ESCO only.** `TA-agents` has a suite adapter for ESCO and none
for the other three. They are in the graph and reachable by Cypher, not through
the tools. Writing the three adapters is mechanical, since all four already
implement the same contract.

**`enumerate_paths` is slow.** One occupation-to-occupation call considered
81,317 routes and took 27 seconds. Usable for experiments, not for a chat turn.

**Nothing knows how people actually move.** No transition data, no training
data, no time or effort anywhere in the four. Every route is a skill gap, not
an observed path.

## Things to try

- Ask for a job title that does not exist, such as "bioinformatics engineer",
  and watch whether the client admits it or quietly answers about something
  else.
- Compare two near occupations, then two distant ones. ESCO gives 41 shared
  skills for biomedical engineer to bioinformatics scientist and **zero** for
  specialist nurse to data analyst.
- Ask for the O*NET numbers behind a crossed occupation and check the client
  reports the spread rather than the mean. One ESCO occupation reaches a median
  of 2 O*NET occupations and up to 21.
- Ask `score_paths` for a ranking on ESCO and read the refusal.
