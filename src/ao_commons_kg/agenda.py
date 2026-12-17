"""The research agenda, and where the corpus meets it.

`data/agenda.yml` holds the research streams and the open problems AO Commons
has published for each, linked to the corpus's own questions. This module
reads it, refuses anything that does not resolve, and builds the view the
website and the MCP server read: stream, then problem, then question, then
the claims asking it and the claims bearing on its answer, with every count
taken from the corpus at build time rather than typed in.

A view, not a layer. Streams and problems are not graph nodes and never
appear in a release: the agenda is a plan, the graph is a library, and a plan
that became part of the library would change every time the people setting it
changed their minds. What the view adds is the join — which of the agenda's
problems the corpus has any paper asking, and which it has none for.

Reproducible like a release: no clock reads, no unordered iteration reaching
the output. The date in the output is the agenda's own `as_of`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import yaml

from .models import RelationType

REPO = Path(__file__).resolve().parent.parent.parent
DEFAULT_AGENDA = REPO / "data" / "agenda.yml"
DEFAULT_CURATED = REPO / "data" / "curated.yml"


class AgendaError(ValueError):
    """An agenda file that cannot be trusted as written."""


def load_agenda(path: str | Path = DEFAULT_AGENDA, *,
                questions: Iterable | None = None,
                curated_streams: Iterable[str] | None = None) -> dict:
    """Read the agenda, refusing any link that does not resolve.

    Pass `questions` and every question a problem names must exist; pass
    `curated_streams` and every stream's reading list must be one curated.yml
    holds. A link to nothing would render as coverage the corpus does not
    have, which is the one mistake this file must not make.
    """
    path = Path(path)
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    known_questions = {q.id for q in questions} if questions is not None else None
    known_curated = set(curated_streams) if curated_streams is not None else None
    themes = list(payload.get("themes") or [])

    seen: set[str] = set()
    for s_index, stream in enumerate(payload.get("streams") or [], start=1):
        where = f"{path.name} stream {s_index}"
        for required in ("id", "name", "theme"):
            if not stream.get(required):
                raise AgendaError(f"{where}: missing `{required}`")
        _unique(stream["id"], "stream:", where, seen)
        if stream["theme"] not in themes:
            raise AgendaError(f"{where}: theme {stream['theme']!r} is not one of {themes}")
        curated = stream.get("curated")
        if curated and known_curated is not None and curated not in known_curated:
            raise AgendaError(
                f"{where}: curated stream {curated!r} is not in curated.yml — "
                "renamed there, or never added")

        problems = stream.get("problems") or []
        if not problems:
            raise AgendaError(f"{where}: a stream with no problems is a heading, not an agenda")
        for p_index, problem in enumerate(problems, start=1):
            at = f"{where}, problem {p_index}"
            for required in ("id", "text"):
                if not problem.get(required):
                    raise AgendaError(f"{at}: missing `{required}`")
            _unique(problem["id"], "problem:", at, seen)
            if not str(problem["text"]).rstrip().endswith("?"):
                raise AgendaError(f"{at}: a problem is phrased as a question")
            linked: set[str] = set()
            for l_index, link in enumerate(problem.get("questions") or [], start=1):
                here = f"{at}, link {l_index}"
                qid = link.get("question")
                if not qid:
                    raise AgendaError(f"{here}: missing `question`")
                if not link.get("because"):
                    raise AgendaError(
                        f"{here}: missing `because` — no paper says its question "
                        "is an instance of this problem, so somebody decided, "
                        "and the reason is what a reader checks")
                if known_questions is not None and qid not in known_questions:
                    raise AgendaError(f"{here}: {qid!r} is not a question we hold")
                if qid in linked:
                    raise AgendaError(f"{here}: {qid!r} is linked twice")
                linked.add(qid)
    return payload


def _unique(identifier: str, prefix: str, where: str, seen: set[str]) -> None:
    if not str(identifier).startswith(prefix):
        raise AgendaError(f"{where}: id must start with {prefix!r}")
    if identifier in seen:
        raise AgendaError(f"{where}: duplicate id {identifier!r}")
    seen.add(identifier)


def curated_streams(path: str | Path = DEFAULT_CURATED) -> dict[str, list[str]]:
    """Each curated stream's name and the records on its reading list."""
    path = Path(path)
    if not path.exists():
        return {}
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {s["name"]: list(s.get("records") or []) for s in doc.get("streams") or []}


def build(agenda: dict, *, questions, edges, claims, resources,
          curated: dict[str, list[str]]) -> dict:
    """The agenda with the corpus joined in. Plain data, sorted, no clock.

    Per question, the claims that ask it and the claims bearing on its
    answer, kept in two lists because they are two judgments. Per stream, the
    reading list's size and how much of it has been read down to claims —
    the number that says where reading would do the most good.
    """
    claims = list(claims)
    by_claim = {c.id: c for c in claims}
    by_resource = {r.id: r for r in resources}
    read: dict[str, int] = {}
    for claim in claims:
        read[claim.resource_id] = read.get(claim.resource_id, 0) + 1

    asking: dict[str, list] = {q.id: [] for q in questions}
    towards: dict[str, list] = {q.id: [] for q in questions}
    for edge in edges:
        bucket = {RelationType.ADDRESSES: asking,
                  RelationType.BEARS_ON: towards}.get(edge.relation)
        if bucket is None or edge.target_id not in bucket or edge.source_id not in by_claim:
            continue
        bucket[edge.target_id].append((edge.source_id, edge.source_location or ""))

    cited: set[str] = set()

    def claim_out(claim_id: str, because: str) -> dict:
        claim = by_claim[claim_id]
        cited.add(claim.resource_id)
        return {
            "id": claim.id,
            "record": claim.resource_id,
            "kind": getattr(claim.claim_type, "value", claim.claim_type),
            "text": claim.text,
            "quote": claim.quote,
            "because": " ".join(because.split()),
            "checked": bool(getattr(claim, "verdict", None)),
        }

    question_out: dict[str, dict] = {}
    for question in sorted(questions, key=lambda q: q.id):
        ask = sorted(asking[question.id])
        bear = sorted(towards[question.id])
        question_out[question.id] = {
            "text": question.text,
            "note": " ".join((question.note or "").split()),
            "status": question.status,
            "asserted_by": question.asserted_by or "",
            "asked_by": [claim_out(c, b) for c, b in ask],
            "evidence": [claim_out(c, b) for c, b in bear],
            "papers_asking": len({by_claim[c].resource_id for c, _ in ask}),
            "papers_bearing": len({by_claim[c].resource_id for c, _ in bear}),
        }

    streams_out = []
    for stream in agenda.get("streams") or []:
        reading = sorted(curated.get(stream.get("curated") or "", []))
        held = [r for r in reading if r in by_resource]
        problems_out = []
        for problem in stream["problems"]:
            problems_out.append({
                "id": problem["id"],
                "text": " ".join(str(problem["text"]).split()),
                "questions": [{"id": link["question"],
                               "because": " ".join(str(link["because"]).split())}
                              for link in problem.get("questions") or []],
            })
        linked = sorted({q["id"] for p in problems_out for q in p["questions"]})
        streams_out.append({
            "id": stream["id"],
            "name": stream["name"],
            "about": stream.get("about") or "",
            "theme": stream["theme"],
            "curated": stream.get("curated") or "",
            "problems": problems_out,
            "coverage": {
                "problems": len(problems_out),
                "problems_with_a_question": sum(1 for p in problems_out if p["questions"]),
                "questions": len(linked),
                "reading_list": len(reading),
                "reading_list_held": len(held),
                "reading_list_read": sum(1 for r in held if r in read),
                "claims_from_reading_list": sum(read.get(r, 0) for r in held),
            },
        })
        cited.update(held)

    records_out = {}
    for rid in sorted(cited):
        record = by_resource.get(rid)
        if record is None:
            continue
        records_out[rid] = {
            "title": record.title,
            "year": (record.published_at or "")[:4],
            "url": record.url or (f"https://doi.org/{record.doi}" if record.doi else ""),
            "claims": read.get(rid, 0),
        }

    return {
        "source": agenda.get("source", ""),
        "as_of": str(agenda.get("as_of", "")),
        "asserted_by": agenda.get("asserted_by", ""),
        "links_asserted_by": agenda.get("links_asserted_by", ""),
        "themes": list(agenda.get("themes") or []),
        "streams": streams_out,
        "questions": question_out,
        "records": records_out,
        "counts": {
            "streams": len(streams_out),
            "problems": sum(s["coverage"]["problems"] for s in streams_out),
            "problems_with_a_question": sum(
                s["coverage"]["problems_with_a_question"] for s in streams_out),
            "questions": len(question_out),
            "questions_on_the_agenda": len({q["id"] for s in streams_out
                                            for p in s["problems"] for q in p["questions"]}),
        },
    }


def load_and_build(path: str | Path = DEFAULT_AGENDA, *, curated_path=DEFAULT_CURATED,
                   claims=None, resources=None) -> dict:
    """Everything `build` needs, read from the repository's own files."""
    from .claims import load_claims
    from .questions import load_questions
    from .resources import load_resources

    claims = list(load_claims()) if claims is None else list(claims)
    resources = list(load_resources()) if resources is None else list(resources)
    questions, edges = load_questions(claims=claims)
    curated = curated_streams(curated_path)
    agenda = load_agenda(path, questions=questions, curated_streams=curated)
    return build(agenda, questions=questions, edges=edges, claims=claims,
                 resources=resources, curated=curated)
