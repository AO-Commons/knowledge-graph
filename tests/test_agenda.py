"""The research agenda: what it must refuse, and what the published join holds."""

from __future__ import annotations

import json

import pytest
import yaml

from ao_commons_kg.agenda import (
    DEFAULT_AGENDA, AgendaError, curated_streams, load_agenda, load_and_build,
)
from ao_commons_kg.claims import load_claims
from ao_commons_kg.questions import load_questions


def write(tmp_path, payload):
    path = tmp_path / "agenda.yml"
    path.write_text(yaml.safe_dump(payload, allow_unicode=True), encoding="utf-8")
    return path


def minimal(**problem_over):
    problem = {"id": "problem:x", "text": "Does it hold?",
               "questions": [{"question": "question:capability-measurement-transfer",
                              "because": "the same question"}]}
    problem.update(problem_over)
    return {"themes": ["T"], "streams": [{
        "id": "stream:s", "name": "S", "theme": "T", "curated": None,
        "problems": [problem]}]}


@pytest.fixture(scope="module")
def corpus_questions():
    questions, _ = load_questions(claims=list(load_claims()))
    return questions


# --- refusals --------------------------------------------------------------

def test_the_real_agenda_resolves(corpus_questions):
    """Every question it names is held and every reading list exists."""
    payload = load_agenda(questions=corpus_questions,
                          curated_streams=curated_streams())
    assert payload["streams"]


def test_a_link_with_no_reason_is_refused(tmp_path):
    path = write(tmp_path, minimal(questions=[
        {"question": "question:capability-measurement-transfer"}]))
    with pytest.raises(AgendaError, match="missing `because`"):
        load_agenda(path)


def test_a_link_to_a_question_we_do_not_hold_is_refused(tmp_path, corpus_questions):
    path = write(tmp_path, minimal(questions=[
        {"question": "question:nothing-like-this", "because": "x"}]))
    with pytest.raises(AgendaError, match="not a question we hold"):
        load_agenda(path, questions=corpus_questions)


def test_a_reading_list_that_does_not_exist_is_refused(tmp_path):
    payload = minimal()
    payload["streams"][0]["curated"] = "A stream curated.yml never had"
    with pytest.raises(AgendaError, match="not in curated.yml"):
        load_agenda(write(tmp_path, payload), curated_streams=curated_streams())


def test_a_problem_must_be_a_question(tmp_path):
    with pytest.raises(AgendaError, match="phrased as a question"):
        load_agenda(write(tmp_path, minimal(text="It holds.")))


def test_duplicate_ids_are_refused(tmp_path):
    payload = minimal()
    payload["streams"][0]["problems"].append(dict(payload["streams"][0]["problems"][0]))
    with pytest.raises(AgendaError, match="duplicate id"):
        load_agenda(write(tmp_path, payload))


def test_an_unknown_theme_is_refused(tmp_path):
    payload = minimal()
    payload["streams"][0]["theme"] = "Elsewhere"
    with pytest.raises(AgendaError, match="theme"):
        load_agenda(write(tmp_path, payload))


def test_a_problem_with_no_question_is_allowed(tmp_path):
    """It says no paper here asks it yet, which is the point of showing it."""
    load_agenda(write(tmp_path, minimal(questions=[])))


# --- the published join ----------------------------------------------------

@pytest.fixture(scope="module")
def built():
    return load_and_build()


def test_the_build_is_reproducible(built):
    """No clock and no unordered iteration: same inputs, same bytes."""
    again = load_and_build()
    assert json.dumps(built, sort_keys=False) == json.dumps(again, sort_keys=False)


def test_asking_and_bearing_are_kept_in_two_lists(built):
    for qid, question in built["questions"].items():
        asking = {c["id"] for c in question["asked_by"]}
        bearing = {c["id"] for c in question["evidence"]}
        assert asking, f"{qid}: a question must have a claim asking it"
        assert not asking & bearing, f"{qid}: a claim both asks and bears on it"
        assert all(c["kind"] == "gap" for c in question["asked_by"])
        assert all(c["kind"] != "gap" for c in question["evidence"])


def test_every_record_named_is_described(built):
    named = {c["record"] for q in built["questions"].values()
             for c in q["asked_by"] + q["evidence"]}
    assert named <= set(built["records"])


def test_counts_add_up(built):
    c = built["counts"]
    assert c["streams"] == len(built["streams"])
    assert c["problems"] == sum(len(s["problems"]) for s in built["streams"])
    assert 0 < c["problems_with_a_question"] <= c["problems"]
    for stream in built["streams"]:
        cov = stream["coverage"]
        assert cov["reading_list_read"] <= cov["reading_list_held"] <= cov["reading_list"]


def test_the_problems_are_the_published_ones():
    """Copied word for word from aocommons.org/research; a paraphrase here
    would put words in AO Commons' mouth on its own agenda."""
    payload = yaml.safe_load(DEFAULT_AGENDA.read_text(encoding="utf-8"))
    assert payload["source"] == "https://aocommons.org/research"
    texts = [p["text"] for s in payload["streams"] for p in s["problems"]]
    assert len(texts) == len(set(texts)) == 44
