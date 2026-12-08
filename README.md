# humanize

A free, open-source Claude skill that rewrites text so it reads like a person wrote it, without changing its facts, numbers, quotes, links or formatting.

Type `/humanize` followed by your text (or right after pasting text), and you get back only the rewritten text.

> Not affiliated with CleverFiles or cleverhumanizer.ai. The optional `clever-api` backend calls their official API with your own key. It never automates their website.

---

## Install (30 seconds)

### Claude Code: plugin (recommended, easy to update)

```bash
claude plugin marketplace add coolblueyoshi/humanize-skill
claude plugin install humanize@humanize-skill
```

Or, inside a Claude Code session: `/plugin marketplace add coolblueyoshi/humanize-skill`, then `/plugin install humanize@humanize-skill`.

Plugin skills are namespaced, so the command is **`/humanize:humanize`**.

### Claude Code: manual install (gives you plain `/humanize`)

```bash
git clone --depth 1 https://github.com/coolblueyoshi/humanize-skill.git /tmp/humanize-skill \
  && mkdir -p ~/.claude/skills \
  && cp -R /tmp/humanize-skill/skills/humanize ~/.claude/skills/
```

The command is **`/humanize`**. To install it for a single project instead, copy the folder to `.claude/skills/humanize` in that project. Start a new Claude Code session to pick it up.

| Install method | Where the skill lives | Command |
|---|---|---|
| Plugin marketplace | Claude Code plugin cache | `/humanize:humanize` |
| Manual (personal) | `~/.claude/skills/humanize/SKILL.md` | `/humanize` |
| Manual (project) | `.claude/skills/humanize/SKILL.md` | `/humanize` |

### Claude apps (claude.ai, desktop, mobile)

Download [`dist/humanize.zip`](https://github.com/coolblueyoshi/humanize-skill/raw/main/dist/humanize.zip) (or zip the `skills/humanize` folder yourself). Then upload it as a custom skill from the Skills section of your Claude settings (see [Anthropic's help center](https://support.claude.com) if you can't find it; custom skills need code execution turned on). In the apps, ask "humanize this: …" or type `/humanize` if your app shows skills in the slash menu. The frontmatter only uses fields the apps accept.

---

## Before / after

**Before**

> In today's fast-paced world, remote work has become more than just a trend — it's a fundamental shift in how we approach productivity. As organizations navigate this ever-evolving landscape, it's important to note that the benefits are truly multifaceted: flexibility, autonomy, and work-life balance. Let's delve into why companies like GitLab, which has operated fully remote since 2014, are leveraging asynchronous communication to unlock their teams' full potential. It's not just about where you work — it's about how you work. Ultimately, embracing remote work is a testament to the power of trust in the modern workplace.

**After** (`/humanize`)

> Remote work has changed how many companies think about productivity, and the change looks permanent. The upside shows up in more than one place: people get flexibility, autonomy and a better work-life balance. Take GitLab. It has been fully remote since 2014 and relies on asynchronous communication so its teams can do their best work without everyone being online at once. Where you work matters less than how you work. And going remote says a lot about how much a company trusts its people.

More examples, including Spanish, Portuguese, markdown, and text full of numbers and quotes, are in [evals/results.md](evals/results.md).

---

## Usage

```text
/humanize <text>
/humanize --style clear <text>
/humanize --diff <text>
/humanize --backend clever-api --style normal <text>
/humanize                      # uses the most recent text you pasted
```

| Flag | Values | Default | What it does |
|---|---|---|---|
| `--style` | `normal`, `clear` | `normal` | `normal` gives flowing prose. `clear` gives a tighter structure, with each paragraph leading with its point (Clever's "Clear & Structured"). |
| `--backend` | `native`, `clever-api` | `native` | Chooses who does the rewrite (see below). |
| `--diff` | none | off | Adds a short "What changed" list after the text. |

Put flags before the text. If there's no text after the command, the skill uses the last text you pasted. If there isn't any, it asks you for some.

**What it always keeps:** meaning, facts, numbers, names, direct quotes (word for word), citations, links, code, and markdown structure (headings, lists, tables). It replies in the same language and regional variety as your input. It's tested on English, Spanish and Portuguese.

**What it removes:** stock AI patterns such as "It's not X, it's Y", "delve", "In today's fast-paced world", reflexive lists of three, em-dash overuse and "In conclusion" closers. It also cuts filler and stacked hedges and fixes a flat, same-length sentence rhythm. The full rubric is in [`skills/humanize/references/style-rules.md`](skills/humanize/references/style-rules.md).

**Long texts:** anything over 3,000 words is split at paragraph boundaries (never inside a code block), rewritten chunk by chunk, and rejoined using the original spacing.

---

## Backends

One interface, two adapters.

### `native` (default, zero setup)

Claude does the rewrite itself, following [`references/style-rules.md`](skills/humanize/references/style-rules.md). No keys, no network, no extra installs.

### `clever-api` (optional, bring your own key)

Calls CleverFiles' official humanize API (`POST /v1/humanize`) through [`scripts/clever_api.py`](skills/humanize/scripts/clever_api.py), which uses only the Python standard library.

```bash
export CLEVER_API_KEY="your-key"        # from CleverFiles; the API is waitlist-only
# optional, if CleverFiles gives you a different host:
export CLEVER_API_BASE_URL="https://..."
```

The API isn't publicly documented yet, so the base URL, auth header, request fields and response fields all sit in one clearly marked **`CLEVER API CONFIG`** block at the top of `clever_api.py`. Check those values against what CleverFiles sends you. `--style normal` maps to "Normal" and `--style clear` maps to "Clear & Structured".

If the key is missing or the call fails, the skill tells you in one line and falls back to `native`. Output from the API is also checked against the preserve rules, and anything it changed (a number, a quote, a link) is put back.

**This project never automates the cleverhumanizer.ai website.** No browser automation, no Playwright or Selenium, no clicking buttons. Their Terms (§6.3) forbid scripts. Only the official API counts as the `clever-api` backend.

---

## Responsible use

Use this to make your own writing clearer and more natural. Follow your school's, employer's or publisher's rules on AI-assisted writing, and disclose AI help where those rules ask you to. This skill doesn't promise to get text past AI detectors, and you shouldn't rely on it for that.

---

## Development

```text
humanize-skill/
├── .claude-plugin/plugin.json        plugin manifest
├── .claude-plugin/marketplace.json   marketplace catalog (this repo is the marketplace)
├── skills/humanize/SKILL.md          the skill
├── skills/humanize/references/style-rules.md
├── skills/humanize/scripts/clever_api.py   optional API backend (stdlib only)
├── skills/humanize/scripts/chunk.py        paragraph-aware chunking (stdlib only)
├── tests/                            pytest: chunking, API client (mocked HTTP), fallback
├── evals/                            6 samples, outputs, checker, results.md, e2e/ install check
└── dist/humanize.zip                 the skill folder, zipped for upload to the Claude apps
```

```bash
python3 -m pytest -q                 # unit tests, no network
python3 evals/check.py --strict      # re-score evals/outputs and regenerate evals/results.md
claude plugin validate .             # validate the plugin + marketplace manifests
```

## Contributing new style rules

The rubric is the product, and new rules are the most useful contribution. In short: add the pattern, one real example and the fix to `references/style-rules.md`, add a sample to `evals/` that shows it, and run the checks. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
