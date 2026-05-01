# Huxley Skill Registry

The discovery feed for [Huxley](https://github.com/ma-r-s/Huxley) skills. Where any client (the Huxley PWA, a CLI, a third-party browser) goes to find skills it can install.

> **Status**: Tier 1 of the marketplace v2 design. Static JSON, federated by fork, GitHub-curated. See [`docs/skill-marketplace.md`](https://github.com/ma-r-s/Huxley/blob/main/docs/skill-marketplace.md) for the architectural context.

## What this repo is (and isn't)

**This repo is**:

- **The canonical feed** for installable Huxley skills, served as static JSON via GitHub raw / jsdelivr.
- **A metadata-only registry**. Skill code lives on PyPI (or in the skill's own GitHub repo); we point at it.
- **PR-curated**. New skills land via a pull request that adds a `skills/<name>.json` entry; CI validates against `schema.json`; Mario (or future maintainers) review.
- **Forkable for federation**. An organization running a Huxley fleet can fork this repo, apply allow/deny lists, and point its PWA at its own `index.json`. Same pattern Anthropic's [MCP Registry](https://registry.modelcontextprotocol.io/) uses.

**This repo is not**:

- A package host. PyPI is.
- A code-signing or security-scanning service.
- A search backend (yet — that's Tier 2).
- A ratings / reviews store (yet — that's Tier 2).

## Layout

```
huxley-registry/
├── schema.json              # JSON Schema 2020-12 — the contract every entry validates against
├── index.json               # The canonical feed: a summary array of every skill (clients fetch this)
├── skills/
│   ├── audiobooks.json      # Per-skill detail (full metadata)
│   ├── news.json
│   └── ...
├── scripts/
│   ├── validate.py          # Lints every skills/*.json against schema.json
│   └── check_index_sync.py  # Asserts index.json mirrors skills/*.json
└── .github/workflows/
    └── validate.yml         # Runs both scripts on every PR
```

## How clients fetch the feed

Static JSON, no API:

```
https://raw.githubusercontent.com/ma-r-s/huxley-registry/main/index.json
```

Or via jsdelivr's CDN for higher availability:

```
https://cdn.jsdelivr.net/gh/ma-r-s/huxley-registry@main/index.json
```

A client (Huxley PWA, CLI, browser) loads `index.json`, displays the summary list, and follows the `detail` pointer (`skills/<name>.json`) for richer per-skill data on click.

## Adding your skill

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Short version:

1. Publish your skill to PyPI.
2. Fork this repo.
3. Add `skills/<your-skill-name>.json` (no `huxley-skill-` prefix in the filename — `audiobooks.json`, `stocks.json`).
4. Add a corresponding entry to `index.json`.
5. Run `python scripts/validate.py && python scripts/check_index_sync.py` locally to catch errors before opening the PR.
6. Open a PR. CI will validate; Mario will review.

The PR submitter's GitHub account must match the `author.github` field, and the `namespace` must be `io.github.<that-handle>.<skill-name>`. This is the namespace verification — it prevents anyone from submitting on someone else's behalf.

## Tiers

The `tier` field on each entry is curation-only:

- **`first-party`** — maintained in the Huxley repo's workspace by the framework's authors. Iterates lockstep with the SDK; usually the most up-to-date.
- **`community`** — maintained by anyone else. Reviewed at submission, not continuously.
- **`experimental`** — early / unstable. The flag is the skill author's own honesty signal; the registry surfaces it so users can opt in deliberately.

**Every tier installs the same way**: `uv add huxley-skill-<name>`. Tier is not an installation privilege.

## Federation

Forking is supported. To run a private registry for an org / fleet:

1. Fork `ma-r-s/huxley-registry` to `your-org/huxley-registry`.
2. Apply your allow/deny list (delete `skills/*.json` files you don't want; add internal-only ones).
3. Update `index.json` to match (or regenerate from the surviving detail files).
4. Configure your Huxley PWA / CLI to point at your fork's `index.json` URL.

Pulling upstream changes is just a `git pull`; conflicts on `index.json` are deterministic (your changes win for the entries you maintain).

## License

MIT — see [`LICENSE`](LICENSE).
