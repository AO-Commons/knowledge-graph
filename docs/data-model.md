# Data model

A few node kinds, about a dozen edge types, and one rule: every edge can say where it came from.

## Nodes

A release holds `topic`, `resource`, `claim`, `question`, `concept`, `organization`, `person` and `entity` nodes. Claims are described in [reading-a-paper.md](reading-a-paper.md), questions in [open-problems.md](open-problems.md), concepts and entities in [concepts-and-entities.md](concepts-and-entities.md).

### Topic

One node of the taxonomy.

- `code` is the identifier and the hierarchy. `2.2.1`'s parent is `2.2`, derived from the code. A contradicting `parent_code` is an error.
- `usage_mode` is `navigation`, or `coding_scheme` for Section 11, where multi-tagging is normal.
- `subpoints` are the unnumbered bullets under a topic in the source file. They have no codes, so codes stay stable.

### Resource

Anything a researcher might read or use: paper, preprint, report, standard, repository, tool, dataset, postmortem, incident, regulation. Identity comes from external identifiers (`doi`, `openalex_id`, `arxiv_id`) where possible.

| Field | Rule |
|---|---|
| `taxonomy_topics` | Topic codes |
| `facets` | F1–F12 values, checked against controlled vocabularies. An unknown value is an error |
| `review_status` | Whether tags and facets were checked. Always published, even at its default |
| `reviewed_by` | Set only with a review. Never for an automated pass |
| `is_borrowed_background` | Section 15 material, left out of counts of the field's own literature |
| `role` | `primitive`, `anchor`, `benchmark`, `method`, `law`, `survey` or `context`. Set by hand or left empty |

- Only a named human moves a record to `reviewed`.
- `needs-review` means something is suspected wrong. Reviewers start there.
- Airtable's internal `Curation State` (Candidate → Ready to publish) is never published.

### Entity

Approaches, methods, implementations, benchmarks, systems. One generic type with an `entity_type` field.

### Organization

A university, lab, company or agency a record comes from. One file each in `data/organizations/`.

- `organization_type`: `university`, `research-institute`, `frontier-lab`, `company`, `foundation`, `government`, `standards-body` or `collective`.
- `roles`: any of `research`, `infrastructure`, `deployment`, `standards`, `evaluation`, `funding`, `convening`, or none.
- `city`, `country`, `ror` and `website` come from registries. `organization_type` and `roles` are set by hand.

Never name a field `kind`. In a release, `kind` is the node's kind, and the field would overwrite it.

### Person

Derived from bylines. Nobody files a person. `data/people/` holds the judgments for the few anyone has checked: which account is whose, which spellings are one person.

Name folding:

- Punctuation, accents and hyphens fold. A hyphen folds to a space, so `Joon-Sung Park` meets `Joon Sung Park`.
- Initials never expand. `J. Leibo` and `Joel Z. Leibo` stay two people until someone says otherwise.

## Edges

| Relation | Kind | Requires |
|---|---|---|
| `CITES`, `PARENT_OF` | Deterministic | Nothing. Read from structured metadata |
| `SIMILAR_TO` | Computed | `method` and `score` |
| `MAKES_CLAIM`, `ABOUT`, `TAGGED_WITH`, `DISCUSSES`, `PROPOSES`, `EVALUATES`, `IMPLEMENTS`, `DESCRIBES_FAILURE_OF`, `BELONGS_TO_TOPIC`, `RELATED_TO`, `EXTENDS` | Read from the source, or inferred | `confidence_class`, plus provenance |
| `SUPPORTS`, `DISAGREES_WITH`, `QUALIFIES`, `EXTENDS_CLAIM` | Claim to claim, inferred | `confidence_class` and reasoning |
| `ADDRESSES` | Claim to question: a gap that asks it | `confidence_class` and `because` |
| `BEARS_ON` | Claim to question: a claim to read towards an answer | `confidence_class` and `because`. Never a gap |
| `AUTHORED`, `AFFILIATED_WITH` | Read off the record | `EXTRACTED`, no reasoning |

- `confidence_class` is `EXTRACTED`, `INFERRED` or `AMBIGUOUS`. On a `CITES` edge it is an error.
- `MAKES_CLAIM` runs from a resource to its claim. `ABOUT` runs from a claim to its concepts' topics and is `INFERRED`.
- `AFFILIATED_WITH` runs from the person, so one researcher can have different affiliations on different papers.
- `SIMILAR_TO` must name its method (`bibliographic-coupling`, `co-citation`, …).

## Releases

```
data/releases/<version>/
├── nodes.jsonl           {"kind": "topic"|"resource"|"claim"|"question"
│                          |"concept"|"organization"|"person"|"entity", ...}
├── relationships.jsonl
├── taxonomy.json         the tree alone, for consumers who only want to browse
├── graph.mira.jsonld     the same corpus in MIRA's vocabulary
├── mira-report.json      what that projection could not say, counted and named
├── metadata.json         counts, relation and confidence breakdowns, license
└── checksums.txt         over everything above, the MIRA files included
```

Releases are reproducible. Nodes sort by `(kind, id)` and edges by `(relation, source, target)`. Empty values are omitted. No clock is read unless `built_at` is passed in. Anyone can use the export without our code.

## Left out

No venue nodes, reputation scores or vector index. Add a node family only when a real query needs it.
