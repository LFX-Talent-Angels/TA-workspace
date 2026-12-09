# ADR-0011: "What comes before X" uses learn-order-v1, mirrored

- **Status:** Proposed
- **Date:** 2026-12-05
- **Deciders:** mentee team; mentors to accept
- **Mirrors:** amends TA-agents `docs/decisions/0013-learning-order-policy.md` (learn-order-v1)

## Context

The web app shows "What comes next" (successors) as a directed flow. Users also ask the reverse:
"what do I need before X?" No taxonomy stores a full prerequisite graph, so an answer must keep
what a taxonomy *states* apart from what Talent Angels *infers*, exactly as successors does.

## Decision

Add **Predecessors(X)** to the learning-order capability, under the same versioned policy
`learn-order-v1`, with no model call:

- **ESCO, stated:** the skills X needs (essential `RELATED_TO` links out of X).
- **ESCO, policy:** X's broader skill, and related skills with an *earlier* reuse level than X.
- **SFIA, stated:** the previous level of the same skill. A skill with no level has no parents.
- **Any other taxonomy:** `no_order_data`. Talent Angels never invents an order.
- Same caps as successors (depth 1–4, breadth 1–10, `max_nodes`), stated parents first, then
  reuse level, label and node ID; no node repeated, hubs not expanded, deterministic output.
- Every surface that has successors gets predecessors: CLI, `/predecessors`, MCP tool, HTTP
  capability, and the plain phrases "what comes before X" and "what do I need before X".
- The UI draws stated links solid and policy links dashed, labelled "Talent Angels rule".

## Alternatives considered

- **Reverse the successors tree in the UI** — no backend work, but every other surface (CLI, MCP,
  chat) would lack it, and the UI would have to re-derive the policy.
- **Ask the model for prerequisites** — fluent, but not grounded in taxonomy data; rejected by
  ADR-0003's honesty rule (graph facts only, model text labelled).

## Consequences

- One more registry capability, so MCP/CLI tool lists, their tests and evals change.
- Predecessors are only as good as the order signals in ESCO and SFIA; the other three
  taxonomies answer `no_order_data`, and the UI says so plainly.
