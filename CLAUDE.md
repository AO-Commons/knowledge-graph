# CLAUDE.md: AO Commons Knowledge Graph

A map of research on **agentic organizations**: organizations where machine agents hold operational or decision authority. This repository is public.

## What this is for

The graph helps a researcher, human or agent, find the right few primary sources faster and more cheaply than a web search. It helps decide what to read. It never replaces the source.

Judge every change by that. If a feature doesn't make a real research question cheaper to answer, don't add it.

A claim represents someone's work to strangers, so:

- **Quote, don't replace.** The quote is the authority. The paraphrase never says more than the quote.
- **Keep the hedges.** "May", "seems to" and "plausible" stay in the paraphrase.
- **Keep shown and argued apart.** An implication is not a finding.
- **Credit the right people.** Prior work is credited to whoever did it.
- **Let the author correct it.** An author's correction outranks a machine's reading.

Say *reading* and *drafting*, not *extraction*. A model drafts claims from a paper, and people check them against it.

## Writing

Everything here is read by people who are skimming: docs, the site, issue comments, commit messages, code comments. Write plainly.

- Short sentences, one idea each. Start with what the thing is or does.
- Everyday words. "Use", not "leverage". "Check", not "interrogate".
- Say it once. No closing line that restates the point.
- No contrast framing ("X, not Y", "The unit is not A. It is B.", "rather than"). Say what it is.
- No slogans, aphorisms or dramatic lines.
- Avoid these words: honest, quietly, silently, deliberately, on purpose, worth, crucially, simply, genuinely.
- No dashes between clauses. Use a full stop or a comma. Avoid semicolons.
- Explain why only when the reader needs it to act, in one sentence. Put the history of a decision in the commit message or PR, not in docs or comments.
- Code comments: one or two lines, only where the code is not obvious.
- Use headings, short lists and tables for reference material.
- Don't hard-code counts that go stale. Use the page's placeholders, or leave the number out.
- Keep every fact, rule, caveat, command and link. If a sentence carries a constraint, keep the constraint.
- "We" means AO Commons. Address the reader as "you".
- Titles of commits, pull requests and issues say what changed, in plain words a newcomer understands: "Stop the load workflow if the database check fails". No internal nicknames ("the mirror"), metaphors or clever phrasing. Under about 60 characters.

## The taxonomy is the source of truth

[`taxonomy/agentic-org-research-library-taxonomy-v3.md`](taxonomy/agentic-org-research-library-taxonomy-v3.md) is authoritative.

- Don't invent a parallel taxonomy.
- Don't collapse it into generic AI categories.
- Don't renumber codes. A code is a stable identifier, and old tags must still resolve.

It has three structures:

1. **Numbered hierarchy:** navigation topics. The code is the hierarchy: `2.2.1`'s parent is `2.2`, whatever the indentation.
2. **Section 11:** a failure coding scheme (`usage_mode: coding_scheme`). An incident usually carries several codes.
3. **F1–F12:** flat facets on a resource. Never turn them into a second tree.

When the corpus shows a gap, try in this order: aliases, multi-tagging across existing topics, a cross-link, and only then a new topic. **Never expand the taxonomy because a model invented a concept.**

## Scoping precedents

Boundary decisions, recorded so they aren't argued again and so the automatic scope scan applies the same line.

**Human-AI hybrid decision-making is in scope** (2026-09-10, issue #15). The exclusion register removes political theory, social choice and deliberative democracy when the work is about human collective decisions that would be the same without machines. It does not remove work where a machine drafts, mediates, advises or designs the mechanism that people then ratify. Most early agentic organizations are hybrid, so how people and machines share authority is a core question.

Test: would removing the machine leave the finding intact? A study of deliberation quality that happens to use software is out. A study of what changes when an AI drafts the group's position is in.

**Sybil resistance and coordination detection are in scope where an agent acts on the signal** (2026-12-18, issue #92). This applies when a machine agent either uses participation, endorsement or reputation signals to exercise delegated authority, or is the synthetic participant producing them. Example: an agent that releases funds after ten endorsements can be steered by one person holding ten accounts. The taxonomy files this under 10.4 (Sybil agents and synthetic participation) and 2.7 (agent-held reputation and accrued weight).

Social-bot and coordinated-behavior detection on platforms where no agent holds authority is out, however good the method. At most one or two foundational works may be held as section 15 borrowed background. Personhood credentials are in, because AI agents can pass as people. A study of bots amplifying articles on a social platform is out.

## Enforce the scope test

> An item belongs if it would change how you design, operate, oversee, or hold accountable an organization where agents act with real authority.

Work on human collective governance that doesn't change when machine agents are involved does not belong. The taxonomy's exclusion register is binding: when ingestion proposes an excluded resource, it must say what changes because machine agents hold authority.

Section 15 is kept shallow. It points into mature neighbouring fields (organizational theory, zero-trust security, aviation safety, corporate law) without ingesting them. Mark those resources as borrowed background.

## Provenance

Every non-deterministic edge records how it was made. A `CITES` edge from scholarly metadata and a `RELATED_TO` edge from a model are different claims and must never look the same.

- **Deterministic** (`CITES`, `PARENT_OF`): no confidence class. Adding one implies a judgment nobody made.
- **Computed** (`SIMILAR_TO`): always a named `method` and a `score`.
- **Read from the source or inferred:** a `confidence_class` plus the source text.

If you can't say where an edge came from, don't add it.

**Three intake shapes:**

1. A paper with a scholarly identifier.
2. A tool.
3. A written work with neither, such as a lab write-up, a research blog post or an open proceedings page. It reads its own text at intake and commits a snapshot, because a web page can change or disappear and a quote needs to stay checkable. It has no references or citations, so it can't be admitted by expansion or help admit anything else. Prefer the paper whenever the page names one. See [docs/web-sources.md](docs/web-sources.md).

## Who decides what

The corpus grows from its own citations without a person approving each record. A work is admitted when enough records we already hold cite it (the threshold rises with each step away from a human-chosen record) and it passes a scope scan against the scope test and the exclusion register. Every admitted record carries its generation, the papers that cited it, and the scan's reasoning.

- **Machines** resolve, deduplicate, propose and admit.
- **People** decide what a record is about, whether a claim represents its paper faithfully, and what the taxonomy is.

Reviewing auto-admitted records is how the scan earns a looser threshold. Until there is evidence for that, the settings stay conservative.

## Keep it small

- Three node families: Resource, Topic, Entity. One generic Entity with an `entity_type`, not a node family per concept.
- About a dozen relationship types.
- SQLite or Postgres, not a graph database.
- No vector store unless measurement shows it improves retrieval.

Don't build in V1: a universal ontology, reputation systems, a custom graph or vector database, a general research agent, or full-text ingestion of whole corpora.

**Claim-to-claim relations are in scope, narrowly.** Four relations named after CiTO: `SUPPORTS`, `DISAGREES_WITH`, `QUALIFIES`, `EXTENDS_CLAIM`. Each is asserted by a person and carries a confidence class and its reasoning. Still out of scope: warrants, backing, rebuttal nodes, and any scheme that needs its own node family.

**Concepts are a vocabulary, not a node family.** A concept tag says what a claim argues about. The taxonomy says where a record is filed. Concepts grow bottom-up from claims. The taxonomy stays top-down and stable.

Prefer deleting complexity to keeping an elegant architecture.

## Cost

Graph first, source second. For an ordinary query: search the taxonomy and graph, return compact metadata, pick 5–15 candidate sources, and only then fetch text for those. Never send the corpus to a model. Cache metadata, classifications, similarity and readings.

MCP tools return compact structured records: enough for an agent to decide what to read, not the papers themselves.

## Conventions

- Python 3.11 or later, standard library by default. A new dependency needs a reason.
- Releases are reproducible: no clock reads, no random ordering. `built_at` is passed in, never read from the system.
- Tests live in `tests/` and run with `pytest`. The taxonomy tests run against the real v3 file as well as the fixture.
- Dates in ISO format.

## Public repository

Git history is public. No internal strategy, no CRM references, no unannounced work. Discussion about the taxonomy and the graph belongs in the private `internal` repo.
