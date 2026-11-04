# ADR-0009: The BLS and JobTech suites — what we load, and how they meet the others

- **Status:** Proposed
- **Date:** 2026-11-04
- **Deciders:** Alberto Ceballos (mentor); proposed by Aman Sarraf
- **Builds on:** ADR-0006 (data sources), ADR-0008 (Pathfind contract)
- **Mirrors:** `TA-memory/decisions/0009-bls-and-jobtech-suites.md` (on acceptance)

## Context

ADR-0006 adopted BLS (US, public domain) and Sweden's JobTech Taxonomy (CC0) as
the fourth and fifth suites, without saying which of their data to load or how
they relate to ESCO and O\*NET. The final sprint builds both as full suites
(team decision, 2026-11-04). The Evaluator will need BLS's wage and outlook.
JobTech's labels are Swedish, while our users and our embedding model are English.

## Decision

**1. BLS = SOC 2018 occupations plus Employment Projections (2025–35).**
- **Data loaded:**
  - 867 detailed occupations, with SOC direct-match titles as aliases
  - 580 SOC groups
  - entry education and training as ranked nodes
  - the 17 EP skills, scored 1–5 per occupation
- **Skill edges:** `essential` when BLS scores the skill ≥ 3.5 ("Very important" and up), `optional` from 2.5, and no edge below that.
- **Facts on each occupation:** wage, employment change, openings, entry education, experience and training. EP figures that BLS publishes only for an aggregate say so on the card (`projection_aggregate`).
- **Pinning:** every file is pinned by SHA-256. bls.gov needs a contact in the User-Agent.

**2. JobTech = Taxonomy version 31.**
- **Data loaded:** 2,105 occupation names, 603 SSYK 2012 groups, 6,752 skills, 58 skill headlines, and 4,394 substitutability links.
- **An occupation's skills:**
  - JobTech's direct `essential`/`optional` links (API; 897 occupations), and
  - otherwise its SSYK unit group's skills, marked `group`.
- **`group` counts as optional,** so a skill gap never calls a group skill essential.

**3. Published facts travel as data.**
- `NodeRef` gains an optional `facts` map (a contract change), and Locate copies an allowlist of published facts into it.
- Cards state each fact with its source and period ("Median annual wage: $92,650 (BLS, May 2025)").
- The model still may not state pay or outlook from memory.

**4. No cross-suite identity; crosswalks are codes.**
- BLS stores the O\*NET-SOC codes BLS used (`onet_soc_codes`).
- JobTech stores its own ESCO matches as URIs (`esco_exact|close|broad|narrow`). All 16,974 of them resolve in our ESCO graph.
- Nothing links one suite's node to another's.

**5. English questions reach JobTech through JobTech's own ESCO matches.**
- **When it applies:** only when JobTech finds nothing for the words.
- **How:** the same words are looked up in ESCO. If ESCO matches by words, JobTech's published matches to those ESCO records are offered at a declared confidence below any word match (0.55–0.65), and the card says so.
- **Example:** "baker in jobtech" → *Bagare/Konditor*.
- **Why not translate labels with a model:** that would put model text next to taxonomy data.
- **Not done now:** a multilingual embedding model (it would also fix Spanish) stays future work.

**6. Search on the new suites (measured on the embedded graphs, 2026-11-04).**
- **Meaning-search cut-off:** BLS keeps the shared 0.74. JobTech requires 0.88, because the English model
  scores Swedish labels poorly: gibberish reached 0.756.
- **Compound words:** JobTech matches compound-word parts (opt-in `compound_min_len`). No other suite does.
- **Aliases:** an alias that differs only in case is a casefold match (0.85).
- **Codes:** a code is found whatever kind is asked, including with "SSYK"/"SOC" in front.

**7. Job-to-job moves.**
- **JobTech substitutability** reads "a person in A can do B's job to that degree". This is inferred from the data:
  a basic nurse substitutes a geriatric nurse at 75% and a children's nurse at 25%.
- **In chat:** "what can A move to?" lists A's outgoing moves with the percentage. O*NET lists its related
  occupations. ESCO, BLS and SFIA say they publish none.
- **Scope:** this is one step, not Pathfinder.

**8. New suites are opt-in for batch tagging.**
- Each attached suite costs one more model call per row. So SFIA, BLS and JobTech are tagged only when `--suites` or `TA_TAG_SUITES` asks for them.

## Consequences

- **Locate and Connect work on five suites.**
  - Chat answers "how much does a web developer earn in BLS?" from the graph.
  - English questions find Swedish JobTech records.
- **BLS has only 17 broad skills,** so its Pathfinder routes are coarse. Its value is wage, outlook and education, which the Evaluator can use.
- **Swedish compounds hide their parts from word search** ("utvecklare" does not reach *Mjukvaruutvecklare*). Recorded as a known limit.
- **The gap thresholds** for BLS (8) and JobTech (15) are provisional until PF-6 golden pairs measure them.
- **TA-agents must bump its `ta-taxonomies` pin** before the BLS and JobTech wiring can merge.

## Follow-ups

- Confirm the substitutability reading (decision 7) with Arbetsförmedlingen if routes are phrased as advice.
- Choose a multilingual embedding model (Spanish and Swedish).
