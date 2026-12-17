# Contributing to the AO Commons Knowledge Graph

The AO Commons Knowledge Graph maps research on autonomous organizations (AOs) and multi-agent systems: how they are organized, governed, evaluated and kept safe.

We welcome contributions from researchers, authors, developers and practitioners. You don't need to write code.

## Current status: Preview

The Knowledge Graph is in early preview. **Don't rely on it as a research or discovery tool yet.** Coverage is incomplete, a model drafts the claims, most records haven't been reviewed by a person, and some features are still in development.

Right now we most need help growing and reviewing the research collection.

## How you can contribute

### 1. Submit relevant research

**If you've written research on autonomous organizations or multi-agent systems, we'd especially like to hear from you.**

We want papers, preprints, technical reports, benchmarks, evaluations and documented experiments on topics such as:

- Multi-agent coordination, cooperation, and organizational behavior
- Delegation, authority, governance, and human oversight
- Multi-agent safety, security, alignment, and failure modes
- Autonomous organizations and real-world agent deployments
- Organizational design, incentives, and institutional mechanisms for AI systems

Submit your own work or recommend work by others. Tools, deployments, organizations and articles are welcome too.

The test for what belongs: would it change how you design, operate, oversee, or hold accountable an organization where AI agents act with real authority? Work on human decision-making that would be the same without AI agents is out of scope.

[Suggest research with the suggestion form](https://github.com/AO-Commons/knowledge-graph/issues/new?template=suggest-addition.yml).

The form asks for a link, DOI or arXiv ID and a short note on why it's relevant. We fill in the title, authors and other details from the link. Links to code, datasets or evaluations help where they exist.

### 2. Help improve the research collection

If you know the field, you can help by:

- Suggesting papers or research areas we're missing
- Correcting metadata, citations, or author information
- Flagging papers that have been incorrectly classified
- Suggesting changes to the research taxonomy
- Identifying useful connections between papers, methods, and open research questions

For corrections, [use the correction form](https://github.com/AO-Commons/knowledge-graph/issues/new?template=request-adjustment.yml) and include the relevant source. If you wrote the work in question, say so on the form. For taxonomy changes, [use the taxonomy form](https://github.com/AO-Commons/knowledge-graph/issues/new?template=taxonomy.yml).

### 3. Contribute to the code

Developers can help with the data pipelines, classification, graph infrastructure, evaluations and interfaces.

```bash
pip install -e ".[dev]"
pytest
```

See the [open issues](https://github.com/AO-Commons/knowledge-graph/issues) for current work. For larger changes, open an issue to discuss your approach before you send a pull request.

## What happens to contributions?

A bot checks each suggestion against the scope test above, usually within a minute. If it's in scope, the bot fills in the details and adds it to the collection marked as unreviewed. If it isn't, the bot posts its reasoning on the issue, and you can reply to dispute it.

Corrections and taxonomy changes are reviewed by a person. Being in the collection doesn't mean AO Commons has verified a paper's findings.

For more about AO Commons and our research, visit [aocommons.org](https://aocommons.org).

## Terms

Contributions to the research collection are licensed [CC BY 4.0](LICENSE). Contributions to the code are licensed [MIT](LICENSE-CODE). By contributing, you confirm you have the right to license your contribution that way.

Please don't include personal information about third parties. Participation is governed by our [Code of Conduct](CODE_OF_CONDUCT.md).
