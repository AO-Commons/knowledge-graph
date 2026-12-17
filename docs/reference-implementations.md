# What we take from the reference implementations

What we adopted from each reference the build brief names, and where we differ.

## Learning Commons

[docs.learningcommons.org](https://docs.learningcommons.org/) · [knowledge-graph repo](https://github.com/learning-commons-org/knowledge-graph)

The closest reference for shape and simplicity. Read it before a structural decision. Their public repository holds only a README, a LICENSE and `tutorials/`. The engine, APIs and MCP server are closed. You can copy the org layout (one repo per product) and the distribution model.

Adopted:

- **`nodes.jsonl` + `relationships.jsonl` as the portable release**, loadable into a graph database or Postgres, or greppable, without our code.
- **Several access surfaces.** Local download, REST and MCP. Local files need no account or network.
- **Stable IDs.** `topic:2.2.2` means the same thing in every release and copy.
- **Attribution and licensing on graph objects.** Their edges carry `author`, `provider`, `attributionStatement` and `license`. Our imported edges carry their own `attribution`, for people who copy edges without `metadata.json`.
- **Documented relationship and vocabulary pages**, the model for [data-model.md](data-model.md) and [`facets.py`](../src/ao_commons_kg/facets.py).

Not adopted:

- **Their education ontology.** Don't borrow their entity names.
- **Edges without confidence or method.** Their edges are curated by experts. Ours come from citations, computed similarity and model inference, so each says which. See Graphify.

## Connected Papers

[connectedpapers.com/about](https://www.connectedpapers.com/about)

We use two ideas and none of their infrastructure:

- Direct citation is a poor similarity measure. Bibliographic coupling (shared references) and co-citation (shared citers) find related papers that never cite each other.
- Expand a seed into a small neighborhood. We compute similarity inside the curated corpus and a candidate ring, never the global graph.

## Graphify

[Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify)

A design reference and a component to benchmark. Not our schema, and not a dependency unless a spike shows it beats the in-house path.

Adopted:

- **`EXTRACTED` / `INFERRED` / `AMBIGUOUS`.** Every non-deterministic edge declares which it is and where it came from. The schema refuses one that cannot.
- A small reading contract (`{nodes, edges}`).
- Scoped queries over repeated corpus reads.
- Incremental processing keyed on content hashes.
- No vector database until it measurably helps.

## OpenAlex

[developers.openalex.org](https://developers.openalex.org/)

Our scholarly backbone: identity, DOI resolution, references, citations, open-access status, retractions. We store the AO Commons subset and never rebuild a global index. Imported citations are deterministic, with no confidence class and an `attribution` naming the source.

## Ai2 Asta / Semantic Scholar

[allenai.org/asta/resources](https://allenai.org/asta/resources)

An optional connector and a benchmark. Baseline B in [the evaluation set](../evals/README.md) is a frontier model querying a strong general scientific retrieval system. AO Commons has to beat it on AO research questions.
