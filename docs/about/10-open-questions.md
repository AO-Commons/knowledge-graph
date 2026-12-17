---
id: asked
title: Open questions
order: 10
---

When you ask the library something, your question goes on a public list under
your name. The list is sorted by how many other people backed the same
question.

Reader questions are a weaker source than gap claims. A gap claim is an author
saying in print that something is unresolved. A reader question is someone
wondering. The two are always labelled.

Reader questions show what the corpus is missing. `questions --propose` only
finds questions the corpus already holds material for. With {{read}} of
{{records}} records read, most of the field is not covered yet.

## Eligibility

Five gates decide what goes on the list, in this order. Four cost nothing,
because answering already works them out. A maintainer reads what passes all
five.

1. **About autonomous organizations?** Checked by the scope judge that
   decides what enters the corpus.
2. **A question, or a lookup?** "Do you have this paper?" is answered by the
   index.
3. **Still unsettled here?** Left off if the library already answered it
   well, with citations, at strong confidence.
4. **Could research settle it?** A separate judge checks that the subject is
   machine agents holding authority, and that a paper could close it. A
   prediction, a preference or a request for a definition can't. The test:
   can you name what a paper would have to report?
5. **Already asked?** A near duplicate is folded into the existing question.

A question that fails a gate is not recorded, so a gate that rejects too much
leaves no trace.

Gates one and four lean opposite ways. The scope judge leans towards "in
scope", because calling a real question off-topic is the worse mistake when
answering. The eligibility judge leans towards "no", because people use the
list to choose what to research.

## Seconding

One click, at no cost, and it earns you nothing. The count beside a question
is how many **other** people wanted it. You can't second your own. Asking a
question someone already asked seconds theirs.

## Tags

| Tag | Means |
| --- | --- |
| nothing on this yet | Retrieval matched no claim. |
| read, but not on this | The papers that would answer it are held and unread. |
| argued, not measured | Claims exist, and all of them argue. |
| one measurement, thin | One evidence claim bears on it, and the answer was weak. |
| now an open problem | Someone wrote it up and the corpus took it. |

## Becoming an open question

A reader question never enters `questions.yml` by itself. Someone writes it up
and opens a pull request.
