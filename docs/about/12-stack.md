---
id: stack
title: The stack
order: 12
---

The corpus is files in a public git repository. Every change is a reviewable
diff, every release is reproducible, and the data does not depend on any one
service. The web app is a separate site that loads a copy of a release.

| Layer | What | Why |
| --- | --- | --- |
| Storage | YAML and JSONL in git | the diff is the review |
| Library | Python 3.11+, PyYAML the only hard dependency | installs anywhere, few moving parts |
| Identity and citations | OpenAlex | ids, citation counts, institutions |
| Preprint text | Semantic Scholar | abstracts and references OpenAlex lacks for preprints |
| Bylines, titles and full text | arXiv | the submission itself |
| Judgment | Claude: scope scans, drafting claims, tags and links | marked unconfirmed, never shown as a person's judgment |
| Automation | GitHub Actions | intake, growth, readings, filings to pull requests, deploys |
| Agents | a read-only MCP server | an assistant can query the corpus directly |
| Web app | Next.js, a database and GitHub sign-in | search a release and review claims |

The numbers on these pages are filled in from the corpus when the page is
built, so they match it.
