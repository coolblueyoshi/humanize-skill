#!/usr/bin/env python3
"""Score humanize outputs against the preserve rules and write evals/results.md.

  python3 evals/check.py            # check evals/outputs/* against evals/inputs/*
  python3 evals/check.py --strict   # exit 1 if any check fails

Each case needs evals/inputs/NAME.md, evals/outputs/NAME.md and an entry in
evals/cases.json. Outputs are produced by running the skill (native backend)
on each input; see evals/README.md.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

NUM_RE = re.compile(r"(?<![\w])[$€£R]*\$?\s?\d[\d.,]*%?")
URL_RE = re.compile(r"https?://[^\s)\]>]+")
QUOTE_RE = re.compile(r"\"([^\"\n]{3,})\"|“([^”\n]{3,})”")
CITE_RE = re.compile(r"\[\d+\]|\([A-Z][A-Za-z]+(?: et al\.)?, \d{4}\)")
MDLINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")

STOPWORDS = {
    "en": "the and of to is in that it for with as was on are be this you have not but by".split(),
    "es": "el la de que y en los se del las un por con una para es al lo como más pero sus le ya".split(),
    "pt": "o a de que e do da em um para é com não uma os no se na por mais as dos como mas ao".split(),
}

AI_TELLS = [
    r"\bdelv(e|es|ing)\b", r"\btapestry\b", r"\btestament\b", r"\brealm\b", r"\blandscape\b",
    r"\bjourney\b", r"\bembark", r"\bunlock", r"\bunleash", r"\bharness", r"\bleverag", r"\bseamless",
    r"\brobust\b", r"\bcutting-edge\b", r"\bgame-changer\b", r"\bmultifaceted\b", r"\bholistic\b",
    r"\bfoster", r"\bempower", r"\bmeticulous", r"\bnavigat(e|ing) (this|the)\b",
    r"in today's (fast-paced )?world", r"ever-evolving", r"\b(it's|it is|isn't|is not) (just|only) ",
    r"\bin conclusion\b", r"^\s*ultimately\b", r"\ball in all\b", r"\bit's important to note\b",
    r"\bit's worth noting\b", r"nothing short of", r"world-class",
    # Spanish
    r"en el mundo actual", r"cabe destacar", r"\ben resumen\b", r"\ben conclusión\b",
    r"no se trata (solo|solamente|únicamente)", r"\bsumergir", r"\bholístic", r"\bsin duda\b",
    # Portuguese
    r"no mundo (atual|de hoje|dinâmico de hoje)", r"vale ressaltar", r"\bem suma\b", r"\bem resumo\b",
    r"não se trata apenas", r"não é apenas", r"\balavanc", r"\bjornada\b",
]
PREAMBLE_RE = re.compile(r"^\s*(here('s| is)|sure[,!]|certainly|aquí (tienes|está)|aqui (está|vai)|claro[,!])", re.I)


def norm_quotes(s: str) -> str:
    return s.replace("“", '"').replace("”", '"').replace("’", "'")


def numbers(text: str) -> set:
    out = set()
    for m in NUM_RE.findall(text):
        n = m.strip().rstrip(".,")
        if n:
            out.add(n)
    return out


def detect_lang(text: str) -> str:
    words = re.findall(r"[a-záéíóúâêôãõçñü]+", text.lower())
    scores = {lang: sum(w in sw for w in words) for lang, sw in STOPWORDS.items()}
    return max(scores, key=scores.get)


def sentences(text: str) -> list:
    prose = FENCE_RE.sub("", text)
    prose = "\n".join(l for l in prose.splitlines() if not l.lstrip().startswith(("#", "-", "*", "|", ">")))
    parts = re.split(r"(?<=[.!?])\s+", prose)
    return [p for p in parts if len(p.split()) >= 2]


def check(inp: str, out: str, case: dict) -> list:
    """Return [(check_name, passed, detail)]."""
    res = []
    o = norm_quotes(out)

    missing = sorted(n for n in numbers(inp) if n not in out)
    res.append(("Numbers kept", not missing, ", ".join(missing) or f"{len(numbers(inp))} kept"))

    quotes = [a or b for a, b in QUOTE_RE.findall(norm_quotes(inp))]
    q_missing = [q for q in quotes if q not in o]
    res.append(("Quotes verbatim", not q_missing, "; ".join(q_missing) or f"{len(quotes)} kept"))

    cites = CITE_RE.findall(inp)
    res.append(("Citations kept", all(c in out for c in cites), f"{len(cites)} citation(s)"))

    urls = URL_RE.findall(inp)
    u_missing = [u for u in urls if u not in out]
    res.append(("Links kept", not u_missing and len(MDLINK_RE.findall(inp)) == len(MDLINK_RE.findall(out)),
                ", ".join(u_missing) or f"{len(urls)} URL(s)"))

    names_missing = [n for n in case.get("must_keep", []) if n not in out]
    res.append(("Names & key terms kept", not names_missing, ", ".join(names_missing) or "all present"))

    h_in = [(l, t) for l, t in HEADING_RE.findall(inp)]
    h_out = [(l, t) for l, t in HEADING_RE.findall(out)]
    code_in = FENCE_RE.findall(inp) + INLINE_CODE_RE.findall(FENCE_RE.sub("", inp))
    md_ok = [l for l, _ in h_in] == [l for l, _ in h_out] and all(c in out for c in code_in)
    bullets_in = len(re.findall(r"^\s*[-*] ", inp, re.M))
    bullets_out = len(re.findall(r"^\s*[-*] ", out, re.M))
    md_ok = md_ok and (bullets_in == 0 or bullets_out >= bullets_in)
    res.append(("Markdown & code intact", md_ok,
                f"{len(h_in)} heading(s), {len(code_in)} code span(s), {bullets_in} bullet(s)"))

    lang = detect_lang(out)
    res.append(("Same language", lang == case["lang"], f"expected {case['lang']}, got {lang}"))

    tells_in = [p for p in AI_TELLS if re.search(p, inp, re.I | re.M)]
    tells_out = [p for p in AI_TELLS if re.search(p, out, re.I | re.M)]
    res.append(("AI patterns removed", not tells_out,
                f"{len(tells_in)} found in input, {len(tells_out)} left" + (f": {tells_out}" if tells_out else "")))

    paras = [p for p in re.split(r"\n\s*\n", FENCE_RE.sub("", out)) if p.strip()]
    worst = max((p.count("—") for p in paras), default=0)
    res.append(("Em dashes ≤ 1 per paragraph", worst <= 1, f"in: {inp.count(chr(0x2014))}, out: {out.count(chr(0x2014))}"))

    ratio = len(out.split()) / max(1, len(inp.split()))
    res.append(("Length 45–110% of input", 0.45 <= ratio <= 1.10, f"{ratio:.0%}"))

    res.append(("No preamble", not PREAMBLE_RE.search(out), out.strip().splitlines()[0][:40] if out.strip() else "(empty)"))

    s_in = [len(s.split()) for s in sentences(inp)]
    s_out = [len(s.split()) for s in sentences(out)]
    if len(s_out) >= 3:
        sd_in = statistics.pstdev(s_in) if len(s_in) > 1 else 0.0
        sd_out = statistics.pstdev(s_out)
        res.append(("Sentence-length variety (info)", True, f"stdev {sd_in:.1f} → {sd_out:.1f} words"))
    return res


def main(argv: list) -> int:
    strict = "--strict" in argv
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    lines = [
        "# Eval results",
        "",
        "Generated by `python3 evals/check.py` from `evals/inputs/` and `evals/outputs/`.",
        "Outputs come from running `/humanize` (native backend) on each input; see `evals/README.md`.",
        "The checks are automatic and only cover the preserve rules plus a scan for known AI patterns.",
        "They don't measure whether a text \"passes\" an AI detector, and nothing in this repo claims it will.",
        "",
    ]
    summary, total_fail = [], 0
    blocks = []
    for name, case in cases.items():
        inp = (HERE / "inputs" / f"{name}.md").read_text(encoding="utf-8")
        outp = HERE / "outputs" / f"{name}.md"
        if not outp.exists():
            summary.append(f"| {case['title']} | — | missing output |")
            total_fail += 1
            continue
        out = outp.read_text(encoding="utf-8")
        results = check(inp, out, case)
        fails = [r for r in results if not r[1]]
        total_fail += len(fails)
        scored = [r for r in results if "(info)" not in r[0]]
        summary.append(f"| {case['title']} | `{case['flags'] or 'default'}` | "
                       f"{'PASS' if not fails else 'FAIL'} ({len(scored) - len(fails)}/{len(scored)}) |")
        b = [f"## {case['title']} (`{name}`)", "",
             f"Command: `/humanize {case['flags'] + ' ' if case['flags'] else ''}<text>`", "",
             "**Before**", "", "````markdown", inp.rstrip(), "````", "",
             "**After**", "", "````markdown", out.rstrip(), "````", "",
             "| Check | Result | Detail |", "|---|---|---|"]
        for check_name, ok, detail in results:
            b.append(f"| {check_name} | {'pass' if ok else '**FAIL**'} | {detail.replace('|', '/')} |")
        blocks += b + [""]
    lines += ["## Summary", "", "| Sample | Flags | Result |", "|---|---|---|", *summary, "",
              f"**{len(cases)} samples, {total_fail} failed check(s).**", ""]
    lines += blocks
    (HERE / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(summary))
    print(f"{total_fail} failed check(s)")
    return 1 if (strict and total_fail) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
