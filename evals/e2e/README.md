# End-to-end check (v1.0.0)

Run on 2026-12-08 against the published GitHub repo, in a fresh, empty `HOME`.

## Install from the marketplace

```console
$ claude plugin marketplace add coolblueyoshi/humanize-skill
√ Successfully added marketplace: humanize-skill (declared in user settings)
$ claude plugin install humanize@humanize-skill
√ Successfully installed plugin: humanize@humanize-skill (scope: user)
$ claude plugin list
  > humanize@humanize-skill
    Version: 1.0.0
    Status: √ enabled
```

The session's init event registered the command `humanize:humanize`, so it's typed as `/humanize:humanize`. A manual copy into `~/.claude/skills/humanize` registered `humanize` (`/humanize`) instead. The installed `SKILL.md` was identical to the repo's.

## Fallback path from the installed copy

```console
$ python3 <installed>/skills/humanize/scripts/clever_api.py in.md     # no CLEVER_API_KEY
clever-api: CLEVER_API_KEY is not set
exit=2
```

## Run

```text
/humanize:humanize --diff <contents of evals/inputs/03-email-pt.md>
```

Output: [`03-email-pt.diff-output.md`](03-email-pt.diff-output.md). The rewrite is the same as `evals/outputs/03-email-pt.md`, followed by a Portuguese "O que mudou" list (the `--diff` flag). Scored with `evals/check.py` on the text above the `---`: 11/11 checks pass.

The headless `claude -p` in the test container wasn't signed in to a model, so the rewrite step was done by Claude in the authoring session, following the installed `SKILL.md` and `references/style-rules.md`. The install, command registration and script steps ran through the real CLI.
