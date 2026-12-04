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
