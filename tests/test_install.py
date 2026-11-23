"""Install, update and uninstall (A-harness 4.0, 4.1; A-revisions 3): this system's build by its release's names
(system and processor: on Linux the static musl build, whatever its C library, since only it is built without goose's
online model catalogue), its pinned address, size, sha256 and hosts, downloaded, checked and unpacked as its release
lays it out (Windows: goose-package/goose.exe; Linux: ./goose), CURRENT written only once it is whole, a wrong sum, a
cancel and a failure each leaving nothing half-built and the install in use as it was, an older folder that cannot be
removed said and left, the uninstall refused while a window runs and leaving what it keeps, a missing Visual C++
runtime said on Windows, and a goose of yours reported and never run.

Real archives are made here in memory and unpacked by the library for real (zip and tar.gz: Python's own); the web,
the window's process and the login are stand-ins. Nothing is downloaded, installed or started."""
from __future__ import annotations

import json
import os
import stat

import pytest

import plugin_platform_goose as plugin
from conftest import DATA, PROGRAM_BYTES, archive, chosen, installed, made, never, pin, refused, tarred, zipped
from liminal_libs.machines import download
from liminal_libs.machines.ai import CANCELLED, CANCELLED_AFRESH
from liminal_libs.machines.terminal import Output
from plugin_platform_goose import constants


# -- this system's build -----------------------------------------------------------------------------------------------
BUILDS = {  # what each system gets: Windows' one build, and on every Linux the static musl build
    ("windows", "AMD64"): "goose-x86_64-pc-windows-msvc.zip",
    ("linux", "x86_64"): "goose-x86_64-unknown-linux-musl.tar.gz",
    ("linux", "aarch64"): "goose-aarch64-unknown-linux-musl.tar.gz",
    ("linux", "arm64"): "goose-aarch64-unknown-linux-musl.tar.gz",
}


@pytest.mark.parametrize("system, machine", list(BUILDS))
def test_each_system_gets_its_build_and_no_linux_gets_a_glibc_one(tmp_path, system, machine):
    """The glibc builds are built with goose's default features, online-model-meta among them, which fetches
    models.dev's catalogue at every start; only the musl builds leave it out (build-cli-linux.yml: --no-default-features
    --features portable-default), and they are static, so they run on a glibc Linux too. Windows has one build."""
    p = made(tmp_path, system, machine=machine)
    assert p.build()[0] == BUILDS[(system, machine)] and p.source().name == BUILDS[(system, machine)]
    assert not any("-gnu" in asset for asset, _, _ in constants.TARGETS.values())
    record = json.loads((DATA / "release-v1.60.2.json").read_text(encoding="utf-8"))
    said = record["features"][BUILDS[(system, machine)]]
    assert ("no online-model-meta" in said) is (system == "linux")
    assert all("online-model-meta" in why for name, why in record["left_out"].items() if "-gnu.tar.gz" in name)


@pytest.mark.parametrize("system, machine, target", [
    ("windows", "AMD64", "windows-x64"),
    ("linux", "x86_64", "linux-x64"),
    ("linux", "aarch64", "linux-arm64"),
    ("linux", "arm64", "linux-arm64"),
])
def test_the_build_is_the_one_its_release_names_for_this_system(tmp_path, system, machine, target):
    p = made(tmp_path, system, machine=machine)
    assert p.target() == target and p.runs_here() == ""
    asset, size, sha = constants.TARGETS[target]
    source = p.source()
    assert (source.url, source.name, source.size, source.sha256, source.hosts) == (
        "https:" + "//github.com/aaif-goose/goose/releases/download/v1.60.2/" + asset, asset, size, sha,
        ("release-assets.githubusercontent.com",))
    pkg = p.package()
    assert (pkg.title, pkg.version, pkg.pin, pkg.size) == ("goose", "1.60.2", "1.60.2", size)
    assert pkg.hosts == ("github.com", "release-assets.githubusercontent.com")
    assert pkg.licence == ("goose: Apache-2.0 (Block, Inc.; a project of the Agentic AI Foundation at the Linux "
                           "Foundation).")
    assert pkg.checked == ("It is checked against the sha256 pinned in this plugin, as GitHub's record of the release "
                           "gives it (the release publishes no sums file of its own).")
    assert pkg.parts == f"goose 1.60.2's command-line program for this system ({asset})"


def test_the_build_is_worked_out_once_and_a_processor_without_one_is_said(tmp_path):
    asked = []
    p = made(tmp_path, "linux")
    p._machine = lambda: asked.append(1) or "x86_64"
    for _ in range(3):
        p.target()
    assert asked == [1]  # (the base's status asks it at every draw: worked out once)
    arm = made(tmp_path / "arm", "windows", machine="ARM64")
    assert arm.target() == "windows-arm64" and arm.package() is None
    assert arm.runs_here() == ("goose 1.60.2 builds no command-line program for Windows on ARM64 (Windows x64 alone): "
                               "it is not installed here")
    other = made(tmp_path / "other", "linux", machine="riscv64")
    assert other.target() == "" and other.package() is None
    assert other.runs_here() == "goose 1.60.2 has no build for riscv64 on Linux: it is not installed here"
    status = other.status()
    assert status["valid"] is True and status["installed"] == ("not installed: goose 1.60.2 has no build for riscv64 "
                                                               "on Linux: it is not installed here")
    assert not any(f["id"] == "ai-install" for f in status["forms"])
    assert "no build for riscv64" in refused(lambda: other.install(True))
    assert "no build for riscv64" in refused(other.source)


def test_a_processor_that_cannot_be_named_has_no_build_and_the_page_says_so(windows):
    windows._machine = lambda: (_ for _ in ()).throw(RuntimeError("no word"))  # (a machine that cannot be named)
    status = windows.status()
    assert status["valid"] is True and status["installed"].startswith("not installed: goose 1.60.2 has no build for "
                                                                      "this processor on Windows")


def test_the_processor_is_read_from_python_alone(tmp_path, monkeypatch):
    """platform.machine() names the processor; nothing else of the system is read for the build (no C library: every
    Linux takes the static musl build)."""
    p = made(tmp_path, "linux")
    p._machine = None
    monkeypatch.setattr(plugin.py_platform, "machine", lambda: "aarch64")
    assert p.machine_word() == "aarch64" and p.target() == "linux-arm64"
    assert not hasattr(plugin, "_libc") and not hasattr(constants, "GLIBC")


# -- the Visual C++ runtime goose.exe is linked against ----------------------------------------------------------------
def test_a_missing_visual_cpp_runtime_is_said_on_windows_alone(tmp_path):
    """goose.exe is built with Rust's dynamic C runtime (.cargo/config.toml sets only link-args; the zip holds goose.exe
    alone): without Microsoft's redistributable it ends at once. Looked for in %SystemRoot%\\System32, never installed:
    the page says so, before Install and before Open…, and installing it is yours."""
    p = made(tmp_path, "windows", runtime=False)
    missing = tmp_path / "Windows" / "System32" / "vcruntime140.dll"
    assert p.runtime_missing() == str(missing)
    status = p.status()
    assert status["valid"] is True and status["problem"] == (
        f"Microsoft's Visual C++ 2015-2022 redistributable (x64) is not installed here ({missing} is missing): "
        "goose.exe is linked against it and ends at once without it (0xC0000135). Installing it is yours: Microsoft "
        "publishes it")
    assert any(f["id"] == "ai-install" for f in status["forms"])  # (Install is not refused for it)
    missing.parent.mkdir(parents=True)
    missing.write_bytes(b"a stand-in runtime")
    assert p.runtime_missing() == "" and "problem" not in p.status()
    linux = made(tmp_path / "lin", "linux", runtime=False)
    assert linux.runtime_missing() == "" and "problem" not in linux.status()


def test_windows_own_folder_is_read_from_its_variable(tmp_path):
    p = made(tmp_path, "windows")
    p._system_root = None
    p.out.env["SystemRoot"] = str(tmp_path / "Windows")  # (told apart without regard to case)
    assert p.runtime_missing() == ""
    p.out.env["SystemRoot"] = str(tmp_path / "Elsewhere")
    assert p.runtime_missing() == str(tmp_path / "Elsewhere" / "System32" / "vcruntime140.dll")


# -- the install -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["windows", "linux"])
def test_install_downloads_checks_and_unpacks_it_and_puts_it_in_use(tmp_path, monkeypatch, system):
    p = made(tmp_path, system)
    p.out.opener = web = pin(monkeypatch, p.target(), archive(system))
    out = Output()
    answer = p.install(True, log=out)
    folder = p.home / "app" / "1.60.2"
    program = folder / constants.PROGRAM[system]
    assert answer["ok"] is True and answer["said"] == f"goose 1.60.2 installed in {program}"
    assert program.read_bytes() == PROGRAM_BYTES[system]
    assert sorted(x.name for x in folder.iterdir()) == [constants.PROGRAM[system]]  # goose-package/ left out
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "1.60.2\n"
    assert web.asked == [constants.FILES + constants.TARGETS[p.target()][0]]
    assert not (p.home / "downloads").exists()  # the archive removed after a good install
    assert p.installed().path == str(program) and p.installed().version == "1.60.2"
    assert answer["lines"][0] == f"goose 1.60.2: {program}" and "nothing was started" in answer["lines"]
    assert "is the file pinned: its sha256 is" in out.read()[0]  # checked against its pinned sum, said in the panel
    if os.name != "nt" and system == "linux":
        assert os.stat(program).st_mode & stat.S_IXUSR  # runnable, as its archive gives it
    status = p.status()
    assert status["summary"] == "goose 1.60.2" and not any(f["id"] == "ai-install" for f in status["forms"])
    assert "installed by this plugin" in status["installed"]
    assert refused(lambda: p.install(True)) == "goose 1.60.2 is installed already"


@pytest.mark.skipif(os.name == "nt", reason="a file's mode is Linux's: Windows keeps none")
def test_a_program_its_archive_gives_without_its_run_bit_is_made_runnable(tmp_path, monkeypatch):
    p = made(tmp_path, "linux")
    p.out.opener = pin(monkeypatch, p.target(), tarred({"./": None, "./goose": PROGRAM_BYTES["linux"]}, mode=0o644))
    answer = p.install(True, log=Output())
    program = p.home / "app" / "1.60.2" / "goose"
    assert answer["ok"] is True and "goose made runnable for you" in answer["lines"]
    assert os.stat(program).st_mode & 0o700 == 0o700


def test_install_asks_its_licence_first_and_refuses_in_words_before_anything(windows, monkeypatch):
    p = windows
    p.out.opener = web = pin(monkeypatch, "windows-x64", archive("windows"))
    e = pytest.raises(ValueError, p.install).value
    assert e.accept == "accept_licence" and web.asked == [] and not (p.home / "app").exists()
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-install")
    assert form["job"] is True and form["fields"][0]["name"] == "accept_licence"
    assert form["confirm"]["words"].startswith(
        "goose 1.60.2's command-line program for this system (goose-x86_64-pc-windows-msvc.zip) is downloaded from "
        "github.com and release-assets.githubusercontent.com (about ")
    assert "as GitHub's record of the release gives it" in form["confirm"]["words"]
    assert form["fields"][0]["words"].startswith("goose: Apache-2.0 (Block, Inc.; a project of the Agentic AI")


def test_a_wrong_sum_removes_the_part_and_installs_nothing(tmp_path, monkeypatch):
    p = made(tmp_path)
    installed(p, "1.59.0")
    p.out.opener = pin(monkeypatch, "windows-x64", archive("windows"))
    name, size, _ = constants.TARGETS["windows-x64"]
    monkeypatch.setitem(constants.TARGETS, "windows-x64", (name, size, "0" * 64))  # what came is not the file pinned
    answer = p.install(True, log=Output())
    assert answer["ok"] is False and "is not the file pinned" in answer["said"]
    assert answer["said"].startswith("goose 1.60.2 was not installed: ")
    assert not (p.home / "downloads" / (name + ".part")).exists() and not (p.home / "app" / "1.60.2").exists()
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "1.59.0\n"  # the one in use as it was
    assert p.installed().version == "1.59.0"


def test_an_older_install_is_updated_and_its_folder_removed(tmp_path, monkeypatch):
    p = made(tmp_path)
    installed(p, "1.59.0")
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-install")
    assert form["title"] == "Update goose to 1.60.2"
    p.out.opener = pin(monkeypatch, "windows-x64", archive("windows"))
    answer = p.install(True, log=Output())
    assert answer["ok"] is True and (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "1.60.2\n"
    assert any("removed 1.59.0" in line for line in answer["lines"]) and not (p.home / "app" / "1.59.0").exists()


def test_a_cancel_keeps_the_part_and_answers_the_bases_cancelled_words(windows, monkeypatch):
    p = windows
    p.out.opener = web = pin(monkeypatch, "windows-x64", archive("windows") * 64)  # (any bytes: it is never unpacked)
    web.piece = 1024
    out = Output()
    web.cancel_at = constants.FILES + constants.TARGETS["windows-x64"][0]  # Cancel, clicked as goose comes
    web.then = out.cancel
    answer = p.install(True, log=out)
    left = sorted(x.name for x in (p.home / "downloads").iterdir())
    gone = f"the half-built {p.home / 'app' / '1.60.2'} was removed"
    assert answer == {"said": CANCELLED, "ok": False, "lines": [gone]}
    assert left == ["goose-x86_64-pc-windows-msvc.zip.part"] and not (p.home / "app" / "1.60.2").exists()
    assert not (p.home / "app" / "CURRENT").exists() and p.installed() is None
    assert CANCELLED != CANCELLED_AFRESH
    assert any(f["id"] == "ai-forget-download" for f in p.status()["forms"])  # what was kept can be forgotten


def test_a_missing_file_installs_nothing_and_leaves_the_one_in_use(tmp_path, monkeypatch):
    p = made(tmp_path)
    installed(p, "1.59.0")
    web = pin(monkeypatch, "windows-x64", archive("windows"))
    web.files.clear()  # 404
    p.out.opener = web
    answer = p.install(True, log=Output())
    assert answer["ok"] is False and "HTTP 404" in answer["said"]
    assert not (p.home / "app" / "1.60.2").exists() and (p.home / "app" / "1.59.0" / "goose.exe").is_file()
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "1.59.0\n"


@pytest.mark.parametrize("system, members, where", [
    ("windows", {"goose.exe": PROGRAM_BYTES["windows"]}, "in its goose-package folder"),  # not where it is laid out
    ("windows", {"goose-package/README.md": b"no program"}, "in its goose-package folder"),
    ("linux", {"goose-package/goose": PROGRAM_BYTES["linux"]}, "at its root"),
])
def test_an_archive_without_its_program_where_its_release_puts_it_is_not_put_in_use(tmp_path, monkeypatch, system,
                                                                                    members, where):
    p = made(tmp_path, system)
    data = zipped(members) if system == "windows" else tarred(members)
    p.out.opener = pin(monkeypatch, p.target(), data)
    answer = p.install(True, log=Output())
    name = constants.TARGETS[p.target()][0]
    assert answer["ok"] is False
    assert answer["said"].endswith(f"{name} holds no {constants.PROGRAM[system]} {where}: goose is not installed")
    assert not (p.home / "app" / "CURRENT").exists() and not (p.home / "app" / "1.60.2").exists()


def test_an_older_folder_that_cannot_be_removed_is_said_and_left(tmp_path, monkeypatch):
    p = made(tmp_path)
    installed(p, "1.59.0")
    p.out.opener = pin(monkeypatch, "windows-x64", archive("windows"))
    real = download.remove_tree

    def held(folder, inside):
        if str(folder).endswith("1.59.0"):
            raise OSError(f"{folder}\\goose.exe could not be removed: it is in use")
        return real(folder, inside)
    monkeypatch.setattr(download, "remove_tree", held)
    answer = p.install(True, log=Output())
    assert answer["ok"] is True and (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "1.60.2\n"
    assert any(line.startswith(f"{p.home / 'app' / '1.59.0'} could not be removed") and
               line.endswith("the next install or uninstall removes it") for line in answer["lines"])
    assert (p.home / "app" / "1.59.0").is_dir()


def test_an_install_without_its_program_is_no_install(windows):
    folder = installed(windows)
    (folder / "goose.exe").unlink()
    assert windows.installed() is None
    assert any(f["id"] == "ai-install" for f in windows.status()["forms"])


# -- the uninstall -----------------------------------------------------------------------------------------------------
def test_uninstall_is_refused_while_a_window_runs_and_leaves_what_it_keeps(windows, project):
    p = windows
    installed(p)
    chosen(p, folder=project)
    assert p.open(str(project))["ok"] is True
    providers = sorted(p.providers(project).iterdir())
    assert len(providers) == 1
    root = p.root(project)
    (root / "data").mkdir(parents=True)
    (root / "data" / "sessions.db").write_bytes(b"its sessions")
    (root / "config" / "secrets.yaml").write_text("an_extension: its sign-in\n", encoding="utf-8")
    assert refused(lambda: p.uninstall(True)) == (f"stop the window open in {project} first: goose is not removed "
                                                  "while it runs")
    p.out.popen.windows[0].code = 0  # the window closed
    e = pytest.raises(ValueError, p.uninstall).value
    assert e.accept == "accept_removal"
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-uninstall")
    assert f"its folders under {p.roots()}, with its sessions (your prompts and code)" in form["confirm"]["words"]
    assert "the secrets it keeps itself, as text (config/secrets.yaml" in form["confirm"]["words"]
    answer = p.uninstall(True)
    assert answer["ok"] is True and answer["said"] == f"goose 1.60.2 removed from {p.home}"
    assert not (p.home / "app").exists() and p.installed() is None
    assert (root / "data" / "sessions.db").is_file() and sorted(p.providers(project).iterdir()) == providers
    assert (root / "config" / "secrets.yaml").is_file()  # (said to stay, and it stays)


# -- a goose of yours --------------------------------------------------------------------------------------------------
def test_a_goose_of_yours_is_reported_and_never_run(windows, tmp_path):
    p = windows
    yours = tmp_path / "bin" / "goose.exe"
    yours.parent.mkdir()
    yours.write_bytes(b"the user's own")
    p.out.which = lambda name, *a, **k: str(yours) if name == "goose" else None
    status = p.status()
    assert status["yours"] == f"{yours} is yours: left as it is, not used from here"
    shared = next(r for r in status["tables"][0]["rows"] if r[0] == "What it shares with a goose of yours")
    assert shared[1].endswith(f"{yours} is yours and is left as it is: never run, read, configured, replaced or "
                              "removed from here.")
    assert status["installed"].startswith("not installed: Install… brings goose 1.60.2")  # its own copy, beside
    assert p.out.popen.made == []  # never run (the runner and the streamer refuse: Asked)
    p.out.which = lambda name, *a, **k: None
    script = tmp_path / "home" / ".local" / "bin" / "goose.exe"  # where its install scripts put it
    script.parent.mkdir(parents=True)
    script.write_bytes(b"the user's own")
    assert p.yours() == str(script)
    mine = installed(p) / "goose.exe"
    p.out.which = lambda name, *a, **k: str(mine)  # its own copy is never the user's
    script.unlink()
    assert p.yours() == ""
    bash = tmp_path / "home" / "goose" / "goose.exe"  # download_cli.sh's under Git Bash: $USERPROFILE/goose
    bash.parent.mkdir()
    bash.write_bytes(b"the user's own")
    assert p.yours() == str(bash)
    bash.unlink()
    p.out.which = lambda name, *a, **k: (_ for _ in ()).throw(OSError("no PATH"))
    assert p.yours() == ""


def test_on_linux_a_goose_of_yours_is_looked_for_in_local_bin_alone(linux, tmp_path):
    (tmp_path / "home" / "goose").mkdir()
    (tmp_path / "home" / "goose" / "goose").write_bytes(b"not where its scripts put one on Linux")
    assert linux.yours() == ""
    (tmp_path / "home" / ".local" / "bin").mkdir(parents=True)
    (tmp_path / "home" / ".local" / "bin" / "goose").write_bytes(b"the user's own")
    assert linux.yours() == str(tmp_path / "home" / ".local" / "bin" / "goose")


def test_a_version_is_never_read_by_running_it(windows):
    installed(windows)
    windows.out.runner = never("a short command")
    answer = windows.refresh()  # a runner asked would raise Asked: its version is its folder's pin
    assert answer["ok"] is True and answer["said"].startswith("read again: goose 1.60.2, installed by this plugin")


def test_the_pins_are_the_figures_read_from_its_release_record():
    """Each archive this plugin pins, with the size and the sha256 GitHub's record of the release gives it
    (tests/data, the record as it was read on 2026-11-23, twice), and its layout as the release's workflows make it."""
    record = json.loads((DATA / "release-v1.60.2.json").read_text(encoding="utf-8"))
    assert record["tag"] == constants.TAG and record["prerelease"] is False and record["sums_file"] is None
    assert record["published_at"].startswith(constants.RELEASED)
    assert sorted(a for a, _, _ in constants.TARGETS.values()) == sorted(record["assets"])
    for asset, size, sha in constants.TARGETS.values():
        assert record["assets"][asset] == {"size": size, "digest": "sha256:" + sha}, asset
        assert len(sha) == 64 and sha == sha.lower()
    assert record["layout"]["windows"].startswith("goose-package/goose.exe") and constants.STRIP["windows"] == 1
    assert record["layout"]["linux"].startswith("./goose") and constants.STRIP["linux"] == 0
    assert record["immutable"] is False  # (a file replaced there no longer matches its pinned sha256)
