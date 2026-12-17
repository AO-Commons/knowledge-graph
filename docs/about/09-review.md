---
id: review
title: Review
order: 9
---

Review asks one question per claim: **is this what the paper says?** The
quote sits under the claim and can't be edited, because it is what the claim
is checked against.

| Action | Means | Records |
| --- | --- | --- |
| Add as is | the claim says what the quote says, no more | accurate |
| Adjust | nearly right. Rewrite it in your words and press Confirm wording. The tags follow | your wording |
| Remove | the paper does not say this | not-in-source, a drafting fault |

An adjustment counts only once you confirm the wording. Until then it is not
submitted.

## After Submit

1. Your filing opens a prefilled GitHub issue.
2. A bot checks every claim id and tag. If something is wrong, it replies on
   the issue. Otherwise it opens a pull request.
3. Merging records the verdict under your name. An adjustment replaces the
   claim with your wording.

The pull request list is the audit trail: every human judgment, who made it,
and what it changed.

## What the screen tells you

- A paper read from its abstract only says so above its claims.
- A claim redrafted after someone judged it comes back to the queue. A
  verdict applies only to the wording it was given.

Nothing is uploaded as you work. Your filing stays in your browser until you
send it.
