# The reader documentation

One file per section of the reader docs: what the corpus is, what it is for,
and how it is built. The web app copies these files into its Docs page as they
are. They also read fine here on GitHub.

The contributor documentation is in `docs/*.md`, one level up. It is longer
and written for people changing the corpus.

## Numbers

Use placeholders for every number. They are filled from the corpus when the
page renders. A typed number goes stale.

Available: `{{records}}` `{{claims}}` `{{read}}` `{{topics}}`
`{{reviewed}}` `{{machineChecked}}` `{{primary}}` `{{questions}}`, and per
claim kind `{{kind.evidence}}` `{{kind.position}}` `{{kind.protocol}}`
`{{kind.definition}}` `{{kind.background}}` `{{kind.gap}}`
`{{kind.limitation}}`.

## Format

Front matter sets `id` (the anchor), `title` and `order`. Tables, lists,
emphasis and fenced code blocks render. Nothing else does.

Draw a pipeline, a set of gates or a mapping in a fenced block. Monospace
renders the same in the app and on GitHub.

## Writing a section

Follow the writing rules in `CLAUDE.md`: short sentences, everyday words, each
point said once.

## Naming a section

A title shows up in the nav, in search results, in an agent's retrieval
snippet and in pasted links. Only the nav gives it any context.

1. **Lead with the subject noun.** The first two words should say what the
   section is about.
2. **Use the word people would type.** *Admission*, *Review*, *Changelog*,
   *Roadmap*.
3. **One subject per section.** A title that needs "and" is usually two
   sections.
4. **Put the explanation in the first sentence**, under the title.

`id` is part of every shared link. Renaming a title does not change its `id`.
