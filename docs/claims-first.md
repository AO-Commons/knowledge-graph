# Claims first

**Status:** partly built. See [What is built](#what-is-built) and [What is left](#what-is-left).

For how the corpus is processed today, see [pipeline.md](pipeline.md).

## The idea

Claims are the unit that carries meaning: tags, relations, retrieval. A paper's place in the taxonomy is **derived from its claims**, plus a short hand-filed list for what derivation cannot see.

## Why

- Most records need more than one topic code, which is a sign of describing a container by its contents.
- Fine-grained tags failed on papers: when the taxonomy was collapsed from 568 codes to 103, most leaves held nothing. The concept vocabulary is just as fine and works on claims.
- Claims used to carry both `topic_codes` and `concept_tags`, which disagreed. Topics now derive from concepts, and `Claim.topic_codes` is gone.

## What derivation sees and misses

Comparing derived topics with hand-filed ones on the first papers with claims:

- **Gains** were mostly right. Melting Pot gained 5.2 and 5.3 because one of its claims says solving it requires modeling trust and deception.
- **Losses** followed a pattern: `1.2` agency and organizational theory, `15.3` borrowed background, `16.4` research methods, `14.5` MARL environments. These describe the kind of move a paper makes, such as reframing a field or contributing a method.

No single sentence carries a reframing. So derivation adds codes, and a short hand-filed list of framing codes stays.

**Caveat.** The full-text audit ([evals/results/2026-10-01-statement-audit.md](../evals/results/2026-10-01-statement-audit.md)) found some gains came from mis-tagged claims. Building the Loop's lost `16.4` came from claims never drawn from its methods. Re-read in full, it derives both hand-filed codes. The comparison needs re-measuring on corrected claims. The other losses stand until their papers are read in full.

## Primary and context claims

- **Primary:** evidence and positions, what has been shown and argued. Nearly all asserted relations run between these.
- **Context:** background, protocol, limitation, definition. These help judge a primary claim.

So:

- Linking pairs primary claims by default.
- Context travels with its primary claim. A finding should come back with its background, protocol and limitation from the same paper.
- **Protocol is also queryable.** "Who has found this, working that way?" joins a subject on an evidence claim to a technique on a protocol claim. The MCP tool `who_found` answers it.
- **One vocabulary for all types.** `dynamic-evaluation` is a technique on one paper's protocol claim and a subject on another's evidence claim. The claim's type says which role the tag plays.

## The design

- **Claims carry specific tags.** Finer tags propose better relations.
- **Every concept belongs to a taxonomy category** through `Concept.topics`.
- **A paper's categories are derived plus a hand-filed remainder.** Derived: the union of its claims' concepts' topics (`concepts.derived_topics`). Hand-filed: the framing codes.
- **Citations stay paper-level** and become a proposal signal: if A cites B, A's claims are candidates for relations to B's. Claim-level citation would need citation contexts from full text.

## Reading needs

1. One assertion, one subject, to SciFact's criteria: fluent, atomic, decontextualized, faithful.
2. A rule for what is not a claim, such as facts about the paper's own instrument.
3. Attribution (own or other) asked while drafting.
4. Tags checked against the vocabulary while drafting.
5. An accuracy number against the gold set.

Items 1 to 4 are in [reading-a-paper.md](reading-a-paper.md) and the gates in `extract.py`. Item 5 needs more review.

## Order of work

1. Show derived categories **beside** hand-filed ones. No existing data changes.
2. Add citations as a relation-proposal signal.
3. Measure reading and run it over more papers.
4. When claims cover most of the corpus, stop hand-filing the codes derivation can see. Keep the framing codes.

Switching at once would shrink the navigable corpus to the records with claims.

## What is built

- The `definition` claim type ([concepts-and-entities.md](concepts-and-entities.md)).
- `ABOUT` edges from claims to their concepts' topics in every release, and `concepts.derived_topics`.
- Primary-only pairs in `aokg relate`.
- `who_found` in the MCP server.
- The reading brief, gates, audit and `read-paper.yml` ([pipeline.md](pipeline.md), stage 4).

## What is left

- A derived-categories view on the site.
- Citations as a relation-proposal signal.
- An accuracy number for reading.
- Retiring hand-filing for codes derivation can see.

## The goal

A map of what the field asserts and where it disagrees with itself. Researchers have asked for this as *find who has already said this* and *show me the camps and the gaps*.
