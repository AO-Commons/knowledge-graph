"""Finishing a reading: the mechanical half, done without a judgment."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import finish_reading  # noqa: E402


def _setup(tmp_path, monkeypatch, tags, coverage="unknown"):
    resources = tmp_path / "resources"
    claims = tmp_path / "claims"
    resources.mkdir()
    claims.mkdir()
    record = {"id": "resource:arxiv:0000.00001", "title": "A paper",
              "resource_type": "preprint", "text_coverage": coverage}
    (resources / "arxiv-0000.00001.yml").write_text(yaml.safe_dump(record))
    doc = {"resource_id": record["id"],
           "claims": [{"id": "claim:arxiv:0000.00001:1", "text": "t",
                       "concept_tags": tags}]}
    (claims / "arxiv-0000.00001.yml").write_text(yaml.safe_dump(doc))
    extras = tmp_path / "concepts-extra.yml"
    extras.write_text((REPO / "taxonomy" / "concepts-extra.yml").read_text(encoding="utf-8"))
    monkeypatch.setattr(finish_reading, "RESOURCES", resources)
    monkeypatch.setattr(finish_reading, "CLAIMS", claims)
    monkeypatch.setattr(finish_reading, "EXTRAS", extras)
    import ao_commons_kg.concepts as concepts
    real = concepts.load_vocabulary
    monkeypatch.setattr(finish_reading, "load_vocabulary",
                        lambda: real(extra_path=extras))
    return resources, claims, extras


def test_a_read_record_says_it_was_read_in_full(tmp_path, monkeypatch):
    resources, _, _ = _setup(tmp_path, monkeypatch, [])
    assert finish_reading.mark_read("resource:arxiv:0000.00001")
    record = yaml.safe_load((resources / "arxiv-0000.00001.yml").read_text())
    assert record["text_coverage"] == "full-text"


def test_a_coverage_somebody_set_is_left_alone(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, [], coverage="abstract-only")
    assert not finish_reading.mark_read("resource:arxiv:0000.00001")


def test_a_new_tag_joins_the_vocabulary_as_a_proposal(tmp_path, monkeypatch):
    _, _, extras = _setup(tmp_path, monkeypatch, ["wholly-novel-quibble-about-ledgers"])
    out = finish_reading.resolve_tags("resource:arxiv:0000.00001", "A paper", "2026-12-18")
    assert out["added"] == ["wholly-novel-quibble-about-ledgers"]
    entry = next(c for c in yaml.safe_load(extras.read_text())["concepts"]
                 if c["id"] == "wholly-novel-quibble-about-ledgers")
    assert "Proposed by the model reading A paper" in entry["note"]


def test_a_near_duplicate_is_retagged_to_the_existing_term(tmp_path, monkeypatch):
    """The loader's own rule: two names for one idea, use the existing one."""
    _, claims, _ = _setup(tmp_path, monkeypatch, ["dynamic-evaluations"])
    out = finish_reading.resolve_tags("resource:arxiv:0000.00001", "A paper", "2026-12-18")
    assert out["retagged"] == {"dynamic-evaluations": "dynamic-evaluation"}
    doc = yaml.safe_load((claims / "arxiv-0000.00001.yml").read_text())
    assert doc["claims"][0]["concept_tags"] == ["dynamic-evaluation"]
