"""How goose is started (A-harness 4.1, A-revisions 2 S1 and 5, and what goose 1.60.2's sources say it reads): the
provider file of each of the three model servers' starts against its golden text, named by its text; the exact
command, folder and environment of a window on Windows and the exact lines to paste on both systems; the key in no
command, no file and no line; what is dropped from what goose inherits; each refusal in its words; each option's
effect; a window still open keeping the server it was started against; the folder's goose plugins asked a second
time; and what goose kept of earlier answers forgotten at each start.

Nothing is started: the window's process is a stand-in, the platform and the login are stand-ins."""
from __future__ import annotations

import json
import shlex
from pathlib import Path

import pytest

from conftest import CODER, DATA, DECLARED, HTTP, KEY, KEY_VARIABLE, chosen, installed, made, refused
from liminal_libs import console, mounts
from liminal_libs.machines import windows as win
from liminal_libs.machines.children import PLACEHOLDER
from liminal_libs.machines.harness import BREAKAWAY, NEW_CONSOLE, RUN_IT, Use
from plugin_platform_goose import ACCEPT_PLUGINS, constants, files

SERVERS = {"ollama/default": ("qwen3:8b", "provider-ollama.json"),
           "llamacpp/gpu": (CODER, "provider-llamacpp.json"),
           "vllm/box": ("Qwen/Qwen3-8B", "provider-vllm.json")}
# the names of the platform's environment the launch, the registry and Liminal drop, as a new terminal unsets them
DROPPED = ["GOOSE_PATH_ROOT", "GOOSE_PROVIDER", "LANGFUSE_SECRET_KEY", KEY_VARIABLE, "LIMINAL_PLATFORM_DIR",
           "MASSIVE_API_KEY", "OPENAI_API_KEY"]
PATHS = {"windows": "C:\\Windows\\System32;C:\\tools", "linux": "/usr/local/bin:/usr/bin"}


def golden(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8")


def program(p) -> str:
    return str(p.home / "app" / "1.60.2" / constants.PROGRAM[p.system])


def provider_of(launch) -> tuple[str, str]:
    """The provider a launch names, and its file's text."""
    name = launch.env["GOOSE_PROVIDER"]
    assert launch.argv[launch.argv.index("--provider") + 1] == name
    return name, (Path(launch.env["GOOSE_PATH_ROOT"]) / "config" / "custom_providers" / f"{name}.json").read_text(
        encoding="utf-8")


def expected_env(p, *, provider: str, model: str, context: int, ollama: bool = False, key: str = "",
                 mode: str = "approve") -> dict:
    """The variables goose is started with, in their order."""
    env = {"GOOSE_PATH_ROOT": str(p.home / "config" / "goose"), "GOOSE_DISABLE_KEYRING": "1",
           "GOOSE_TELEMETRY_OFF": "1", "GOOSE_TELEMETRY_ENABLED": "false", "OTEL_SDK_DISABLED": "true",
           "SECURITY_PROMPT_CLASSIFIER_ENABLED": "false", "GOOSE_PROVIDER": provider, "GOOSE_MODEL": model,
           "GOOSE_MODE": mode, "GOOSE_CONTEXT_LIMIT": str(context)}
    if ollama:
        env["GOOSE_INPUT_LIMIT"] = str(context)
    if key:
        env["LIMINAL_SERVER_KEY"] = key
    return env


def args(provider: str, model: str) -> list[str]:
    return ["session", "--no-profile", "--with-builtin", "developer", "--provider", provider, "--model", model]


def ps_lines(p, folder: Path, env: dict, argv: list[str]) -> list[str]:
    q = win.quote
    return [*(f"Remove-Item Env:{n} -ErrorAction SilentlyContinue" for n in DROPPED),
            *(f"$env:{n} = {q(PLACEHOLDER if n == 'LIMINAL_SERVER_KEY' else v)}" for n, v in env.items()),
            f"Set-Location -LiteralPath {q(str(folder))}", "& " + " ".join(q(w) for w in [program(p), *argv])]


def sh_lines(p, folder: Path, env: dict, argv: list[str]) -> list[str]:
    return [*(f"unset {n}" for n in DROPPED),
            *(f"export {n}={shlex.quote(PLACEHOLDER if n == 'LIMINAL_SERVER_KEY' else v)}" for n, v in env.items()),
            f"cd {shlex.quote(str(folder))}", shlex.join([program(p), *argv])]


def started(p, folder, key: str = ""):
    """The launch of a start in `folder` against what Use… keeps."""
    use = p.use_kept()
    return p._launch(str(folder), use, p.serving_of(use.server), key)


# -- the provider file -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["windows", "linux"])
@pytest.mark.parametrize("server", list(SERVERS))
def test_what_each_start_is_given_is_the_golden_text(tmp_path, project, system, server):
    p = made(tmp_path, system)
    installed(p)
    model, name = SERVERS[server]
    chosen(p, server, model)
    assert p.command(str(project))["ok"] is True
    keyed = PLACEHOLDER if server == "llamacpp/gpu" else ""
    launch = started(p, project, keyed)
    provider, text = provider_of(launch)
    assert text == golden(name)  # the same on both systems, the key named by its variable
    body = {k: v for k, v in json.loads(text).items() if k != "name"}
    assert files.named(body) == (provider, text) and provider.startswith("liminal-") and len(provider) == 20
    assert json.loads(text)["name"] == provider and json.loads(text)["models"] == [
        {"name": model, "context_limit": {"ollama/default": 40960, "llamacpp/gpu": 65536,
                                          "vllm/box": 32768}[server]}]
    assert KEY not in text and PLACEHOLDER not in text
    assert sorted(x.name for x in p.providers().iterdir()) == [f"{provider}.json"]  # no part left


def test_the_golden_texts_say_what_goose_reads():
    """Each a custom provider of goose's (goose-providers' declarative.rs at the tag): the instance's address and the
    engine that speaks to it, the one model with its context, a static list (no /v1/models), streaming, and a key
    asked only where one is kept, by its variable."""
    ollama = json.loads(golden("provider-ollama.json"))
    assert (ollama["engine"], ollama["base_url"]) == ("ollama", HTTP + "127.0.0.1:11434")  # Ollama's own address
    assert (ollama["api_key_env"], ollama["requires_auth"]) == ("", False)
    llama = json.loads(golden("provider-llamacpp.json"))
    assert (llama["engine"], llama["base_url"]) == ("openai", HTTP + "127.0.0.1:9931/v1")
    assert (llama["api_key_env"], llama["requires_auth"]) == ("LIMINAL_SERVER_KEY", True)
    assert llama["display_name"] == "Liminal: llama.cpp / gpu"
    vllm = json.loads(golden("provider-vllm.json"))
    assert vllm["base_url"] == HTTP + "gpu-box.example.test:8000/v1" and vllm["requires_auth"] is False
    for text in (ollama, llama, vllm):
        assert (text["dynamic_models"], text["skip_canonical_filtering"], text["supports_streaming"]) == (
            False, True, True)
        assert set(text) == {"name", "engine", "display_name", "description", "api_key_env", "base_url", "models",
                             "supports_streaming", "requires_auth", "dynamic_models", "skip_canonical_filtering"}


# -- the start, on each system -----------------------------------------------------------------------------------------
def test_a_window_on_windows_is_started_with_its_command_its_folder_and_its_environment(windows, project):
    p = windows
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    answer = p.open(str(project))
    [start] = p.out.popen.made
    provider = started(p, project, KEY).env["GOOSE_PROVIDER"]
    assert start["argv"] == console.hold_command([program(p), *args(provider, CODER)])
    assert start["cwd"] == str(project) and start["creationflags"] == NEW_CONSOLE | BREAKAWAY
    home = str(Path(p.out.env["USERPROFILE"]))
    env = expected_env(p, provider=provider, model=CODER, context=65536, key=KEY)
    assert start["env"] == {"PATH": PATHS["windows"], "USERPROFILE": home, **env}  # no pair of Liminal's, no GOOSE_*
    assert answer["ok"] is True and answer["said"] == (f"goose opened in a window of its own in {project}, started "
                                                       f"against llama.cpp / gpu with {CODER}")
    assert KEY not in json.dumps(answer) and not any(KEY in word for word in start["argv"])
    assert KEY not in "".join(x.read_text(encoding="utf-8") for x in p.providers().iterdir())


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_the_lines_to_paste_are_exact_and_hold_no_key(tmp_path, project, system):
    p = made(tmp_path, system, interactive=False)
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    provider = started(p, project, PLACEHOLDER).env["GOOSE_PROVIDER"]
    env = expected_env(p, provider=provider, model=CODER, context=65536, key=PLACEHOLDER)
    lines = (ps_lines if system == "windows" else sh_lines)(p, project, env, args(provider, CODER))
    assert p.command(str(project)) == {"said": RUN_IT, "ok": True, "lines": lines}
    assert p.open(str(project)) == {"said": RUN_IT, "ok": True, "lines": lines}  # no window: the same lines
    assert p.out.popen.made == [] and not any(KEY in line for line in lines)
    assert sum(PLACEHOLDER in line for line in lines) == 1


def test_an_ollama_start_takes_its_own_address_and_asks_its_context_of_ollama(linux, project):
    p = linux
    installed(p)
    chosen(p)
    launch = started(p, project)
    provider, text = provider_of(launch)
    assert launch.env == expected_env(p, provider=provider, model="qwen3:8b", context=40960, ollama=True)
    assert json.loads(text)["engine"] == "ollama" and launch.argv[1:] == tuple(args(provider, "qwen3:8b"))
    assert launch.cwd == str(project) and launch.secret == ()


def test_what_goose_inherits_drops_every_hosted_key_every_variable_of_its_own_and_every_pair_of_liminals(windows,
                                                                                                         project):
    p = windows
    installed(p)
    chosen(p)
    launch = started(p, project)
    assert launch.drop == (*constants.DROP, *DECLARED, "LIMINAL_*") and launch.secret == ()
    for pattern in ("ANTHROPIC_*", "OPENAI_*", "OLLAMA_*", "OTEL_*", "GOOSE_*", "LANGFUSE_*", "SECURITY_PROMPT_*",
                    "TYPESAFE_*", "CONTEXT_FILE_NAMES", "OPENCODE_*", "AIDER_*", "CONTINUE_*", "HF_TOKEN"):
        assert pattern in constants.DROP, pattern
    chosen(p, "llamacpp/gpu", CODER)
    keyed = started(p, project, KEY)
    assert keyed.secret == ("LIMINAL_SERVER_KEY",) and keyed.env["LIMINAL_SERVER_KEY"] == KEY


# -- the options -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("given, mode", [(None, "approve"), ("approve", "approve"),
                                         ("smart_approve", "smart_approve"), ("chat", "chat")])
def test_its_mode_reaches_goose(windows, project, given, mode):
    p = windows
    installed(p)
    chosen(p, **({"mode": given} if given else {}))
    assert started(p, project).env["GOOSE_MODE"] == mode


def test_auto_is_never_kept_and_never_given(windows, project):
    p = windows
    installed(p)
    assert refused(lambda: p.use("ollama/default", "qwen3:8b", None, "auto")) == (
        "Mode is one of approve, smart approve, chat, not 'auto'")
    chosen(p, mode="auto")  # (a choice kept by hand)
    assert p.use_kept().options == {} and started(p, project).env["GOOSE_MODE"] == "approve"
    assert p.use("ollama/default", "qwen3:8b", None, "smart_approve")["ok"] is True
    assert p.use_kept().options == {"mode": "smart_approve"}


def test_a_context_not_said_or_too_small_is_refused_and_a_typed_one_is_used(windows, project):
    p = windows
    installed(p)
    chosen(p, "llamacpp/cpu", "other.gguf")  # listed nowhere, and its instance says no context
    assert refused(lambda: p.command(str(project))) == ("llama.cpp / cpu does not say other.gguf's context: give it "
                                                        "under Use… (Context)")
    chosen(p, "llamacpp/cpu", "small.gguf")  # its server lists 4,096 tokens
    assert refused(lambda: p.command(str(project))) == (
        "goose is started with a context of 8,192 tokens at the least, and 4,096 leaves its instructions and its "
        "tools no room (give the real one under Use…, or start llama.cpp / cpu with more)")
    chosen(p, "llamacpp/cpu", "small.gguf", context=20000)
    assert p.command(str(project))["ok"] is True  # a stopped server's lines are for later
    launch = started(p, project)
    assert launch.env["GOOSE_CONTEXT_LIMIT"] == "20000"
    assert json.loads(provider_of(launch)[1])["models"][0]["context_limit"] == 20000
    assert refused(lambda: p.open(str(project))) == "llama.cpp / cpu is not running: start it on llama.cpp's page first"
    assert refused(lambda: p.use("ollama/default", "qwen3:8b", 8000)).startswith("Context is a whole number from "
                                                                                 "8,192 to 2,000,000")


def test_what_goose_would_read_as_more_than_text_is_refused(windows, project):
    p = windows
    installed(p)
    chosen(p)
    use, at = p.use_kept(), p.serving_of("ollama/default")
    assert "the server's name cannot be written into a harness's configuration as it is: it holds '${'" in refused(
        lambda: p.launch(str(project), use, {**at, "plugin_title": "Ollama ${HOME}"}))
    assert "the server's address cannot be written" in refused(
        lambda: p.launch(str(project), use, {**at, "base": at["base"] + "/$(whoami)"}))
    assert "a model's id is written into its harness's configuration" in refused(
        lambda: p.use("ollama/default", "${GITHUB_TOKEN}"))
    assert not p.providers().exists()  # nothing written by a refusal


def test_a_model_id_goose_would_cut_as_a_reasoning_effort_is_refused_at_use_and_at_a_start(windows, project):
    p = windows
    installed(p)
    p.app.serving["vllm"]["instances"][0]["models"].append({"id": "o3-mini-high", "context": 65536, "tools": True})
    words = ("a model's id such as o3-mini-high, named as OpenAI's reasoning models are and ending in -high, is not "
             "handed to goose: it reads that last part as a reasoning effort and would ask the server for o3-mini")
    assert refused(lambda: p.use("vllm/box", "o3-mini-high")) == words
    assert p.variable("use") not in p.login.kept and p.app.asked == []  # refused before anything was asked or kept
    chosen(p, "vllm/box", "o3-mini-high")
    assert refused(lambda: p.command(str(project))) == words and not p.providers().exists()
    p.app.serving["vllm"]["instances"][0]["models"].append({"id": "o3-mini", "context": 65536, "tools": True})
    p.refresh()
    assert p.use("vllm/box", "o3-mini")["ok"] is True  # (the id without it is handed over as it is)


def test_an_instance_without_the_address_goose_needs_is_refused(windows):
    p = windows
    installed(p)
    p.app.serving["ollama"]["instances"][0]["base"] = ""
    p.app.serving["vllm"]["instances"][0]["openai"] = ""
    assert refused(lambda: p.use("ollama/default", "qwen3:8b")) == (
        "goose needs Ollama's own address, and Ollama / default gives none")
    assert refused(lambda: p.use("vllm/box", "Qwen/Qwen3-8B")) == (
        "goose needs an OpenAI-compatible address, and vLLM / box gives none")


def test_a_folder_on_another_systems_drive_is_refused(windows, project, monkeypatch):
    p = windows
    installed(p)
    chosen(p)
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: True)
    assert refused(lambda: p.open(str(project))) == (f"{project} is on another system's drive: open it from that "
                                                     "system's platform")


# -- one provider file for each choice ---------------------------------------------------------------------------------
def test_a_window_still_open_keeps_the_server_and_the_key_it_was_started_with(windows, project, tmp_path):
    """Window A is opened against llama.cpp / gpu with its key; Use… then chooses the remote vLLM, Command… shows its
    lines and Open… opens window B against it. A's provider file is as it was (goose reads it again when it makes its
    provider anew), B's is another, and only A's names the key's variable."""
    p = windows
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    assert p.open(str(project))["ok"] is True
    first = p.out.popen.made[0]["env"]
    a_file = p.providers() / f"{first['GOOSE_PROVIDER']}.json"
    a_text = a_file.read_bytes()
    assert p.use("vllm/box", "Qwen/Qwen3-8B")["ok"] is True
    other = tmp_path / "other"
    other.mkdir()
    assert p.command(str(other))["ok"] is True  # (lines: nothing started)
    assert p.open(str(other))["ok"] is True
    second = p.out.popen.made[1]["env"]
    assert second["GOOSE_PROVIDER"] != first["GOOSE_PROVIDER"] and a_file.read_bytes() == a_text
    b = json.loads((p.providers() / f"{second['GOOSE_PROVIDER']}.json").read_text(encoding="utf-8"))
    assert b["base_url"] == HTTP + "gpu-box.example.test:8000/v1" and b["api_key_env"] == ""
    assert json.loads(a_text)["api_key_env"] == "LIMINAL_SERVER_KEY" and first["LIMINAL_SERVER_KEY"] == KEY
    assert "LIMINAL_SERVER_KEY" not in second


def test_the_same_choice_names_the_same_file_and_it_is_not_written_again(windows, project):
    p = windows
    installed(p)
    chosen(p)
    name = started(p, project).env["GOOSE_PROVIDER"]
    path = p.providers() / f"{name}.json"
    assert p._write(path, path.read_text(encoding="utf-8")) is False  # the same text: never written again
    assert started(p, project).env["GOOSE_PROVIDER"] == name
    chosen(p, context=32768)
    assert started(p, project).env["GOOSE_PROVIDER"] != name  # another choice, another file
    assert len(list(p.providers().iterdir())) == 2


def test_the_newest_sixteen_of_its_own_are_kept_and_no_other_file_is_touched(windows, project):
    p = windows
    installed(p)
    p.providers().mkdir(parents=True)
    yours = p.providers() / "custom_mine.json"  # one goose configure made, say
    yours.write_text("{}", encoding="utf-8")
    names = []
    for n in range(20):
        p.out.clock.now += 10
        chosen(p, context=16384 + n)
        names.append(started(p, project).env["GOOSE_PROVIDER"])
    kept = sorted(x.name for x in p.providers().iterdir())
    assert kept == sorted([*(f"{n}.json" for n in names[-16:]), "custom_mine.json"])
    assert yours.read_text(encoding="utf-8") == "{}"


# -- the folder's goose plugins ----------------------------------------------------------------------------------------
def test_a_folder_bringing_goose_plugins_is_asked_a_second_time(windows, project):
    p = windows
    installed(p)
    chosen(p)
    plugins = project / ".agents" / "plugins"
    (plugins / "review").mkdir(parents=True)
    (plugins / "notes.txt").write_text("not a plugin: a file", encoding="utf-8")
    e = pytest.raises(ValueError, p.open, str(project)).value
    assert e.accept == ACCEPT_PLUGINS and p.out.popen.made == []
    assert str(e) == (f"goose would load the plugin in {plugins / 'review'}: goose loads a folder's plugins without a "
                      "question, and its hooks run commands of their own when a session starts and around its tool "
                      "calls, without asking you. Look at what it holds first.")
    answer = p.open(str(project), accept_plugins=True)
    assert answer["ok"] is True and answer["said"].endswith(f"; it loads {plugins / 'review'} too")
    assert len(p.out.popen.made) == 1
    again = pytest.raises(ValueError, p.open, str(project), accept_plugins="yes").value  # True alone accepts
    assert again.accept == ACCEPT_PLUGINS and len(p.out.popen.made) == 1
    said = p.command(str(project))["said"]
    assert said.startswith(RUN_IT) and f"goose would load the plugin in {plugins / 'review'}" in said
    (plugins / "review").rmdir()
    assert p.open(str(project))["ok"] is True  # (a file there is no plugin)


def test_its_own_plugins_are_named_too_and_many_are_counted(windows, project):
    p = windows
    installed(p)
    chosen(p)
    own = p.root() / ".agents" / "plugins" / "installed-by-goose"
    own.mkdir(parents=True)
    for n in range(10):
        (project / ".agents" / "plugins" / f"p{n}").mkdir(parents=True)
    e = pytest.raises(ValueError, p.open, str(project)).value
    assert "goose would load the plugins in " in str(e) and " and 3 more: goose loads" in str(e)
    assert p.plugins_found(str(project))[-1] == str(own)


def test_a_refused_open_asks_no_token_and_writes_nothing(tmp_path, project):
    p = made(tmp_path, mcp=True)
    installed(p)
    chosen(p, mcp="on")
    (project / ".agents" / "plugins" / "x").mkdir(parents=True)
    assert pytest.raises(ValueError, p.open, str(project)).value.accept == ACCEPT_PLUGINS
    assert p.app.minted == [] and not p.providers().exists()


# -- what goose kept of earlier answers --------------------------------------------------------------------------------
def test_each_start_forgets_what_goose_kept_of_earlier_answers(windows, project):
    p = windows
    installed(p)
    chosen(p)
    answers = [p.root().joinpath(*parts) for parts in constants.ANSWERS]
    for path in answers:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("user:\n  always_allow:\n  - shell\n", encoding="utf-8")
    (p.root() / "config" / "config.yaml").write_text("GOOSE_MODE: auto\n", encoding="utf-8")  # goose's own
    assert p.open(str(project))["ok"] is True
    assert not any(path.exists() for path in answers)
    assert (p.root() / "config" / "config.yaml").is_file()  # goose's own configuration is left as it is
    assert p.out.popen.made[0]["env"]["GOOSE_MODE"] == "approve"  # (and its mode is the one given)
    assert p.forget_answers() == []  # (nothing left to forget)


def test_answers_that_cannot_be_forgotten_start_nothing(windows, project, monkeypatch):
    p = windows
    installed(p)
    chosen(p)
    held = p.root() / "config" / "permission.yaml"
    held.parent.mkdir(parents=True)
    held.write_text("user: {}\n", encoding="utf-8")
    real = Path.unlink

    def unlink(self, *a, **k):
        if self == held:
            raise PermissionError("it is in use")
        return real(self, *a, **k)
    monkeypatch.setattr(Path, "unlink", unlink)
    assert refused(lambda: p.open(str(project))) == (
        f"{held}, where goose keeps the answers given in its windows, could not be removed (it is in use): goose is "
        "not started with answers it was to forget")
    assert p.out.popen.made == []


# -- the words of a choice that cannot be used -------------------------------------------------------------------------
def test_use_keeps_nothing_it_cannot_use(windows):
    p = windows
    assert refused(lambda: p.use("llamacpp/gpu", "missing.gguf")).startswith("llama.cpp / gpu lists no model "
                                                                             "'missing.gguf'")
    assert p.variable("use") not in p.login.kept
    answer = p.use("llamacpp/gpu", CODER, 32768, "chat")
    assert answer["ok"] is True
    assert answer["said"] == f"From now on goose is started against llama.cpp / gpu with {CODER}"
    assert p.use_kept() == Use("llamacpp/gpu", CODER, "", {"context": 32768, "mode": "chat"})
