# Contributions

Who made this library, and what each part rests on.

`data/contributions.json` lists every contribution the repository records, by contributor. `scripts/build_contributions.py` generates it from the files that say who did what, with no extra fields to fill in. Edit the source records, never the output.

## What counts

| Kind | Who | Read from |
|---|---|---|
| `wrote` | The authors of every record the library holds | each record's byline |
| `proposed` | Whoever proposed a record | the record's provenance (`from issue #N by @login`) |
| `reviewed-claim` | Whoever judged whether a claim says what its paper says | `evals/gold/claims.yml` |
| `reviewed-filing` | Whoever decided where a record belongs in the taxonomy | `evals/gold/tags.yml` |
| `asserted-relation` | Whoever judged how two claims relate | `data/claim-relations.yml` |
| `verified-identity` | The maintainer who confirmed who a reviewer is | `data/people/` |
| `drafted` | The model that drafted a claim *(machine)* | each claim's provenance |
| `admitted` | Citation expansion, admitting a record the corpus cites *(machine)* | each record's provenance |

- **Authors come first.** Each contribution records what it `builds_on`, so credit leads back to the paper and its authors.
- **One person, one entry.** A reviewer whose GitHub account is verified as a byline name is listed under that name. An author reviewing their own paper appears once, with those verdicts marked `by_author`. Unverified logins stay as `@name`.
- **`used_by`** records later use: citing records, claims drawn from a paper, relations joining them. It is recomputed on every build. It counts use and says nothing about value. A citation can be a criticism.

## Left out

- **Scores, weights and ranking.** People are listed by name. Any future valuation will be proposed in the open first.
- **Machine work under a person's name.** Model drafts and crawl admissions are listed under `machines`.
- **Code and documentation.** Git records those.

## Sources

The design follows four of the nine principles in Rennie and Potts, *Design Principles for Contribution Systems* (SSRN 5190625):

| Principle | Here |
|---|---|
| Value is created through networks of dependencies | `builds_on`, with authors first |
| Dynamic and continuous valuation | `used_by`, recomputed on every build |
| Legibility in value recognition | Every entry names its source file. Nothing is hidden or weighted. (SourceCred became a problem when contributors could not see how they were weighted.) |
| Machine-readable contributions, with human intervention | The ledger is data, and machine work is kept apart |

We skip three principles about rewarding contributors and growing a contributor base (prioritizing high-value contributors, rewarding contributors over passive participants, reaching critical mass), because the library rewards nobody. If it ever does, start there.

## Correcting it

If you are missing, miscounted or listed twice, open an issue. The fix is usually in the source: a byline, a provenance line, or an identity link in `data/people/`.
