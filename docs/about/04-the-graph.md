---
id: graph
title: Nodes and edges
order: 4
---

The graph's nodes and the edges between them. Every one is a file in git, or
derived from one.

```
   Person ── AFFILIATED_WITH ──▶ Organization
     │
   AUTHORED
     ▼
   Resource ── ABOUT ──▶ Topic
     │
   MAKES_CLAIM
     ▼
   Claim ── TAGGED_WITH ──▶ Concept
     │
   ADDRESSES, BEARS_ON
     ▼
   Question
```

## Nodes

| Node | Is | Where it lives |
| --- | --- | --- |
| Resource | a paper, a tool or a deployment | `data/resources/` |
| Claim | one assertion, with the quote it came from | `data/claims/` |
| Question | an open question that several claims ask, {{questions}} of them | `data/questions.yml` |
| Concept | a fine-grained tag on claims. Shared tags suggest claims to read together | `taxonomy/concepts-extra.yml` |
| Topic | a category in the taxonomy, {{topics}} of them | `taxonomy/` |
| Person | an author, one spelling per person | derived from bylines |
| Organization | a university, lab, company or agency, with a city | `data/organizations/` |

## Edges

| Edge | Runs between | Made by |
| --- | --- | --- |
| `MAKES_CLAIM` | a resource and its claims | drafting |
| `TAGGED_WITH` | a claim and a concept | drafting, checked at review |
| `ABOUT` | a resource and a topic | computed from its claims' concepts |
| `PARENT_OF` | a topic and its subtopic | the taxonomy's codes |
| `ADDRESSES` | a gap claim and the question it asks | inferred, with reasoning |
| `BEARS_ON` | a claim and a question it helps answer | inferred, with reasoning |
| `CITES` | two resources we both hold | OpenAlex and Semantic Scholar |
| `SUPPORTS` | two claims | inferred, with reasoning |
| `DISAGREES_WITH` | two claims | inferred, with reasoning |
| `QUALIFIES` | two claims | inferred, with reasoning |
| `EXTENDS_CLAIM` | two claims | inferred, with reasoning |
| `SIMILAR_TO` | two resources | bibliographic coupling |
| `AUTHORED` | a person and a record they wrote | the byline |
| `AFFILIATED_WITH` | a person and an organization | the record's affiliation data |

Claim-to-claim relations are kept in `data/claim-relations.yml`. Their names
come from CiTO (Shotton, 2010), and `ADDRESSES` from
[MIRA](https://github.com/MIRA-science/schema), so outside readers know what
they mean. `BEARS_ON` links a claim you would read to answer a question. The
gap claims that ask it use `ADDRESSES`.

**Inferred edges are model drafts unless a person asserted them.** Each one
gives its reasoning and names who made it. A drafted edge stays unconfirmed
until a person checks it.

`AUTHORED` and `AFFILIATED_WITH` are read off the record, so they carry no
reasoning. An affiliation belongs to the person, who can be at different
institutions on different papers.

People are derived from bylines. `data/people/` adds what a byline can't:
which account belongs to whom, and the evidence for that. Organizations have
one file each, because `kind` and `roles` are judgments.
