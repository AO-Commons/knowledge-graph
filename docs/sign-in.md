# Signing in

Sign-in is built but switched off. The site works without it. A maintainer has to turn it on.

## Why it needs a server

The site is static, on GitHub Pages. OAuth needs a client secret, which cannot live in a page. `auth/worker.js` is a Cloudflare Worker that holds it. It is a separate Worker so it answers to only one set of credentials.

You don't need to sign in to see who built what. The People view reads the public contribution log. Signing in marks your own acts as yours and, later, will let you act as yourself.

## Turning it on

1. Register a GitHub OAuth App with the Worker's `/callback` as the callback URL. This step is manual.
2. Run `wrangler secret put` for `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` and `SESSION_SECRET` (any long random string).
3. Check `SITE_ORIGIN` in `auth/wrangler.toml` is the Pages origin (currently `https://ao-commons.github.io`), then deploy.

## What a session holds

- **The numeric GitHub account id.** GitHub frees renamed handles for anyone to claim, so a session never keys on the handle. The handle is for display.
- **No access token.** The flow asks for no scope, so a leaked token could not write.

A session grants no standing. Whether an account's judgment counts as an author's is set offline by the attestation ladder in `data/people/`, by a person who records how they checked. A session must never set `by_author`.

## The write path (open decision)

Filing from the site means writing to the corpus. Two options:

| Option | For | Against |
|---|---|---|
| (a) The signed-in person's own token | The pull request is theirs | Needs `public_repo` scope and a user token held for the session |
| (b) A bot token that records who asked | No user token at rest | git history credits a bot with a person's decision |

Whoever accepts the risk chooses. The code does not.

Either way:

- A filing lands as a pull request, never a direct commit. `merge_filing.py` and the review path assume this.
- Site acts are recorded in `data/contributions.json` against whoever performed them.

## Trusted reviewers

Also open: what is a trusted reviewer? The ladder has `claimed`, `vouched` and `verified`. `verified` is empty because nothing yet produces a proof a stranger could re-check. Signing in proves control of a GitHub account. It can support a vouch but not replace one.
