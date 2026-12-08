"""The fallback path: clever_api.py signals failure with a non-zero exit code and a
single stderr line, and SKILL.md tells Claude to report that line and use native."""
import json
import re
import subprocess
import sys
import urllib.error

import clever_api
from conftest import ROOT, SKILL_DIR

SCRIPT = SKILL_DIR / "scripts" / "clever_api.py"


def never_called(*a, **k):
    raise AssertionError("no HTTP call should be made")


def test_missing_key_exits_2_with_one_line(tmp_path, capsys):
    f = tmp_path / "in.md"
    f.write_text("Some text.", encoding="utf-8")
    code = clever_api.main([str(f)], opener=never_called, env={})
    err = capsys.readouterr()
    assert code == 2
    assert err.out == ""
    assert err.err.strip() == "clever-api: CLEVER_API_KEY is not set"
    assert err.err.count("\n") == 1


def test_api_failure_exits_3_with_one_line(tmp_path, capsys):
    f = tmp_path / "in.md"
    f.write_text("Some text.", encoding="utf-8")

    def boom(req, timeout=None):
        raise urllib.error.URLError("connection refused")

    code = clever_api.main([str(f)], opener=boom, env={"CLEVER_API_KEY": "k"})
    err = capsys.readouterr()
    assert code == 3
    assert err.out == ""
    assert err.err.startswith("clever-api: could not reach the API")
    assert err.err.count("\n") == 1


def test_success_exits_0(tmp_path, capsys):
    f = tmp_path / "in.md"
    f.write_text("Some text.", encoding="utf-8")

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps({"humanized_text": "Rewritten."}).encode()

    code = clever_api.main(["--style", "clear", str(f)], opener=lambda req, timeout=None: R(),
                           env={"CLEVER_API_KEY": "k"})
    assert code == 0
    assert capsys.readouterr().out == "Rewritten."


def test_empty_input_and_bad_style(tmp_path, capsys):
    f = tmp_path / "empty.md"
    f.write_text("  \n", encoding="utf-8")
    assert clever_api.main([str(f)], opener=never_called, env={"CLEVER_API_KEY": "k"}) == 4
    assert clever_api.main(["--style", "fancy", str(f)], opener=never_called, env={}) == 4


def test_real_process_without_key_falls_back(tmp_path):
    """End to end as the skill runs it: a subprocess with no key and no network."""
    f = tmp_path / "in.md"
    f.write_text("Hello.", encoding="utf-8")
    env = {"PATH": "/usr/bin:/bin"}
    p = subprocess.run([sys.executable, str(SCRIPT), str(f)], capture_output=True, text=True, env=env)
    assert p.returncode == 2
    assert p.stdout == ""
    assert p.stderr.strip() == "clever-api: CLEVER_API_KEY is not set"


def test_skill_md_documents_fallback_and_portable_frontmatter():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1)
    top_keys = {line.split(":", 1)[0] for line in fm.splitlines() if line and not line.startswith(" ")}
    # Keys allowed when a skill is uploaded to the Claude apps / Skills API.
    assert top_keys <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    assert re.search(r"^name: humanize$", fm, re.M)
    desc = re.search(r"^description: (.+)$", fm, re.M).group(1)
    assert len(desc) <= 1024 and "<" not in desc and ">" not in desc
    assert "Any other exit code" in text and "native" in text
    assert "cleverhumanizer.ai" in text and "Never open, script or automate" in text
    assert len(text.splitlines()) < 500


def test_no_browser_automation_anywhere():
    banned = re.compile(r"playwright|selenium|puppeteer|webdriver", re.I)
    for path in (ROOT / "skills").rglob("*"):
        if path.is_file() and path.suffix in {".py", ".md"}:
            body = path.read_text(encoding="utf-8")
            if path.name == "SKILL.md":
                body = body.replace("Playwright, Selenium", "")  # the prohibition itself
            assert not banned.search(body), f"browser automation reference in {path}"


def test_manifests_are_consistent():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert plugin["name"] == "humanize"
    assert market["owner"]["name"]
    (entry,) = market["plugins"]
    assert entry["name"] == plugin["name"]
    assert entry["source"] == "./"


def test_dist_zip_matches_skill_folder():
    """dist/humanize.zip (for upload to the Claude apps) must match skills/humanize."""
    import zipfile
    zpath = ROOT / "dist" / "humanize.zip"
    with zipfile.ZipFile(zpath) as z:
        zipped = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    on_disk = {
        str(p.relative_to(SKILL_DIR.parent)): p.read_bytes()
        for p in SKILL_DIR.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    assert zipped == on_disk, "rebuild dist/humanize.zip (see CONTRIBUTING.md)"
    assert all(n.startswith("humanize/") for n in zipped)
