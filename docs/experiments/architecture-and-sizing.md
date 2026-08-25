# Architecture and storage, measured

Everything below was measured on graphs loaded locally on 2026-08-24, not
estimated, unless a row says otherwise. Numbers that are extrapolated say so.

---

## What we are storing, and why it is four different things

These get conflated, and they have different sizes, different growth rates,
and different rules about what may be written to them.

| layer | what it holds | who may write | grows with |
|---|---|---|---|
| **1. Source taxonomies** | what ESCO, O\*NET, BLS, SFIA published | a loader, from a pinned snapshot | new releases only |
| **2. Crosswalks** | correspondences between suites, with provenance | a loader, from a published table | new sources |
| **3. Operational memory** | what was asked, what was answered, at what cost | every turn | **usage** |
| **4. Derived claims** | what the project itself asserts | a reviewer, never a loader | curation effort |

Layer 1 and 2 are read-mostly and bounded. Layer 3 is the only one that grows
without limit. Layer 4 does not exist yet and should not be populated by a
model — the type exists so the temptation has somewhere to be refused.

---

## Layer 1 and 2: the graphs, measured

Neo4j 5 community. Measured on running containers, not estimated.

| graph | nodes | edges | **data on disk** | transaction logs |
|---|---|---|---|---|
| ESCO (full, English) | 18,237 | 159,375 | **63 MB** | 515 MB |
| O\*NET + BLS + SFIA together | 22,813 | 259,239 | **99 MB** | 515 MB |
| **All four + crosswalk** | **41,189** | **427,134** | **141 MB** | 771 MB |

**The transaction logs dominate, and they are not data.** Neo4j retains them
by a configurable policy; left at defaults, a 4 GB disk fills during a load
and nothing warns first. Size the disk for the load, not for the graph.

**Everything, in one graph, is 141 MB.** An earlier estimate of 250 MB was
made by adding up separate containers, which double-counts: the crosswalk
container held its own copies of ESCO and O*NET nodes. Loading all four into
one graph is smaller as well as simpler.

Per-node cost differs by suite. ESCO runs about 3.5 KB per node with its
multilingual labels and descriptions; O*NET more, because every edge carries
importance, level, sample size, standard error and confidence bounds.

### What that means for a server

The whole taxonomy layer fits comfortably in **1 GB of disk and 2 GB of RAM**.
Provision **4–8 GB of disk** so loads have room, and cap log retention.

Disk was never the constraint. It is worth saying plainly because the question
"can we afford to load the real data" was open for weeks, and the answer is
that the full classification weighs less than this repository's virtualenv.

---

## Layer 3: operational memory

One real run-log record, measured: **1,240 bytes**.

```
gen_ai   542 B    tokens, model, cost
result   141 B    node ids, confidence, warnings
tools    122 B
graph     46 B
```

| queries | today's record |
|---|---|
| 100,000 | 124 MB |
| 1,000,000 | **1.2 GB** |

Today's record stores question, capability, node ids, warnings, cost and
telemetry. It does **not** store the route, the context, the versions or any
feedback. Adding those — which is what a navigable memory requires — is
roughly **3–5× larger**: call it **4–6 GB per million queries**.

### Reproducibility is the part that gets forgotten

A stored answer is only useful later if it can be recomputed. That needs the
suite snapshot version, the policy version, the software version, and a hash
of the parameters. None of that is recorded today, and every record written
without it can never be reconstructed. **This costs bytes now and is
unrecoverable later.**

---

## Embeddings

Nodes embeddable today, counted: **39,076** across ESCO and O\*NET.

| model | dims | graph index |
|---|---|---|
| e5-small (multilingual) | 384 | **57 MB** |
| e5-large / bge-m3 | 1024 | **153 MB** |

Plus roughly **150 MB per million queries** if each query is embedded too, at
384 dims.

Neo4j 5 has a native vector index, so no fourth system is required. Measured
on a smaller graph it added ~101 MB over a 45 MB database — the index costs
more than the vectors, and it is the honest number to plan with.

**Why embeddings at all, given the full-text index is now fast.** Not for
semantics. For language: the graph is loaded in English, so `enfermera`
returns zero and no lexical index fixes that. Measured on 15 labelled
situations, destination recall in the top ten was **1/15 lexical, 14/15
vector-by-slot**. That is a translation problem wearing a retrieval costume.

---

## The architecture this implies

```
                    ┌──────────────────────────────┐
   question  ───▶   │  intent, split into slots    │   one LLM call
                    │  origin · goal · constraints │   ~$0.0015 (Haiku)
                    └──────────────┬───────────────┘
                                   │  each slot resolved separately
                    ┌──────────────▼───────────────┐
                    │  Locate: exact → alias →     │   0 tokens
                    │  casefold → contains →       │   ~5 ms indexed
                    │  vector (last, ≤0.60)        │
                    └──────────────┬───────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │  graph traversal, Cypher     │   0 tokens
                    │  shared / missing / weighted │   ~16 ms
                    └──────────────┬───────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │  answer, verified against    │   0 tokens if templated
                    │  the nodes it names          │
                    └──────────────────────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │  run log: question, route,   │   ~1.2–6 KB
                    │  versions, cost, outcome     │
                    └──────────────────────────────┘
```

Three properties worth keeping:

**The graph work costs nothing.** Cypher and the indexes are free and
deterministic. Everything expensive is a model call, and there is at most one
per turn on this shape.

**Vectors sit inside Locate, not around it.** Splitting the intent into slots
and resolving each separately beat embedding the whole question: 13/13 versus
7/13 on origin recall. A single vector blurs an origin, a goal and a
constraint into one point.

**Nothing is asserted that was not retrieved.** Whatever writes the final
sentence must be checked against the nodes it names, or the guarantee lives in
the model's disposition rather than in the code.

---

## Where memory fits, and where it does not

A dedicated memory service self-hosts as three containers: its API, a Postgres
with pgvector, and **its own Neo4j**. Given the project already runs Neo4j
with a native vector index, that is a second graph doing what the first can do.

The distinction that matters: **the taxonomy is not what needs remembering.**
Layer 1 is published fact that changes on a release cadence. What is worth
remembering is layer 3 — what people asked, what they were shown, whether it
helped. That is a different store with different retention rules and a
different privacy answer.

And a measured caution: memory services embed whole conversations, which is
the format that performed *worse* here than typed slots. Storing the
normalised intent — origin, goal, constraints — is both smaller and more
retrievable than storing the transcript.

---

## Total, at one million queries

| | |
|---|---|
| Four taxonomies + crosswalks | ~250 MB |
| Graph embeddings, 384 dims | ~57 MB |
| Vector index overhead | ~100 MB |
| Enriched run log, 1M queries | 4–6 GB |
| Query embeddings, 1M | ~150 MB |
| **Total** | **~5–7 GB** |

An 8 GB VPS holds all of it, transaction logs included, for roughly €8–15 a
month.

## And the number that actually decides the budget

| 100,000 queries | cost |
|---|---|
| Graph traversal | **$0** |
| Storage of the results | cents |
| **Model calls** | **$294 – $1,176** |

Storage is not the constraint and never was. **The design question is not
where to keep the answers — it is how many model calls each answer takes.**
One call per turn is affordable at any scale we are planning for. Four is not.
