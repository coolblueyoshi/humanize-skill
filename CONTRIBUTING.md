# Contributing

Thanks for helping make `humanize` better. The most useful contributions are **new style rules** backed by real examples.

## Adding a style rule

1. **Find the pattern in the wild.** Paste a real sentence (or a lightly anonymized one) that shows it.
2. **Add it to [`skills/humanize/references/style-rules.md`](skills/humanize/references/style-rules.md)** in the right section:
   - section 2.3 for filler and hedging
   - the table in section 2.4 for stock AI patterns (pattern | example | fix)
   - section 2.6 for language-specific tells (add a new language heading if needed)
3. **Make it specific.** Two people reading the rule should apply it the same way. "Sound more natural" isn't a rule. "Replace *in order to* with *to*" is.
4. **Don't break the preserve rules.** A rule can never ask the model to change a number, name, quote, citation, link, code or the author's stance.
5. **Add it to the checker** if a regex can catch it: append to `AI_TELLS` in [`evals/check.py`](evals/check.py).
6. **Add or extend an eval sample** in `evals/inputs/` (and its entry in `evals/cases.json`) that contains the pattern. Run `/humanize` on it, save the result to `evals/outputs/`, then run:

   ```bash
   python3 -m pytest -q
   python3 evals/check.py --strict
   ```

7. Open a pull request with the before/after in the description.

## Code changes

- Scripts must stay **standard library only** (no pip dependencies) so the skill works anywhere Python 3.9+ runs.
- Add tests in `tests/` for any change to `chunk.py` or `clever_api.py`. Tests never touch the network. Use the fake opener pattern in `tests/test_clever_api.py`.
- Keep `SKILL.md` under 500 lines, and keep its frontmatter to `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` so it still uploads to the Claude apps.
- Run `claude plugin validate .` if you touch `.claude-plugin/`.

## Hard rule

Never add code, instructions or docs that automate the cleverhumanizer.ai website (browser automation, Playwright, Selenium, scripted clicking). Its Terms (§6.3) forbid it, and `tests/test_fallback.py` checks for it.

## Releases

Bump `version` in `.claude-plugin/plugin.json` and `metadata.version` in `SKILL.md`, add a `CHANGELOG.md` entry, and tag `vX.Y.Z`.

Whenever anything in `skills/humanize/` changes, rebuild the app upload zip (a test fails if you forget):

```bash
rm -f dist/humanize.zip
cd skills && find humanize -name __pycache__ -prune -o -type f -print | sort | zip -q -X -D ../dist/humanize.zip -@
```
