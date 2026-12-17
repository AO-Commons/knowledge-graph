# Profiling a tool

The tooling mirror lists what to build with. A profile answers what a tool lets agents do and what stops them, read from the tool's own documentation. The mirror says:

> Nothing here is a claim by AO Commons about a tool; a profiled record in
> `data/resources/` is.

`aokg profile` writes profiles. Growth admits papers the corpus cites. Profiling reads tools the mirror lists.

```sh
aokg profile --propose-only        # what is waiting, in the order it would be read
aokg profile --dry-run             # read and profile, write nothing
aokg profile --budget 3            # write three
aokg profile --only LangGraph      # one tool by name
```

## What a profile must contain

A draft missing any of these is refused:

| Field | What it must say |
|---|---|
| `agent_model` | What authority the tool gives a machine: what it can act on, spend, send, change or decide |
| `human_controls` | What constrains that, and **whether it is built in or a setting someone has to turn on** |
| *what is undocumented* | Written into `source_provenance`. Often the most useful part |

Every claim names its source document in `sources[].supports`. A profile where nothing traces to a fetched page is refused.

## What it refuses

Refusal is the common outcome.

- **No key.** Nothing is written without `ANTHROPIC_API_KEY`. It never falls back to the upstream summary.
- **No readable documentation.**
- **A README that is only a feature list.** The model sets `confident` to false. The profiler follows links to documentation sites.
- **A field no document supports.** Tri-state fields have an `unknown` value, and `unknown` is never written out.

## What it does not do

- **File.** `taxonomy_topics` stays empty. Filing comes from claims ([pipeline.md](pipeline.md), stage 7).
- **Limit itself to the shortlist.** `tooling.candidates` only sets reading order. The queue is every unprofiled entry, shortlist first.

## Why it opens a pull request

`grow.yml` commits papers straight to `main`. A profile states, under our name, what someone else's software does, so a person checks it first. Merging means the profile is ready for review. The record still lands `unreviewed`.

## Reviewing a profile

1. Does `human_controls` describe a mechanism that exists, or one the documentation only implies? The second is the main risk.
2. Does each `sources[].supports` entry back its fields? Open the page.
3. Is anything stated that no cited document says?

## Running it unattended

[`.github/workflows/profile.yml`](../.github/workflows/profile.yml) runs on Wednesdays, after Monday's tooling sync and Tuesday's growth, with a budget of three. The key lives on the `scope-scan` environment, which only admits `main`. Keep the budget small, because each profile needs checking.
