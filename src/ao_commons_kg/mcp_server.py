#!/usr/bin/env python3
"""An MCP server over the knowledge graph. Read-only.

    aokg-mcp            # after `pip install -e '.[mcp]'`

Thin on purpose. Every question lives in `ao_commons_kg.queries` as a pure
function returning plain data; this file is the protocol binding and nothing
else. If a tool here ever needs logic of its own, that is the signal the query
does not belong yet.

Read-only is a design decision, not a limitation to fix later. Filings and
claim verdicts enter through the review site and a pull request, where they
are attributable to a person and visible before they land. A tool that let an
agent write into the gold set would put unattributable judgments into the one
dataset every measurement is taken against.

What this will not answer: research questions. "What reduces cascading
failures" needs claims across the corpus, verified. Today there are 45,
covering 6 of 61 records, none verified. Every response carries the review
status so a caller can see that for itself rather than being told a number it
cannot check.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from ao_commons_kg import queries  # noqa: E402

try:
    # `MCPServer` in the 2.x SDK; this was `FastMCP` in 1.x, and importing the
    # old name gets you the "not installed" message below rather than an error
    # naming the real problem.
    from mcp.server import MCPServer
except ImportError:  # pragma: no cover - a missing optional dependency
    print(
        "The MCP SDK is not installed. It is an optional extra, because the rest\n"
        "of this package deliberately depends on almost nothing:\n\n"
        "    pip install -e '.[mcp]'\n",
        file=sys.stderr,
    )
    raise SystemExit(1)


# Loaded once at start-up. The corpus changes when a build runs, and a server
# holding a stale copy would quietly disagree with the site — so this is a
# restart, not a cache to invalidate.
# Built on first use rather than at import, so `--help`, the console-script
# shim and a stray import do not read the whole corpus off disk.
_CORPUS: queries.Corpus | None = None


def corpus() -> queries.Corpus:
    global _CORPUS
    if _CORPUS is None:
        _CORPUS = queries.Corpus()
    return _CORPUS


server = MCPServer(
    "ao-commons-knowledge-graph",
    instructions=(
        "The AO Commons research library: a taxonomy of agentic-organization "
        "research, the records filed under it, the people who wrote them, and "
        "machine-drafted claims with the sentence each came from.\n\n"
        "Two things to hold onto when using it. Topic tags are a first pass "
        "unless a record says it was reviewed, and claims are a model's reading "
        "of a quoted sentence until a person has verified them — so prefer the "
        "quote to the paraphrase, and say which you are relying on. Call "
        "`coverage` first if you need to know how much of this is checked."
    ),
)


def as_text(payload) -> str:
    """MCP carries text. JSON keeps the structure a caller needs to filter on."""
    return json.dumps(payload, ensure_ascii=False, indent=2)


@server.tool()
def coverage() -> str:
    """How much of the library has been checked by a person, and how much has not.

    Worth calling before relying on anything else: it says how many records
    have been reviewed and how many claims verified, which is what decides how
    much weight the other answers can carry.
    """
    return as_text(queries.coverage(corpus()))


@server.tool()
def search_topics(term: str, limit: int = 10) -> str:
    """Find topics in the 103-code taxonomy by word, including known aliases.

    Aliases matter here: "MARL" finds the multi-agent reinforcement learning
    topic even though those words are not in its title.
    """
    return as_text(queries.search_topics(corpus(), term, limit))


@server.tool()
def get_topic(code: str) -> str:
    """One topic: its place in the tree, its children, and what is filed under it.

    Records filed directly under the code are separated from those filed under
    its children, because "nothing here" and "nothing below here" are different
    facts about a branch.
    """
    return as_text(queries.get_topic(corpus(), code))


@server.tool()
def who_found(subject: str = "", method: str = "", claim_type: str = "",
              limit: int = 20) -> str:
    """Who has shown or argued something about `subject`, working via `method`.

    Two questions asked of different claims and joined through the paper.
    The subject is a tag on a finding or a position — what was shown or
    argued. The method is a tag on a method claim in the same paper — how
    it was done. "What has been found about generalization to unfamiliar
    partners, by people testing against held-out background populations" is
    one query, not two searches and a manual intersection.

    `claim_type` narrows to findings or to positions; left empty it returns
    both and nothing else, because background and limitation are how you
    judge an answer rather than what you were asking for. `get_statement`
    returns those alongside any claim.

    Concepts are one vocabulary, not one per claim type. Eight of the
    seventeen terms in use already sit on more than one type — the same term
    names a technique on a method and a subject on a finding — and the
    claim's type says which role it is playing.
    """
    from .claims import by_subject_and_method

    found = by_subject_and_method(
        corpus().claims, subject=subject, method=method,
        claim_type=claim_type or "")
    return as_text({
        "asked": {"subject": subject, "method": method, "type": claim_type or "primary"},
        "matches": [
            {
                "id": hit["claim"].id,
                "text": hit["claim"].text,
                "type": hit["claim"].claim_type.value,
                "paper": hit["paper"],
                "concepts": hit["claim"].concept_tags,
                "verified": hit["claim"].review_status.value != "unreviewed",
                "method_statements": [
                    {"text": m.text, "concepts": m.concept_tags} for m in hit["via"]
                ],
            }
            for hit in found[:limit]
        ],
    })


@server.tool()
def get_statement(claim_id: str, with_context: bool = True) -> str:
    """One claim, its source sentence, and the context needed to judge it.

    Findings and positions are what the library is asked for — what has been
    shown, and what has been argued. Background, method and limitation are
    how you decide what a finding is worth once you have it, so they travel
    with it rather than being returned as peers in a search.

    Also returns the relations this claim is an end of, with the
    reasoning behind each. Every one is inferred and most are currently a
    machine's draft; the response says which.
    """
    from .claims import context_for, load_claim_relations, load_claims

    claims = load_claims()
    by_id = {c.id: c for c in claims}
    claim = by_id.get(claim_id)
    if not claim:
        return as_text({"error": f"no claim {claim_id!r}"})

    def brief(c) -> dict:
        return {
            "id": c.id, "text": c.text, "type": c.claim_type.value,
            "primary": c.claim_type.is_primary,
            "attribution": c.attribution.value,
            "attributed_to": c.attributed_to or "",
            "concepts": c.concept_tags,
            "quote": c.quote,
            "from": c.extracted_from,
            "verified": c.review_status.value != "unreviewed",
        }

    payload = {"claim": brief(claim), "of_paper": claim.resource_id}
    if with_context:
        payload["context"] = [brief(c) for c in context_for(claim, claims)]
    payload["relations"] = [
        {"relation": r.relation.value,
         "direction": "from this" if r.source_id == claim_id else "to this",
         "other": (by_id[r.target_id if r.source_id == claim_id else r.source_id].text),
         "because": r.source_location,
         "asserted_by": r.extraction_method}
        for r in load_claim_relations(claims=claims)
        if claim_id in (r.source_id, r.target_id)
    ]
    return as_text(payload)


@server.tool()
def search_concepts(term: str = "", unused: bool = False, limit: int = 20) -> str:
    """Search the claim vocabulary — what a claim can be tagged with.

    Different from `search_topics`. A topic is a shelf a record is filed on,
    103 of them. A concept is what a claim argues about, 523 of them, and
    it is the thing that decides which claims can ever be proposed as
    related to each other: two claims sharing a concept become a candidate
    pair, and two claims with no concept in common never meet.

    Which makes this the tool to reach for before adding a term. The one
    failure mode a vocabulary has is silent — two labels for one idea break
    nothing and quietly halve the relations either would have proposed — so
    the question worth asking first is always whether the idea is already
    here under another name.

    `unused` lists concepts no claim carries. Most of the 523 are unused:
    514 were inherited from the taxonomy's own subpoints and only a handful
    have met a claim yet.
    """
    from .concepts import load_vocabulary, similar_terms, usage

    vocabulary = load_vocabulary()
    counts = usage(corpus().claims, vocabulary)

    if unused:
        found = [c for c in vocabulary.concepts.values() if not counts.get(c.id)]
    elif term:
        found = [c for c in vocabulary.search(term)]
        # A near-miss is the answer to "is this already here", so surface it
        # even when the words do not overlap.
        found += [c for _, c in similar_terms(term, vocabulary) if c not in found]
    else:
        found = [c for c in vocabulary.concepts.values() if counts.get(c.id)]

    return as_text({
        "vocabulary_size": len(vocabulary),
        "carrying_a_statement": sum(1 for n in counts.values() if n),
        "matches": [
            {"id": c.id, "label": c.label, "topics": list(c.topics),
             "origin": c.origin, "claims": counts.get(c.id, 0)}
            for c in found[:limit]
        ],
    })


@server.tool()
def search_records(term: str, limit: int = 10) -> str:
    """Find papers, tools and deployments by title, author or abstract."""
    return as_text(queries.search_records(corpus(), term, limit))


@server.tool()
def get_record(record_id: str) -> str:
    """One record in full, with every claim drawn from it and its source sentence."""
    return as_text(queries.get_record(corpus(), record_id))


@server.tool()
def get_claims(record: str = "", claim_type: str = "", only_unverified: bool = False,
               limit: int = 50) -> str:
    """Claims drawn from the corpus, each with the sentence it was read from.

    `claim_type` is one of finding, method, definition, limitation, gap, position,
    background.
    A finding is something the work reports observing; a position is an
    argument offered without evidence in that work, and conflating the two is
    how a graph comes to report that something has been shown when it was only
    argued.
    """
    return as_text(queries.get_claims(
        corpus(), record=record or None, claim_type=claim_type or None,
        only_unverified=only_unverified, limit=limit,
    ))


@server.tool()
def tools_for(need: str, limit: int = 8) -> str:
    """What the library holds that bears on a builder's problem.

    Ask it in the builder's words — "stop an agent overspending", "approve an
    action before it runs", "audit what an agent did". It resolves through the
    taxonomy rather than by product category, and returns the tools filed on
    those branches with what oversight each ships, the research on the same
    branches, and anything from the mirrored builder-tooling list that nobody
    here has assessed.

    It does not recommend. Nothing in this corpus has been reviewed yet, and
    most tools are unprofiled; a ranked answer would be confident about
    unchecked parts.
    """
    return as_text(queries.tools_for(corpus(), need, limit))


@server.tool()
def get_author(name: str) -> str:
    """A person, what the library holds by them, and who they wrote it with.

    Matched allowing for initials and accents, so "joel z leibo" finds
    "Joel Z. Leibo".
    """
    return as_text(queries.get_author(corpus(), name))


@server.tool()
def related_records(record_id: str, limit: int = 10) -> str:
    """What a record connects to, with the basis of each connection named.

    Citations are read from reference lists. Shared-reference scores are
    computed by this project as bibliographic coupling and are not a claim by
    either paper about the other; the response says so.
    """
    return as_text(queries.related_records(corpus(), record_id, limit))


@server.tool()
def agenda(stream: str = "") -> str:
    """The AO Commons research agenda, and what the library holds for each part of it.

    Without `stream`: every research stream with its open problems, which of
    the library's own questions each problem meets, and how much of each
    stream's reading list has been read down to claims. A problem with no
    question is one no paper in the library asks yet — the gap, stated.

    With `stream` (an id like `stream:field-infrastructure`, or a word from
    its name): that stream alone, with every linked question's claims — the
    ones asking it and the ones bearing on its answer, each with its quote.
    Links from problems to questions, and from claims to questions, were drafted
    by a model and are unconfirmed unless a record says otherwise.
    """
    return as_text(queries.agenda(corpus(), stream))


def main() -> None:
    """Entry point for `aokg-mcp`, and for running the module directly."""
    server.run()


if __name__ == "__main__":
    main()
