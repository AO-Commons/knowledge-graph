---
id: pipeline
title: The pipeline
order: 7
---

Nine stages take a paper from arriving to having citable claims. Machines run
most of them. Review needs a person, and it is the bottleneck.

```
  machine ────────────────────────────────▶   a person ──▶ machine

  1 intake    ─┐
  2 resolution ├─▶ 4 reading ──▶ 5 tagging ──┬─▶ 8 review ──▶ 9 release
  3 admission ─┘       │                     │       ▲
     3a growth         │                6 linking    │
     3b scouting       └──▶ 7 filing                 │
                                                     │
                       the bottleneck ───────────────┘
```

| Stage | Who | What happens | Status |
| --- | --- | --- | --- |
| 1 Intake | machine | The Add form for one item, a bulk script for a reading list, or the weekly citation crawl. Each record says which. | {{records}} records |
| 2 Resolution | machine | OpenAlex for identity, citations and institutions. Semantic Scholar for preprint abstracts and references. arXiv for the byline, title and abstract of an arXiv paper. | citations inside the corpus |
| 3 Admission | machine | Candidates from two routes go through one scope scan. See Admission. | runs Tuesdays |
| 3a Growth | machine | `aokg grow` follows citations both ways. Forward citations cost a query per held record, and are how recent work arrives. | 40 a run |
| 3b Scouting | machine | `scripts/scout.py` finds work the citation graph can't see. It never admits. A person decides. | run by hand |
| 4 Reading | machine, then a person | A model drafts claims from the full text, each with a word-for-word quote, through five gates. A maintainer starts each reading with the read-paper workflow, for curated papers only. The claims arrive as a pull request. arXiv is the only full-text route. | {{read}} of {{records}} records |
| 5 Tagging | machine, then a person | Fine-grained concepts on claims. A term exists because a claim needed it. | concepts in use |
| 6 Linking | machine, then a person | Shared concepts suggest pairs. Relations are drafted with reasoning and stay unconfirmed until a person checks them. Most pairs should be nothing. | relations drafted |
| 7 Filing | machine | A paper's categories are the topics its claims' concepts sit under. | computed |
| 8 Review | a person | Does each claim say what its quote says? A verdict is tied to the wording it was given. | {{reviewed}} of {{claims}} |
| 9 Release | machine | A fixed, citable version. Same inputs, same bytes. A release is never edited. Fixes go in the next one. | checksummed |

Reading, tagging and linking are model drafts, marked unconfirmed until a
person checks them.
