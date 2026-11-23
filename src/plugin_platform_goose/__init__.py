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

- Install: this system's archive of goose 1.60.2's command-line program (Windows x64; Linux x64 and ARM64, the glibc
  build on glibc 2.28 or newer, the static musl one on musl and older glibc), pinned by name, size and sha256
  (constants.py), downloaded only at the user's click, as a job, unpacked into <home>/app/1.60.2 and put in use once
  whole. A goose of the user's own (on PATH, or in ~/.local/bin) is a fact, never run, read, configured, replaced or
  removed. Never run from here: goose update, goose configure, its install scripts, its desktop app.
- The start: `goose session --no-profile --with-builtin developer` in the folder, with the provider and the model
  named, and Liminal's MCP's bridge as one stdio extension where Use… turned it on: no extension of a configuration
  file, no plugin's MCP server, none of goose's own default extensions but its developer (shell and files). Its
  folders moved into the plugin's (GOOSE_PATH_ROOT: its configuration, sessions, logs, plugins); the model server's
  instance as a custom provider of goose's, one file for each choice, named by its text (files.py); its keyring off,
  its telemetry off twice, OpenTelemetry's export and the prompt-injection classifier's endpoint off; its mode (asks
  before every tool call unless chosen otherwise: goose's own default runs every tool without asking, and is not
  offered); the context it is told; the instance's key, where one is kept, in its environment alone. What goose kept
  of the answers given in its windows (an Always Allow holds for every folder) is forgotten at each start.
- Refused before a start, in words: a context it is not told or under 8,192 tokens, what goose would read as more than
  text in a value it is given, a model's id goose would cut as a reasoning effort (o3-mini-high: it would ask for
  o3-mini), a bridge command goose's --with-extension cannot carry; and, until a second confirmation
  (accept_plugins), a folder that brings goose plugins (its .agents/plugins), whose hooks run commands without
  asking.
- Before you use it (page.py): what it does as you, its mode, the answers it keeps, its extensions, what stays local,
  the folder's files, the model, what it shares with a goose of yours, its configuration (goose's system configuration
  file, where there is one, as a problem); a key, plain http and Liminal's MCP where they apply. Nothing is run or
  asked over the network for the page.

    python -m plugin_platform_goose status | command [FOLDER] | install --force | uninstall --force
"""
from __future__ import annotations

import contextvars
import dataclasses
import os
import platform as py_platform
import re
import sys
import threading
from pathlib import Path
from typing import Callable, Mapping

from liminal_libs import mounts
from liminal_libs.machines import download, harness
from liminal_libs.machines.ai import Installed, Outside, Package, Refusal, Setting, exactly
from liminal_libs.machines.children import Launch
from liminal_libs.machines.download import Source
from liminal_libs.machines.harness import Harness, HarnessRun, Use, server_words

from . import constants as pins
from . import files, page
from .apis import APIS, DOWNLOADS, GOOSE

__version__ = "0.1.0"
LIBS_FLOOR = "1.66.0"  # pyproject's floor: goose's mark in icons.js, Liminal's MCP for a harness, its values checked
ACCEPT_PLUGINS = "accept_plugins"  # Open…'s second confirmation: the folder's goose plugins loaded all the same
SHOWN_MOST = 8  # plugins named in words, at the most


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", str(version or ""))[:3])


def _libc() -> tuple[str, str]:
    """This Python's C library and its version as platform.libc_ver() says them (("glibc", "2.39")); ("", "") where
    it names none (musl's)."""
    try:
        said = tuple(py_platform.libc_ver())
    except (OSError, ValueError):
        return "", ""
    return (str(said[0]), str(said[1])) if len(said) >= 2 else ("", "")


def _alpine() -> bool:
    """Whether this is Alpine (or a musl system marked as it). Looked at only."""
    return os.path.exists(pins.ALPINE)


def _get(env: Mapping[str, str], name: str, windows: bool) -> str:
    """A variable of `env`, told apart without regard to case on Windows, as Windows reads a name."""
    if not windows:
        return str(env.get(name) or "")
    wanted = name.upper()
    return next((str(v) for k, v in env.items() if str(k).upper() == wanted and v), "")


def _number(value) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else None


@dataclasses.dataclass
class _Call:
    """What a launch is prepared for: Open… (`opening`, its second confirmation `accepted`) or Command…; the launch
    notes the goose plugins a start in that folder would load (`found`)."""

    opening: bool
    accepted: bool = False
    found: tuple[str, ...] = ()


_CALL: contextvars.ContextVar[_Call | None] = contextvars.ContextVar("plugin_platform_goose_call", default=None)


class GooseRun(HarnessRun):
    """The harness's run state, with this system's build as worked out once (the system it was worked out for, it) and
    one generated file written at a time."""

    def __init__(self):
        super().__init__()
        self.target: tuple[str, str] | None = None
        self.writing = threading.Lock()  # (two Open… at once)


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
                          "goose's own judgement: what it judges low-risk runs without asking, the rest is asked"),
                         ("chat", "chat", "it calls no tools: it answers, and never acts")),
                note="goose's own default, auto, runs every tool call without asking: it is not offered here"),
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
        "own; its Open… takes a second confirmation (accept_plugins). What it adds is inside launch(): the provider "
        "file it generates for goose and the variables it is started with, every pair of Liminal's kept out of them "
        "by the base.",
    )

    def __init__(self, outside: Outside | None = None, *, machine: Callable[[], str] | None = None,
                 libc: Callable[[], tuple[str, str]] | None = None, alpine: Callable[[], bool] | None = None,
                 system_config: Callable[[], Path] | None = None):
        """`outside`: the AI base's outside things (a test's stand-ins); `machine`, `libc`, `alpine`: what this
        processor and this Linux are (platform.machine(); platform.libc_ver(); Alpine's file); `system_config`: goose's
        system configuration file. None: the real ones, looked at when asked. Making it reads nothing."""
        super().__init__(outside)
        self._machine, self._libc, self._alpine, self._system_config = machine, libc, alpine, system_config

    # -- this system's build ------------------------------------------------------------------------------------------
    def machine_word(self) -> str:
        """This processor as Python names it ("AMD64", "x86_64", "aarch64"): "" where it cannot say."""
        try:
            return str((self._machine or py_platform.machine)() or "").strip()
        except Exception:  # noqa: BLE001 - a machine that cannot be named has no build here
            return ""

    def _musl_build(self) -> bool:
        """Whether this Linux takes goose's musl build: a musl system (Alpine's mark, or a C library Python does not
        name glibc), or a glibc older than its glibc build's 2.28. Where it cannot be told, the static musl build,
        which runs on either."""
        try:
            if (self._alpine or _alpine)():
                return True
            name, version = (self._libc or _libc)()
        except Exception:  # noqa: BLE001 - not known: the build that runs on either
            return True
        if str(name).lower() != "glibc":
            return True
        have = _numbers(version)
        return bool(have) and have < pins.GLIBC

    def target(self) -> str:
        """This system's build of goose, as this plugin names it ("windows-x64", "linux-arm64-musl"): "" for a
        processor goose has no build for. Worked out once, nothing run."""
        system = self.system
        with self._rt.lock:
            kept = self._rt.target
        if kept is not None and kept[0] == system:
            return kept[1]
        arch = pins.ARCHES.get(self.machine_word().lower(), "")
        found = ""
        if arch:
            found = f"{system}-{arch}"
            if system == "linux" and self._musl_build():
                found += "-musl"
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

    # -- what is installed --------------------------------------------------------------------------------------------
    def _program_in(self, folder: Path) -> Path:
        return Path(folder) / pins.PROGRAM[self.system]

    def root(self) -> Path:
        """goose's own folder for what is started from here (GOOSE_PATH_ROOT): its configuration (config/, the
        provider files among it), its sessions (data/), its logs (state/) and its plugins (.agents/)."""
        return self.home / "config" / pins.ROOT

    def providers(self) -> Path:
        """The folder of goose's custom providers, where the plugin writes one file for each choice."""
        return self.root() / "config" / pins.PROVIDERS

    def package(self) -> Package | None:
        """What Install brings here: goose 1.60.2's archive for this system, its bytes, its licence and the hosts it
        comes from; None where nothing is installed from here."""
        if self.runs_here():
            return None
        asset, size, _ = self.build()
        return Package("goose", pins.PIN, size, pins.LICENCE, pins.HOSTS, parts=page.parts(asset),
                       keeps=page.keeps(str(self.root())), checked=page.CHECKED)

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
        scripts put it (~/.local/bin). Looked at only: never run, read, configured, replaced or removed from here."""
        found: list[Path] = []
        try:
            on_path = self.out.which("goose")
        except Exception:  # noqa: BLE001 - a PATH that cannot be read: none found there
            on_path = None
        if on_path:
            found.append(Path(on_path))
        home = self._user_home()
        if home is not None:
            found.append(home.joinpath(*pins.YOURS, pins.PROGRAM[self.system]))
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
        """The mode goose is started in (GOOSE_MODE): what Use… chose, approve where nothing is."""
        said = str((use.options.get("mode") if use is not None else "") or "approve")
        return said if said in pins.MODES else "approve"

    def plugins_found(self, folder) -> tuple[str, ...]:
        """The goose plugins a start in `folder` would load, each by its folder: those the folder brings (its
        .agents/plugins, which goose reads in the folder it is started in and loads without a question:
        plugins/discovery.rs and hooks/mod.rs), then this copy's own (<root>/.agents/plugins: none, unless goose was
        told to install one). Looked at only, PLUGINS_LOOKED entries of each at the most."""
        found: list[str] = []
        for place in (Path(str(folder)).joinpath(*pins.PLUGINS), self.root().joinpath(*pins.PLUGINS)):
            try:
                with os.scandir(place) as entries:
                    names = sorted(e.name for _, e in zip(range(pins.PLUGINS_LOOKED), entries))
            except OSError:
                continue
            for name in names:
                try:
                    if (place / name).is_dir():
                        found.append(str(place / name))
                except OSError:
                    continue
        return tuple(dict.fromkeys(found))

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

    def write_provider(self, name: str, text: str) -> Path:
        """The provider file of one choice written into goose's custom providers (named by its text: an older start's
        is never written again with another server in it), stamped with the plugin's clock so it counts as the newest;
        the plugin's own beyond PROVIDERS_KEPT removed, the oldest first (a line naming one removed then fails to start
        goose rather than start it against another server). A file there that is not the plugin's is left as it is."""
        folder = self.providers()
        path = folder / f"{name}.json"
        self._write(path, text)
        try:
            now = float(self.out.clock())
            os.utime(path, (now, now))
        except (OSError, ValueError, TypeError, OverflowError):
            pass  # (the time the system gave it stands)
        mine: list[tuple[float, str]] = []
        try:
            with os.scandir(folder) as entries:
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
        for _, old in sorted(mine, reverse=True)[pins.PROVIDERS_KEPT - 1:]:
            try:
                (folder / old).unlink()
            except OSError:
                continue  # (gone already, or in use: the next start looks again)
        return path

    def forget_answers(self) -> list[str]:
        """What goose kept of the answers given in its windows forgotten (pins.ANSWERS: an Always Allow, which holds
        by a tool's name for every session and folder, and the judgements it keeps): the files removed, by name. A
        Refusal in words when one is there and cannot be removed: goose is not started with answers it was to
        forget."""
        gone = []
        for parts in pins.ANSWERS:
            path = self.root().joinpath(*parts)
            try:
                path.unlink()
            except FileNotFoundError:
                continue
            except OSError as e:
                raise Refusal(page.unforgotten(str(path), " ".join(str(e).split()))) from None
            gone.append(path.name)
        return gone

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
        (named as OpenAI's reasoning models are and ending in -high, say: goose would ask the server for another)."""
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
        that choice written into its own folder (files.provider, named by its text), `goose session --no-profile
        --with-builtin developer` with that provider and the model named, Liminal's MCP's bridge as a stdio extension
        where Use… turned it on (`mcp_wiring`), its folders moved into the plugin's, its keyring, telemetry,
        OpenTelemetry and classifier off, its mode, its context, the key (where one is kept) named by
        LIMINAL_SERVER_KEY alone, and what goose kept of earlier answers forgotten. Refused in words: its own folder on
        another system's drive; not installed; a model's id goose would cut as a reasoning effort; what goose would
        read as more than text in the server's name or address; a context it is not told, or one under 8,192 tokens;
        for Open…, a folder bringing goose plugins until they are accepted (accept_plugins); a bridge --with-extension
        cannot carry; answers kept that cannot be forgotten."""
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
            call.found = found
            if call.opening and found and not call.accepted:
                raise Refusal(page.plugins_words(found, SHOWN_MOST), accept=ACCEPT_PLUGINS)
        wiring = self.mcp_wiring(use)  # (None while Liminal's MCP is off; asked last: a refusal above asks nothing)
        extension = ""
        if wiring is not None:
            try:
                extension = files.extension(wiring.argv)
            except ValueError as e:
                raise Refusal(page.bridge_words(str(e))) from None
        name, text = files.named(files.provider(engine="ollama" if ollama else "openai", display=display,
                                                base_url=address, model=model, context=context, keyed=bool(key)))
        self.write_provider(name, text)
        self.forget_answers()
        env = {"GOOSE_PATH_ROOT": str(self.root()), **pins.FIXED, "GOOSE_PROVIDER": name, "GOOSE_MODEL": model,
               "GOOSE_MODE": self.mode_of(use), "GOOSE_CONTEXT_LIMIT": str(context)}
        if ollama:
            env["GOOSE_INPUT_LIMIT"] = str(context)  # (Ollama's num_ctx: only it overrides Ollama's own, ollama.rs)
        if key:
            env[pins.SECRET] = key
        argv = [str(self._program_in(here)), "session", "--no-profile", "--with-builtin", pins.BUILTIN,
                "--provider", name, "--model", model]
        if extension:
            argv += ["--with-extension", extension]
        return Launch(tuple(argv), env=env, cwd=folder, drop=pins.DROP, secret=(pins.SECRET,) if key else ())

    def open(self, folder=None, accept_plugins=False) -> dict:
        """goose started in `folder` against the server Use… chose (the base's Open…), once the goose plugins that
        folder brings are accepted. A folder's .agents/plugins holds plugins goose loads without a question, whose
        hooks run commands of their own when a session starts and around its tool calls, without asking: while any is
        there, Open… is refused naming them until `accept_plugins` (its second confirmation) is true."""
        call = _Call(opening=True, accepted=exactly(accept_plugins))
        mark = _CALL.set(call)
        try:
            out = super().open(folder)
        finally:
            _CALL.reset(mark)
        if call.found:
            out = {**out, "said": f"{out.get('said', '')}; it loads {page.joined(call.found)} too"}
        return out

    def command(self, folder=None) -> dict:
        """The lines that start goose in `folder` against the server Use… chose (the base's Command…), said with the
        goose plugins a start there would load, whose hooks run without asking."""
        call = _Call(opening=False)
        mark = _CALL.set(call)
        try:
            out = super().command(folder)
        finally:
            _CALL.reset(mark)
        if call.found:
            out = {**out, "said": f"{out.get('said', '')}. {page.plugins_words(call.found, SHOWN_MOST)}"}
        return out

    def open_words(self, use: Use, at) -> str:
        """What Open…'s confirmation ends with: goose acts with your rights, its mode, the answers forgotten, the
        folder's files and plugins."""
        return page.open_words(self.mode_of(use))

    # -- its Main ---------------------------------------------------------------------------------------------------
    def main_more(self) -> dict:
        """Before you use it: what goose does that you should know before a start (page.rows), drawn before the Model
        servers table. Nothing is run or asked over the network: what the model server serves is the base's reading,
        kept."""
        use = self.use_kept()
        at = self.serving_of(use.server) if use is not None else None
        system_config = self.system_configuration()
        folder = use.folder if use is not None and use.folder and os.path.isdir(use.folder) else ""
        found = self.plugins_found(folder) if folder else ()
        mcp = self.mcp_on(use)
        if use is None or at is None:
            rows = page.rows(server=page.NO_SERVER, model="", mode=self.mode_of(use), system=self.system,
                             root=str(self.root()), providers=str(self.providers()), typed=None, known=None,
                             used=None, listed=None, native="", keyed=False, plain=False, yours=self.yours(),
                             system_config=system_config, chosen=False, folder=folder, found=found, mcp=mcp,
                             responses=False)
            return {"tables": [page.table(rows)]}
        typed, known, context = self.contexts(use, at)
        rows = page.rows(server=server_words(at), model=use.model, mode=self.mode_of(use), system=self.system,
                         root=str(self.root()), providers=str(self.providers()), typed=typed, known=known, used=context,
                         listed=self.tools_listed(use, at), native=str(at.get("native") or ""),
                         keyed=bool(str(at.get("key") or "").strip()), plain=bool(at.get("plain")), yours=self.yours(),
                         system_config=system_config, chosen=True, folder=folder, found=found, mcp=mcp,
                         responses=not self._ollama(at) and bool(pins.RESPONSES.search(use.model)))
        return {"tables": [page.table(rows)]}

    def status(self) -> dict:
        """Its Main: the harness's (the install, what it uses, the Model servers, Use…, Open…, Command…), Before you
        use it, Open…'s second confirmation for a folder's goose plugins, and its facts: the build pinned for this
        system, a goose of yours, its mode; goose's system configuration file, where there is one, as a problem. Nothing
        is run and nothing is asked over the network. Never raises."""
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
        found = self.system_configuration()
        if found:
            out["problem"] = "; ".join(p for p in (str(out.get("problem") or ""), page.system_problem(found)) if p)
        for form in out.get("forms") or []:
            fields = form.get("fields") or []
            if form.get("id") == "ai-open" and not any(f.get("name") == ACCEPT_PLUGINS for f in fields):
                form["fields"] = [*fields, {"name": ACCEPT_PLUGINS, "type": "accept", "title": page.ACCEPT_TITLE,
                                            "yes": page.ACCEPT_YES, "words": page.ACCEPT_WORDS}]
        return out

    def api_facts(self) -> dict:
        """What it holds of its APIs, asking nothing: the install, what it is started against, this system's file."""
        try:
            have, use, build = self.installed(), self.use_kept(), self.build()
        except Exception:  # noqa: BLE001 - what it holds is extra: its page is drawn without it
            return {}
        return {
            GOOSE: {"Installed": f"{have.version} in {have.path}" if have is not None else "not installed",
                    "Started against": f"{use.server}: {use.model}" if use is not None else "nothing yet",
                    "Its folder": str(self.root())},
            DOWNLOADS: {"This system's build": build[0] if build is not None else "none pinned"},
        }


MACHINE = GoosePlugin()

__all__ = ["MACHINE", "GoosePlugin", "Refusal", "LIBS_FLOOR", "__version__"]
