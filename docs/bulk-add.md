# Adding many resources at once

For an agent working through a reading list of twenty or more papers. For one or two, use the [**Add** tab on the site](https://ao-commons.github.io/knowledge-graph/), which resolves the paper, suggests topics and opens the issue.

You turn a list of identifiers into records in `data/resources/`, one YAML file each, and open a pull request. You do not decide whether a paper belongs or where it is filed. Records arrive `unreviewed`, and a person confirms topics later.

## Steps

```bash
git clone https://github.com/AO-Commons/knowledge-graph.git
cd knowledge-graph
python3 -m pip install -e '.[scholarly]'
git checkout -b add/<something-describing-the-batch>
```

Put the identifiers in a file, one per line: DOIs, arXiv ids, arXiv URLs, or links to a tool's site. Bullets, numbered lists, `#` comments and trailing punctuation are fine:

```
# from the multi-agent safety reading list
- https://arxiv.org/abs/2502.14143
- 10.1145/3770291.3770333
2511.03434
- https://arxiv.org/abs/2401.11880 [14.2, 5.2]
```

Square brackets at the end of a line hold taxonomy codes. Add them only if you are sure. A wrong code looks like a judgment someone made.

```bash
python3 scripts/bulk_add.py papers.txt            # says what it would do
python3 scripts/bulk_add.py papers.txt --write    # writes the records
```

The dry run reports what it would add, what the library already holds, what repeats in your file, and what it could not resolve.

```bash
python3 -m pytest -q                              # the records must load
git add data/resources && git commit -m "Add N resources on <topic>"
git push -u origin add/<branch> && gh pr create --fill
```

## Duplicates

- An identifier already in the library is skipped and the original kept, across forms: `10.48550/arXiv.2502.14143` matches `https://arxiv.org/abs/2502.14143`.
- A repeat in your file keeps its first appearance.

Don't re-add a skipped paper under a second id.

## Resolution

Metadata comes from OpenAlex, then Semantic Scholar, then arXiv. arXiv decides for preprints, because index author records can point to someone with a similar name. If none has the paper, it is reported as failed. Add it through the Add tab with a title.

## Rate limits

The APIs are free and unauthenticated. The script waits 6 seconds between lookups (`--pause`). At 1 second, Semantic Scholar throttles and papers come back as not found. A few hundred identifiers is fine overnight. For thousands, split the list or ask first.

## A good pull request

- One batch per branch, with a sentence saying where the list came from.
- Only `data/resources/` changed.
- The dry-run output in the description.
- No topic codes you are unsure of.
