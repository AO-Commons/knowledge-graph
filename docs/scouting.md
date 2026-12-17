# Scouting: finding work the citation graph cannot see

`aokg grow` only finds papers that cite us or that we cite. `Candidate` support counts held records connected by citation, and generation 1 needs two. A paper with no connection never clears the threshold. For example, the arXiv query `cat:cs.MA AND abs:"delegation"` returned *CAPMAS: Capability-Based Delegation of Privileges in Multi-Agent Systems*, which is central to our scope and which expansion would never reach.

The scout searches for such work. Run it with `scripts/scout.py` or the **Scout for new work** workflow (`.github/workflows/scout.yml`, dispatch only).

## Where queries come from

Queries come from the corpus, never from a model:

- **Deepen** (`--deepen`): concepts in use, because claims needed them.
- **Widen** (`--widen`): taxonomy subpoints nothing is filed under. These map our blind spots.

Half the queries come from where we hold nothing. Searching only what we hold would repeat what citation expansion does better.

## The bound: topical support

Without citation support, the scope scan would be the only gate, and admitting everything cited would already admit far too much. So the scout uses a bound the corpus computes locally, for free:

- **BM25** (`classify.py`) scores the abstract against the 103-topic taxonomy.
- **Concept overlap** with the working vocabulary.
- **The agent check.** BM25 measures whether a work is about organizations. It cannot tell whether machine agents hold authority there. So a find must also match a broad pattern (`agent`, `LLM`, `autonomous`, `automated` and similar). The scope scan decides whether agents hold authority.

A find must clear `--threshold` to reach the scan. The bound exists to keep the scan's cost down. If the scan refuses most of what clears it, the bound is too loose.

## Sources

| Source | Cost | Gives | Built |
|---|---|---|---|
| arXiv API | free, no key | category + keyword, newest first | yes |
| OpenAlex | free, no key | search across venues, filters by date and concept | yes |
| Emergent Mind | free tier, or $10–12/month for Pro | trending papers, ranked by attention | yes, optional (`EMERGENTMIND_API_KEY`) |
| Hacker News, GitHub | free, no key | attention on work too new to cite | no |

- **Emergent Mind** is asked once per run, for trending papers. One request returns up to 50, and the free tier allows 50 requests a month. The source stops when the month's remaining requests run low. Without a key, the sweep uses arXiv and OpenAlex only.
- Emergent Mind's terms forbid copying their content. The scout keeps only an arXiv id and resolves everything from arXiv, OpenAlex and Semantic Scholar.
- **Attention** is used only for work too new to be cited, and only to reach the scan, never to clear it.

## What the scout may do

The scout proposes and never admits. It writes to `data/candidates/` with the reasons behind each score, and the workflow opens an issue. A person promotes. (`grow` admits automatically because two held papers citing a work is a vote. A search result has none.)

It reuses `likely_same_work` for duplicates, the scope scan as the gate, `refused.yml` so a refusal is not proposed again, and a hard budget per run (`--budget`, `--scan-budget`).

## Risks

| Risk | What to watch |
|---|---|
| Queries from what we hold return more of the same | Share of admissions under a concept the corpus had no paper for. Near zero means a rut |
| Attention fills the corpus with whatever trended | Attention used for anything but reaching the scan |
| A model writing its own queries drifts the scope | Queries that do not trace to the taxonomy or vocabulary |
| Scope scan cost | The scan budget |

## Stages

1. **Built.** arXiv and OpenAlex, corpus queries, local scoring.
2. **Built.** The scope scan and candidate file.
3. **Partly built.** Emergent Mind is optional. Hacker News and GitHub are not built.
