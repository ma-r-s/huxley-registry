# Contributing a skill to the registry

Step-by-step. Should take 15-20 minutes if your skill is already on PyPI.

## Prerequisites

- Your skill is **published to PyPI** as `huxley-skill-<name>` (or self-hosted on `git+https://...` for private). The registry is metadata-only; we don't host code.
- Your skill's source repo is **public** so users can read it before installing. Open-source license recommended.
- Your skill's README has at least the install command and one example voice intent.
- Your **GitHub username** is the author identity. The PR submitter's account must match the `author.github` field in your entry.

## Step 1 — fork and clone

```bash
git clone git@github.com:<your-username>/huxley-registry.git
cd huxley-registry
```

(Fork via the GitHub UI first if you haven't.)

## Step 2 — write your `skills/<name>.json`

Use one of the existing entries as a template. The simplest first-party skill is [`skills/system.json`](skills/system.json); the canonical third-party reference is [`skills/stocks.json`](skills/stocks.json).

The full schema with field-by-field documentation is in [`schema.json`](schema.json). The required fields:

- **`namespace`** — `io.github.<your-github-handle>.<skill-name>`. Must match your GitHub account.
- **`name`** — The PyPI package name, with the `huxley-skill-` prefix.
- **`display_name`** — Human-readable. Title case, under 40 chars.
- **`tagline`** — One-line pitch under 100 chars.
- **`description`** — Longer paragraph (up to 1000 chars). Plain text or simple Markdown.
- **`version`** — Latest released semver.
- **`tier`** — `community` (almost always — `first-party` is reserved for skills maintained in the Huxley repo's workspace).
- **`author`** — `{ github: <handle>, name: <display name> }`. Optional `email`.
- **`license`** — SPDX identifier, e.g. `MIT`, `Apache-2.0`.
- **`huxley_sdk_min`** — Minimum `huxley-sdk` version your skill works against.
- **`categories`** — 1-4 from the controlled vocabulary in `schema.json`.
- **`voice_intents`** — 1-10 example utterances. Plain user-spoken text.
- **`links`** — `{ source, docs }` required; `issues` and `homepage` optional.
- **`install`** — `{ pypi: <package-name>, command: "uv add <package-name>" }`.
- **`config_schema_present`** — `true` if your skill declares `Skill.config_schema` non-None.
- **`platforms`** — One or more of `linux`, `darwin`, `windows`. List only what you've tested.
- **`submitted_at`** — Today's date in `YYYY-MM-DD`.

## Step 3 — add a summary entry to `index.json`

The `skills` array in `index.json` is the canonical feed clients fetch. For each detail file, add a summary entry that mirrors a subset of fields. Use existing entries as a template; the fields the index summary mirrors are listed in `scripts/check_index_sync.py` (and CI will reject your PR if they disagree with your detail file).

## Step 4 — validate locally

```bash
pip install jsonschema==4.23.0
python scripts/validate.py
python scripts/check_index_sync.py
```

Both must pass. The validator pinpoints schema violations by JSON path; the sync checker catches index/detail disagreement.

## Step 5 — open the PR

Open the PR from your fork. Title format: `Add <skill-name>` or `Update <skill-name> to <version>`.

The PR description should answer:

- What does the skill do (one sentence)?
- What's the install command (`uv add huxley-skill-<name>`)?
- One example voice intent the LLM should route to it.

## Step 6 — review

Mario (or future registry maintainers) review:

1. **Namespace verification**: the PR's GitHub login matches `author.github` and the namespace's handle portion.
2. **Package installs cleanly**: a quick `uv add <pkg>` in a clean venv.
3. **Source is reasonable**: a glance at the skill's source code on GitHub. Not a security audit; just a "this isn't obviously malicious or broken" check.
4. **Metadata is honest**: voice intents reflect what the skill actually handles; `config_schema_present` matches reality; `huxley_sdk_min` reflects what the skill actually requires.

Reasonable PRs merge in days, not weeks. If something needs changing, expect comments.

## Updating an existing entry

Open a PR editing your existing `skills/<name>.json` and the matching `index.json` row. Bump `version`, update `submitted_at`, add a line in your skill's CHANGELOG.md. Same review path.

## Deprecating a skill

If your skill is abandoned or superseded, set `deprecated: true` and add `deprecation_reason: "<one sentence, ideally pointing at a successor>"`. The registry hides deprecated skills from default browsing but keeps the entry for reproducibility — users with the skill already installed don't lose anything.

## Removing a skill

The bar is high: removal breaks every running deployment that has the skill installed. We prefer `deprecated: true` for almost all cases. Removal is for skills that turn out to be malicious / impersonating / legally compromised. Open an issue first to discuss.

## Style

- Tagline: under 100 chars, ends with a period, no marketing fluff.
- Description: lead with the most useful sentence. No "this is the best..." language.
- Voice intents: phrase them as a user would speak them. "what's the news" not "Tool: news_get(query)".
- Categories: use the existing vocabulary; if no category fits, open an issue to propose adding one.

## Questions

Open an issue at https://github.com/ma-r-s/huxley-registry/issues.
