# Open problems

How a question gets onto the open problems surface, what it is made of, and what its numbers count.

**Status:** live. Reader-asked questions are handled in the application (see [Questions readers ask](#questions-readers-ask)).

See also [pipeline.md](pipeline.md), stage 4, for the reading that produces gap claims, and [agenda.md](agenda.md) for how questions meet the AO Commons research agenda.

## Gaps and questions

- A **`gap` claim** is one paper saying something is unresolved, in its own words and scope, with its quote.
- A **question** is what several gap claims are asking. It is its own node. Each gap reaches it by an `ADDRESSES` edge that keeps the gap's quote, paper and wording.

Both names come from [MIRA](https://github.com/MIRA-science/schema), a shared schema for research graphs, where the edge also runs from `Claim` to `Question`.

These two sentences come from papers with no shared citation, author or vocabulary:

> How well the same measurement layout transfers to other social-AI suites
> remains an open question

> METR's investigation focused on very complex tasks, but it is not clear if
> this trend holds for more simple tasks

Both ask whether a number belongs to the agent or to the conditions it was measured under. A search would not connect them. The corpus can, because it holds the sentences.

## Fields

Questions live in [`data/questions.yml`](../data/questions.yml). The edge belongs to neither paper, so it is kept in its own file, like `claim-relations.yml`.

| Field | Contains | Required |
|---|---|---|
| `id` | `question:` and a slug | yes |
| `text` | the question, in the corpus's voice, ending in `?` | yes |
| `note` | why these claims are one question | yes |
| `concept_tags` | the concepts it sits under | no |
| `status` | `open`, `answered`, or `retired` | defaults to `open` |
| `asserted_by` / `asserted_on` | who made the judgment, and when | no, but fill it in |
| `addressed_by` | the claims asking it, each with a `because` | yes, at least one |
| `evidence` | claims bearing on its answer, each with a `because` | no |
| `evidence_asserted_by` / `evidence_asserted_on` | who linked the evidence, and when | no, but fill it in |

- **`note` is the judgment** that these sentences are one question. If it does not hold up against its claims, the question is wrong.
- **Every entry needs a `because`.** No paper says its question is an instance of another's. Someone decided, so every edge is `INFERRED` and carries its reasoning.

All current questions were drafted by a model and are unconfirmed, and `asserted_by` says so.

## Evidence

`evidence` lists claims that bear on answering the question: a result that would move the answer, an argument for one, or a limit on where one holds. Link a claim only if someone working on the question would need to read it. Topical overlap is not enough.

```yaml
    evidence_asserted_by: claude-opus-5-5 (drafted, unconfirmed)
    evidence_asserted_on: "2026-12-18"
    evidence:
      - claim: claim:arxiv:2604.23459:3
        because: >-
          Reports that the riskiest communication topology in one environment
          was the safest in another. A measured security property whose
          ranking did not hold across testbeds.
```

- Each entry becomes a **`BEARS_ON`** edge, never `ADDRESSES`. Asking and bearing on an answer are different judgments and must look different. The MIRA export maps both to `addresses`, told apart only by the source node's class.
- `questions.bearing()` counts papers, claims, and how many are `evidence` claims (`shown`). These counts are never added to `reach()`.
- Evidence never marks a question answered. A person sets `status` after reading.

A question asserts only that the corpus holds claims asking it. Whether anyone has answered it is unknown, because too few records have been read. So `status` is never computed.

## Two numbers

```
papers        distinct papers holding a claim that addresses it
occurrences   claims that address it
```

A question one paper asks twice is that paper's framing. One that two papers ask is a claim about a field. So the two numbers are always shown separately. `questions.reach()` returns them, and `test_papers_and_occurrences_are_counted_apart` checks it. A question with one occurrence is kept so the next paper to ask it has somewhere to land.

Run `aokg questions` to see current questions and counts.

## What the loader refuses

- a missing `id`, `text` or `note`
- an `id` that does not start with `question:`
- a duplicate `id`
- a `text` that does not end in `?`
- a `status` other than `open`, `answered` or `retired`
- a question no claim addresses
- an `addressed_by` or `evidence` entry with no `claim` or no `because`
- an entry naming a claim we do not hold (cut, renamed or never read)
- a `gap` claim listed as evidence. It asks the question, so it belongs in `addressed_by`
- an evidence claim that already asks the same question

`test_every_gap_statement_is_accounted_for` adds one more: a gap claim that reaches no question fails the suite.

## Adding or correcting a question

1. Read the related gap claims and their quotes.
2. If they are one question, add it to `data/questions.yml` with a `note` saying why, and one `addressed_by` entry per claim with its own `because`.
3. If a cluster is wrong, fix the note first. It may describe a question the claims don't ask, or be too vague.
4. Run `pytest tests/test_questions.py` and `aokg build`. The build refuses a dangling edge.

## Proposing a question

```
aokg questions            the questions, with how far each reaches
aokg questions --propose  concepts that look like a question nobody has clustered
```

`--propose` lists candidates and never adds them. A concept is proposed when:

- at least two distinct papers carry it,
- at least two `position`, `gap` or `limitation` claims carry it,
- no `evidence` claim carries it, and
- no existing question covers it.

The no-evidence rule separates "nobody has shown this" from "somebody has and you haven't read it". The command prints claim ids so you can read them. A person still writes the question.

## Questions readers ask

A question a reader types is weaker than a gap claim, which is an author saying in print that something is unresolved. Keep the two apart and label which is which. Reader questions are still useful: they are the only signal of topics no held paper mentions.

A reader-asked question lives in the application. It is never a question node and never enters `questions.yml` by itself. Someone has to read it, write the question, and open a pull request.

### The eligibility test

Five gates, in order, decide which reader questions go on the list a maintainer reads. A question that fails a gate is not stored, so a gate that rejects too much leaves no trace. The exception: a question the library answered well fails gate 3 but is kept, to show it has an answer here.

1. **Is it about autonomous organizations?** The scope judge answers this on every ask. Out of scope is never eligible, however often asked. This is the only gate that rejects the asker.
2. **Is it more than a lookup?** "Do you have this paper?" or a bare URL is answered by the index, even when the answer is no.
3. **Is it unsettled here?** An answer that cited claims at strong confidence settles it. Only questions that came back `unread` or `nothing-held`, or were answered weakly, are eligible.
4. **Could this field settle it?** Both must hold:
   - It is about machine agents holding authority, or an adjacent subject: multi-agent coordination, agent evaluation, identity, reputation, machine accountability.
   - A paper could close it. Predictions, preferences and requests for definitions cannot be closed. Test: can you name what a paper would have to report?

   A model judges this gate. It is stricter than gate 1: the scope judge leans towards "in scope" so it doesn't wrongly refuse a reader, while this gate leans the other way because the list guides research.
5. **Has someone already asked it?** A near duplicate counts towards the existing question, so the list ranks questions and not phrasings.

A maintainer can also mark a question ineligible, with a recorded reason.

Passing the gates means a person asked it, the library could not answer it, and a paper could. It does not make the question true, well posed or important. A person writes the question, and `asserted_by` records who.

### Promotion

Not built. A promoted question should record that it came from a reader, so `questions.yml` shows its origin without the application.

## Not built yet

- **Answering.** Nothing marks a question answered. `status` is set by hand.
- **Review.** No question has been confirmed by a person.
- **Proposals as files.** `--propose` only prints. When others act on proposals, write them to a file, as the scout does with `--write`.
