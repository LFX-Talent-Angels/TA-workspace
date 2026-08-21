# Contributing to Talent Angels

Welcome! Talent Angels is an open-source mentorship project under
**LF Decentralized Trust**. This guide applies to **all repos** in the
`LFX-Talent-Angels` org. By contributing you agree to the
[Code of Conduct](./CODE_OF_CONDUCT.md).

## TL;DR

```bash
git switch -c feature/my-change           # 1. branch
# ... make changes (with your AI coding agent if you like) ...
git add -A
git commit -s -m "feat: add my change"    # 2. commit WITH -s (DCO sign-off)
git push -u origin feature/my-change      # 3. push the branch
gh pr create --base dev --fill            # 4. open a PR against dev
```

Note the base: pull requests go to **`dev`**, never to `main`. See
[section 3](#3-branch--commit).

## 1. Set up

1. Read the meta-repo [`README.md`](./README.md) and run
   `bin/setup-workspace.sh`.
2. Read [`AGENTS.md`](./AGENTS.md) — the project policy that AI agents and humans
   both follow. (`CLAUDE.md` imports it, so there is only one copy.)
3. Set up your AI coding agent: see [`docs/onboarding/`](./docs/onboarding/).

## 2. Pick up work

- Browse open issues in the relevant repo. Comment to claim one before starting.
- For new ideas, open an issue first so a mentor can scope it with you.
- Keep each PR to **one logical change**. Small PRs get reviewed faster.

## 3. Branch & commit

The code repos (`TA-agents`, `TA-taxonomies`, `TA-site`, `TA-app`) use two
long-lived branches:

| Branch | What it is        | To merge into it                            |
| ------ | ----------------- | ------------------------------------------- |
| `dev`  | Integration trunk | 1 approval from any contributor + green CI  |
| `main` | What we publish   | 1 approval **from a code owner** + green CI |

- Branch from `dev`: `feature/<desc>`, `fix/<desc>`, or `docs/<desc>`.
- **Open your PR against `dev`.** `main` only receives promotions from `dev`.
  A PR opened against `main` by mistake gets retargeted, not rejected.
- **Never push to `dev` or `main`.** Both reject direct pushes and force pushes.
- Conventional commit subjects are encouraged: `feat:`, `fix:`, `docs:`,
  `test:`, `refactor:`, `chore:`.

### Where your branch lives

The rules are the same either way. Only the location differs.

- **Without write access** — this is the normal path, and you are welcome:
  fork the repo, push your branch to your fork, and open the PR against `dev`.
- **With write access** (the mentee team): push your branch to the org repo
  directly, no fork needed.

### Stacked PRs

When one change depends on another, use GitHub's native stacked pull requests
instead of writing "do not merge before X" in the description:

```bash
gh extension install github/gh-stack
gh stack init --trunk dev
gh stack view      # check the order
gh stack submit    # push and create the linked PRs
```

Every branch of a stack must live in the same repository, so this needs write
access. Cross-fork stacks are not supported by GitHub. Submit two or three
layers and wait for review before building further.

### Developer Certificate of Origin (DCO) — required

Every commit must be **signed off**. This certifies you wrote the code or have
the right to submit it under the repo's license (see https://developercertificate.org).

```bash
git commit -s -m "your message"
```

This appends a line like:

```
Signed-off-by: Your Name <your.email@example.com>
```

Set your identity once so `-s` works:

```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

Forgot to sign off? Fix the last commit with `git commit --amend -s --no-edit`,
or a range with `git rebase --signoff dev`.

## 4. Working with coding agents

This project is **agent-driven** — coding agents (Claude Code, Codex, Cursor,
Antigravity, …) do the bulk of implementation and you direct them. Using one is
the expected workflow, not a shortcut.

- Your agent should read `AGENTS.md` before acting. It carries the project
  rules, so any compliant agent behaves consistently. `CLAUDE.md` imports it.
- **You are accountable** for what you submit. Review and test agent output;
  sign off the commit yourself.
- Don't paste secrets or personal data (e.g. anything from `Mentees/`) into a
  prompt or a commit.
- Capture non-obvious decisions and learnings in `TA-memory`.

## 5. Open a PR

- Set the base branch to **`dev`** (`gh pr create --base dev`).
- Fill in the PR template. Link the issue it closes.
- CI must be green and every commit DCO-signed. Both are enforced: a red build
  cannot be merged.
- Address review comments by pushing new commits (don't force-push during
  review unless asked).

## 6. Review & merge

- **Into `dev`:** one approval from any contributor, plus green CI. Review each
  other's work; you do not need a mentor for this.
- **Into `main`:** one approval from a code owner, listed in
  `.github/CODEOWNERS`, plus green CI. This is the promotion gate, and it is
  where a mentor reviews (see [`GOVERNANCE.md`](./GOVERNANCE.md)).
- Merge via **squash** to keep history clean; the squashed commit keeps a DCO
  sign-off.

## Questions

Open a discussion or issue, or raise it in office hours / the project channel.
Thank you for contributing! 🚀
