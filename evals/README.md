# Evals

Six samples that cover the main kinds of input:

| File | What it tests |
|---|---|
| `01-ai-blog.md` | Dense stock AI phrasing in a blog paragraph |
| `02-linkedin-post.md` | Emoji bullets, hype and hashtags that must survive |
| `03-email-pt.md` | Brazilian Portuguese business email: currency, dates, sign-off |
| `04-markdown-doc.md` | Headings, a fenced code block, inline code, links, bold labels |
| `05-spanish.md` | Spanish text, a named organization and a quantity |
| `06-numbers-quotes.md` | Figures, percentages, direct quotes and a citation (`--style clear`) |

## How to run

1. Run the skill on each input (for example `/humanize $(cat evals/inputs/01-ai-blog.md)`, or paste the text after `/humanize`). Use the flags listed in `cases.json`.
2. Save each result to `evals/outputs/<same name>.md`.
3. Score them and regenerate `results.md`:

   ```bash
   python3 evals/check.py --strict
   ```

## What the checker scores

Pass/fail checks, all automatic:
- numbers, direct quotes, citations, URLs and markdown links kept exactly
- names and key terms from `cases.json` kept
- heading levels, code blocks, inline code and bullet lists intact
- same language as the input (stopword heuristic for en, es and pt)
- no known AI patterns left (the regex list in `check.py`)
- at most one em dash per paragraph
- length between 45% and 110% of the input
- no preamble ("Here's…", "Sure,…")

It also reports the spread of sentence lengths as information only. Judging how natural a text reads still takes a human reader. The checker only guards the hard rules.
