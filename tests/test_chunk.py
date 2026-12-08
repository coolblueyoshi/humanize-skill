import json

import pytest

import chunk
from chunk import count_words, join_chunks, split_into_chunks


def para(n_words: int, word: str = "word") -> str:
    """A paragraph of n_words words made of short sentences."""
    words = [word] * n_words
    for i in range(9, n_words, 10):
        words[i] = word + "."
    return " ".join(words)


def roundtrip(text, max_words):
    chunks = split_into_chunks(text, max_words)
    assert "".join(t + s for t, s in chunks) == text
    assert join_chunks([t for t, _ in chunks], [s for _, s in chunks]) == text
    return chunks


def test_count_words_spaces_and_cjk():
    assert count_words("one two  three\nfour") == 4
    assert count_words("") == 0
    assert count_words("日本語") == 3
    assert count_words("Hola, ¿qué tal?") == 3


def test_short_text_is_one_chunk():
    text = "First paragraph.\n\nSecond paragraph."
    assert split_into_chunks(text, 3000) == [(text, "")]


def test_exactly_at_limit_is_one_chunk():
    text = para(3000)
    assert len(split_into_chunks(text)) == 1


def test_splits_on_paragraph_boundaries_above_limit():
    paras = [para(1200, w) for w in ("alpha", "beta", "gamma", "delta")]
    text = "\n\n".join(paras)
    chunks = roundtrip(text, 3000)
    assert len(chunks) == 2
    for t, _ in chunks:
        assert count_words(t) <= 3000
        # no paragraph was cut in half
        assert all(p in paras for p in t.split("\n\n"))


def test_preserves_irregular_separators_and_edges():
    text = "\n\nIntro line.  \n \n\n" + para(40, "x") + "\n\n\n" + para(40, "y") + "\n"
    chunks = roundtrip(text, 50)
    assert len(chunks) >= 2


def test_does_not_split_inside_code_fence():
    code = "```python\n" + "\n\n".join(f"x{i} = {i}" for i in range(30)) + "\n```"
    text = para(20, "a") + "\n\n" + code + "\n\n" + para(20, "b")
    chunks = roundtrip(text, 25)
    assert any(code in t for t, _ in chunks), "fenced block must stay in one chunk"


def test_oversize_paragraph_splits_by_sentence():
    text = para(250)
    chunks = roundtrip(text, 100)
    assert len(chunks) >= 3
    for t, _ in chunks:
        assert count_words(t) <= 100
        assert t.rstrip().endswith(".") or t is chunks[-1][0]


def test_oversize_sentence_without_punctuation_splits_by_words():
    text = " ".join(["w"] * 230)
    chunks = roundtrip(text, 100)
    assert all(count_words(t) <= 100 for t, _ in chunks)


def test_join_strips_editor_trailing_newlines():
    text = para(30, "a") + "\n\n" + para(30, "b")
    chunks = split_into_chunks(text, 40)
    edited = [t.upper() + "\n" for t, _ in chunks]
    out = join_chunks(edited, [s for _, s in chunks])
    assert "\n\n\n" not in out
    assert out.startswith("A A") and "B B" in out


def test_join_length_mismatch():
    with pytest.raises(ValueError):
        join_chunks(["a"], [])


def test_invalid_max_words():
    with pytest.raises(ValueError):
        split_into_chunks("hi", 0)


def test_cli_split_join_roundtrip(tmp_path, capsys):
    text = "\n\n".join(para(60, w) for w in ("um", "dois", "tres", "quatro"))
    src = tmp_path / "in.md"
    src.write_text(text, encoding="utf-8")
    out = tmp_path / "chunks"
    assert chunk.main(["split", str(src), "--out", str(out), "--max-words", "100"]) == 0
    manifest = json.loads((out / "manifest.json").read_text())
    assert len(manifest["files"]) == 4
    capsys.readouterr()
    assert chunk.main(["join", str(out)]) == 0
    assert capsys.readouterr().out == text


def test_cli_count(tmp_path, capsys):
    f = tmp_path / "t.md"
    f.write_text("a b c", encoding="utf-8")
    assert chunk.main(["count", str(f)]) == 0
    assert capsys.readouterr().out.strip() == "3"
