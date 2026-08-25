# Four taxonomies, one graph: how we built it and how navigation works

A walkthrough for the team. Everything here is measured on a local graph, not
estimated.

To build the graph yourself, follow [`mcp-crosswalk.md`](mcp-crosswalk.md).
For what a client needs to know to navigate it, see
`docs/navigating-the-combined-graph.md` in `TA-agents`.

---

## 1. What we set out to do

A user says where they are and where they want to go. The system answers with
a route: what transfers, what is missing, and how far the gap is. To answer
that from data rather than from model memory, we need occupations and skills as
nodes we can traverse, and we need more than one source, because no single
taxonomy covers occupation detail, generic skill levels, labour market
outcomes, and seniority at the same time.

We mounted four suites and joined them. Current state:

```
41,189 nodes    427,134 edges

  ESCO   18,237      O*NET  20,839      BLS  1,820      SFIA  154
```

---

## 2. The four suites, and what each one forced us to do differently

The interesting part is not that all four loaded. It is that each one broke a
different assumption, and the loader had to answer for it.

### ESCO (European Commission) — the skill detail

Occupations, skills, and the essential/optional relation between them. This is
the densest layer: 233,331 `HAS_SKILL` edges.

**What was different:** nothing structural. ESCO is the well-behaved case, and
it became the reference shape the other three were measured against. It
downloads without registration, and a full ingest takes about 22 seconds.

**What we learned anyway:** ESCO skills are written per occupation. "Administer
medication" belongs to nursing and to nothing else. That fact drives everything
in section 5.

### O*NET (US Department of Labor) — the ratings

Occupations, tasks, and a small set of generic skill and knowledge elements
that every occupation is rated against.

**What was different:** O*NET does not assert that an occupation has a skill.
It publishes a **rating** with a scale, a sample size, and a confidence
interval. So the loader carries the numbers, and `score_paths` uses the lower
bound of the confidence interval (`onet-importance-lower-ci`) rather than the
point estimate. This is the only suite where we can rank a route on published
evidence instead of on a rule we invented.

### BLS (US Bureau of Labor Statistics) — the outcomes

Employment, ten-year projections, wages, and the SOC occupation spine.

**What was different, three things:**

- **It has holes in its own hierarchy.** 276 of the 450 broad SOC groups implied
  by BLS's own detailed codes have no published row. The spine still needs them
  as roll-up targets, so the loader creates them from the code, marks them
  `title_source='derived'`, and counts them in validation, so a node with no
  label does not look like a load bug.
- **It ships codes without a lookup.** The projections files use an
  `aspect_type` code with no meanings file. Rather than hardcode our reading of
  it, the loader re-derives the meanings on every run from arithmetic the source
  itself has to satisfy. If the code list changes under us, the load stops
  instead of silently relabelling 796,810 numbers.
- **It asserts an absence.** BLS has no skills layer, and ADR-0006 adopts it as
  the occupation spine only. The loader checks that no `HAS_SKILL` edge leaves a
  BLS node. An invariant nobody enforces is just a comment.

### SFIA — the seniority levels

147 IT skills across 7 levels of responsibility.

**What was different: licensing.** SFIA's descriptive text is not ours to
redistribute. So the loader stores structure only: skill codes, level numbers,
and the relations between them. No level names, no descriptions. The guardrail
is checked at load time, and we verified every stored key is structural.

This is the same rule as ADR-0006's "evidence is a pointer, not a payload",
and SFIA is where it actually bites.

---

## 3. How we connected them

Two different mechanisms, and the difference matters.

### The published crosswalk: ESCO to O*NET

ESCO and O*NET were built independently. There is no shared identity, so we did
not invent one. We loaded the correspondence table published jointly by the
European Commission and the US Department of Labor.

**8,487 correspondences. 97.4% of ESCO occupations cross.**

Two things we were careful about:

- **Who says it, versus how it was made.** The table's technical report
  describes a fine-tuned BERT proposing candidates and human reviewers
  validating them. It is authoritative because of who stands behind it, not
  because it follows mechanically from anything. Those are separate claims, so
  the model keeps them on separate fields: `Provenance` says who, `MappingMethod`
  says how.
- **Absence is recorded, not dropped.** 80 ESCO occupations the table never
  mentions and 59 O*NET occupations nothing reaches are stored as explicit
  `NoLink` nodes. Recording only one side would make the crosswalk look like
  full coverage of O*NET when it is not.

**The join is not one-to-one, and this is the single most important operational
fact.** Over the 2,959 ESCO occupations that cross:

| | O*NET occupations reached |
|---|---|
| median | 2 |
| mean | 2.56 |
| 90th percentile | 5 |
| maximum | 21 |

Only 40.9% are one-to-one. The median question becomes two questions here. A
transition question has two anchors and each fans out independently, so it
compounds.

### The shared code spine: BLS to O*NET

BLS and O*NET both use SOC codes, so no published table is needed. The join is
the code itself. This is cheaper and safer than the ESCO crosswalk, and it is
why BLS was adopted as the spine rather than as another parallel taxonomy.

SFIA joins to nothing yet. It is a standalone levels layer.

---

## 4. How navigation works

Four capabilities, one contract, the same four functions in every suite:

```
search_nodes      Locate    text          -> nodes, with a confidence
get_neighbors     Connect   node          -> what is directly attached
enumerate_paths   Pathfind  node, node    -> routes between them
score_paths       Evaluate  routes        -> ranked under a stated policy
```

**Locate is honest about how it matched.** Confidence is a declared category,
not a probability: `0.95` the official name, `0.90` an official synonym, `0.85`
case-insensitive, `0.70` a substring. A `0.70` means "I found something, you may
not have meant it".

This is worth showing the team, because it is where the design earns its
keep and where it still fails. `teacher` resolves to `politics lecturer` at
`0.90`, because "teacher" genuinely is a listed alternative label for it in
ESCO. The confidence is honest and the answer is still wrong. **Confident and
wrong is harder to catch than unsure.**

**Refusal is a feature.** ESCO's `score_paths` returns
`score_paths_not_implemented`. ESCO edges are binary, essential or optional,
with no weight, so there is nothing to rank on. Returning an invented ranking
would be worse than returning nothing, so it returns nothing and says why.

---

## 5. Putting it together: the answer we want to give

Take a real case we tested. A biomedical engineer who wants to become a
bioinformatics scientist.

### Step one, locate both ends and say what you found

The title the user asks for often does not exist. There is no "bioinformatics
engineer" node in any suite. What exists is `bioinformatics scientist`, reached
by substring at `0.70` and by the synonym "bioinformatician" at `0.90`. The
answer has to say that, because the user's own words are the thing being
approximated.

### Step two, compare the two skill sets, and keep the direction

Naive shared-skill counting throws away the most useful information. Split by
the essential/optional relation on both sides instead:

| from biomedical engineer | to bioinformatics scientist | count | what it means to the user |
|---|---|---|---|
| optional | essential | **22** | this is the work: upgrade it |
| essential | essential | **12** | transfers as is |
| essential | optional | **3** | you are ahead here |

The 22 are almost entirely the academic research block: publish research, apply
for funding, disseminate results, FAIR data management. That is the real
structural difference between the two roles, and it is not the code.

The 3 are `genetics`, `mathematics`, and `scientific research methodology`.
Those are assets going this direction, and no shared-skill count would ever
surface them.

**So the primitive is not overlap. It is overlap with a direction of change.**

### Step three, when ESCO has nothing, cross to O*NET

The approach above works because these two occupations are close. Measured
overlap:

```
biomedical engineer -> bioinformatics scientist    41 shared    37% overlap
data analyst        -> data scientist              51 shared    45% overlap
specialist nurse    -> data analyst                 0 shared     0% overlap
```

**A nurse and a data analyst share exactly zero ESCO skills.** This is not a
data quality problem. ESCO skills are occupation-specific, so distant
occupations correctly share none. But it is precisely the transition a person
would most want help with, and the shared-skill approach has nothing to say.

Cross to O*NET through the crosswalk and the same question answers, because
O*NET's elements are generic and every occupation is rated on all of them:

```
specialist nurse -> data analyst, via O*NET

  Programming                  1.44 -> 3.20   (+1.77)
  Computers and Electronics    2.89 -> 4.30   (+1.41)
  Design                       1.56 -> 2.76   (+1.19)
  Engineering and Technology   1.89 -> 3.01   (+1.12)
  Mathematical Reasoning       2.75 -> 3.50   (+0.75)
```

Zero becomes a measurable gradient on five axes.

**This is the clearest argument for why we have a crosswalk at all.** Not to
have more data. To make the hard questions answerable: ESCO gives named,
concrete skills for near transitions, O*NET gives a measurable distance when
ESCO gives nothing.

### Step four, add what the other two suites know

BLS answers "is this worth doing" (employment, ten-year projection, wages).
SFIA answers "at what level" for IT roles. Both attach to the route rather than
defining it.

---

## 6. What is honestly missing

Worth being direct about this with the team, because it is where the work is.

**There is no effort or time data in any of the four.** The graph can say "22
skills to upgrade" or "raise Programming by 1.77". It cannot say what that
costs in months or in what order. No better taxonomy fixes this. It needs a
layer we would have to build.

**Nothing in the graph knows how people actually move.** No occupation
transition data, no "X% of biomedical engineers move into bioinformatics". Every
route we produce is a skill gap, not an observed path, and it must be labelled
as such.

**The gap has inverted.** For most of this project the data was missing. Now
the data is there and the wiring is not: TA-agents calls `enumerate_paths` and
`score_paths` in zero files, and the `pathfind` and `evaluate` skills are five
and six line skeletons.

**The MCP serves one suite per call.** All four are reachable through the
tools, but crossing between them is not: the crosswalk edge and the SOC code
join still need a direct query.

**Silence is the dangerous failure.** When we asked the graph a transition
question, it returned skills with no warning that it has no path data. The
answer looked complete. Warnings are how the architecture says no, and this is
a case where no warning fires.

---

## 7. The one rule that kept paying off

Three separate times, an agent reported counts that were not in the graph it
claimed to measure. Each time, its own test had reloaded a fixture underneath
itself. Asking "is that number in the graph right now" surfaced a real bug on
all three occasions: a destructive test with no restore, foreign-node
corruption, and an ambiguous join key.

We found the same thing again today. The graph was reported as carrying all
four suites. It carried two. BLS and SFIA had been left out of a resumed load,
and nothing failed, because nothing checks.

**Post-load validation has to run against a graph that contains another suite.**
A suite that only ever validates alone cannot catch this.
