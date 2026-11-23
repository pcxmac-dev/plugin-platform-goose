"""The plugin conforms to the class contract (plugin API 2.2): liminal_libs.sources.conformance, read from the plugin
alone (nothing runs). A harness of the platform's AI plugins, drawn under AI plugins, Harnesses, after the other five;
its icon goose's own mark, drawn by the library; its hooks the harness base's and no other, Open… with its second
confirmation; Liminal's MCP offered by its bridge; what it says of the interface it shares; one run state for the
registry's copies; its versions and its floor as pyproject says them."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

import liminal_libs
import plugin_platform_goose as module
from liminal_libs.machines import harness
from liminal_libs.machines.ai import AiPlugin
from liminal_libs.machines.harness import Harness
from liminal_libs.sources.conformance import assert_module_conforms
from liminal_libs.ui import STATIC

HERE = Path(__file__).resolve().parent.parent
PYPROJECT = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))


def release(version: str) -> tuple[int, ...]:
    """A release's number as a tuple ("1.66.0" -> (1, 66, 0)), what follows its digits left out."""
    return tuple(int(re.match(r"\d*", part).group() or 0) for part in str(version).split(".")[:3])


def test_it_conforms_to_the_class_contract():
    found = assert_module_conforms(module)
    assert [p.name for p in found] == ["goose"] and all(p.api == "2.2" and not p.is_record for p in found)
    assert {p.SYSTEM for p in found} == {"platform"} and {p.KIND for p in found} == {"machine"}
    assert all(p.apis and p.interface()["apis"] == [a.name for a in p.apis] for p in found)
    p = module.MACHINE
    assert isinstance(p, Harness) and isinstance(p, AiPlugin) and p.title == "goose"  # (its maker writes it so)
    assert p.about.startswith("goose, ") and len(p.about) <= 120


def test_it_is_drawn_under_ai_plugins_harnesses_after_the_others():
    """Its section and group (liminal-libs 1.62.0, drawn by liminal-platform 0.31.0): AI plugins, Harnesses, at 525,
    after OpenCode 520, Aider 521, Continue 522, Codex CLI 523 and Pi 524 (the plan of 2026-11-18: Cline's place)."""
    p = module.MACHINE
    assert (p.SECTION, p.GROUP, p.order) == ("ai", "harness", 525)


def test_its_icon_is_its_makers_mark_drawn_by_the_library():
    """goose's goose in flight, in liminal-libs 1.66.0's icons.js, the plugin's floor: a mark missing, or drawn under
    another name, fails it."""
    assert module.MACHINE.ICON == "goose"
    drawn = set(re.findall(r"^\s*([a-z]+):\s*'", (STATIC / "icons.js").read_text(encoding="utf-8"), re.M))
    assert "goose" in drawn, f"liminal-libs {liminal_libs.__version__} draws no goose mark"


def test_its_hooks_are_the_harness_bases_and_no_other():
    p = module.MACHINE
    hooks = p.interface()["hooks"]
    assert set(hooks) == {"present", "status", "refresh", "install", "uninstall", "use", "open", "command",
                          "ask_models"}
    assert p.HOOKS == Harness.HOOKS and "terminal" not in hooks
    assert p.JOB_HOOKS == ("install",) and p.CANCEL_HOOKS == ("install",)
    assert not p.gives("check") and p.STEPS == () and not p.gives("setup")  # the page asks Install at once
    assert hooks["open"] == "(folder=None, accept_plugins=False) -> 'dict'"  # Open…'s second confirmation
    assert hooks["use"] == "(server, model, *values) -> 'dict'" and hooks["command"] == "(folder=None) -> 'dict'"
    assert getattr(module.GoosePlugin.open, "held", False)  # waits for no install: AiPlugin's START_HOOKS


def test_its_options_and_liminals_mcp():
    p = module.MACHINE
    assert [s.name for s in p.OPTIONS] == ["context", "mode", "mcp"]  # Use…'s fields after the server and model
    assert p.OPTIONS[-1] is harness.MCP_OPTION and p.MCP_WIRES == ("stdio",)
    mode = p.OPTIONS[1]
    assert mode.default == "approve" and [c[0] for c in mode.choices] == ["approve", "smart_approve"]
    assert "auto" not in [c[0] for c in mode.choices]  # goose's own default runs every tool call without asking
    # goose 1.60.2 has no chat mode: "chat" is an alias of approve (goose_mode.rs), which offers every tool, asked
    assert "chat" not in [c[0] for c in mode.choices] and "chat" not in mode.note.split("(")[0]
    context = p.OPTIONS[0]
    assert (context.min, context.max) == (8192, 2_000_000)


def test_what_it_says_of_the_interface_it_shares():
    """The Internal API tab's words (read by name; every plugin is middleware): a harness with no hook of its own, so
    no read of its own and no service; what it asks of the other plugins (the model servers and the MCP plugin) and
    what it keeps through the login are the base's."""
    p = module.MACHINE
    assert module.GoosePlugin.__dict__["READ_HOOKS"] == () and module.GoosePlugin.__dict__["SERVICE_HOOKS"] == ()
    assert "KEEPS" not in module.GoosePlugin.__dict__
    assert [ask[:2] for ask in p.ASKS] == [("", "serving"), ("", "models_of"), ("mcp", "client_offer"),
                                           ("mcp", "ensure_client"), ("mcp", "launch_token"), ("mcp", "end_launch")]
    assert p.KEEPS == ((p.variable("use"), "what it is started against: the model server, the model, the folder last "
                                           "opened and its options"),)
    assert p.variable("use") == "LIMINAL_AI_GOOSE_USE"
    reads = {*AiPlugin.READ_HOOKS, *Harness.READ_HOOKS}
    assert reads == {"refresh", "command", "ask_models"} and reads <= set(p.interface()["hooks"])
    assert all(isinstance(n, str) and 0 < len(n) <= 400 for n in p.INTERNAL_NOTES)
    assert set(harness.MCP_NOTES) <= set(p.INTERNAL_NOTES)
    for hook in ("use", "open", "command", "status"):  # each says what it is in its first sentence
        assert (getattr(module.GoosePlugin, hook).__doc__ or "").strip(), hook


def test_a_copy_the_registry_hands_out_shares_what_the_plugin_keeps():
    p = module.GoosePlugin()
    copy = p.with_(origin="the plugin directory's checkout")
    assert copy is not p and copy._rt is p._rt and copy.out is p.out
    assert type(p._rt).__name__ == "GooseRun"


def test_its_versions_and_its_floor_are_pyprojects():
    project = PYPROJECT["project"]
    assert module.__version__ == project["version"] == "0.1.0"
    assert project["dependencies"] == ["liminal-libs>=1.66.0"]
    assert module.LIBS_FLOOR == module.MACHINE.LIBS_FLOOR == "1.66.0"
    assert project["entry-points"]["liminal.providers"] == {"goose": "plugin_platform_goose"}
    assert release(liminal_libs.__version__) >= release(module.LIBS_FLOOR)
    assert module.MACHINE.too_old() == ""
    changelog = (HERE / "CHANGELOG.md").read_text(encoding="utf-8")
    assert re.search(r"^## (\S+) \((\S+)\)", changelog, re.M).groups() == (module.__version__, "2026-11-23")


def test_a_library_older_than_its_floor_is_said_and_refuses_every_hook(monkeypatch, tmp_path):
    """Below 1.66.0 there is no goose mark and no Liminal's MCP for a harness: the page says so, and nothing runs."""
    from conftest import made, refused

    p = made(tmp_path)
    monkeypatch.setattr(liminal_libs, "__version__", "1.65.1")
    assert p.too_old() == "goose needs liminal-libs 1.66.0 or newer, and this is 1.65.1: update the library"
    status = p.status()
    assert status["valid"] is False and status["why"] == p.too_old()
    assert refused(lambda: p.ask("install", True)) == p.too_old()
