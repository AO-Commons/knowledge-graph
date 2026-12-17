#!/usr/bin/env python3
"""Finish a reading: the mechanical half of what a new claims file needs.

    python3 scripts/finish_reading.py resource:arxiv:2603.10028
    python3 scripts/finish_reading.py --from /tmp/reading.json

A reading writes one claims file. Three other things have to agree with it
before the suite passes, and none of them is a judgment:

- **The record says what was read.** A reading only happens over arXiv full
  text, so a record with claims and `text_coverage: unknown` becomes
  `full-text`. A reviewer judging claims needs to know they came from the
  whole paper rather than its abstract.
- **Every concept tag resolves.** The reader may propose a tag the vocabulary
  does not hold. One too close to an existing term is retagged to that term,
  which is the loader's own rule ("use the existing one"), and said so in
  the output. The rest are added to `taxonomy/concepts-extra.yml` marked as
  the reader's proposal, so a person reviewing the reading reviews them too.
- **`data/concepts.json` is rebuilt,** since it is generated from the claims.

What it does not do is the judgment half: a `gap` claim still has to be
placed under a question in `data/questions.yml` by somebody reading it, and
the suite says which until that is done.
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from ao_commons_kg.concepts import load_vocabulary, similar_terms, slug  # noqa: E402

EXTRAS = REPO / "taxonomy" / "concepts-extra.yml"
CLAIMS = REPO / "data" / "claims"
RESOURCES = REPO / "data" / "resources"
DUMP = dict(sort_keys=False, allow_unicode=True, width=88)


def _file(resource_id: str, folder: pathlib.Path) -> pathlib.Path:
    return folder / (resource_id.removeprefix("resource:").replace(":", "-") + ".yml")


def mark_read(resource_id: str) -> bool:
    path = _file(resource_id, RESOURCES)
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    if record.get("text_coverage") not in (None, "unknown"):
        return False
    record["text_coverage"] = "full-text"
    path.write_text(yaml.safe_dump(record, **DUMP), encoding="utf-8")
    return True


def _label(tag: str) -> str:
    words = tag.replace("-", " ")
    return words[:1].upper() + words[1:]


def resolve_tags(resource_id: str, title: str, today: str) -> dict:
    """Retag near-duplicates to the existing term; add the rest as proposals."""
    claims_path = _file(resource_id, CLAIMS)
    doc = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    vocabulary = load_vocabulary()
    known = set(vocabulary.concepts)
    unknown = sorted({t for c in doc["claims"] for t in c.get("concept_tags") or []} - known)

    retag: dict[str, str] = {}
    added: list[str] = []
    extras_text = EXTRAS.read_text(encoding="utf-8")
    new_entries = []
    for tag in unknown:
        close = similar_terms(_label(tag), vocabulary)
        if close:
            retag[tag] = close[0][1].id
            continue
        label = _label(tag)
        if slug(label) != tag:
            label = tag.replace("-", " ")
        new_entries.append({
            "id": tag, "label": label, "topics": [], "origin": "claim",
            "note": (f"Proposed by the model reading {title} on {today}. The label "
                     "is the reader's, and unreviewed until somebody checks the "
                     "reading's claims."),
            "added": today,
        })
        added.append(tag)

    if retag:
        for claim in doc["claims"]:
            tags = claim.get("concept_tags") or []
            claim["concept_tags"] = list(dict.fromkeys(retag.get(t, t) for t in tags))
        claims_path.write_text(yaml.safe_dump(doc, **DUMP), encoding="utf-8")

    if new_entries:
        block = yaml.safe_dump(new_entries, **DUMP)
        block = "\n".join("  " + line if line else line for line in block.splitlines())
        EXTRAS.write_text(extras_text.rstrip() + "\n\n" + block + "\n", encoding="utf-8")
        load_vocabulary()   # refuses a collision now, where a person is looking

    return {"retagged": retag, "added": added}


def rebuild_concepts() -> None:
    from build_concepts import OUTPUT, build
    OUTPUT.write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")


def finish(resource_id: str, *, today: str | None = None) -> dict:
    today = today or datetime.date.today().isoformat()
    record = yaml.safe_load(_file(resource_id, RESOURCES).read_text(encoding="utf-8"))
    out = {"resource_id": resource_id, "marked_read": mark_read(resource_id)}
    out.update(resolve_tags(resource_id, record["title"], today))
    rebuild_concepts()
    return out


def describe(result: dict) -> str:
    lines = []
    if result["marked_read"]:
        lines.append("Marked the record `text_coverage: full-text`.")
    if result["retagged"]:
        lines.append("Concept tags retagged to an existing near-identical term: "
                     + ", ".join(f"`{a}` → `{b}`" for a, b in result["retagged"].items()))
    if result["added"]:
        lines.append("Concept tags added to the vocabulary as the reader's proposals, "
                     "to review with the claims: "
                     + ", ".join(f"`{t}`" for t in result["added"]))
    return "\n".join(lines) or "Nothing to finish."


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("resource_id", nargs="?")
    parser.add_argument("--from", dest="reading", type=pathlib.Path,
                        help="the reading.json read_paper.py wrote")
    parser.add_argument("--today")
    args = parser.parse_args(argv)
    resource_id = args.resource_id or json.loads(args.reading.read_text())["resource_id"]
    print(describe(finish(resource_id, today=args.today)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
