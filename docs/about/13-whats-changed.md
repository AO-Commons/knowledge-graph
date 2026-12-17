---
id: changes
title: Changelog
order: 13
---

**17 December 2026. Release v0.13.0.**

- **The research agenda.** `data/agenda.yml` holds the ten streams and 44
  problems from [aocommons.org/research](https://aocommons.org/research), each
  linked to the corpus questions it meets. Published as `agenda.json` beside
  the site and through the MCP `agenda` tool.
- **Evidence on questions.** `BEARS_ON` edges link the claims that bear on
  answering a question, kept apart from the gap claims that ask it. A model
  drafted them. They are unconfirmed.
- **Fifteen more papers read** for the agenda's thinnest streams: 42 papers
  read, 23 questions. Model-drafted claims, quotes checked against arXiv full
  text, none yet checked by a person.
- Readings run through the read-paper workflow. A maintainer starts each one,
  for curated papers only, and the claims arrive as a pull request.
- Sybil resistance and coordination detection are in scope where an agent acts
  on the signal.
- arXiv papers take their title and abstract from arXiv. Seven wrong titles
  were fixed.

**Early November 2026. Release v0.12.0.**

- The repository's site became a preview page listing records.
- `data/curated.yml` lists the records AO Commons stands behind, by research
  stream. Only curated papers can be read.
- The intake bot runs a scope scan on each suggestion issue. It adds the
  record marked unreviewed, or posts its reasoning.

**29 October 2026. Fifteen papers read.**

- 294 claims, up from 112. 11 open questions, up from four. One is asked by
  six papers with no shared author: how to evaluate a system of agents as a
  whole.
- Foundational economics and law (Coase, Williamson, Aghion and Tirole and
  twelve others) are held as background and not read.

**Late October 2026.**

- Every release carries a **MIRA** graph.
- Organizations and people became nodes, with `AUTHORED` and
  `AFFILIATED_WITH` edges.
- Reader questions go on a public list anyone can second, behind five gates.
- Answers can be judged six ways. Each verdict becomes an issue under your own
  GitHub account.

**October 2026.** Gap claims are grouped into questions. `aokg questions
--propose` suggests new ones. These docs moved into markdown in the
repository.

**September 2026.** Claims became the unit. Tags moved onto claims, drafting
got five gates, and citation growth runs with a scope scan and a budget. The
review screen became add, adjust or remove. Verdicts are tied to wording.

**August 2026.** The filing site, the 3D graph, the MCP server, the scholarly
pipeline, and 568 taxonomy codes cut to 103 topics.

**Earlier.** The taxonomy, the data model, portable releases, and tool
profiles.
