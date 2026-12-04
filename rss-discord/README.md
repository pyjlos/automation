# rss-discord

Polls engineering blog RSS/Atom feeds and posts new articles to a Discord channel via
webhook. Runs hourly via `.github/workflows/rss-discord.yml`; no local machine required.

## Adding a feed

Add an entry to `feeds.json`:

```json
{ "name": "Some Blog", "feed_url": "https://example.com/feed" }
```

The next run seeds `seen.json` for that feed without posting its backlog, then posts new
entries on subsequent runs.

## AWS blog choice

AWS publishes many separate team blogs. This tracks the **AWS Architecture Blog**
(`https://aws.amazon.com/blogs/architecture/feed/`) as the single most broadly
engineering-focused one, rather than enumerating every AWS blog.

## Feeds not included

Two requested blogs have no official public RSS/Atom feed as of this writing, so they
were left out rather than guessing or relying on an unofficial scraper feed:

- **Uber Engineering** — the legacy `eng.uber.com/feed/` 404s and the current blog has
  no feed link or working `/rss`/`/feed` path.
- **Anthropic Engineering** — `anthropic.com/engineering` has no `/rss.xml` or `/feed`;
  only unofficial third-party scraper feeds exist.

If either publishes an official feed later, add it to `feeds.json` as usual.
