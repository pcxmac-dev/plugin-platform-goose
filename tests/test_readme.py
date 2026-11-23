"""What the README and the CHANGELOG tell the user, where the plugin's behaviour rests on their words (the behaviour
itself is tested beside the code): what only a real run confirms is listed; what it cannot make safe is said; the
install's pin and its hosts; a folder's plugins asked about; what each start forgets. Read as text, nothing run."""
from __future__ import annotations

import re
from pathlib import Path

from plugin_platform_goose import constants

HERE = Path(__file__).resolve().parent.parent


def words(name: str) -> str:
    """A file's text with its line breaks and runs of spaces as one space, as it reads."""
    return re.sub(r"\s+", " ", (HERE / name).read_text(encoding="utf-8"))


def test_the_readme_lists_what_only_a_real_run_confirms():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    assert "\n## Not yet confirmed by a real run\n" in readme
    said = words("README.md")
    for item in ("`--no-profile` loads none of goose's default extensions",
                 "reads the plugin's provider file from `GOOSE_PATH_ROOT`",
                 "a folder's goose plugins' hooks are loaded under `--no-profile`",
                 "the Visual C++ runtime", "Each archive's layout",
                 "inherits goose's environment", "No update check"):
        assert item in said, item


def test_the_readme_says_what_it_cannot_make_safe():
    said = words("README.md")
    assert "### What it cannot make safe" in (HERE / "README.md").read_text(encoding="utf-8")
    for item in ("goose's maker does not sandbox its agent", "goose's system configuration file",
                 "a shell command its agent runs could read it", "its hints"):
        assert item in said, item


def test_the_readme_says_how_the_install_is_pinned_and_from_where():
    said = words("README.md")
    assert all(name in said for name, _, _ in constants.TARGETS.values())
    assert all(host in said for host in constants.HOSTS)
    assert "GitHub's record of the release" in said and "not marked immutable" in said
    assert "Open… is refused until you accept them in a second confirmation" in said
    assert "forgets what goose kept of the answers given in its windows" in said


def test_the_changelog_names_its_release_and_the_users_words():
    changelog = words("CHANGELOG.md")
    assert changelog.startswith("# Changelog ## 0.1.0 (2026-11-23)")
    assert '"Yes, Goose"' in changelog and "Needs liminal-libs>=1.66.0." in changelog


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
