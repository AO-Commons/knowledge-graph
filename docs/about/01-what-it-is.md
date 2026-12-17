---
id: what
title: The corpus
order: 1
---

A library of research on **autonomous organizations**: organizations where
machine agents hold operational or decision authority.

It holds {{records}} records. Most are research: preprints, peer-reviewed
papers, technical reports and articles. The rest are the tools, benchmark
suites and deployments that research is about. They are records too, so a
claim can point at one.

## Claims

The library stores what papers assert, one **claim** at a time. Each claim
has:

- the exact sentence it came from
- what kind of claim it is
- whose result it is
- tags specific enough to join on

There are {{claims}} claims so far, from {{read}} records. A model drafts
them. {{reviewed}} have been checked against the paper by a person.

Each claim shows its quote beside our wording, so you can check it, and
disagree, without opening the PDF.

## Where it lives

The corpus is files in a public git repository. You can read it, diff it,
fork it, cite a fixed version, and query it from an AI assistant through a
read-only MCP server.

The web app is a searchable copy of a release. Sign in with GitHub to review
claims.

A release is checksummed and never edited after it is published, so a
citation to it means the same thing next year. Every release also ships in
[MIRA](https://github.com/MIRA-science/schema), an open schema for research
graphs.
