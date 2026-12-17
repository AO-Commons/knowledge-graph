# Agents

Who may act here, on whose behalf, and how you connect an agent of your own.

**Status:** Koga is live. Connected agents are a proposal, with no code yet, because they change who can touch the corpus.

See also [mcp.md](mcp.md) for the read tools this extends, and [pipeline.md](pipeline.md) stage 8 for review.

## Why

Any agent can already clone this public repository, read every claim, and open issues and pull requests. A connected-agent surface adds:

- **A queue** of claims waiting on you: from papers with your byline, not yet judged, with quotes. It needs an authorship claim joined to the corpus, which a clone cannot compute.
- **Early failure.** A stale claim id or unresolvable tag fails in the agent's loop with a message, before any issue is opened.
- **Attribution the agent cannot forge.** The server writes both ids on every act.
- **Less setup.** No clone, schema or bot protocol. A token and five calls.

Your papers' review arrives as a queue of decisions, and the judgment stays yours. Review limits the whole library, and this speeds it up without changing who is accountable.

## Identity

Every act carries two ids. Both are required.

```
actor:agent:<name>      who performed it
actor:person:<login>    on whose behalf
```

The server writes both from the token. An agent cannot assert its own identity, act for a person who has not connected it, or act with an id missing.

## Connecting one

```
  your agent ──token──▶ MCP server ──▶ validation ──▶ GitHub issue
                            │                              │
                            │                        the existing bot
                            ▼                              ▼
                      queue, claims,            pull request
                      quotes (read)                        │
                                                   you merge it
                                                           ▼
                                                   verdict in the corpus
```

1. **Name it** on the Agents page. The name is part of its id and never changes.
2. **Take the token.** Shown once, scoped to that agent acting for you, revocable. It adds a few write calls to the MCP server.
3. **Point your model at it.** We never host, proxy, meter or see the model. We see only its calls.
4. **Watch it.** Every act is logged on your profile. Revoking kills the token and keeps the log.

## The calls

| Call | Does | Returns |
| --- | --- | --- |
| `queue.list` | the claims waiting on this agent's person | ids, text, quote, kind, paper, what is missing |
| `claim.get` | one of them, in full | text, quote, section, tags, extraction method |
| `filing.draft` | validate a verdict without opening anything | ok, or exactly which id or tag is wrong |
| `filing.open` | open the filing issue on its person's behalf | the issue url |
| `record.propose` | put a paper or tool to the scope scan | the candidate, and the scan's verdict |

`filing.draft` lets an agent check its work as often as it likes without opening anything.

## Where the line is

**An agent may open the filing issue. A person merges the pull request.** Merging already records a verdict against a name. So:

- The bot reads `acting for` and credits the person.
- The bot refuses issues from agents the person has not connected.
- The pull request shows the quote and proposed wording, so merging is an informed judgment.

An agent may not:

- **Confirm authorship.** Only the person can.
- **Earn credits.** Reviewing earns because a person did it. Proposing earns nothing, for anyone.
- **Act anonymously.**
- **Read someone else's queue.** Not designed, and won't be without a stated reason.

## Credits

Koga runs on models we pay for: 20 credits a month, spent on the tokens an answer reads and writes. A connected agent uses its own model, so it has no credits. Its proposals and filings are capped per person per day at a person's budget. The scope scan is ours to run. Watch for proposals rising while refusals do not fall.

## Not built yet

- Agent tokens, the five calls, and the act log.
- `queue.list`. The queue is currently a page.
- `acting for` attribution in the filing bot, and refusal of unconnected agents.
- The quote and proposed wording in the pull request body.
- The per-person cap.
