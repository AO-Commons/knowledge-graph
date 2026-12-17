# Concepts, definitions and entities

**Status:** the `definition` claim type is built. Entities are a proposal.

## Three kinds of thing

| Kind | What it is | Example | Where it lives |
|---|---|---|---|
| Concept | An idea another paper could hold under another name | AOI, building the loop | `concept_tags`, the vocabulary |
| Definition | The claim where a paper fixes what a term means | "We introduce AOI: the capacity for ..." | a claim typed `definition` |
| Entity | A named thing that exists, which you could link to | KOI, Telescope | `entity_ids`, once built |

Building the Loop (Rennie et al., EPIC 2025) has all three. It introduces Artificial Organizational Intelligence (AOI), and builds on BlockScience's Knowledge Organization Infrastructure (KOI). Its first draft forced all three through tags and claim types: the AOI definition was typed as a method, KOI was typed as the paper's own method, and one concept tagged ten of eleven claims.

## Definitions (built)

A `definition` claim introduces a term or fixes its meaning.

- **Not `protocol`:** a protocol is how something is done. A definition is what a word means.
- **Not `position`:** a definition argues nothing. "AOI is not about replacing organizations with AI" scopes a term.

**Tag a definition with the concept it defines.** Then "who coined this term, and what did they mean?" is answered by the definition claims with that tag. A later redefinition carries the same tag, and the two can be linked with `QUALIFIES` or `DISAGREES_WITH`.

Definitions are not proposed for linking yet. Add that when two papers first define the same concept.

**Open case:** `arxiv:2511.03434:3` (six trust models) is a typology a paper works through. It stays a `protocol` until a person reviews it.

## Entities (proposal)

Entities need their own slot:

- A concept's check is collision (is this idea here under another name?). That makes no sense for a proper noun.
- A named thing needs aliases (KOI, KOI-net, Knowledge Organization Infrastructure) and identifiers (repository, specification, website). Concepts have neither.

**Already in the code, unused:** the `Entity` type in `src/ao_commons_kg/models.py` (`entity_type`: `approach`, `method`, `implementation`, `framework`, `model`, `benchmark`, `dataset`, `organization`, `standard`, `system`) and `Claim.entity_ids`.

Organizations now have their own node ([data-model.md](data-model.md)). BlockScience and Metagov are in `data/organizations/`. Use those before creating an `organization` entity.

**To build:**

1. `data/entities/<slug>.yml`, one per entity, with `entity_type`, `name`, `aliases`, `external_ids` and `source_provenance`.
2. A loader that fails when a claim's `entity_ids` do not resolve.
3. Entities in the release as `kind: entity`.
4. The drafting model names the systems a claim is about, checked against the entity list.

**First entities:** KOI (`standard`, a protocol) and Telescope (`system`).

**No new edge needed.** `claim:doi:10-1111-epic-70009:19` argues that KOI is one architecture that makes AOI possible. With `entity_ids: [koi]` beside its AOI tag:

- "What implements AOI?" is claims tagged AOI with a system or standard entity.
- "Who runs KOI?" is claims carrying KOI and an organization.

If a query needs a direct edge, `IMPLEMENTS` between entities already exists.

**Left out:** a node family per entity type, scoring of entities, and entities for names mentioned in passing. An entity enters when a claim is about it.
