#!/usr/bin/env python3
"""Paragraph-aware chunking for the humanize skill. Standard library only.

Texts above MAX_WORDS (default 3,000 words, the per-request cap of the Clever
API) are split at paragraph boundaries, never inside a fenced code block. Each
chunk remembers the exact whitespace that followed it, so rewritten chunks can
be joined back without visible seams.

CLI:
  chunk.py count [FILE]                      print the word count (stdin if no FILE)
  chunk.py split [FILE] --out DIR [--max-words N]
                                             write DIR/chunk_001.md ... + DIR/manifest.json
  chunk.py join DIR                          print the chunks joined back together
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

MAX_WORDS = 3000

# CJK / kana / hangul characters count as one word each; everything else is
# counted as whitespace-separated tokens.
_CJK = "぀-ヿ㐀-䶿一-鿿가-힯"
_WORD_RE = re.compile(rf"[{_CJK}]|[^\s{_CJK}]+")

# A paragraph break: a run of blank lines, including trailing spaces on the
# line before it, so the paragraph text itself never ends in whitespace.
_PARA_SEP_RE = re.compile(r"[ \t]*\n[ \t]*\n(?:[ \t]*\n)*")
_SENTENCE_SEP_RE = re.compile(r"(?<=[.!?。！？])\s+")
_FENCE_RE = re.compile(r"^[ \t]*(```|~~~)[^\n]*\n.*?^[ \t]*\1[ \t]*$", re.M | re.S)

Chunk = Tuple[str, str]  # (text, separator that followed it in the original)


def count_words(text: str) -> int:
    """Approximate word count that also works for languages without spaces."""
    return len(_WORD_RE.findall(text))


def _fence_spans(text: str) -> List[Tuple[int, int]]:
    return [(m.start(), m.end()) for m in _FENCE_RE.finditer(text)]


def _split_units(text: str, sep_re: re.Pattern, protect_fences: bool) -> List[Chunk]:
    """Split text into (unit, separator) pairs. Joining unit+sep for every pair
    reproduces the input exactly."""
    spans = _fence_spans(text) if protect_fences else []
    units: List[Chunk] = []
    pos = 0
    for m in sep_re.finditer(text):
        if any(s <= m.start() < e for s, e in spans):
            continue  # never split inside a fenced code block
        units.append((text[pos:m.start()], m.group(0)))
        pos = m.end()
    units.append((text[pos:], ""))
    return units


def _split_oversize(unit: str, max_words: int) -> List[Chunk]:
    """Split a single paragraph that is longer than max_words: by sentence first,
    then by words as a last resort. Fenced code is never split."""
    if _FENCE_RE.fullmatch(unit.strip()):
        return [(unit, "")]
    sentences = _split_units(unit, _SENTENCE_SEP_RE, protect_fences=False)
    out: List[Chunk] = []
    for sent, sep in sentences:
        if count_words(sent) <= max_words:
            out.append((sent, sep))
            continue
        words = _split_units(sent, re.compile(r"\s+"), protect_fences=False)
        out.extend(_pack(words, max_words))
        out[-1] = (out[-1][0], sep)
    return _pack(out, max_words)


def _pack(units: List[Chunk], max_words: int) -> List[Chunk]:
    """Greedily group consecutive units into chunks of at most max_words."""
    chunks: List[Chunk] = []
    buf, buf_words, last_sep = "", 0, ""
    for text, sep in units:
        n = count_words(text)
        if buf and buf_words + n > max_words:
            chunks.append((buf, last_sep))
            buf, buf_words = "", 0
        buf = buf + last_sep + text if buf else text
        buf_words += n
        last_sep = sep
    if buf or not chunks:
        chunks.append((buf, last_sep))
    return chunks


def split_into_chunks(text: str, max_words: int = MAX_WORDS) -> List[Chunk]:
    """Return [(chunk_text, separator_after), ...]. Text at or under max_words
    comes back as a single chunk. "".join(c + s for c, s in chunks) == text."""
    if max_words < 1:
        raise ValueError("max_words must be >= 1")
    if count_words(text) <= max_words:
        return [(text, "")]
    head = re.match(r"(?:[ \t]*\n)*", text).group(0)
    tail = re.search(r"\s*\Z", text[len(head):]).group(0)
    core = text[len(head):len(text) - len(tail)] if tail else text[len(head):]

    units: List[Chunk] = []
    for para, sep in _split_units(core, _PARA_SEP_RE, protect_fences=True):
        if count_words(para) > max_words:
            pieces = _split_oversize(para, max_words)
            pieces[-1] = (pieces[-1][0], sep)
            units.extend(pieces)
        else:
            units.append((para, sep))
    chunks = _pack(units, max_words)
    first_text, first_sep = chunks[0]
    chunks[0] = (head + first_text, first_sep)
    last_text, _ = chunks[-1]
    chunks[-1] = (last_text, tail)
    return chunks


def join_chunks(texts: List[str], separators: List[str], strip: bool = True) -> str:
    """Join (possibly rewritten) chunk texts using the original separators.
    With strip=True, trailing whitespace an editor added to a chunk is removed
    first, so the original paragraph spacing is what the reader sees."""
    if len(texts) != len(separators):
        raise ValueError("texts and separators must be the same length")
    parts = []
    for t, s in zip(texts, separators):
        parts.append((t.rstrip() if strip and s else t) + s)
    return "".join(parts)


def _read_input(path: str | None) -> str:
    if path and path != "-":
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("count", help="print the word count")
    c.add_argument("file", nargs="?")
    s = sub.add_parser("split", help="split into chunk files")
    s.add_argument("file", nargs="?")
    s.add_argument("--out", required=True)
    s.add_argument("--max-words", type=int, default=MAX_WORDS)
    j = sub.add_parser("join", help="join chunk files back together")
    j.add_argument("dir")
    args = p.parse_args(argv)

    if args.cmd == "count":
        print(count_words(_read_input(args.file)))
        return 0
    if args.cmd == "split":
        chunks = split_into_chunks(_read_input(args.file), args.max_words)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        names = []
        for i, (text, _) in enumerate(chunks, 1):
            name = f"chunk_{i:03d}.md"
            (out / name).write_text(text, encoding="utf-8")
            names.append(name)
        manifest = {"files": names, "separators": [sep for _, sep in chunks],
                    "max_words": args.max_words}
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"{len(chunks)} chunk(s) written to {out}")
        for name, (text, _) in zip(names, chunks):
            print(f"  {name}: {count_words(text)} words")
        return 0
    if args.cmd == "join":
        d = Path(args.dir)
        manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        texts = [(d / n).read_text(encoding="utf-8") for n in manifest["files"]]
        sys.stdout.write(join_chunks(texts, manifest["separators"]))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
