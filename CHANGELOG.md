# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-08

### Added
- `humanize` skill (`skills/humanize/SKILL.md`) for Claude Code and the Claude apps.
- `native` backend with a detailed rubric in `references/style-rules.md`: preserve rules, rhythm, plain words, filler and hedging cuts, stock AI patterns, and Spanish and Portuguese tells.
- Optional `clever-api` backend (`scripts/clever_api.py`, stdlib only) using the user's `CLEVER_API_KEY`, with a one-line notice and a fallback to `native` on any failure.
- Flags: `--style normal|clear`, `--backend native|clever-api`, `--diff`.
- Paragraph-aware chunking above 3,000 words (`scripts/chunk.py`) with exact rejoin.
- Plugin manifest and marketplace catalog: install with `claude plugin install humanize@humanize-skill`.
- pytest suite (chunking, mocked API client, fallback path) and 6 eval samples with an automatic preserve-rule checker.
- `dist/humanize.zip` for uploading the skill to the Claude apps, and an end-to-end marketplace install record in `evals/e2e/`.
