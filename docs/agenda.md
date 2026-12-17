# The research agenda

How the AO Commons research agenda meets the corpus, and what the numbers
published beside the site count.

**Status:** added 2026-12-18.

## Two directions, one join

The agenda is top-down: ten research streams and the open problems AO Commons
has published for each at [aocommons.org/research](https://aocommons.org/research).
It says what needs answering.

The questions in [`data/questions.yml`](../data/questions.yml) are bottom-up:
what papers in the corpus say is unresolved, clustered from their gap claims.
They say what the field is asking.

[`data/agenda.yml`](../data/agenda.yml) is where the two meet. Each problem
lists the corpus questions it meets, each link with a `because`. A problem
with no link is not an error. It says no paper the corpus holds asks that
problem yet, which is the most useful thing the file shows: the reading
list's gap, stated.

## What it is not

- **Not taxonomy.** The taxonomy says where a record is filed and is the
  source of truth for that. An agenda changes when the people setting it change
  their minds, and putting it in the taxonomy would make a research plan look
  like a classification.
- **Not graph nodes.** Streams and problems never enter a release. The agenda
  is a view over the graph: the join is computed at build time from committed
  inputs.
- **Not a count.** Nothing in `agenda.yml` is a number, so nothing in it goes
  stale when a paper is read.

## What a stream reaches

A stream names the stream in [`data/curated.yml`](../data/curated.yml) that
holds its reading list. That is how a stream reaches records and claims:
through a list a person put together, not through a model's guess about which
papers belong to which stream.

## The published file

`scripts/build_agenda.py` writes `site/agenda.json` and the Pages workflow
publishes it beside the site. It is rebuilt rather than committed, because every
reading changes the counts.

| Field | Is |
|---|---|
| `streams[].problems[].questions` | corpus questions the problem meets, with `because` |
| `streams[].coverage` | problems meeting a question; reading list size, held, read; claims from it |
| `questions.<id>.asked_by` | the gap claims asking it (`ADDRESSES`), with quote and `because` |
| `questions.<id>.evidence` | claims bearing on its answer (`BEARS_ON`), with quote and `because` |
| `records` | title, year, link and claim count for every record named above |

The MCP server's `agenda` tool returns the same data: an overview without an
argument, one stream in full with one.

## Who asserted what

The problems are AO Commons' own, copied word for word from the published
page. The links from problems to questions, and the evidence links on the
questions, were drafted by a model and are unconfirmed. Each file says so in
`links_asserted_by` and `evidence_asserted_by`, and a person's correction
replaces the drafter's name with their own.
