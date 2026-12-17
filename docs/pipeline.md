# The pipeline, stage by stage

What happens to a paper between arriving and being citable, and who or what does each part.

For current coverage figures, see the figures table in the README (refreshed by `scripts/update_readme_stats.py`) or call the MCP server's `coverage` tool.

```
  1  INTAKE          three doors                          live
  2  RESOLUTION      metadata, references                 live
  3  ADMISSION       scope, duplicates                    live, automatic
  4  READING         claims out of text                   live, machine-drafted
  5  TAGGING         concepts on claims                   live
  6  LINKING         relations between claims             live
  7  FILING          categories, derived from claims      partly computed
  8  REVIEW          a person decides                     live, thin
  9  RELEASE         a fixed, citable version             live, each also MIRA
```

Filing comes after reading, because you can't say what a paper is about before knowing what it contains. See [claims-first.md](claims-first.md).

## 1 · Intake

Every path ends in one YAML file per record under `data/resources/`. `source_provenance` records which door it came through, and is never inferred or defaulted.

| Door | For | Run by | Gate |
|---|---|---|---|
| **Add tab** | one paper | a person, via a prefilled issue | scope scan, then lands `unreviewed` |
| **`bulk_add.py`** | a reading list | a contributor, opens a PR | PR review |
| **`aokg grow`** | the citation graph | Tuesday cron | threshold + scope scan + budget |

- **Add tab:** issue labeled `new-resource` → `new-resource.yml` runs the scope scan (`judge_suggestion.py`) → `add_resource.py` → commit to main → Pages rebuilds. A refused suggestion gets the reasoning on the issue. A scan that cannot answer refuses. No maintainer is needed: a new record changes no existing judgment, and `git revert` undoes it.
- **Bulk** runs the same path in a loop, with the same resolution and duplicate check. See [bulk-add.md](bulk-add.md).
- *Proposed:* a browser extension that sends the Add tab's request from an arXiv or DOI page.

## 2 · Resolution

| Source, in order | Gives | Why |
|---|---|---|
| **OpenAlex** | identity, citation counts, institutions, references | the backbone |
| **Semantic Scholar** | abstracts and references for preprints | OpenAlex has no references for preprints |
| **arXiv** | the byline | **last and decisive** for a preprint, because it is the submission itself |

- Reference lists go to `data/scholarly/references.jsonl`, keyed by resource id. The record does not hold them.
- Per-author affiliations stay paired (`Resource.affiliations`).
- Organization names fold only on the country suffix. `Google (United States)` and `Google (United Kingdom)` are one company. `Google DeepMind` is separate. Ambiguous cases are reported, never merged.
- A fetched work is checked against the record before its metadata is written, because an identifier can point to the wrong paper.

```bash
aokg resolve --source semanticscholar --refresh
```

## 3 · Admission

`aokg grow` runs on Tuesdays (`grow.yml`). Filters run cheapest first.

- **Both directions.** Backward: works our papers cite. Forward: works that cite ours (`--since`, `--no-citers`). Forward is the only way to reach a paper too new to be cited. Both count the same towards support.
- **Rising threshold.** Generation 1 needs 2 held papers connected to it. Each further generation needs one more. This slows growth but does not stop a famous work.
- **Scope scan.** A model reads the abstract against the scope test and exclusion register, and must state what changes *because machine agents hold authority*. A scan that errors refuses.
- **Budget.** 40 admissions per run (`--budget`). The rest wait.
- **Duplicates.** A likely duplicate is skipped and remembered, because nobody is there to decide.

Refusals are recorded with reasons. Every admitted record carries its generation, the papers that cited it, and the scan's reasoning in `source_provenance`. Admitting everything cited would multiply the corpus many times over, mostly with works only one held paper cites.

## 4 · Reading

A model drafts claims from a paper's full text, and people check them. Each claim has `text`, `quote`, `standalone`, a type, the section, and the reading method.

- **Workflow.** A maintainer starts `read-paper.yml` from the Actions tab for an issue or record id. It runs `scripts/read_paper.py` and opens a pull request. Only papers in `data/curated.yml` are read. A paper already read is refused. A failed reading writes no file.
- **Brief.** [reading-a-paper.md](reading-a-paper.md).
- **Checks.** The gates in `extract.py` refuse some drafts and report six other problems. `scripts/check_claims.py` runs them over claims already held.
- **Audit.** A model that did not draft the claims audits each paper against its full text with [evals/machine/audit-brief.md](../evals/machine/audit-brief.md). The first audit is [evals/results/2026-10-01-statement-audit.md](../evals/results/2026-10-01-statement-audit.md).

Reading takes about seven judgments per paper, so only machine drafting keeps pace with intake. Drafts stay marked unconfirmed, and review of them is the evidence for loosening the rules.

### Finding gaps

A `gap` claim is usually announced: "remains an open question", "we leave to future work". `scripts/find_gaps.py` finds those passages and hands them to the drafting model, which decides the claim and writes the quote. The pattern never writes a claim.

```bash
python3 scripts/find_gaps.py --paper 2511.03434
python3 scripts/find_gaps.py --corpus --limit 30
```

- The match is grammatical. `open` meaning unresolved ends the sentence or leads into the question. "An open specification" does not match.
- A paper naming an absence it then fills is stating background. One naming an absence it leaves for others is stating a gap.
- A limitation bounds this result ("we evaluated only on English"). A gap is about the field.

Gaps are clustered into questions. See [open-problems.md](open-problems.md).

### Independent verification

`scripts/verify_extraction.py` gives a fresh verifier the claim, quote and section, shuffled, with no gloss, tags or attribution. Answers go to `data/machine-checks.yml`. A disagreement moves a claim to `needs-review`. Only a named human's verdict reaches `reviewed`.

```bash
python3 scripts/verify_extraction.py packet --paper resource:arxiv:2606.03237
python3 scripts/verify_extraction.py record --answers answers.yml --by claude-opus-5
```

## 5 · Tagging

Tags are fine-grained so they propose good relations. Two claims sharing `sanction-sensitivity` belong together. Two sharing `inter-agent trust` may not.

The vocabulary grows from claims. Taxonomy subpoints are a suggestion pool: search them before inventing a term. A subpoint joins the vocabulary when a claim first uses it. A concept is cheap to change. A topic code is a stable identifier.

- A tag that does not resolve fails.
- A concept whose id disagrees with its label fails.
- A term that collides with an existing one is refused, with no override. Use the existing term, or find a name that says what differs.
- Prefer the more specific term: `agent reputation systems` over `agent reputation`.

```bash
aokg concepts --propose "Delegation revocation latency"   # is this already here?
aokg concepts                                             # the whole list's state
```

[`data/concepts.json`](../data/concepts.json) lists every term with its topics, origin and claim count. `scripts/build_concepts.py` rebuilds it on every Pages run, and it is committed so pull requests show changes. It also lists pairs that look like one idea, inherited from taxonomy subpoints. Those can only be fixed in the taxonomy. Agents use the MCP tool `search_concepts`.

## 6 · Linking

**Concepts propose.** Claims from different papers that share a tag and are not yet judged become candidate pairs. By default only evidence and position claims are paired.

```bash
aokg relate            # the queue
aokg relate --draft    # with a YAML skeleton per pair
aokg relate --within-papers   # also pair claims from the same paper
```

**People assert,** in `data/claim-relations.yml`. Four types, named after CiTO: `SUPPORTS`, `DISAGREES_WITH`, `QUALIFIES`, `EXTENDS_CLAIM`. Each is `INFERRED` and must carry its reasoning, or the loader refuses it. A model-drafted relation says so.

Most candidates should come to nothing. A high yield means the vocabulary is too loose.

*Proposed:* if A cites B, A's claims become candidates for relations to B's claims.

## 7 · Filing

Each concept sits under topic codes. Every release has an `INFERRED` `ABOUT` edge from each claim to those topics. `concepts.derived_topics` gives a paper's union, with counts.

Derivation adds codes a filer missed. It misses codes for the kind of move a paper makes, such as agency theory, borrowed background or research method. So derived codes only add, and `taxonomy_topics` stays hand-filed for those framing codes. Older hand-filed codes are kept.

A person files through a prefilled issue, and `filing-to-pr.yml` turns it into a pull request. The PR list is the record of every human filing judgment.

## 8 · Review

Only people do this. A reviewer answers two questions in one sitting: **where does this record belong**, and **does each claim say what its quote says**. They also see attribution, concepts, and relations, including machine drafts awaiting judgment.

| Verdict | Meaning |
|---|---|
| `accurate` | The claim says what the paper says |
| `adjusted` | The reviewer rewrote the sentence |
| `overstated` | In the paper, but the paraphrase says more than the source |
| `not-in-source` | The paper does not say it |
| `ambiguous` | The source does not settle it |

Verdicts reach `evals/gold/claims.yml` through pull requests. Classification numbers are measured against this gold set. Little has been reviewed, so accuracy figures cannot be quoted yet.

## 9 · Release

```bash
aokg build --version v1.0.0
```

Nodes sort by id and edges by their triple. No timestamp unless passed in. The same inputs give the same bytes. A release is never rewritten, even when a record in it is later found wrong. Releases are in `data/releases/`.

## Who does what

```
machine, unattended      intake · resolution · admission · release
machine, then confirmed  reading · tagging · linking · filing (derived)
human only               review · the framing codes derivation cannot see
```

Only the bottom line needs a person, so review is where help is needed.
