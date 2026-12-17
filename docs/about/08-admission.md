---
id: admission
title: Admission
order: 8
---

Every route into the corpus ends at one gate, the scope scan. No route uses a
keyword score. The routes differ in what a candidate must clear first.

| | Suggestion | Growth | Scouting |
| --- | --- | --- | --- |
| Finds | what someone proposes on the suggestion form | papers the corpus cites, or that cite it | papers linked to nothing we hold |
| First bound | a person chose it | cited by two held papers at one hop, three at two | BM25 against our taxonomy, plus overlap with concepts claims have needed |
| Budget | one per issue | 40 admitted a run | 25 scanned a run |
| On passing | added, marked unreviewed | added | written to a candidate file for a person to promote |

## The scope scan

A model reads the abstract against the scope test and a register of past
exclusions. It must say in one sentence what about designing, operating or
overseeing an organization where agents hold authority is different because
of the work. If it can't, the answer is no. If the scan errors, the candidate
is refused.

Every route sends the same policy. A scouted paper is not described as "cited
by 0 papers", because that would read as weak evidence.

There are three answers: admit, refuse, or **borrowed background**. Borrowed
background is adjacent work the library points at, such as an evaluation
suite or a foundational method. Melting Pot is held this way.

## Results

A September 2026 growth run considered 3,659 works, admitted 40 (the full
budget) and refused 119. The scout's first scan admitted 5 of 12, three as
borrowed background. If the scan refuses most of what clears a bound, the
bound is too loose.

Every admission stores the scan's reasoning in its record. Refusals are kept
too. A verdict that changes between runs is reported.
