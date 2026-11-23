"""Liminal's MCP for goose (liminal-libs 1.66.0's harness base; the plan of 2026-11-18: "Goose, if built:
--with-extension naming the bridge"): off unless Use… turns it on; then the MCP plugin is asked how it is reached and
for goose's agent before anything is kept; each Open… that opens a window asks a token for that window alone, handed
to goose in its environment alone, which the stdio extension's process inherits (goose's extension_manager/stdio.rs
clears nothing); the bridge named on goose's command line as one --with-extension, its words carried as goose's own
splitter reads them back; Command… asks no token; a bridge goose cannot be handed is refused and its token ended at
once; a window's token ended once it is gone.

The MCP plugin is the conftest's stand-in (`App(mcp=True)`); nothing is started."""
from __future__ import annotations

import json

import pytest

from conftest import BRIDGE, CODER, TOKEN_VARIABLE, chosen, form, installed, made, refused
from liminal_libs.machines import harness
from liminal_libs.machines.harness import RUN_IT
from plugin_platform_goose import Refusal, files


@pytest.fixture
def wired(tmp_path):
    p = made(tmp_path, "windows", mcp=True)
    installed(p)
    return p


def extension_of(argv) -> str:
    argv = list(argv)
    return argv[argv.index("--with-extension") + 1] if "--with-extension" in argv else ""


def test_it_is_off_unless_use_turns_it_on(wired, project):
    field = form(wired.status(), "ai-use")["fields"][-1]
    assert field["name"] == "mcp" and field["value"] == "off" and field["note"] == harness.MCP_OPTION.note
    for value in (None, "off"):
        assert wired.use("ollama/default", "qwen3:8b", None, None, value)["lines"] == ["kept in the test's pairs"]
    assert wired.open(str(project))["ok"] is True
    assert wired.command(str(project))["ok"] is True
    assert wired.app.mcp_asks() == [] and wired.app.minted == []
    start = wired.out.popen.made[0]
    assert "--with-extension" not in start["argv"] and TOKEN_VARIABLE not in start["env"]


def test_use_turning_it_on_asks_how_it_is_reached_and_for_its_agent_before_anything_is_kept(wired):
    saved_before: list = []
    real_ask = wired.app.ask

    def ask(name, hook, args):
        saved_before.append((hook, len(wired.login.saved)))
        return real_ask(name, hook, args)
    wired.app.ask = ask
    answer = wired.use("ollama/default", "qwen3:8b", None, None, "on")
    assert wired.app.mcp_asks() == [("client_offer", []), ("ensure_client", ["goose"])]
    assert [n for hook, n in saved_before if hook in ("client_offer", "ensure_client")] == [0, 0]  # asked first
    assert answer["lines"] == [
        "kept in the test's pairs", "Liminal's MCP: goose's agent goose is kept, granted nothing yet",
        "each window it opens reaches it by the MCP plugin's bridge (stdio), with a token of its own"]
    assert wired.use_kept().options == {"mcp": "on"} and wired.app.minted == []  # no token at Use…


def test_each_open_hands_its_window_a_token_of_its_own_and_names_the_bridge(wired, project):
    chosen(wired, "llamacpp/gpu", CODER, mcp="on")
    answer = wired.open(str(project))
    assert wired.app.mcp_asks() == [("client_offer", []), ("launch_token", [])]
    [token] = wired.app.minted
    start = wired.out.popen.made[0]
    assert start["env"][TOKEN_VARIABLE] == token and sum(token in v for v in start["env"].values()) == 1
    assert not any(token in word for word in start["argv"]) and token not in start["cwd"]
    extension = extension_of(start["argv"])
    assert extension == "liminal:" + " ".join(BRIDGE)  # (no word of it needs a quote)
    assert files.split_back(extension.split(":", 1)[1]) == BRIDGE  # as goose's own splitter reads it back
    assert not any(token in x.read_text(encoding="utf-8") for x in wired.providers(project).iterdir())
    assert answer["lines"] == ["its window's process: 4321", "closing the window ends it",
                               "Liminal's MCP: the window has a token of its own, ended once it is gone"]
    assert token not in json.dumps(answer)
    wired.open(str(project))  # each Open… its own
    assert len(wired.app.minted) == 2 and wired.out.popen.made[1]["env"][TOKEN_VARIABLE] == wired.app.minted[1]


def test_command_asks_no_token_and_says_where_one_is_given(wired, project):
    chosen(wired, mcp="on")
    lines = wired.command(str(project))
    assert wired.app.minted == [] and [h for h, _ in wired.app.mcp_asks()] == ["client_offer"]
    assert lines["said"] == (f"{RUN_IT} ({harness.MCP_LINES.format(variable=TOKEN_VARIABLE)}). Its first two lines "
                             "reset what goose kept of this folder's answers (an Always Allow among them) as they run, "
                             "before goose's own")
    assert not any(TOKEN_VARIABLE in line for line in lines["lines"])
    assert any("'--with-extension'" in line and "liminal:C:\\Python\\python.exe" in line for line in lines["lines"])
    wired.out.interactive = lambda: False  # Open… without a desktop: the lines, and no token either
    shown = wired.open(str(project))
    assert wired.app.minted == [] and shown["lines"] == lines["lines"]


@pytest.mark.parametrize("bridge, carried", [
    (["C:\\Program Files\\Python\\python.exe", "-I", "C:\\mcp\\bridge.py"],
     "liminal:'C:\\Program Files\\Python\\python.exe' -I C:\\mcp\\bridge.py"),
    (["/usr/bin/python3", "-I", "/home/o'brien/bridge.py", "--port", "9775"],
     "liminal:/usr/bin/python3 -I /home/o'brien/bridge.py --port 9775"),
    (["/opt/my tools/python3", "/home/o'brien/my bridge.py"],
     "liminal:'/opt/my tools/python3' \"/home/o'brien/my bridge.py\""),
])
def test_a_bridge_with_spaces_or_quotes_is_carried_as_goose_reads_it(wired, project, bridge, carried):
    wired.app.offer["bridge"] = bridge
    chosen(wired, mcp="on")
    assert wired.open(str(project))["ok"] is True
    extension = extension_of(wired.out.popen.made[0]["argv"])
    assert extension == carried and files.split_back(extension.split(":", 1)[1]) == bridge


@pytest.mark.parametrize("bridge, why", [
    (["C:\\a=b\\python.exe", "bridge.py"], "holds '=', which goose takes for a variable it sets"),
    (["python", "say \"it's\" here"], "holds a double quote with whitespace or a single quote"),
])
def test_a_bridge_goose_cannot_be_handed_starts_nothing_and_its_token_is_ended(wired, project, bridge, why):
    wired.app.offer["bridge"] = bridge
    chosen(wired, mcp="on")
    words = refused(lambda: wired.open(str(project)))
    assert words.startswith("Liminal's MCP cannot be handed to goose: ") and why in words
    assert words.endswith("Nothing was started") and wired.out.popen.made == []
    assert wired.app.ended == wired.app.minted and len(wired.app.minted) == 1  # (asked, then ended at once)


def test_a_hold_longer_than_goose_waits_for_a_call_starts_nothing_and_its_token_is_ended(wired, project):
    """goose gives a call of a --with-extension stdio extension DEFAULT_EXTENSION_TIMEOUT, 300 s, which the flag cannot
    change (config/extensions.rs; session/mod.rs, parse_stdio_extension), and the MCP plugin holds an agent's call up
    to its hold for your answer, the base's MCP timeout being the hold and a minute more: a hold past 240 s would have
    goose fail a call the MCP plugin still waits on, so the start is refused and the token it was given ended."""
    chosen(wired, mcp="on")
    wired.app.offer["hold_s"] = 600  # (the MCP plugin's page takes 10 to 600 s)
    words = refused(lambda: wired.open(str(project)))
    assert words == ("goose gives a call of Liminal's MCP 300 s at the most, which nothing changes, and the MCP plugin "
                     "holds goose's calls up to 600 s for your answer (a call may take 660 s): set goose's hold to 240 "
                     "s or less on the MCP plugin's page. Nothing was started")
    assert wired.out.popen.made == [] and wired.app.minted == wired.app.ended and len(wired.app.minted) == 1
    assert refused(lambda: wired.command(str(project))) == words  # (the lines would fail alike)
    wired.app.offer["hold_s"] = 241
    assert refused(lambda: wired.open(str(project))).startswith("goose gives a call of Liminal's MCP 300 s")
    wired.app.offer["hold_s"] = 240  # a call held 240 s, then run: 300 s
    assert wired.open(str(project))["ok"] is True and len(wired.out.popen.made) == 1
    assert wired.app.ended == wired.app.minted[:2]  # (the window's own token is kept while it is open)


def test_answers_that_cannot_be_reset_open_no_window_and_its_token_is_ended(wired, project, monkeypatch):
    chosen(wired, mcp="on")

    def held(root):
        raise Refusal(f"{root}: could not be reset")
    monkeypatch.setattr(wired, "reset_answers", held)
    assert refused(lambda: wired.open(str(project))).endswith(": could not be reset")
    assert wired.out.popen.made == [] and wired.app.ended == wired.app.minted and len(wired.app.minted) == 1


def test_without_the_mcp_plugin_use_says_so_and_keeps_nothing(tmp_path, project):
    p = made(tmp_path, "windows", mcp=False)
    installed(p)
    words = refused(lambda: p.use("ollama/default", "qwen3:8b", None, None, "on"))
    assert words.startswith("Liminal's MCP is on for goose (Use…), and the MCP plugin did not say how it is reached")
    assert p.variable("use") not in p.login.kept
    chosen(p, mcp="on")  # (kept by hand)
    assert "the MCP plugin did not say how it is reached" in refused(lambda: p.open(str(project)))
    assert p.out.popen.made == []


def test_a_windows_token_is_ended_once_the_window_is_gone(wired, project):
    chosen(wired, mcp="on")
    wired.open(str(project))
    wired.open(str(project))
    first, second = wired.app.minted
    wired.status()
    assert wired.app.ended == []  # both open
    wired.out.popen.windows[0].code = 0
    wired.status()  # seen at a status
    assert wired.app.ended == [first]
    wired.out.popen.windows[1].code = 1
    wired.app_stopping()  # or at the platform's stop
    assert wired.app.ended == [first, second]


def test_its_page_says_how_it_reaches_liminals_mcp(wired):
    chosen(wired, mcp="on")
    said = {what: words for what, words in wired.status()["tables"][0]["rows"]}["Liminal's MCP"]
    assert said.startswith("With Liminal's MCP on (under Use…), each window reaches it by the MCP plugin's bridge")
    assert "liminal__<tool>" in said and "the commands goose runs inherit that environment" in said
    chosen(wired)
    assert "Liminal's MCP" not in {what for what, _ in wired.status()["tables"][0]["rows"]}
