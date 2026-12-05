# Handoff: finish the Talent Angels UI (2026-12-05)

The build run stopped on a Claude usage limit during the last step (B6, review and live test).
Any coding agent can finish from here.

## Done and committed (local only)

- TA-agents `feature/web-chat`: `18b5d71` (what comes before, market list depth/breadth fix),
  `eba0fbb` (tag upload, rows, decisions, downloads), `5a24083` (path data in web replies, no server paths).
- TA-app `feature/platform-ui`: `0bca54f`, `8a8b27d`, `a38192a`, `6a55632`, `82337bd`
  (look, 3D graphs, flows, exports, tagging screen).

## Left to do

1. TA-app has uncommitted work (`git status`: 7 modified files, `e2e/live-profiles.spec.ts` new).
   Read the diff, finish it, run the checks, commit.
2. Two polish items, apparently not done: the Settings page still looks like stacked rounded cards;
   the conversation list shows raw `/map` text.
3. Run every check in both repos, then both live suites, on the final code
   (commands: "Automated checks" in `ta-app-run-and-test.md`). The API is not running now.
4. Walk the checklist in `ta-app-run-and-test.md` against the real backend, mainly the steps
   so far covered only by sample data. Correct the guide where it is wrong: it is a draft.
5. Update the status table in `ta-app-alive-and-workbench.md` (B5 `82337bd`, B6), then commit
   `docs/` in TA-workspace on branch `docs/adr-0010-frontend-stack`.

## Rules

- `git commit -s`, local only, never push. Never commit `.env*` or print key values.
- Use a scratch `TA_AGENTS_HOME` and `TA_TAG_ROOT`. Never touch `~/Documents/DEMO-TA`.
- Don't edit `TA-taxonomies`. Leave TA-agents' untracked `node_modules/` and `package*.json` alone.
- Design bans: gradients, glows, glass, emoji, sparkles; one popover shadow only.

## Paste this into the new agent

> Read CLAUDE.md, then docs/plans/ta-app-handoff.md, and finish the "Left to do" list in order.
> Report what you ran and what failed.
