"""goose for Liminal (the user, 2026-11-18: "top 4 inference engines, top 4 agentic harnesses (open source)", "all
platform", "both linux and windows compatibility"; 2026-11-23, when Cline failed its check: "Yes, Goose"; and, from
2026-11-16 and 2026-11-17: "they will be classified as AI plugins", "all three plugins need to allow installation and
configuration of their respective code", "all plugins are middleware"): goose, the open-source agent Block made and
the Agentic AI Foundation now holds, its command-line program installed pinned into the platform's own folder,
configured against one instance of an inference plugin's, and opened in a folder the user picks.

A harness (liminal_libs.machines.harness.Harness, liminal-libs 1.66.0), so middleware of that kind: the standard
interface of a harness, with no hook of its own. The base gives the install's job and its forms, Use… (the instance,
asked of the inference plugins through the platform, its model and goose's options kept through the login), Open…
(a window of its own where there is a desktop, the lines to paste anywhere else), Command…, Liminal's MCP (off unless
Use… turns it on), and keeps every pair of Liminal's out of what it starts. What this plugin says:

- Install: this system's archive of goose 1.60.2's command-line program (Windows x64; Linux x64 and ARM64, the static
  musl build on every Linux, the one build that never fetches models.dev's model catalogue), pinned by name, size and
  sha256 (constants.py), downloaded only at the user's click, as a job, unpacked into <home>/app/1.60.2 and put in use
  once whole. On Windows the Visual C++ runtime goose.exe is linked against is looked for, and its absence said as a
  problem: installing it is the user's. A goose of the user's own (on PATH, in ~/.local/bin, or on Windows in
  %USERPROFILE%\\goose) is a fact, never run, read, configured, replaced or removed. Never run from here: goose
  update, goose configure, its install scripts, its desktop app.
- The start: `goose session --no-profile --with-builtin developer` in the folder, with the provider and the model
  named, and Liminal's MCP's bridge as one stdio extension where Use… turned it on: no extension of a configuration
  file, no plugin's MCP server, none of goose's own default extensions but its developer (shell, files and images). Its
  folders moved into one of the plugin's for that folder (GOOSE_PATH_ROOT, a whole path: its configuration, sessions,
  logs and plugins, so what goose keeps of one folder's answers never reaches another's); the model server's instance
  as a custom provider of goose's, one file for each choice, named by its text (files.py), every other file there
  checked as goose reads it; its keyring off, its telemetry off twice, OpenTelemetry's export and both of its
  classifiers off; its mode (asks before every tool call unless chosen otherwise: goose's own default runs every tool
  without asking, and is not offered); the context it is told; the instance's key, where one is kept, in its
  environment alone. What goose kept of the answers given in that folder's windows is reset by a window Open… opens,
  just before it opens, and by the lines to paste as they run (never by Command… itself, a read): permission.yaml
  written anew with read_image asked before, its judgements removed.
- Refused before a start, in words: a context it is not told or under 8,192 tokens, what goose would read as more than
  text in a value it is given, a model's id goose would cut as a reasoning effort (o3-mini-high: it would ask for
  o3-mini), a bridge command goose's --with-extension cannot carry, a hold of the MCP plugin's longer than goose waits
  for a call, a file among goose's custom providers it cannot read (it would load none); and, until a second
  confirmation (accept_plugins) tied to the plugins it named, a folder that brings goose plugins (its .agents/plugins,
  its first 256 entries looked at, and one holding more counted as bringing some), whose hooks run commands without
  asking.
- Before you use it (page.py): what it does as you, its mode, the answers it keeps, its extensions, what stays local
  and what it still reaches, the folder's files and skills, its plugins, the model, what it shares with a goose of
  yours (your own skills among it), its configuration (goose's system configuration file, where there is one, as a
  problem); a key, plain http and Liminal's MCP where they apply. Nothing is run or asked over the network for the
  page.

    python -m plugin_platform_goose status | command [FOLDER] | install --force | uninstall --force
"""
from __future__ import annotations

import contextvars
import dataclasses
import hashlib
import os
import platform as py_platform
import shlex
import sys
import threading
from pathlib import Path
from typing import Callable, Mapping

from liminal_libs import mounts
from liminal_libs.machines import children, download, harness
from liminal_libs.machines import windows as win
from liminal_libs.machines.ai import Installed, Outside, Package, Refusal, Setting, exactly
from liminal_libs.machines.children import Launch
from liminal_libs.machines.download import Source
from liminal_libs.machines.harness import Harness, HarnessRun, Use, server_words

from . import constants as pins
from . import files, page
from .apis import APIS, DOWNLOADS, GOOSE

__version__ = "0.1.1"
LIBS_FLOOR = "1.99.0"  # pyproject's floor: goose's mark in icons.js, Liminal's MCP for a harness, its values checked
ACCEPT_PLUGINS = "accept_plugins"  # Open…'s second confirmation: the folder's goose plugins loaded all the same
SHOWN_MOST = 8  # plugins named in words, at the most
NAMED_KEPT = 16  # folders whose refusal's plugins are kept for its second confirmation, at the most


def _get(env: Mapping[str, str], name: str, windows: bool) -> str:
    """A variable of `env`, told apart without regard to case on Windows, as Windows reads a name."""
    if not windows:
        return str(env.get(name) or "")
    wanted = name.upper()
    return next((str(v) for k, v in env.items() if str(k).upper() == wanted and v), "")


def _number(value) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else None


def _is_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


@dataclasses.dataclass
class _Call:
    """What a launch is prepared for: Open… (`opening`, its second confirmation `accepted`) or Command…; the launch
    notes the goose plugins a start in that folder would load (`found`) and the folder's skills (`skills`), and the
    lines say they were made (`shown`)."""

    opening: bool
    accepted: bool = False
    found: tuple[str, ...] = ()
    skills: tuple[str, ...] = ()
    shown: bool = False


_CALL: contextvars.ContextVar[_Call | None] = contextvars.ContextVar("plugin_platform_goose_call", default=None)


class GooseRun(HarnessRun):
    """The harness's run state, with this system's build as worked out once (the system it was worked out for, it),
    one generated file written at a time, and the goose plugins each folder's last refusal named (by the folder's
    key), which Open…'s second confirmation accepts."""

    def __init__(self):
        super().__init__()
        self.target: tuple[str, str] | None = None
        self.writing = threading.Lock()  # (two Open… at once)
        self.named: dict[str, tuple[str, ...]] = {}


class GoosePlugin(Harness):
    """goose, a harness of the platform's AI plugins: its command-line program installed, pinned, into its own folder,
    started against one model server's instance in a folder you pick (Harness: Use…, Open…, Command…, the install's
    job, Liminal's MCP)."""

    name = "goose"
    title = "goose"  # (its maker writes it so)
    about = page.ABOUT
    order = 525  # the harnesses: OpenCode 520, Aider 521, Continue 522, Codex CLI 523, Pi 524, goose 525
    ICON = "goose"  # its goose in flight, seen from below (liminal-libs 1.66.0's icons.js)
    LIBS_FLOOR = LIBS_FLOOR
    apis = APIS  # what it attaches to: goose itself, and the file Install downloads (apis.py)
    RUN_STATE = GooseRun
    OPTIONS = (
        Setting("context", "Context", "number", min=pins.FEWEST, max=pins.MOST,
                note=("what the model really has on that server, in tokens: goose is told it, and Ollama is asked to "
                      "load the model with it; left empty: the server's word")),
        Setting("mode", "Mode", "choice", "approve",
                choices=(("approve", "approve", "it asks before every tool call: each command, edit and read"),
                         ("smart_approve", "smart approve",
                          "goose's own judgement: what it judges low-risk runs without asking, the rest is asked")),
                note=("goose's own default, auto, runs every tool call without asking: it is not offered here (its old "
                      "chat mode is gone: goose reads it as approve)")),
        harness.MCP_OPTION,
    )
    MCP_WIRES = ("stdio",)  # the MCP plugin's bridge, as one stdio extension of --with-extension
    # What it says of the interface it shares (read by name by the Internal API tab, liminal-libs 1.63.0): no hook of
    # its own beyond the harness base's, so no read of its own (the bases' refresh, command and ask_models come by
    # themselves); it serves no other plugin; what it asks of the others (serving, models_of, and the MCP plugin's
    # four) and what it keeps through the login (its use) are the base's ASKS and KEEPS.
    READ_HOOKS: tuple[str, ...] = ()
    SERVICE_HOOKS: tuple[str, ...] = ()
    ASKS = (*Harness.ASKS, *harness.MCP_ASKS)
    INTERNAL_NOTES = (
        *Harness.INTERNAL_NOTES,
        *harness.MCP_NOTES,
        "A harness (liminal_libs.machines.harness.Harness): the standard interface of its kind, with no hook of its "
        "own; its Open… takes a second confirmation (accept_plugins), tied to the plugins its refusal named. What it "
        "adds is inside launch(), its window and its lines: the provider file it writes for goose, the variables it "
        "is started with (no pair of Liminal's: the base's), goose's answers reset.",
    )

    def __init__(self, outside: Outside | None = None, *, machine: Callable[[], str] | None = None,
                 system_config: Callable[[], Path] | None = None, system_root: Callable[[], Path] | None = None):
        """`outside`: the AI base's outside things (a test's stand-ins); `machine`: what this processor is
        (platform.machine()); `system_config`: goose's system configuration file; `system_root`: Windows' own folder
        (%SystemRoot%). None: the real ones, looked at when asked. Making it reads nothing."""
        super().__init__(outside)
        self._machine, self._system_config, self._system_root = machine, system_config, system_root

    # -- this system's build ------------------------------------------------------------------------------------------
    def machine_word(self) -> str:
        """This processor as Python names it ("AMD64", "x86_64", "aarch64"): "" where it cannot say."""
        try:
            return str((self._machine or py_platform.machine)() or "").strip()
        except Exception:  # noqa: BLE001 - a machine that cannot be named has no build here
            return ""

    def target(self) -> str:
        """This system's build of goose, as this plugin names it ("windows-x64", "linux-arm64": on Linux the static
        musl build, whatever its C library): "" for a processor goose has no build for. Worked out once, nothing
        run."""
        system = self.system
        with self._rt.lock:
            kept = self._rt.target
        if kept is not None and kept[0] == system:
            return kept[1]
        arch = pins.ARCHES.get(self.machine_word().lower(), "")
        found = f"{system}-{arch}" if arch else ""
        with self._rt.lock:
            self._rt.target = (system, found)
        return found

    def build(self) -> tuple[str, int, str] | None:
        """goose's archive for this system: (archive, bytes, sha256); None where none is pinned."""
        return pins.TARGETS.get(self.target())

    def runs_here(self) -> str:
        """"" or why goose is not installed on this system, in words: macOS (not this plugin's), a processor it has no
        build for (Windows on ARM64 among them)."""
        if self.out.system is None and sys.platform == "darwin":
            return "goose is installed from here on Windows and Linux only"
        if self.build() is not None:
            return ""
        machine = self.machine_word() or "this processor"
        where = "Windows" if self.system == "windows" else "Linux"
        if self.system == "windows" and pins.ARCHES.get(machine.lower()) == "arm64":
            return (f"goose {pins.PIN} builds no command-line program for Windows on ARM64 (Windows x64 alone): it is "
                    "not installed here")
        return f"goose {pins.PIN} has no build for {machine} on {where}: it is not installed here"

    def source(self) -> Source:
        """The file Install downloads for this system, pinned by its name, its size and its sha256."""
        build = self.build()
        if build is None:
            raise Refusal(self.runs_here() or f"no build of goose {pins.PIN} is pinned here")
        asset, size, sha = build
        return Source(pins.FILES + asset, asset, size, sha, pins.ASSET_HOSTS)

    def runtime_missing(self) -> str:
        """Where the Visual C++ runtime goose.exe is linked against is looked for and is not ("": it is there, or this
        is not Windows): %SystemRoot%\\System32\\vcruntime140.dll. Looked at only."""
        if self.system != "windows":
            return ""
        try:
            given = self._system_root() if self._system_root is not None else ""
            base = Path(given or _get(self._env(), "SystemRoot", True) or pins.SYSTEM_ROOT)
            path = base / "System32" / pins.VC_RUNTIME
            return "" if path.is_file() else str(path)
        except Exception:  # noqa: BLE001 - not known: nothing said
            return ""

    # -- what is installed --------------------------------------------------------------------------------------------
    def _program_in(self, folder: Path) -> Path:
        return Path(folder) / pins.PROGRAM[self.system]

    def roots(self) -> Path:
        """goose's own folders for what is started from here, one for each folder it is started in (`root`), as a
        whole path."""
        return Path(os.path.abspath(self.home / "config" / pins.ROOT))

    def folder_key(self, folder) -> str:
        """A folder's name among goose's own folders: FOLDER_DIGITS hex digits of the sha256 of its path, on Windows
        each letter taken as its capital where that is one letter (as NTFS compares names), so the same folder typed
        in another case is the same."""
        text = str(folder)
        if self.system == "windows":
            text = "".join(c.upper() if len(c.upper()) == 1 else c for c in text)
        return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:pins.FOLDER_DIGITS]

    def root(self, folder) -> Path:
        """goose's own folder for a start in `folder` (GOOSE_PATH_ROOT), a whole path whatever the platform's folder
        is given as (goose drops a relative one and uses your own folders: paths.rs): its configuration (config/, the
        provider files and the answers it keeps among it), its sessions (data/), its logs (state/) and its plugins
        (.agents/). Each folder has its own, so what goose keeps of the answers given in one folder's windows never
        reaches another's."""
        return self.roots() / self.folder_key(folder)

    def providers(self, folder) -> Path:
        """The folder of goose's custom providers for a start in `folder`, where the plugin writes one file for each
        choice."""
        return self.root(folder) / "config" / pins.PROVIDERS

    def package(self) -> Package | None:
        """What Install brings here: goose 1.60.2's archive for this system, its bytes, its licence and the hosts it
        comes from; None where nothing is installed from here."""
        if self.runs_here():
            return None
        asset, size, _ = self.build()
        return Package("goose", pins.PIN, size, pins.LICENCE, pins.HOSTS, parts=page.parts(asset),
                       keeps=page.keeps(str(self.roots())), checked=page.CHECKED)

    def installed(self) -> Installed | None:
        """This plugin's install, files looked at only: the folder app/CURRENT names, with goose's program in it. One
        of the user's own is never this (it is the fact `yours`)."""
        folder = self.current()
        if folder is None:
            return None
        program = self._program_in(folder)
        if not program.is_file():
            return None
        return Installed(folder.name, str(program), "plugin")

    def _mine(self, path: Path) -> bool:
        try:
            Path(path).resolve().relative_to(Path(self.home).resolve())
        except (OSError, ValueError):
            return False
        return True

    def _user_home(self) -> Path | None:
        windows = self.system == "windows"
        found = _get(self._env(), "USERPROFILE" if windows else "HOME", windows)
        return Path(found) if found else None

    def yours(self) -> str:
        """A goose of the user's own ("" when there is none): a program of that name on PATH, else where its install
        scripts put it (~/.local/bin; on Windows also %USERPROFILE%\\goose, download_cli.sh's under Git Bash). Looked
        at only: never run, read, configured, replaced or removed from here."""
        found: list[Path] = []
        try:
            on_path = self.out.which("goose")
        except Exception:  # noqa: BLE001 - a PATH that cannot be read: none found there
            on_path = None
        if on_path:
            found.append(Path(on_path))
        home = self._user_home()
        if home is not None:
            for parts in pins.YOURS.get(self.system, pins.YOURS["linux"]):
                found.append(home.joinpath(*parts, pins.PROGRAM[self.system]))
        for path in found:
            try:
                if path.is_file() and not self._mine(path):
                    return str(path)
            except OSError:
                continue
        return ""

    def install_into(self, log, cancel) -> list[str]:
        """goose's archive downloaded (checked against its pinned size and sha256) and unpacked into app/1.60.2 as
        its release lays it out (Windows: its goose-package folder left out), its program looked for, then put in use
        and the archive removed. A cancel or a failure leaves the install in use as it was (the base removes the
        half-built folder)."""
        source = self.source()
        folder = self.building(pins.PIN)
        archive = self.fetch(source, log=log, cancel=cancel)
        self.unpack(archive, folder, log=log, cancel=cancel, strip=pins.STRIP[self.system])
        program = self._program_in(folder)
        if not program.is_file():
            where = "in its goose-package folder" if self.system == "windows" else "at its root"
            raise download.DownloadError(f"{source.name} holds no {program.name} {where}: goose is not installed")
        lines = [f"goose {pins.PIN}: {program}"]
        if self.system != "windows" and not os.access(program, os.X_OK):
            os.chmod(program, (program.stat().st_mode & 0o777) | 0o700)  # (its archive's mode said it was not)
            lines.append(f"{program.name} made runnable for you")
        lines += self.adopt(pins.PIN)
        return [*lines, *self.forget_downloads()]

    # -- the start ----------------------------------------------------------------------------------------------------
    @staticmethod
    def _ollama(at: Mapping) -> bool:
        return str(at.get("native") or "") == pins.OLLAMA_NATIVE

    def fits(self, at: Mapping) -> str:
        """"" or why goose cannot use the instance `at`, in words: Ollama's own address for an Ollama instance (goose's
        ollama engine, which asks Ollama to load the model with its context), an OpenAI-compatible one for any
        other."""
        if self._ollama(at):
            if str(at.get("base") or "").strip():
                return ""
            return f"{self.title} needs Ollama's own address, and {server_words(at)} gives none"
        return super().fits(at)

    @staticmethod
    def _listed(at: Mapping, model: str) -> dict:
        """The model's row among what its server lists ({"id", "context", "tools"}), {} when it is not listed."""
        for m in at.get("models") or ():
            if isinstance(m, Mapping) and str(m.get("id") or "").strip() == model:
                return dict(m)
        return {}

    def contexts(self, use: Use, at: Mapping) -> tuple[int | None, int | None, int | None]:
        """The model's context: (typed under Use…, the server's word: the model's as it lists it, else the
        instance's, the one goose is told: the typed one first), each None where it is not said."""
        typed = _number(use.options.get("context"))
        known = _number(self._listed(at, use.model).get("context")) or _number(at.get("context"))
        return typed, known, typed or known

    def tools_listed(self, use: Use, at: Mapping) -> bool | None:
        """Whether its server lists the model as calling tools: True, False, or None where it says nothing."""
        said = self._listed(at, use.model).get("tools")
        return said if isinstance(said, bool) else None

    @staticmethod
    def mode_of(use: Use | None) -> str:
        """The mode goose is started in (GOOSE_MODE): what Use… chose, approve where nothing is (or what is not
        offered: goose's own auto, its old chat)."""
        said = str((use.options.get("mode") if use is not None else "") or "approve")
        return said if said in pins.MODES else "approve"

    @staticmethod
    def _folders_in(place: Path) -> tuple[list[str], bool]:
        """The folders among the first PLUGINS_LOOKED entries of `place`, by name and sorted (an entry that cannot
        be told is counted as one, a link followed as goose follows it), and whether it holds more entries than were
        looked at (or could not all be read). Looked at only."""
        names: list[str] = []
        opened = False
        try:
            with os.scandir(place) as entries:
                opened = True
                for n, entry in enumerate(entries):
                    if n == pins.PLUGINS_LOOKED:
                        return sorted(names), True
                    try:
                        if entry.is_dir():
                            names.append(entry.name)
                    except OSError:
                        names.append(entry.name)
        except OSError:
            return sorted(names), opened  # (none there; or not all of it read: counted as more)
        return sorted(names), False

    def plugins_found(self, folder) -> tuple[str, ...]:
        """The goose plugins a start in `folder` would load, each by its folder: those the folder brings (its
        .agents/plugins, which goose reads in the folder it is started in, every child folder of it, and loads without
        a question: plugins/discovery.rs and hooks/mod.rs), then this folder's goose's own (<root>/.agents/plugins:
        none, unless goose was told to install one). Looked at only, PLUGINS_LOOKED entries of each at the most: one
        holding more is named among them as a whole (page.crowded), so a start is never made with a plugin left
        unnamed."""
        found: list[str] = []
        for place in (Path(str(folder)).joinpath(*pins.PLUGINS), self.root(folder).joinpath(*pins.PLUGINS)):
            names, more = self._folders_in(place)
            found += [str(place / name) for name in names]
            if more:
                found.append(page.crowded(str(place), pins.PLUGINS_LOOKED))
        return tuple(dict.fromkeys(found))

    def skills_found(self, folder) -> tuple[str, ...]:
        """The folder's skill folders goose lists to the model and lets it load (its .agents/skills, .goose/skills and
        .claude/skills: skills/mod.rs), those that are there. Looked at only."""
        return tuple(str(p) for p in (Path(str(folder)).joinpath(*parts) for parts in pins.SKILLS) if _is_dir(p))

    def home_skills(self) -> tuple[str, ...]:
        """Your own skill folders goose lists to the model at every start, whatever its folder (your home's
        .agents/skills, .claude/skills and .config/agents/skills), those that are there. Looked at only."""
        home = self._user_home()
        if home is None:
            return ()
        return tuple(str(p) for p in (home.joinpath(*parts) for parts in pins.HOME_SKILLS) if _is_dir(p))

    def _accepted(self, folder, found: tuple[str, ...], accepted: bool) -> None:
        """Open…'s second confirmation for the goose plugins `found` in `folder`: refused, naming them, unless
        `accepted`; and accepted only for the plugins the folder's last refusal named, so one that came since (a pull,
        a checkout) is refused again, named. What a refusal named is kept by folder (NAMED_KEPT at the most) until an
        accepted start takes it: the next Open… asks again."""
        key = self.folder_key(folder)
        with self._rt.lock:
            named = self._rt.named.pop(key, None)
            new = tuple(f for f in found if named is None or f not in named)
            if accepted and not new:
                return
            self._rt.named[key] = found
            while len(self._rt.named) > NAMED_KEPT:
                self._rt.named.pop(next(iter(self._rt.named)))
        if accepted and named is not None:
            raise Refusal(page.plugins_words(new, SHOWN_MOST, more=True), accept=ACCEPT_PLUGINS)
        raise Refusal(page.plugins_words(found, SHOWN_MOST), accept=ACCEPT_PLUGINS)

    def _write(self, path: Path, text: str) -> bool:
        """A generated file written whole (a part file renamed), only when its text changed, one at a time: whether
        it was."""
        mounts.owner_only(path.parent, "Configuring goose")
        with self._rt.writing:
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                if path.read_text(encoding="utf-8") == text:
                    return False
            except (OSError, UnicodeError):
                pass
            part = path.with_name(path.name + download.PART)
            part.write_text(text, encoding="utf-8", newline="\n")
            os.replace(part, path)
            return True

    def write_provider(self, folder, name: str, text: str) -> Path:
        """The provider file of one choice written into the custom providers of `folder`'s goose (named by its text:
        an older start's is never written again with another server in it), stamped with the plugin's clock so it
        counts as the newest; the plugin's own beyond PROVIDERS_KEPT removed, the oldest first, but none chosen in the
        last PROVIDER_AGE_S (a goose starting may have listed it and not read it yet: one gone then stops it loading
        any). A line naming one removed then fails to start goose rather than start it against another server. A file
        there that is not the plugin's is left as it is."""
        place = self.providers(folder)
        path = place / f"{name}.json"
        self._write(path, text)
        try:
            now = float(self.out.clock())
        except (ValueError, TypeError, OverflowError):
            now = None
        if now is not None:
            try:
                os.utime(path, (now, now))
            except (OSError, ValueError, OverflowError):
                pass  # (the time the system gave it stands)
        mine: list[tuple[float, str]] = []
        try:
            with os.scandir(place) as entries:
                for entry in entries:
                    if entry.name == path.name or not pins.PROVIDER_NAME.fullmatch(entry.name):
                        continue
                    try:
                        if entry.is_file(follow_symlinks=False):
                            mine.append((entry.stat(follow_symlinks=False).st_mtime, entry.name))
                    except OSError:
                        continue
        except OSError:
            return path  # nothing is removed when the folder cannot be read
        for when, old in sorted(mine, reverse=True)[pins.PROVIDERS_KEPT - 1:]:
            if now is None or now - when < pins.PROVIDER_AGE_S:
                continue  # (chosen a moment ago, or no clock to tell: kept)
            try:
                (place / old).unlink()
            except OSError:
                continue  # (gone already, or in use: the next start looks again)
        return path

    def unreadable_provider(self, folder) -> str:
        """"" or why goose would load no custom provider at a start in `folder`, in words: the first .json among its
        custom providers (the extension as goose tells it: declarative.rs reads every one, and stops at the first it
        cannot read or parse) that it cannot read as one, named. Looked at only."""
        place = self.providers(folder)
        try:
            with os.scandir(place) as entries:
                names = sorted(e.name for e in entries if Path(e.name).suffix == ".json")
        except OSError:
            return ""
        for name in names:
            path = place / name
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as e:
                return page.unreadable_words(str(path), " ".join(str(e).split()) or type(e).__name__)
            why = files.unreadable(text)
            if why:
                return page.unreadable_words(str(path), why)
        return ""

    def reset_answers(self, root) -> list[str]:
        """What goose kept of the answers given in the windows of one folder's goose (`root`) reset: its
        permission.yaml (an Always Allow, which holds by a tool's name for every session that reads the file) written
        anew with read_image among the tools asked before (pins.ASKED), and the judgements it keeps of earlier calls
        (tool_permissions.json) removed. The files changed, by name. A Refusal in words when one cannot be: goose is
        not started with answers it was to forget."""
        changed = []
        asked = Path(root).joinpath(*pins.PERMISSIONS)
        try:
            if self._write(asked, pins.ASKED):
                changed.append(asked.name)
        except OSError as e:
            raise Refusal(page.unforgotten(str(asked), " ".join(str(e).split()))) from None
        judged = Path(root).joinpath(*pins.JUDGEMENTS)
        try:
            judged.unlink()
        except FileNotFoundError:
            return changed
        except OSError as e:
            raise Refusal(page.unforgotten(str(judged), " ".join(str(e).split()))) from None
        return [*changed, judged.name]

    def reset_lines(self, root: str) -> list[str]:
        """The lines that reset what goose kept of one folder's answers as they run (`reset_answers`'s work, in
        PowerShell's words on Windows, sh's on Linux): permission.yaml written anew, tool_permissions.json removed."""
        asked = str(Path(root).joinpath(*pins.PERMISSIONS))
        judged = str(Path(root).joinpath(*pins.JUDGEMENTS))
        text = pins.ASKED.rstrip("\n")
        if self.system == "windows":
            return [f"Set-Content -LiteralPath {win.quote(asked)} -Value {win.quote(text)} -Encoding Ascii",
                    f"Remove-Item -LiteralPath {win.quote(judged)} -ErrorAction SilentlyContinue"]
        return [f"printf '%s\\n' {shlex.quote(text)} > {shlex.quote(asked)}", f"rm -f -- {shlex.quote(judged)}"]

    def system_file(self) -> Path:
        """goose's system configuration file on this machine, where goose looks for it."""
        if self._system_config is not None:
            return Path(self._system_config())
        if self.system == "windows":
            variable, fallback = pins.SYSTEM_CONFIG["windows"]
            base = _get(self._env(), variable, True) or fallback
            return Path(base) / "goose" / "config.yaml"
        return Path(pins.SYSTEM_CONFIG["linux"])

    def system_configuration(self) -> str:
        """goose's system configuration file, where it is a file ("": none): goose reads it beneath every other at
        every start, whatever it holds (config/base.rs), and no switch leaves it out. Looked at only."""
        path = self.system_file()
        try:
            return str(path) if path.is_file() else ""
        except OSError:
            return ""

    def use(self, server, model, *values) -> dict:
        """It is started against `server` ("<plugin>/<instance>") with `model` from now on, with its options' values
        in their order (the harness base's Use…), kept through your login; a model's id goose would cut refused first
        (named as OpenAI's or xAI's reasoning models are and ending in -high, say: goose would ask the server for
        another)."""
        self._usable()
        said = str(model if model is not None else "").strip()
        asked = files.effort_taken(said)
        if asked:
            raise Refusal(page.effort_words(said, asked))
        return super().use(server, model, *values)

    def _context(self, use: Use, at: Mapping) -> int:
        """The context goose is told; a Refusal in words when none is said or it leaves goose no room."""
        words = server_words(at)
        _, _, context = self.contexts(use, at)
        if context is None:
            raise Refusal(f"{words} does not say {use.model}'s context: give it under Use… (Context)")
        if context < pins.FEWEST:
            raise Refusal(page.too_small(words, context))
        return context

    def launch(self, folder: str, use: Use, at: dict, key: str = "") -> Launch:
        """goose started in `folder` against the instance `at` with `use`'s model and options: the provider file of
        that choice written into that folder's goose (files.provider, named by its text), `goose session --no-profile
        --with-builtin developer` with that provider and the model named, Liminal's MCP's bridge as a stdio extension
        where Use… turned it on (`mcp_wiring`), its folders moved into the folder's own (a whole path), its keyring,
        telemetry, OpenTelemetry and both classifiers off, its mode, its context, the key (where one is kept) named by
        LIMINAL_SERVER_KEY alone. What goose kept of that folder's answers is reset by the window (`_window`) or the
        lines (`_shown`), never here: Command… changes none of it. Refused in words: its own folder on another
        system's drive; not installed; a model's id goose would cut as a reasoning effort; what goose would read as
        more than text in the server's name or address; a context it is not told, or one under 8,192 tokens; for
        Open…, a folder bringing goose plugins until they are accepted (accept_plugins), and again for one that came
        since; a bridge --with-extension cannot carry; a hold of the MCP plugin's longer than goose waits; a custom
        provider's file goose would stop at."""
        trouble = self.home_problem()
        if trouble:
            raise Refusal(trouble)
        here = self.current()
        if here is None or self.installed() is None:
            raise Refusal(f"{self.title} is not installed here: Install… first")
        words, model, ollama = server_words(at), use.model, self._ollama(at)
        address = str((at.get("base") if ollama else at.get("openai")) or "").strip()
        if not address:
            raise Refusal(self.fits(at) or f"{words} gives no address")
        asked = files.effort_taken(model)
        if asked:
            raise Refusal(page.effort_words(model, asked))
        display = f"Liminal: {words}"
        self.clean_value(address, "the server's address")
        self.clean_value(display, "the server's name")
        context = self._context(use, at)
        found = self.plugins_found(folder)
        call = _CALL.get()
        if call is not None:
            call.found, call.skills = found, self.skills_found(folder)
            if call.opening and found:
                self._accepted(folder, found, call.accepted)
        wiring = self.mcp_wiring(use)  # (None while Liminal's MCP is off; asked last: a refusal above asks nothing)
        extension = ""
        if wiring is not None:
            if wiring.timeout_s > pins.EXTENSION_TIMEOUT_S:
                raise Refusal(page.held_words(wiring.hold_s, wiring.timeout_s))
            try:
                extension = files.extension(wiring.argv)
            except ValueError as e:
                raise Refusal(page.bridge_words(str(e))) from None
        name, text = files.named(files.provider(engine="ollama" if ollama else "openai", display=display,
                                                base_url=address, model=model, context=context, keyed=bool(key)))
        self.write_provider(folder, name, text)
        unread = self.unreadable_provider(folder)
        if unread:
            raise Refusal(unread)
        env = {"GOOSE_PATH_ROOT": str(self.root(folder)), **pins.FIXED, "GOOSE_PROVIDER": name, "GOOSE_MODEL": model,
               "GOOSE_MODE": self.mode_of(use), "GOOSE_CONTEXT_LIMIT": str(context)}
        if ollama:
            env["GOOSE_INPUT_LIMIT"] = str(context)  # (Ollama's num_ctx: only it overrides Ollama's own, ollama.rs)
        if key:
            env[pins.SECRET] = key
        argv = [os.path.abspath(self._program_in(here)), "session", "--no-profile", "--with-builtin", pins.BUILTIN,
                "--provider", name, "--model", model]  # (a whole path: it is started in the folder given)
        if extension:
            argv += ["--with-extension", extension]
        return Launch(tuple(argv), env=env, cwd=folder, drop=pins.DROP, secret=(pins.SECRET,) if key else ())

    def _window(self, launch: Launch, folder: str, token: str = "") -> tuple[int | None, str]:
        """The base's window, what goose kept of the answers given in that folder's windows reset just before it opens
        (`reset_answers`): a refusal in words opens nothing."""
        root = str(launch.env.get("GOOSE_PATH_ROOT") or "")
        if root:
            self.reset_answers(root)
        return super()._window(launch, folder, token)

    def _shown(self, launch: Launch) -> list[str]:
        """The base's lines to paste, their first two resetting what goose kept of that folder's answers as they run,
        before goose's own (`reset_lines`): lines shown earlier reset them when they are pasted."""
        lines = super()._shown(launch)
        call = _CALL.get()
        if call is not None:
            call.shown = True
        root = str(launch.env.get("GOOSE_PATH_ROOT") or "")
        if not root:
            return lines
        with self._rt.lock:
            secrets = sorted(self._rt.secrets, key=len, reverse=True)
        if secrets:  # (as the base hides them: a secret is in no line)
            root = children.masked(root, secrets, harness.KEY_INSIDE)
        return [*self.reset_lines(root), *lines]

    def _with_more(self, out: dict, call: _Call) -> dict:
        """An answer of Open… or Command… with what more it says: that its lines reset goose's answers as they run,
        the goose plugins it loads (Open…) or would load (Command…), the folder's skills given to the model."""
        said = str(out.get("said", ""))
        if call.shown:
            said += f". {page.RESET[0].upper()}{page.RESET[1:]}"
        if call.found:
            said += (f"; it loads {page.joined(call.found)} too" if call.opening else
                     f". {page.plugins_words(call.found, SHOWN_MOST)}")
        if call.skills:
            skills = f"the model is given the skills in {page.joined(call.skills)}"
            said += f" {skills[0].upper()}{skills[1:]}" if said.endswith(".") else f"; {skills}"
        return {**out, "said": said}

    def open(self, folder=None, accept_plugins=False) -> dict:
        """goose started in `folder` against the server Use… chose (the base's Open…), once the goose plugins that
        folder brings are accepted. A folder's .agents/plugins holds plugins goose loads without a question, whose
        hooks run commands of their own when a session starts and around its tool calls, without asking: while any is
        there, Open… is refused naming them until `accept_plugins` (its second confirmation) is true, and refused
        again for one that came since they were named. The window resets what goose kept of the folder's answers
        before it opens; the lines shown where none can open reset them as they run."""
        call = _Call(opening=True, accepted=exactly(accept_plugins))
        mark = _CALL.set(call)
        try:
            out = super().open(folder)
        finally:
            _CALL.reset(mark)
        return self._with_more(out, call)

    def command(self, folder=None) -> dict:
        """The lines that start goose in `folder` against the server Use… chose (the base's Command…), the first two
        resetting what goose kept of that folder's answers as they run (Command… itself changes none of it), said with
        the goose plugins a start there would load, whose hooks run without asking, and the folder's skills."""
        call = _Call(opening=False)
        mark = _CALL.set(call)
        try:
            out = super().command(folder)
        finally:
            _CALL.reset(mark)
        return self._with_more(out, call)

    def open_words(self, use: Use, at) -> str:
        """What Open…'s confirmation ends with: goose acts with your rights, its mode, the folder's answers reset (by
        the window, or by the lines as they run), its model catalogue on Windows, the folder's files and skills."""
        return page.open_words(self.mode_of(use), window=self._desktop(), system=self.system)

    # -- its Main ---------------------------------------------------------------------------------------------------
    def main_more(self) -> dict:
        """Before you use it: what goose does that you should know before a start (page.rows), drawn before the Model
        servers table. Nothing is run or asked over the network: what the model server serves is the base's reading,
        kept."""
        use = self.use_kept()
        at = self.serving_of(use.server) if use is not None else None
        folder = use.folder if use is not None and use.folder and os.path.isdir(use.folder) else ""
        common = dict(mode=self.mode_of(use), system=self.system, roots=str(self.roots()), yours=self.yours(),
                      system_config=self.system_configuration(), folder=folder,
                      found=self.plugins_found(folder) if folder else (),
                      skills=self.skills_found(folder) if folder else (), home_skills=self.home_skills(),
                      mcp=self.mcp_on(use))
        if use is None or at is None:
            rows = page.rows(server=page.NO_SERVER, model="", typed=None, known=None, used=None, listed=None,
                             native="", keyed=False, plain=False, chosen=False, responses=False, **common)
            return {"tables": [page.table(rows)]}
        typed, known, context = self.contexts(use, at)
        rows = page.rows(server=server_words(at), model=use.model, typed=typed, known=known, used=context,
                         listed=self.tools_listed(use, at), native=str(at.get("native") or ""),
                         keyed=bool(str(at.get("key") or "").strip()), plain=bool(at.get("plain")), chosen=True,
                         responses=not self._ollama(at) and bool(pins.RESPONSES.search(use.model)), **common)
        return {"tables": [page.table(rows)]}

    def status(self) -> dict:
        """Its Main: the harness's (the install, what it uses, the Model servers, Use…, Open…, Command…), Before you
        use it, Open…'s second confirmation for a folder's goose plugins, and its facts: the build pinned for this
        system, a goose of yours, its mode; goose's system configuration file, where there is one, and on Windows a
        missing Visual C++ runtime, as problems. Nothing is run and nothing is asked over the network. Never raises."""
        out = super().status()
        if out.get("applies") is False or not out.get("valid", True):
            return out
        build = self.build()
        if build is not None:
            out["pinned"] = page.pinned(build[0])
        yours = self.yours()
        if yours:
            out["yours"] = page.yours_fact(yours)
        out["mode"] = page.mode_fact(self.mode_of(self.use_kept()))
        found, missing = self.system_configuration(), self.runtime_missing()
        problems = [str(out.get("problem") or ""), page.system_problem(found) if found else "",
                    page.runtime_problem(missing) if missing else ""]
        if any(problems):
            out["problem"] = "; ".join(p for p in problems if p)
        for form in out.get("forms") or []:
            fields = form.get("fields") or []
            if form.get("id") == "ai-open" and not any(f.get("name") == ACCEPT_PLUGINS for f in fields):
                form["fields"] = [*fields, {"name": ACCEPT_PLUGINS, "type": "accept", "title": page.ACCEPT_TITLE,
                                            "yes": page.ACCEPT_YES, "words": page.ACCEPT_WORDS}]
        return out

    def api_facts(self) -> dict:
        """What it holds of its APIs, asking nothing: the install, what it is started against, its folders, this
        system's file."""
        try:
            have, use, build = self.installed(), self.use_kept(), self.build()
        except Exception:  # noqa: BLE001 - what it holds is extra: its page is drawn without it
            return {}
        return {
            GOOSE: {"Installed": f"{have.version} in {have.path}" if have is not None else "not installed",
                    "Started against": f"{use.server}: {use.model}" if use is not None else "nothing yet",
                    "Its folders": str(self.roots())},
            DOWNLOADS: {"This system's build": build[0] if build is not None else "none pinned"},
        }


MACHINE = GoosePlugin()

__all__ = ["MACHINE", "GoosePlugin", "Refusal", "LIBS_FLOOR", "__version__"]
