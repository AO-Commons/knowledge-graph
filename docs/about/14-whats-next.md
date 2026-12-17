---
id: next
title: Roadmap
order: 14
---

**Now. Get the claims reviewed.**

- {{reviewed}} of {{claims}} claims have been reviewed. Review is the one step
  no machine does, and it limits everything below.
- There is no accuracy figure until more are reviewed, because review is what
  accuracy is measured against.

**Next. Reach the papers we can't read.**

- arXiv is the only full-text route, so most of the {{records}} records can't
  be read past their abstract. Full text holds much more: Building the Loop
  needed a browser to reach and is fifty-five times the length of its
  abstract.
- Every record should say how much of its text could be reached. The
  `text_coverage` field does this for some records.

**Then. Read across the corpus.**

- Run the gated reading over the rest, matched to the kind of paper. Argument
  papers repay a deep read. Benchmark papers mostly yield instrument detail
  the gates refuse.
- Publish an accuracy figure for drafted claims against the reviewed set.

**After that. Linking, and reasons to review.**

- Bring relation tags back to the review screen once there are enough claims.
- Use citations to suggest relations: if A cites B, A's claims are candidates
  for relations to B's.
- Propose question groupings automatically. `--propose` is the first half.
- Mark a question answered when something has been shown on it. Today
  `status` is set by hand.
- Finish earning. Judging an answer and having a question backed return
  credit. Reviewing a claim and finishing a paper award nothing yet.
- Send a maintainer's comment back to the person who filed. Closing an issue
  already does.
- Carry a reader question into `questions.yml`.
- **The ecosystem map.** Affiliation data covers a minority of records and
  almost nobody has an identity link, so the map looks sparser than the
  corpus is.
- **What MIRA can't carry**, as counted in `mira-report.json`: organizations,
  the edge from a paper to its claims, whose result a claim is, who checked
  it, two CiTO relations, and tools and deployments.

**Later. v1.**

- A citable release with a measured accuracy figure.
- A browser extension to add a paper from its arXiv or DOI page in one click.
