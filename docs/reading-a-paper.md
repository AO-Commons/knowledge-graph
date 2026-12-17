# Reading a paper

The brief a model gets when it drafts claims from a paper, and the standard a person checks drafts against. It is based on a full-text audit of the first papers read ([evals/results/2026-10-01-statement-audit.md](../evals/results/2026-10-01-statement-audit.md)).

A reader may never open the paper. So a claim must say what the paper says, no more and no less, in a form its authors would recognize.

## Before drafting

**Read the whole paper.** Every section of the body. The most common failure is drawing claims only from the abstract and conclusion. An abstract leaves out what conclusions rest on, and is often surer than the body.

**Know what kind of paper it is.** An empirical paper has evidence claims. A conceptual or position paper has positions, definitions and perhaps limitations, and may have no evidence claims. Calling its conclusions evidence is a defect.

## The seven kinds of claim

| Type | What it is | The test |
|---|---|---|
| evidence | Something this work observed or measured | Could the paper's own data have come out otherwise? |
| position | An argument, implication or recommendation | Is it argued, not measured? This includes "our analysis finds" in a paper with no experiments |
| definition | A term the paper introduces or fixes the meaning of | Does it say what a word means, not how something is done? |
| protocol | How the work was done: a technique, design or procedure it used | Could someone repeat it? |
| limitation | A boundary the authors put on their own result | Is it about this result, not the field? |
| gap | A question the paper leaves open, or says the field has not answered | Does the paper leave it for someone else? |
| background | The state of the field or prior work, as the paper reports it | Is it someone else's result, or the premise the paper argues from? |

Most often confused:

- **An implication is a position.** "It is then plausible that leading submissions exploited the evaluation" infers from a result.
- **A new term is a definition.** "We introduce X: the capacity for ..."
- **A system the paper builds on is background.** Credit whoever built it, even co-authors. The protocol is what the authors did with it.

## Writing the claim

- **`quote`**: the paper's exact sentence, copied. It is checked character for character against the source.
- **`text`**: one assertion in plain words, saying no more than the quote.
  - **Keep every hedge.** "May", "seems to", "plausible", "can be", "in principle".
  - **Keep the scope.** "Within the Melting Pot suite" stays that.
  - **Keep the modality.** "Must" stays "must". "May" stays "may".
  - **Add no cause or contrast** the paper does not give.
- **`standalone`**: the claim with enough context to check it cold: setting, population, conditions, effect size. Never a note about the paper, and never "the claim the paper is named for".
- **`attribution`**: `own`, or `other` with `attributed_to` naming whose result it is. A cited sentence is usually `other`.
- **`extracted_from`**: the section the quote is in. Check it yourself. The parser misfiles headings containing "evaluation" or "model", and labels sections `other` when it drops a heading.

## Tagging

A tag says what the claim argues about, specifically enough that two claims sharing it belong together.

- **Search before inventing.** The vocabulary and its unused pool are in `data/concepts.json`.
- **A tag must not contradict its claim.** Past errors: "shared schemas" on a protocol for joining systems without one, "stake-based trust" on "where stakes are high", "dynamic evaluation" on a suite with fixed counterparties.
- **No tag on more than half a paper's claims.**
- **A definition carries the concept it defines.** A coined term is a new concept.
- **A protocol carries its technique,** not the paper's subject.

## What not to draft

- Facts about the paper's own instrument: scenario count, run count, metric names.
- The same assertion twice.
- A promise the body does not keep. No evaluation in the body means no evidence to draft.

## After drafting

The gates in `src/ao_commons_kg/extract.py` run on every draft. Claims and tags are first normalized to American spelling. Quotes keep the paper's spelling. The gates refuse:

- a quote not found in the paper
- a claim about the paper's own instrument
- an unstated attribution
- a tag that does not resolve

Six checks report without refusing:

- a protocol tagged with its paper's subject
- a paraphrase surer than its quote
- an evidence claim quoted as argued
- a term not typed as a definition
- a tag on more than half a paper's claims
- a body section with no claim

`scripts/check_claims.py` runs the same checks over claims already held.

**Then an independent audit.** The checks catch structure well and meaning poorly. So a model that did not draft the claims audits each paper's drafts against its full text, with [evals/machine/audit-brief.md](../evals/machine/audit-brief.md). The audit reports to the reviewer and changes nothing.

Every draft arrives `machine-checked`, meaning only that the gates passed. A person decides whether a claim says what its paper says. An author's verdict is recorded as an author's.
