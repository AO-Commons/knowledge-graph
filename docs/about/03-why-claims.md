---
id: why
title: Design principles
order: 3
---

Six decisions shape the corpus. Each has a cost.

## Claims are the unit

Tags, relations and categories attach to claims. A tag can name one
mechanism. A relation can point at the exact claim someone disagrees with. A
paper's categories are computed from its claims, so it can sit in several.

**Cost:** a paper adds little until someone reads it down to its claims.
{{read}} of {{records}} records have claims. The rest hold metadata only.

## Everything shows its source

Every claim carries the sentence it came from. Every inferred edge is marked
inferred and gives its reasoning. Anything a model drafted is marked as
drafted and never shown as a person's judgment.

**Cost:** nothing can be added faster than it can be sourced.

## Machines admit, people judge

Finding, resolving, admitting and tagging run on their own. Only a person
decides whether a claim says what its source says. A verdict is tied to the
wording it was given, so a redrafted claim goes back to the review queue.

**Cost:** the library grows only as fast as people read.

## Open questions come from the papers

When a paper says something is unresolved, we store that sentence as a
**gap** claim. Gaps that ask the same thing are grouped into a **question**,
each with its own quote and paper. There are {{questions}} questions.

We count papers and claims separately. A question two papers ask says
something about the field. A question one paper asks twice is that paper's
framing.

**Cost:** this layer is only as good as the reading under it.

## Counts, no scores

We show how many people saved a record, how many papers reach a question and
how many claims were reviewed. Every number traces back to its rows.

**Cost:** nothing is ranked by importance.

## Small and narrow

The corpus is files in git, with a narrow scope. When we measured it,
admitting everything our records cite would have meant about 4,900 records,
93% of them cited once.

**Cost:** some work you might expect is absent. Each refusal records the scope
test that kept it out.
