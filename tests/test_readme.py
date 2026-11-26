"""What the README and the CHANGELOG tell the user, where the plugin's behaviour rests on their words (the behaviour
itself is tested beside the code): what only a real run confirms is listed, and what goose's sources answer is not;
what it cannot make safe and what goose still reaches are said; the install's pin and its hosts; a folder's plugins
asked about; when what goose kept of a folder's answers is reset. Read as text, nothing run."""
from __future__ import annotations

import re
from pathlib import Path

from plugin_platform_goose import constants

HERE = Path(__file__).resolve().parent.parent


def words(name: str) -> str:
    """A file's text with its line breaks and runs of spaces as one space, as it reads."""
    return re.sub(r"\s+", " ", (HERE / name).read_text(encoding="utf-8"))


def section(name: str, title: str) -> str:
    """One section of a file (from its "## title" to the next "## "), as it reads."""
    text = (HERE / name).read_text(encoding="utf-8")
    start = text.index(f"\n## {title}\n")
    end = text.find("\n## ", start + 1)
    return re.sub(r"\s+", " ", text[start:end if end > 0 else None])


def test_the_readme_lists_what_only_a_real_run_confirms():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    assert "\n## Not yet confirmed by a real run\n" in readme
    said = section("README.md", "Not yet confirmed by a real run")
    for item in ("`--no-profile` loads none of goose's default extensions",
                 "reads the plugin's provider file from `GOOSE_PATH_ROOT`",
                 "a folder's goose plugins' hooks are loaded under `--no-profile`",
                 "Each archive's layout", "inherits goose's environment", "No update check",
                 "the static musl build runs on the user's WSL Ubuntu", "goose reads the `permission.yaml` the plugin "
                 "writes"):
        assert item in said, item


def test_what_goose_s_sources_answer_is_no_longer_said_to_wait_for_a_run():
    """Read at the tag, not waiting for a run (the review of 0.1.0): the Visual C++ runtime, plugins above the folder,
    a plugins settings file of yours, the 300 s of a --with-extension call."""
    waiting = section("README.md", "Not yet confirmed by a real run")
    read = section("README.md", "What was read in goose's sources")
    for item in ("Visual C++ runtime", "above the folder", "~/.config/goose/settings.json", "300 s"):
        assert item not in waiting, item
    for item in ("needs the Visual C++ runtime", "no walk up", "never `~/.config/goose/settings.json`",
                 "`DEFAULT_EXTENSION_TIMEOUT`, 300 s", "`chat` an alias of approve", "models.dev's catalogue"):
        assert item in read, item
    said = words("README.md")
    assert "the same way on Windows and on Linux, nothing needed first" not in said  # (Windows needs its runtime)
    assert "Microsoft's Visual C++ 2015-2022 redistributable (x64)" in said


def test_the_readme_says_what_it_cannot_make_safe():
    said = words("README.md")
    assert "### What it cannot make safe" in (HERE / "README.md").read_text(encoding="utf-8")
    for item in ("goose's maker does not sandbox its agent", "goose's system configuration file",
                 "a shell command its agent runs could read it", "its hints", "and nothing turns off",
                 "`~/.agents/skills`, `~/.claude/skills` and `~/.config/agents/skills`"):
        assert item in said, item
    for item in ("`goose.exe` fetches `https://models.dev/api.json` at every start", "`read_image`",
                 "`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`", "api.osv.dev", "`auto_update`", "goose-docs.ai",
                 "would reach every command goose runs too"):  # what it still reaches, each named
        assert item in said, item


def test_the_readme_says_how_the_install_is_pinned_and_from_where():
    said = words("README.md")
    assert all(name in said for name, _, _ in constants.TARGETS.values())
    assert all(host in said for host in constants.HOSTS)
    assert "GitHub's record of the release" in said and "not marked immutable" in said
    assert "Open… is refused until you accept them in a second confirmation" in said
    assert "which takes only the plugins it named" in said
    assert "by a window Open… opens, just before it opens, and by the lines to paste themselves" in said
    assert "(never by Command… itself, a read)" in said
    assert "reaches every other window that shares the file and saves an answer while it is open" in said
    assert "Skills, the Extension Manager" not in said and "Skills are no extension" in said


def test_the_changelog_names_its_release_and_the_users_words():
    changelog = words("CHANGELOG.md")
    assert changelog.startswith("# Changelog ## 0.1.1 (2026-11-26)") and "## 0.1.0 (2026-11-23)" in changelog
    assert '"Yes, Goose"' in changelog and "Needs liminal-libs>=1.66.0." in changelog
    assert "Skills, the Extension Manager" not in changelog and "chat" not in changelog.split("Its review")[0]
    assert "so an Always Allow holds in its own window alone" not in changelog


def test_no_line_is_longer_than_120_characters():
    for path in sorted([*HERE.rglob("*.py"), *HERE.rglob("*.md"), *HERE.rglob("*.toml"), *HERE.rglob("*.yml")]):
        if any(part in (".git", "__pycache__") for part in path.parts):
            continue
        long = [n for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if len(line) > 120]
        assert long == [], f"{path.relative_to(HERE)}: lines {long}"


def test_no_module_imports_what_it_does_not_use():
    """Each name a module of the package imports is used in it (the review of Continue 0.1.0 found one that was not)."""
    for path in sorted((HERE / "src" / "plugin_platform_goose").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        names = re.findall(r"^from \S+ import \(?([^)\n]+)\)?$", text, re.M)
        imported = [n.strip().split(" as ")[-1] for line in names for n in line.split(",") if n.strip()]
        imported += re.findall(r"^import (\w+)$", text, re.M)
        body = re.sub(r"^(from|import) .*$", "", text, flags=re.M)
        unused = [n for n in imported if n != "annotations" and not re.search(rf"\b{re.escape(n)}\b", body)]
        assert unused == [], f"{path.name}: {unused}"
