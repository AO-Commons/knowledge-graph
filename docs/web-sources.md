# Reading things that were never papers

Lab write-ups, research blog posts and open proceedings pages often carry findings found nowhere else for a year. The intake reads them as **written works**, a third shape beside papers and tools.

## How pages are handled

- **Pages change or vanish.** Reading a page writes a snapshot to `data/snapshots/`: the extracted text, the retrieval date, and the SHA-256 of the HTML. Snapshots are committed (`data/cache/` is ignored by git). Everything after the fetch reads the snapshot, so quotes stay checkable.
- **Pages have no reliable structure.** Headings are found generically and site chrome is removed by name. Text under headings like "Cookie notice" or "Related posts" is dropped. Anything under about 220 characters is treated as a caption or byline.
- **Pages have no scholarly identity.** No references out, no citations in. **A written work can never be admitted by citation expansion and can never help admit anything else.**

## Prefer the paper

When a page names a companion paper, the intake says so:

```
the page names a companion paper (2604.10290); prefer that record if it
covers the same work, because it carries references and citations and
this does not
```

For example, the post *AI Organizations Can Be More Effective but Less Aligned than Individual Agents* names its arXiv preprint. The preprint went in instead, with its references. Paste the link either way. The web path is for work with no paper.

## How a link is routed

Routing uses the form and the link, never the page text.

| Signal | Routed as |
|---|---|
| `github.com`, `gitlab.com`, `huggingface.co` | tool |
| the tool form answered (how agents participate, oversight, maintainer, license) | tool |
| a DOI or arXiv id | paper |
| anything else that parses as an article | written work |
| anything else that does not | refused, with the tool fields suggested |

A page that cannot be read is refused. The reader does not run JavaScript, so client-rendered sites fail.

## Using it

```python
from ao_commons_kg import article

piece = article.read("https://lab.example/post")   # fetch, parse, hash
article.save(piece, "resource:web:a-post")          # commit the snapshot
article.sections_for("resource:web:a-post")         # read it back, no network
```

`article.parse` returns the same `Section` objects as `fulltext.parse`, so gap finding, verbatim checks and drafting work the same as on a paper.
