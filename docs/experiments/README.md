# Experiments

Work that is not part of the product yet. Each document says what was measured
and when, so a reader can tell a number from an expectation.

| document | what it answers |
|---|---|
| [`mcp-crosswalk.md`](mcp-crosswalk.md) | **Start here.** How to bring up the four-taxonomy graph and talk to it over MCP. |
| [`four-taxonomies-walkthrough.md`](four-taxonomies-walkthrough.md) | What we built and why each taxonomy forced a different loader. |
| [`architecture-and-sizing.md`](architecture-and-sizing.md) | What this costs to run, and where operational memory fits. |

The navigation rules a client needs live next to the server that serves them,
in `TA-agents`: `docs/navigating-the-combined-graph.md`.

These live on `experimental/mcp-crosswalk` and are deliberately not opened
against `dev`. The `experimental/` prefix is an exception to the branch naming
in `AGENTS.md`; the rule has not changed for normal work.
