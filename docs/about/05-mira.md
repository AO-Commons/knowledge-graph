---
id: mira
title: Published as MIRA
order: 5
---

Every release includes `graph.mira.jsonld`: the corpus written in
[MIRA](https://github.com/MIRA-science/schema), an open schema for research
questions, the claims that address them, and the evidence behind each.

```
   this corpus                      MIRA

   Resource (paper) ──────────────▶ SourceDocument
   Claim  position ───────────────▶ Claim
          evidence ───────────────▶ Evidence ──▶ sourceDocument
          protocol ───────────────▶ Protocol
   Question ──────────────────────▶ Question
   ADDRESSES · BEARS_ON ──────────▶ addresses
   quote ─────────────────────────▶ Item in the paper's Container

   Topic · Concept · Organization · Person          no class
   CITES · SIMILAR_TO · TAGGED_WITH · ABOUT         no relation
   MAKES_CLAIM · AUTHORED · AFFILIATED_WITH         no relation
```

Both question edges become `addresses`. The class of the source node tells
them apart.

## Checking it

CI validates every build against MIRA's own SHACL shapes, pinned by commit in
`schema/PINNED`. You can run the same check:

```sh
python3 -m pip install '.[mira]'
python3 scripts/validate_mira.py data/releases/v0.13.0
```

Newer pyshacl versions fail v0.13.0 and v0.12.0 on one datatype check:
`created` holds a date where the schema wants a dateTime.

## Vocabulary

Where MIRA has a word, we use it in the data, the code and these docs.

| Here | In MIRA | Note |
| --- | --- | --- |
| Claim | `Claim`, `Evidence` or `Protocol` | set by the claim's kind |
| Resource | `SourceDocument` | ours also covers tools and deployments |
| `DISAGREES_WITH` | `opposes` | CiTO's name, like our other three claim relations |
| Question, `ADDRESSES` | `Question`, `addresses` | taken from MIRA |

## What MIRA can't carry yet

The MIRA file is a second output of the build. The JSONL files and
`models.py` stay the source. Every release ships `mira-report.json`, which
counts what did not fit:

- **The taxonomy and the concepts.** No class for either.
- **Organizations.** No class, and no link to a document.
- **Tools and deployments.** `SourceDocument` means a paper, a book or a
  report.
- **The edge from a paper to a claim.** MIRA links them through a Study and
  its Evidence, which fits work you ran yourself. Only an `evidence` claim can
  name its source.
- **Who checked a claim, and whose result it is.** No slot for either.

The report is written for MIRA's maintainers. If the list stops shrinking,
this page should stop claiming compatibility.
