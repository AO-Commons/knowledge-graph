# The research agenda

How the AO Commons research agenda connects to the corpus, and what the published counts mean.

## How the two sides join

- **The agenda** is ten research streams and the open problems we publish for each at [aocommons.org/research](https://aocommons.org/research).
- **The questions** in [`data/questions.yml`](../data/questions.yml) are what papers in the corpus say is unresolved, clustered from their gap claims.
- [`data/agenda.yml`](../data/agenda.yml) joins them. Each problem lists the corpus questions it meets, each with a `because`.

A problem with no link means no paper in the corpus asks it yet. That is expected, and it shows where the reading list has a gap.

## What the agenda stays out of

- **The taxonomy.** The taxonomy says where a record is filed. An agenda changes when its authors change their minds.
- **Graph nodes.** Streams and problems never enter a release. The join is computed at build time.
- **Counts.** `agenda.yml` holds no numbers, so nothing in it goes stale.

Each stream names a stream in [`data/curated.yml`](../data/curated.yml) holding its reading list. Records and claims reach a stream only through that hand-made list.

## The published file

`scripts/build_agenda.py` writes `site/agenda.json`. The Pages workflow builds and publishes it beside the site. It is not committed, because every reading changes the counts.

| Field | Contains |
|---|---|
| `streams[].problems[].questions` | corpus questions the problem meets, with `because` |
| `streams[].coverage` | problems meeting a question; reading list size, held, read; claims from it |
| `questions.<id>.asked_by` | the gap claims asking it (`ADDRESSES`), with quote and `because` |
| `questions.<id>.evidence` | claims bearing on its answer (`BEARS_ON`), with quote and `because` |
| `records` | title, year, link and claim count for every record named above |

The MCP server's `agenda` tool returns the same data: an overview with no argument, or one stream in full.

## Who asserted what

- The problems are ours, copied word for word from the published page.
- The links from problems to questions, and the evidence links, were drafted by a model and are unconfirmed. The files say so in `links_asserted_by` and `evidence_asserted_by`.
- A person who corrects a link replaces the drafter's name with their own.
