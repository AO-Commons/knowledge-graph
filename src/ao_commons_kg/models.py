"""The three node families and the edges between them.

Deliberately small. V1 has Resource, Topic, and one generic Entity — not a
node type per concept. Adding a fourth node family should require showing
that a real query cannot be answered without it.

IDs are strings with a type prefix (`topic:2.2.2`, `resource:openalex:W123`)
and are stable across releases, independent of whatever database happens to
be storing them. That independence is what makes the JSONL export a usable
product rather than a dump.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass, field
from datetime import date
from enum import Enum
from typing import Any

from .facets import validate as validate_facets

TOPIC_CODE = re.compile(r"^\d+(\.\d+)*$")


class UsageMode(str, Enum):
    """How a topic is meant to be applied.

    Most topics are navigation shelves. Section 11's failure topics are a
    coding scheme: an incident normally carries several of them at once, and
    forcing a single choice would lose the thing that makes the section
    useful.
    """

    NAVIGATION = "navigation"
    CODING_SCHEME = "coding_scheme"


class TopicStatus(str, Enum):
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    """Codes are never reused or renumbered — a deprecated topic keeps its
    code forever so old tags stay resolvable."""


class ReviewStatus(str, Enum):
    """Whether a record's taxonomy tags and facets have been checked.

    Published deliberately, because it changes what a reader should do with a
    result. A first-pass tag assigned from a title is a navigational aid; a
    reviewed one is a claim AO Commons is making. Presenting them identically
    would overstate the corpus.

    `unreviewed` is the default and the honest state of most of the corpus.
    A record moves to `reviewed` only when a named human has checked it —
    an AI pass, however careful, does not promote a record. `machine-checked`
    exists so that a careful AI pass can still be reported as what it is,
    rather than being rounded down to "nobody looked" or up to "reviewed".
    """

    UNREVIEWED = "unreviewed"
    MACHINE_CHECKED = "machine-checked"
    """Mechanically verified and not reviewed. For a claim it means the
    reading gates passed — the quote was found verbatim in the source, the
    claim is about the field rather than the instrument, attribution is
    stated, and every tag resolves.

    It is a real signal and it is not review. Reporting the two as one number
    would be the overstatement this enum exists to prevent; reporting only
    review says nothing was checked at all, which is equally untrue and is
    what "0 reviewed" looked like. A verdict from a named human is the only
    thing that reaches `reviewed`."""
    NEEDS_REVIEW = "needs-review"
    """Actively suspected wrong — a stronger claim than 'not yet looked at',
    and the queue a reviewer should work from first."""
    REVIEWED = "reviewed"
    DISPUTED = "disputed"
    """Someone contested the classification and it has not been settled."""


class ConfidenceClass(str, Enum):
    """Where an edge came from.

    The distinction is the point: a reader must be able to tell a citation
    read out of scholarly metadata from a relationship a model inferred. Any
    edge that isn't deterministic carries this, plus enough provenance to go
    back to the source text.
    """

    EXTRACTED = "EXTRACTED"
    INFERRED = "INFERRED"
    AMBIGUOUS = "AMBIGUOUS"


class RelationType(str, Enum):
    # Deterministic — from scholarly metadata, not reading.
    CITES = "CITES"
    TAGGED_WITH = "TAGGED_WITH"
    PARENT_OF = "PARENT_OF"
    # Computed, with a named method and a score.
    SIMILAR_TO = "SIMILAR_TO"
    # Read from the source or inferred; always carries provenance.
    MAKES_CLAIM = "MAKES_CLAIM"
    """A resource to something it says. Added with the reading that
    populates it — the relation types below have sat here unpopulated since the
    first release, and a vocabulary that promises edges the graph does not have
    is worse than a smaller one."""
    ABOUT = "ABOUT"
    """A claim to the entity or topic it concerns."""
    DISCUSSES = "DISCUSSES"
    PROPOSES = "PROPOSES"
    EVALUATES = "EVALUATES"
    IMPLEMENTS = "IMPLEMENTS"
    DESCRIBES_FAILURE_OF = "DESCRIBES_FAILURE_OF"
    BELONGS_TO_TOPIC = "BELONGS_TO_TOPIC"
    RELATED_TO = "RELATED_TO"
    EXTENDS = "EXTENDS"
    # Claim to claim. Named after CiTO (Shotton, 2010) rather than invented,
    # so the edges mean what a reader outside this project expects and the
    # edge cases were argued about by somebody else first. Four, not CiTO's
    # forty — "a dozen relationship types, not fifty".
    SUPPORTS = "SUPPORTS"
    """cito:supports — this claim is evidence for that one."""
    DISAGREES_WITH = "DISAGREES_WITH"
    """cito:disagreesWith — the two cannot both hold as stated."""
    QUALIFIES = "QUALIFIES"
    """cito:qualifies — narrows or conditions the other, without denying it."""
    EXTENDS_CLAIM = "EXTENDS_CLAIM"
    """cito:extends — takes the other further, or generalizes it."""
    # Claim to question. MIRA's name, like the four above are CiTO's: a
    # shared schema for research graphs had already named this edge, and
    # adopting their word for a layer we had not built cost nothing.
    ADDRESSES = "ADDRESSES"
    """mira:addresses — this claim asks that open question: a `gap` that is
    one instance of it."""
    BEARS_ON = "BEARS_ON"
    """This claim is something a researcher answering that question needs to
    read: a result that would move the answer, an argument for one, or a
    boundary on where one holds. Kept apart from ADDRESSES because asking a
    question and bearing on its answer are different claims about a claim,
    and the two must never look alike."""
    # Record to organization. Read off the record's own affiliation data
    # rather than inferred, which is why it is not in CLAIM_RELATIONS and
    # carries EXTRACTED.
    AFFILIATED_WITH = "AFFILIATED_WITH"
    """This person was at that organization when a record they wrote was
    written. An affiliation belongs to a person, not to a paper: the paper
    reaches the organization in one hop through its authors."""
    AUTHORED = "AUTHORED"
    """This person is on that record's byline."""


CLAIM_RELATIONS = frozenset({
    RelationType.SUPPORTS,
    RelationType.DISAGREES_WITH,
    RelationType.QUALIFIES,
    RelationType.EXTENDS_CLAIM,
})
"""Relations that hold between two claims. Every one is an inference — no
source states "claim A disagrees with claim B" — so each must carry a
confidence class and its reasoning, exactly like a drafted claim. An edge here
that looked deterministic would be asserting a judgment nobody made."""


QUESTION_RELATIONS = frozenset({RelationType.ADDRESSES, RelationType.BEARS_ON})
"""Relations that run from a claim to a question. Inferred, always: a paper
says a thing is unresolved, it does not say which question that is an instance
of. Somebody — or some model — read several claims and decided they were
asking the same thing, and that judgment carries a confidence class and its
reasoning exactly as a claim relation does."""


DETERMINISTIC_RELATIONS = frozenset(
    {RelationType.CITES, RelationType.PARENT_OF}
)
"""Edges read directly from structured metadata. Everything else must say
how confident it is and where it came from."""


def _drop_empty(payload: dict[str, Any]) -> dict[str, Any]:
    """Omit empty values so exported records stay readable.

    False and 0 are kept — `is_retracted: false` is a claim, whereas an empty
    list is just an absence.
    """
    return {
        key: value
        for key, value in payload.items()
        if value not in (None, "", [], {})
    }


@dataclass
class Topic:
    """One node of the taxonomy."""

    code: str
    title: str
    taxonomy_version: str
    parent_code: str | None = None
    top_level_section: str = ""
    description: str | None = None
    aliases: list[str] = field(default_factory=list)
    subpoints: list[str] = field(default_factory=list)
    """Unnumbered bullets sitting under a numbered topic in the source file.

    They are real content — often the most specific phrasing in the taxonomy,
    and exactly what a candidate-topic search should match on — but they carry
    no codes. Inventing codes for them would violate the rule that codes are
    stable identifiers, so they ride along on their parent instead."""
    usage_mode: UsageMode = UsageMode.NAVIGATION
    status: TopicStatus = TopicStatus.ACTIVE
    notes: str | None = None

    def __post_init__(self) -> None:
        if not TOPIC_CODE.match(self.code):
            raise ValueError(f"topic code {self.code!r} is not dotted-numeric")
        derived = self.code.rsplit(".", 1)[0] if "." in self.code else None
        if self.parent_code is None:
            self.parent_code = derived
        elif self.parent_code != derived:
            # The code *is* the hierarchy. A parent that disagrees with it
            # would make browsing and ancestor-rollup diverge.
            raise ValueError(
                f"topic {self.code}: parent_code {self.parent_code!r} "
                f"contradicts the code, which implies {derived!r}"
            )
        if not self.top_level_section:
            self.top_level_section = self.code.split(".", 1)[0]

    @property
    def id(self) -> str:
        return f"topic:{self.code}"

    @property
    def depth(self) -> int:
        return self.code.count(".")

    def ancestor_codes(self) -> list[str]:
        """Codes from the top-level section down to the immediate parent.

        Tagging a leaf implies relevance to everything above it, which is what
        makes browsing work without tagging every level by hand.
        """
        parts = self.code.split(".")
        return [".".join(parts[: i + 1]) for i in range(len(parts) - 1)]

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["id"] = self.id
        payload["usage_mode"] = self.usage_mode.value
        payload["status"] = self.status.value
        return _drop_empty(payload)


TRISTATE = frozenset({"yes", "no", "partial", "unknown"})


@dataclass
class ToolProfile:
    """The extra facts a tool carries that a paper does not.

    A nested object rather than ten more optional fields on Resource: papers
    outnumber tools and should not each carry an empty `self_hostable`.

    `agent_model` and `human_controls` are the fields worth the trouble. They
    record what shape of organization a tool makes possible and what oversight
    it actually ships — which is the question the research library exists to
    answer, asked of software instead of of literature.

    The yes/no/partial/unknown fields are tri-state rather than boolean so an
    unresearched tool is never silently recorded as proprietary.
    """

    agent_model: str | None = None
    human_controls: str | None = None
    maintainer: str | None = None
    open_source: str | None = None
    self_hostable: str | None = None
    model_agnostic: str | None = None
    status: str | None = None
    languages: list[str] = field(default_factory=list)
    protocols: list[str] = field(default_factory=list)
    used_by: list[str] = field(default_factory=list)
    """Slugs of autonomous organizations known to run on this tool — the
    cross-reference into the AO registry."""
    #: Which layer of an autonomous organization's stack the tool is. A
    #: judgment about the tool rather than its maker, so it lives here and not
    #: on the organization: Andon Labs runs AOs, and its Pion is a hosted
    #: platform. Set by hand; a model drafting a profile never sets it.
    layer: str | None = None

    LAYERS = frozenset({
        "control-plane",        # runs a company of agents: org chart, budgets, approvals (Paperclip)
        "hosted-platform",      # someone else runs the agents and their accounts for you (Pion)
        "collaboration-layer",  # where agents and people work together: channels, threads, shared work (Buzz, Raft)
        "dedicated-llm",        # a language model trained to work as the members of an organization of agents (Avalon-M1)
        "framework",            # a specification or blueprint for identifying, governing or holding agents accountable (Accountable Agents Framework)
    })

    def __post_init__(self) -> None:
        if self.layer is not None and self.layer not in self.LAYERS:
            raise ValueError(f"tool.layer is {self.layer!r}; expected one of {sorted(self.LAYERS)}")
        for name in ("open_source", "self_hostable", "model_agnostic"):
            value = getattr(self, name)
            if value is not None and value not in TRISTATE:
                raise ValueError(
                    f"tool.{name} is {value!r}; expected one of {sorted(TRISTATE)}"
                )

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty(asdict(self))


@dataclass
class Resource:
    """Something a researcher may want to read or use.

    Papers, preprints, reports, standards — and tools. A tool is a resource in
    exactly the sense that matters here: something you consult to decide how to
    build. It carries a `tool` profile with the facts software has and
    literature does not.
    """

    id: str
    resource_type: str
    title: str
    description: str | None = None
    abstract: str | None = None
    authors: list[str] = field(default_factory=list)
    organizations: list[str] = field(default_factory=list)
    published_at: date | str | None = None
    updated_at: date | str | None = None
    url: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    openalex_id: str | None = None
    semantic_scholar_id: str | None = None
    repository_url: str | None = None
    license: str | None = None
    is_open_access: bool | None = None
    is_retracted: bool | None = None
    taxonomy_topics: list[str] = field(default_factory=list)
    """Where a person put this record.

    Being demoted. A paper is a container and filing the container asks
    somebody to name what it is "about" before anyone has said what it
    contains — which is why two thirds of these records carry more than one
    code and why 28 carry none. Categories now derive from the concepts on a
    record's claims (`concepts.derived_topics`), and this field is
    shrinking to the codes derivation cannot see: the framing ones, saying
    what kind of move a paper makes rather than what it asserts.

    Filing before reading is no longer a stage. See docs/pipeline.md.
    """
    facets: dict[str, list[str]] = field(default_factory=dict)
    is_borrowed_background: bool = False
    """Section 15 material: relevant by transfer, not about autonomous
    organizations directly. Flagged so it can be excluded from counts that
    claim to measure the field's own literature."""

    role: str | None = None
    """What this record does in the field, as against what it is about.

    The taxonomy says a record's subject and `resource_type` says its form.
    Neither answers the question a reader actually asks of a citation list:
    is this where the vocabulary comes from, is it the thing everyone
    measures against, is it a deployment somebody ran, or is it here because
    a neighbouring field worked the problem first. Two records can share a
    topic and a type and play opposite roles — Coase defines the terms an
    argument is conducted in, Vending-Bench is what a claim is tested
    against.

    Deliberately orthogonal to everything else here, and to MIRA, which has
    no slot for it. A role is a judgment about this corpus rather than a
    property of the work: the same paper is a `primitive` here and an
    ordinary result in the field that produced it. So it is set by hand and
    left empty rather than guessed.
    """

    ROLES = frozenset({
        "primitive",   # where the field's vocabulary comes from (Coase, Aghion & Tirole)
        "anchor",      # a deployment or result the field keeps returning to (Project Vend)
        "benchmark",   # the thing claims are measured against (Vending-Bench, TheAgentCompany)
        "method",      # a technique or instrument others use (performative prediction)
        "law",         # legal and regulatory scholarship bearing on the field
        "survey",      # assembles a field rather than adding a result (Hammond, Reuel)
        "context",     # adjacent work the field borrows from without being about it
    })
    tool: ToolProfile | None = None
    review_status: ReviewStatus = ReviewStatus.UNREVIEWED
    reviewed_by: str | None = None
    """Role or handle of the human who checked the tags. Never personal
    contact details, and never set for an automated pass."""
    sources: list[dict[str, Any]] = field(default_factory=list)
    """Evidence for the record's claims, each with a url and access date.

    Carried through from curation rather than recomputed: a tool entry
    asserting that agents cannot exceed a budget needs the document that
    shows it, and that citation should survive the trip into the graph."""
    affiliations: dict[str, list[str]] = field(default_factory=dict)
    """Author name -> the organizations credited to that author.

    `organizations` is the flattened view and stays, because most callers
    want "which places touched this paper". This is the one that has not
    lost the pairing, and it is what makes "who works on inter-agent trust,
    and where" answerable.

    Keys are bylines as the record spells them, so they join to `authors`
    and to the people graph without a second identity scheme. An author
    with no institution reported is absent rather than present-and-empty —
    OpenAlex omits affiliation often enough that an empty list would read
    as "unaffiliated" when it means "not recorded"."""
    source_provenance: str | None = None
    ingested_at: str | None = None
    text_coverage: str = "unknown"
    """How much of this paper anyone has actually been able to read.

    `full-text` means the body was available and reading saw it.
    `abstract-only` means the record holds a few hundred words and the
    claims drawn from it cannot be more than that abstract states.
    `none` means not even an abstract. `unknown` is the default and means
    nobody has checked.

    Published because it changes what a thin paper means. Building the Loop
    carried three claims for a month, which read as a paper with little
    to say; it is a thirteen-page argument whose publisher answers 403 to an
    automated fetch. A reviewer looking at claims drawn from an abstract
    is looking at the paper's summary of itself, and should be told so rather
    than left to infer it from how few there are."""
    expansion_generation: int = 0
    """How many citation hops from a record a person chose.

    0 for the seed corpus, anything added through the site, and anything a
    contributor put in a reading list — a human decided it belonged. 1 for a
    record admitted because generation-0 papers cited it, 2 for one admitted
    because generation-1 papers did, and so on.

    This is what bounds automatic expansion. The admission threshold rises
    with the generation, so a work three hops out has to be cited by more of
    the corpus than one hop out did. Without it, every admitted paper brings
    its own references, those cross the same fixed bar, and the crawl has no
    edge — projected at roughly 4,900 records from the first pass alone.

    It is also the honest answer to "how did this get here". A generation-3
    record is three inferences from anybody's judgment, and a reader is
    entitled to weigh it accordingly."""

    TOOL_TYPES = frozenset({"code-tool", "repository", "framework", "platform"})

    def __post_init__(self) -> None:
        self.facets = validate_facets(self.facets)
        for code in self.taxonomy_topics:
            if not TOPIC_CODE.match(code):
                raise ValueError(
                    f"resource {self.id}: taxonomy topic {code!r} is not a topic code"
                )
        if isinstance(self.tool, dict):
            self.tool = ToolProfile(**self.tool)
        if isinstance(self.review_status, str):
            self.review_status = ReviewStatus(self.review_status)
        if self.role is not None and self.role not in self.ROLES:
            raise ValueError(
                f"resource {self.id}: role is {self.role!r}; expected one of "
                f"{sorted(self.ROLES)}"
            )
        if self.reviewed_by and self.review_status is ReviewStatus.UNREVIEWED:
            raise ValueError(
                f"resource {self.id}: reviewed_by is set but review_status is "
                "unreviewed — a reviewer without a review is a contradiction"
            )
        if self.tool is not None and self.resource_type not in self.TOOL_TYPES:
            raise ValueError(
                f"resource {self.id}: a tool profile on resource_type "
                f"{self.resource_type!r}; expected one of {sorted(self.TOOL_TYPES)}"
            )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        for key in ("published_at", "updated_at"):
            value = payload.get(key)
            if isinstance(value, date):
                payload[key] = value.isoformat()
        if self.tool is not None:
            payload["tool"] = self.tool.to_dict()
        # Always emitted, even at its default: a consumer must never have to
        # infer that an absent field means unreviewed.
        payload["review_status"] = self.review_status.value
        return _drop_empty(payload)


class Attribution(str, Enum):
    """Whose claim this is: the paper's own, or one it reports from elsewhere.

    Argumentative Zoning's OWN/OTHER distinction (Teufel & Moens, 2002), and
    it is load-bearing rather than tidy. "State-of-the-art agent frameworks
    exhibit prompt injection, sycophancy and deception" is a sentence in
    2511.03434, but it is not that paper's result — it is that paper
    reporting prior work. Without this field, "who has already said X" returns
    whoever most recently repeated X, which is the wrong author and the wrong
    date.

    BACKGROUND claims are where this concentrates: a paper justifies its
    contribution against the state of the field, and most of that state is
    somebody else's result.
    """

    OWN = "own"
    """The paper asserts this on its own account."""
    OTHER = "other"
    """The paper reports this from prior work. `attributed_to` should say
    whose, when the source names it."""


class ClaimType(str, Enum):
    """What kind of claim this is.

    The distinction that earns its keep is EVIDENCE versus POSITION. "Agents
    with budget caps overspent less in our trials" and "agents should have
    budget caps" look alike in an abstract and answer different questions —
    one is evidence, the other is advocacy. A graph that flattens them will
    confidently report that something has been shown when it has only been
    argued.

    The names are MIRA's where MIRA has one. `EVIDENCE` was `finding` and
    `PROTOCOL` was `method` until 2026-10-26: both were our words for things
    a shared schema had already named, and the corpus is published in that
    schema. `protocol` reads oddly on a claim drawn from a Methods
    section — it is bench-science vocabulary — and that is the price of
    speaking one language instead of two.
    """

    EVIDENCE = "evidence"
    """Something the work reports as observed or measured. `mira:Evidence`."""
    PROTOCOL = "protocol"
    """A technique, architecture, or mechanism the work introduces or uses —
    how something is done. A term the work introduces is a `DEFINITION`.
    `mira:Protocol`."""
    DEFINITION = "definition"
    """A term the work introduces or fixes the meaning of. "We introduce
    Artificial Organizational Intelligence: the capacity for organizations to
    make their knowledge legible and governable" is one.

    **The line against `protocol` is what the claim is about.** A protocol is
    how something is done; a definition is what a word means. Before this type
    existed, three of the corpus's six protocol claims were definitions or
    typologies, filed that way because the paper was introducing *something*
    and protocol was the type for introductions. That cost the protocol
    layer its meaning: "who has found this, working that way" joins
    through protocol claims, and a paper that defines a technique without
    using it answers as though it had.

    **The line against `position` is whether anything is argued.** A
    definition stipulates. It can be useful or useless, but the paper's own
    evidence cannot show it false. "AOI is not about replacing organizations
    with AI" sounds like an argument and is scoping a term.

    Tag a definition with the concept it defines. That is the whole join:
    "who coined this, and how did they define it" is the definition
    claims carrying the tag, and a later paper redefining the term
    carries the same one.

    Not primary, for the reason a gap is not: it is not an answer the library
    holds. It says what a word in the answers means."""
    LIMITATION = "limitation"
    """A boundary the authors themselves put on their result. Rare in
    abstracts and disproportionately useful, because it is the part a
    downstream reader is most likely to drop."""
    GAP = "gap"
    """A question the paper says is open — either one it leaves open itself,
    or one it reports the field has not answered.

    The line against `limitation` is what the claim is about. A limitation
    is a boundary on *this result*: what these authors did not test, and what
    their number therefore does not cover. A gap is about the *state of the
    field*: what nobody has answered yet. "We evaluated only on English" is a
    limitation; "whether this survives multilingual training remains an open
    question" is a gap, and the second is the one somebody can go and work on.

    **The line against `background` is whether the paper then closes it.**
    Both types say something has not been done, which is why this needs a
    rule rather than a feel. A paper naming an absence it is about to fill is
    stating the premise it argues *from*, and that is background — Melting Pot
    opens with "no one has yet attempted to build a benchmark ..." and then
    builds one. A paper naming an absence it leaves for somebody else is
    stating a gap — the Dissociative Identity paper says its contribution is
    "the conceptual reframing ... not a finished governance architecture" and
    that how its mechanisms interact "is unexplored".

    Without the rule the same sentence types two ways depending on who reads
    it, and this docstring's own sibling proves it: `BACKGROUND` offers "no
    accepted benchmark exists" as its example, which is gap-shaped by every
    other test.

    They live where limitations live — introductions, discussions,
    conclusions — and are marked in the prose far more often than any other
    type is, because an author stating an open question wants it found."""
    POSITION = "position"
    """An argument or recommendation, offered without evidence in this work."""
    BACKGROUND = "background"
    """An assertion about the state of the field or about prior work, rather
    than about this work's own contribution — "no accepted benchmark exists",
    "this has impeded progress". When it names an absence, it is an absence
    this paper goes on to fill; the absence it leaves to somebody else is a
    `GAP`, and which one it is decides the type. Added after reading full texts rather than
    abstracts, where they turn out to be everywhere and to be load-bearing:
    they are what a paper's contribution is justified against, they are
    routinely asserted without evidence, and they date badly. "Which claims
    about this field has nobody actually measured" is a question worth being
    able to ask."""

    @property
    def is_primary(self) -> bool:
        """Whether this is a claim a researcher comes looking for.

        Evidence and positions are what the library is asked for — what has
        been shown, and what has been argued. Background, protocol and
        limitation are context: how you judge a result once you have one,
        rather than the thing you were searching for.

        A gap is neither, and that is why it is not primary here. It is not
        an answer the library holds; it is a question the library can say
        nobody has answered, which is a different product built on the same
        claims — see `Question`, which is the node gaps cluster into.
        That name is MIRA's rather than ours: their schema calls the node a
        `Question` and the edge from a claim `addresses`, and adopting their
        vocabulary for a layer we had not built yet cost nothing and means
        this graph is already speaking a shared one. See ATTRIBUTION.md.

        A definition is not primary either. Nobody searches the library for
        what a term means in place of what has been shown about it; they find
        the definition through the concept it defines.

        The corpus bears it out. Ten of the first twelve asserted relations
        run between evidence and positions; the argument the field is having
        is carried almost entirely by those two. Context enters that argument
        as grounds — a background premise supporting a result — rather than
        as a participant in it.

        A reading of the types, not a fourth field. Nothing is tagged
        primary; it follows from what kind of claim it is.
        """
        return self in (ClaimType.EVIDENCE, ClaimType.POSITION)


@dataclass
class Claim:
    """Something a resource says, addressable on its own.

    The unit the graph is missing while a paper is its smallest node. Papers
    are containers; the answerable things are inside them, and a question like
    "what reduces cascading failures" is a question about claims, not about
    documents.

    Two fields carry the weight. `quote` is verbatim source text and is what
    makes a claim checkable in seconds rather than by re-reading the paper —
    without it, review costs as much as reading and nobody does it. `text`
    is our paraphrase, which is where distortion enters, so the pair is always
    stored together and shown together.

    A claim is never promoted by the reading that produced it. It arrives
    `unreviewed` exactly like a first-pass tag, for the same reason: a machine
    reading of a sentence is a navigational aid until a person has checked it.
    """

    id: str
    resource_id: str
    text: str
    """The claim, atomic: one assertion about one thing. SciFact's criteria,
    because they are the ones a verification dataset was actually built to —
    fluent, atomic, decontextualized, faithful to the source."""
    quote: str
    standalone: str | None = None
    """The same claim with enough context to be checked by someone who has not
    read the paper. Decomposition strips context and decontextualization puts
    it back; DnDScore measures 10-28 points of verification accuracy in keeping
    both rather than choosing. `text` is what to verify, this is what to
    verify it against."""
    claim_type: ClaimType = ClaimType.EVIDENCE
    entity_ids: list[str] = field(default_factory=list)
    concept_tags: list[str] = field(default_factory=list)
    """Fine-grained concepts this claim argues about, from the concept
    vocabulary rather than from the taxonomy.

    Two layers on purpose. A topic code says what a claim is *about* and is
    coarse by design — fifteen of the first forty-five claims sit on 14.1,
    which tells you they concern capability evaluation and nothing more. A
    concept tag says what is actually at stake — "evaluation gaming",
    "sanction sensitivity" — and is what makes two claims from different
    papers findable as candidates for a relation.

    The vocabulary grows bottom-up from claims, where the taxonomy is
    top-down and stable. That is the whole point: a new concept is cheap and
    reversible, a new topic code is neither."""
    attribution: Attribution = Attribution.OWN
    """Whose claim this is. See `Attribution` — the OWN/OTHER axis is what
    keeps attribution honest when a paper reports prior work."""
    attributed_to: str | None = None
    """For an OTHER claim, whose it is, when the source says. Free text: this
    is a pointer for a reader, not a resolved identity."""
    confidence_class: ConfidenceClass = ConfidenceClass.EXTRACTED
    extracted_from: str = "abstract"
    """Which text this was read out of. An abstract states conclusions and
    omits the evidence for them, so a claim drawn from one supports a weaker
    reading than the same claim drawn from a results section — and a consumer
    cannot tell the difference unless it is recorded."""
    extraction_method: str | None = None
    review_status: ReviewStatus = ReviewStatus.UNREVIEWED
    reviewed_by: str | None = None
    verdict: str | None = None
    """How review landed. `overstated` is the one worth having: the claim is
    in the paper but the paraphrase says more than the source does, which is
    the characteristic failure of reading and is invisible in a yes/no."""
    note: str | None = None
    reviewed_by_author: bool = False
    """Whether the verdict came from somebody on this paper's byline.

    A fact about the reviewer, not a higher score. An author is the highest
    authority on whether a claim says what their paper says, and the
    least disinterested party on whether it overstates — the verdict this
    layer most wants. Published so a reader can weigh it rather than having
    it folded invisibly into a count."""
    machine_check: str | None = None
    """What an independent pass made of this, when one disagreed with the
    reading. A machine cannot review a claim, but it can say which ones
    a person should look at first — which is the only part of review that
    scales."""
    stale_review: str | None = None
    """Set when a verdict was recorded against wording this claim no
    longer has. It names who judged it and when, so the work is visible
    rather than silently discarded — but it does not count as review."""

    # `adjusted` is the reviewer rewriting the sentence rather than grading
    # it. It was added to the filing bot and not here, which meant the first
    # adjustment anybody filed would merge cleanly into the gold set and then
    # make every load of the corpus raise — the site build, the tests and the
    # next filing all failing on a file that arrived by the front door.
    VERDICTS = frozenset({"accurate", "adjusted", "overstated", "not-in-source",
                          "ambiguous"})

    @property
    def fingerprint(self) -> str:
        """What a reviewer actually judged, in twelve hex characters.

        A verdict is stored against a claim id, and an id outlives the
        sentence it points at: re-reading can leave the id in place and
        change the wording under it. Without something recording *what* was
        judged, a verdict from August silently applies to a sentence written
        in November — and for an adjustment, the stored rewrite overwrites the
        new reading outright. So the verdict carries this, and a mismatch
        is treated as unreviewed rather than reviewed.

        Whitespace is collapsed before hashing because the text is stored as a
        wrapped YAML scalar: re-dumping the file at a different width moves
        the line breaks without changing a word, and that must not read as a
        changed claim.
        """
        blob = "\x00".join(
            " ".join((part or "").split()) for part in (self.text, self.quote))
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]

    def __post_init__(self) -> None:
        if isinstance(self.claim_type, str):
            self.claim_type = ClaimType(self.claim_type)
        if isinstance(self.confidence_class, str):
            self.confidence_class = ConfidenceClass(self.confidence_class)
        if isinstance(self.review_status, str):
            self.review_status = ReviewStatus(self.review_status)
        if isinstance(self.attribution, str):
            self.attribution = Attribution(self.attribution)

        if self.attributed_to and self.attribution is Attribution.OWN:
            raise ValueError(
                f"claim {self.id}: attributed_to is set but attribution is own — "
                "a claim cannot be the paper's own and someone else's at once"
            )
        if not self.quote or not self.quote.strip():
            raise ValueError(
                f"claim {self.id}: no quote. A claim with no source text cannot be "
                "checked without re-reading the paper, which is the cost this "
                "layer exists to avoid"
            )
        if self.verdict is not None and self.verdict not in self.VERDICTS:
            raise ValueError(
                f"claim {self.id}: unknown verdict {self.verdict!r}; "
                f"expected one of {sorted(self.VERDICTS)}"
            )
        if self.reviewed_by and self.review_status is ReviewStatus.UNREVIEWED:
            raise ValueError(
                f"claim {self.id}: reviewed_by is set but review_status is "
                "unreviewed — a reviewer without a review is a contradiction"
            )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["claim_type"] = self.claim_type.value
        payload["attribution"] = self.attribution.value
        payload["confidence_class"] = self.confidence_class.value
        # Always emitted, as on Resource: an absent field must never have to be
        # read as "unreviewed".
        payload["review_status"] = self.review_status.value
        return _drop_empty(payload)


@dataclass
class Person:
    """Somebody on a byline.

    Derived rather than filed. There are 2,260 of these and almost all are a
    name on one paper, so a file each would be 2,260 files carrying nothing a
    reader could not get from the byline. What is filed is the overlay:
    `data/people/<slug>.yml` holds the judgments — which GitHub account is
    theirs, which spellings are one person, an ORCID — for the handful anybody
    has looked into.

    The same shape the concept layer uses, and for the same reason: derive the
    node, file the judgment.
    """

    id: str
    name: str
    #: Other spellings seen on bylines, folded into this one by people.py.
    #: Conservative: punctuation and accents fold, initials never expand, so
    #: "J. Leibo" and "Joel Z. Leibo" stay two people until somebody says
    #: otherwise in the overlay.
    aliases: list[str] = field(default_factory=list)
    orcid: str | None = None
    #: The filing account, when one has been linked. See people.Identity.
    github: str | None = None
    #: claimed | vouched | verified — how strongly anybody knows the link is
    #: real. Absent when no link has been claimed at all.
    attestation: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty(asdict(self))


@dataclass
class Organization:
    """A university, lab, company or agency the research comes from.

    Its own node rather than an `Entity` with extra fields. `city` and `ror`
    are true of an organization and of nothing else in that family, and
    hanging them there would make every benchmark and framework carry three
    empty fields — the same argument concepts-and-entities.md makes for why a
    named thing is not a concept, one level down.

    **Two axes, not one.** `organization_type` is what it is; `roles` are
    what it does in this ecosystem. A research institute that also ships
    tooling is both, routinely, and a single field would force a choice that
    is wrong half the time and hard to undo once edges point at it.

    `city` and `ror` are derived from OpenAlex rather than typed by hand:
    they go stale, and ROR is the identifier the rest of the world joins on.
    `organization_type` and `roles` are the judgments a registry cannot make.
    """

    id: str
    name: str
    #: What it is. Exactly one. Named for the field it is, like
    #: `resource_type` and `claim_type` — and not `kind`, which is the word
    #: the release uses for a node's own kind and would silently overwrite it.
    organization_type: str
    #: What it does here. Any number, and an empty list is honest for an
    #: organization that has published and nothing more.
    roles: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    city: str | None = None
    country: str | None = None
    #: https://ror.org/... — the stable identifier, when OpenAlex knows one.
    ror: str | None = None
    website: str | None = None
    #: Where each derived field came from, so a wrong city can be traced.
    source_provenance: str | None = None

    ORGANIZATION_TYPES = frozenset({
        "university",        # degree-granting
        "research-institute",# research, not degree-granting: a national lab, an institute
        "frontier-lab",      # builds frontier models; the field treats these as their own thing
        "company",           # any other commercial organization
        "foundation",        # non-profit: grant-making, stewarding, or both
        "government",        # an agency, ministry or public body
        "standards-body",    # exists to write specifications
        "collective",        # a DAO or autonomous organization: a subject of this corpus
    })

    ROLES = frozenset({
        "research",          # publishes research in this field
        "infrastructure",    # builds the tooling agents run on
        "deployment",        # runs an autonomous organization
        "standards",         # writes specifications
        "evaluation",        # builds or runs benchmarks and evaluations
        "funding",           # grants money
        "convening",         # events, community, coordination
    })

    def __post_init__(self) -> None:
        if self.organization_type not in self.ORGANIZATION_TYPES:
            raise ValueError(
                f"organization {self.id}: unknown organization_type "
                f"{self.organization_type!r}; "
                f"expected one of {sorted(self.ORGANIZATION_TYPES)}")
        if unknown := sorted(set(self.roles) - self.ROLES):
            raise ValueError(
                f"organization {self.id}: unknown role(s) {unknown}; "
                f"expected any of {sorted(self.ROLES)}")
        if len(set(self.roles)) != len(self.roles):
            raise ValueError(f"organization {self.id}: a role is listed twice")

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty(asdict(self))


@dataclass
class Entity:
    """An approach, method, implementation, benchmark, or system.

    One generic type with an `entity_type` field, rather than a node family
    per concept. The distinctions matter for display and filtering, not for
    storage.
    """

    id: str
    entity_type: str
    name: str
    description: str | None = None
    aliases: list[str] = field(default_factory=list)
    external_ids: dict[str, str] = field(default_factory=dict)
    source_provenance: str | None = None

    ENTITY_TYPES = frozenset({
        "approach", "method", "implementation", "framework", "model",
        "benchmark", "dataset", "organization", "standard", "system",
    })

    def __post_init__(self) -> None:
        if self.entity_type not in self.ENTITY_TYPES:
            raise ValueError(
                f"entity {self.id}: unknown entity_type {self.entity_type!r}; "
                f"expected one of {sorted(self.ENTITY_TYPES)}"
            )

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty(asdict(self))


@dataclass
class Question:
    """An open question several claims are asking.

    MIRA's node, and its name. A `gap` claim is one paper saying something
    is unresolved, in that paper's words and bounded by that paper's scope.
    A question is the thing several of those are instances of. The distinction
    is the whole point of the layer: "whether the prosocial ability layout
    transfers beyond Melting Pot" and "how the choice of substrate biases a
    measured capability" are two sentences asking whether a measured
    capability survives a change of testbed, and no keyword search puts them
    together.

    An occurrence is an edge, not a field. Each `gap` ADDRESSES the question
    and keeps its own quote, its own paper and its own wording, so a reader
    meeting the question can see who asked it and in what words rather than a
    paraphrase somebody wrote over the top of them.

    Nothing here is a claim about the world: a question asserts only that the
    corpus holds claims asking it. Whether it is genuinely unanswered is
    what the claims bearing on it are for.
    """

    id: str
    text: str
    """Phrased as a question, in the corpus's own voice rather than any one
    paper's. Short enough to be a name — the papers supply the sentences."""
    concept_tags: list[str] = field(default_factory=list)
    status: str = "open"
    note: str | None = None
    """Why these claims are one question, which is the judgment a reader
    most needs to be able to disagree with."""
    asserted_by: str | None = None
    asserted_on: str | None = None

    STATUSES = frozenset({"open", "answered", "retired"})

    def __post_init__(self) -> None:
        if self.status not in self.STATUSES:
            raise ValueError(
                f"question {self.id}: unknown status {self.status!r}; "
                f"expected one of {sorted(self.STATUSES)}"
            )
        if not self.text.strip().endswith("?"):
            raise ValueError(
                f"question {self.id}: text must be phrased as a question — "
                "a claim here would be a claim nobody made"
            )

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty(asdict(self))


@dataclass
class Relationship:
    """An edge, with enough provenance to be checked."""

    source_id: str
    target_id: str
    relation: RelationType
    confidence_class: ConfidenceClass | None = None
    score: float | None = None
    method: str | None = None
    source_resource_id: str | None = None
    source_location: str | None = None
    extraction_method: str | None = None
    attribution: str | None = None
    """Where a third party's data ends up on this edge.

    Release-level licensing covers what we produce, but an edge imported from
    OpenAlex or Semantic Scholar carries someone else's terms, and a consumer
    who lifts a handful of edges into their own graph never sees our
    metadata.json. Set it on imported edges; leave it unset on ones we derive
    ourselves, where the release license applies."""

    def __post_init__(self) -> None:
        if isinstance(self.relation, str):
            self.relation = RelationType(self.relation)

        if self.relation in DETERMINISTIC_RELATIONS:
            if self.confidence_class is not None:
                raise ValueError(
                    f"{self.relation.value} is read from structured metadata; "
                    "labeling it with a confidence class implies a judgment "
                    "that was never made"
                )
        elif self.relation is RelationType.SIMILAR_TO:
            # Computed, not judged. Hiding the method would make a score
            # impossible to interpret or reproduce.
            if not self.method:
                raise ValueError("SIMILAR_TO requires the method that produced it")
            if self.score is None:
                raise ValueError("SIMILAR_TO requires a score")
        elif self.confidence_class is None:
            raise ValueError(
                f"{self.relation.value} is non-deterministic and must carry a "
                "confidence_class of EXTRACTED, INFERRED, or AMBIGUOUS"
            )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["relation"] = self.relation.value
        if self.confidence_class is not None:
            payload["confidence_class"] = self.confidence_class.value
        return _drop_empty(payload)
