"""How goose is started (A-harness 4.1, A-revisions 2 S1 and 5, and what goose 1.60.2's sources say it reads): the
provider file of each of the three model servers' starts against its golden text, named by its text; the exact
command, folder and environment of a window on Windows and the exact lines to paste on both systems; the key in no
command, no file and no line; what is dropped from what goose inherits; each refusal in its words; each option's
effect; a window still open keeping the server it was started against; the newest provider files kept, one chosen
again among them, none chosen in the last minute removed, and every file there checked as goose reads it; each folder's
own goose folder, a whole path; the folder's goose plugins asked a second time, every entry looked at or the folder
named, and an acceptance taking only what it was asked; and what goose kept of a folder's answers reset by a window as
it opens and by the lines as they run, never by Command… itself.

Nothing is started: the window's process is a stand-in, the platform and the login are stand-ins."""
from __future__ import annotations

import json
import os
import shlex
from pathlib import Path

import pytest

from conftest import CODER, DATA, DECLARED, HTTP, KEY, KEY_VARIABLE, chosen, installed, made, refused
from liminal_libs import console, mounts
from liminal_libs.machines import windows as win
from liminal_libs.machines.children import PLACEHOLDER
from liminal_libs.machines.harness import BREAKAWAY, NEW_CONSOLE, RUN_IT, Use
from plugin_platform_goose import ACCEPT_PLUGINS, constants, files, page

SERVERS = {"ollama/default": ("qwen3:8b", "provider-ollama.json"),
           "llamacpp/gpu": (CODER, "provider-llamacpp.json"),
           "vllm/box": ("Qwen/Qwen3-8B", "provider-vllm.json")}
# the names of the platform's environment the launch, the registry and Liminal drop, as a new terminal unsets them
DROPPED = ["GOOSE_PATH_ROOT", "GOOSE_PROVIDER", "LANGFUSE_SECRET_KEY", KEY_VARIABLE, "LIMINAL_PLATFORM_DIR",
           "MASSIVE_API_KEY", "OPENAI_API_KEY"]
PATHS = {"windows": "C:\\Windows\\System32;C:\\tools", "linux": "/usr/local/bin:/usr/bin"}
SAID = f"{RUN_IT}. {page.RESET[0].upper()}{page.RESET[1:]}"  # what the lines to paste are said with
# a custom provider of goose's own that goose configure made, as goose reads one (declarative.rs)
MINE = {"name": "custom_mine", "engine": "openai", "display_name": "Mine", "base_url": HTTP + "127.0.0.1:1234/v1",
        "models": [{"name": "m", "context_limit": 8192}]}
ALWAYS = "user:\n  always_allow:\n  - shell\n  ask_before: []\n  never_allow: []\n"  # an Always Allow for its shell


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


def expected_env(p, folder, *, provider: str, model: str, context: int, ollama: bool = False, key: str = "",
                 mode: str = "approve") -> dict:
    """The variables goose is started with in `folder`, in their order."""
    env = {"GOOSE_PATH_ROOT": str(p.root(folder)), "GOOSE_DISABLE_KEYRING": "1", "GOOSE_TELEMETRY_OFF": "1",
           "GOOSE_TELEMETRY_ENABLED": "false", "OTEL_SDK_DISABLED": "true",
           "SECURITY_PROMPT_CLASSIFIER_ENABLED": "false", "SECURITY_COMMAND_CLASSIFIER_ENABLED_OVERRIDE": "false",
           "SECURITY_COMMAND_CLASSIFIER_ENABLED": "false", "GOOSE_PROVIDER": provider, "GOOSE_MODEL": model,
           "GOOSE_MODE": mode, "GOOSE_CONTEXT_LIMIT": str(context)}
    if ollama:
        env["GOOSE_INPUT_LIMIT"] = str(context)
    if key:
        env["LIMINAL_SERVER_KEY"] = key
    return env


def args(provider: str, model: str) -> list[str]:
    return ["session", "--no-profile", "--with-builtin", "developer", "--provider", provider, "--model", model]


def answers_of(p, folder) -> tuple[Path, Path]:
    """Where goose keeps the answers given in `folder`'s windows: permission.yaml, tool_permissions.json."""
    root = p.root(folder)
    return root / "config" / "permission.yaml", root / "config" / "permissions" / "tool_permissions.json"


def ps_lines(p, folder: Path, env: dict, argv: list[str]) -> list[str]:
    q = win.quote
    asked, judged = answers_of(p, folder)
    return [f"Set-Content -LiteralPath {q(str(asked))} -Value {q(constants.ASKED.strip())} -Encoding Ascii",
            f"Remove-Item -LiteralPath {q(str(judged))} -ErrorAction SilentlyContinue",
            *(f"Remove-Item Env:{n} -ErrorAction SilentlyContinue" for n in DROPPED),
            *(f"$env:{n} = {q(PLACEHOLDER if n == 'LIMINAL_SERVER_KEY' else v)}" for n, v in env.items()),
            f"Set-Location -LiteralPath {q(str(folder))}", "& " + " ".join(q(w) for w in [program(p), *argv])]


def sh_lines(p, folder: Path, env: dict, argv: list[str]) -> list[str]:
    asked, judged = answers_of(p, folder)
    return [f"printf '%s\\n' {shlex.quote(constants.ASKED.strip())} > {shlex.quote(str(asked))}",
            f"rm -f -- {shlex.quote(str(judged))}",
            *(f"unset {n}" for n in DROPPED),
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
    assert sorted(x.name for x in p.providers(project).iterdir()) == [f"{provider}.json"]  # no part left
    assert files.unreadable(text) == ""  # (goose reads it)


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
    env = expected_env(p, project, provider=provider, model=CODER, context=65536, key=KEY)
    assert start["env"] == {"PATH": PATHS["windows"], "USERPROFILE": home, **env}  # no pair of Liminal's, no GOOSE_*
    assert answer["ok"] is True and answer["said"] == (f"goose opened in a window of its own in {project}, started "
                                                       f"against llama.cpp / gpu with {CODER}")
    assert KEY not in json.dumps(answer) and not any(KEY in word for word in start["argv"])
    assert KEY not in "".join(x.read_text(encoding="utf-8") for x in p.providers(project).iterdir())


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_the_lines_to_paste_are_exact_and_hold_no_key(tmp_path, project, system):
    p = made(tmp_path, system, interactive=False)
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    provider = started(p, project, PLACEHOLDER).env["GOOSE_PROVIDER"]
    env = expected_env(p, project, provider=provider, model=CODER, context=65536, key=PLACEHOLDER)
    lines = (ps_lines if system == "windows" else sh_lines)(p, project, env, args(provider, CODER))
    assert p.command(str(project)) == {"said": SAID, "ok": True, "lines": lines}
    assert p.open(str(project)) == {"said": SAID, "ok": True, "lines": lines}  # no window: the same lines
    assert p.out.popen.made == [] and not any(KEY in line for line in lines)
    assert sum(PLACEHOLDER in line for line in lines) == 1


def test_an_ollama_start_takes_its_own_address_and_asks_its_context_of_ollama(linux, project):
    p = linux
    installed(p)
    chosen(p)
    launch = started(p, project)
    provider, text = provider_of(launch)
    assert launch.env == expected_env(p, project, provider=provider, model="qwen3:8b", context=40960, ollama=True)
    assert json.loads(text)["engine"] == "ollama" and launch.argv[1:] == tuple(args(provider, "qwen3:8b"))
    assert launch.cwd == str(project) and launch.secret == ()


def test_what_goose_inherits_drops_every_hosted_key_every_variable_of_its_own_and_every_pair_of_liminals(windows,
                                                                                                         project):
    p = windows
    installed(p)
    chosen(p)
    launch = started(p, project)
    assert launch.drop == (*constants.DROP, *DECLARED, "LIMINAL_*") and launch.secret == ()
    for pattern in ("ANTHROPIC_*", "OPENAI_*", "OLLAMA_*", "OTEL_*", "GOOSE_*", "LANGFUSE_*", "SECURITY_*",
                    "TYPESAFE_*", "CONTEXT_FILE_NAMES", "OPENCODE_*", "AIDER_*", "CONTINUE_*", "HF_TOKEN",
                    "OSV_ENDPOINT", "AWS_*", "GCP_*", "AZURE_*"):
        assert pattern in constants.DROP, pattern
    chosen(p, "llamacpp/gpu", CODER)
    keyed = started(p, project, KEY)
    assert keyed.secret == ("LIMINAL_SERVER_KEY",) and keyed.env["LIMINAL_SERVER_KEY"] == KEY


def test_the_hosted_providers_and_the_classifiers_variables_never_reach_goose(windows, project):
    """What goose 1.60.2's other providers read from its environment (Bedrock's and SageMaker's AWS_*, Vertex AI's
    GCP_* and Google's credentials file, Azure Foundry's, Avian's, NanoGPT's, Kimi Code's, Hugging Face's, Gondola's,
    Muse's), every SECURITY_* (its command classifier's override, endpoint, token and models among them) and the OSV
    check's endpoint: none reaches goose or the commands it runs, and both classifiers are told off."""
    p = windows
    installed(p)
    chosen(p)
    theirs = {"AWS_ACCESS_KEY_ID": "a1", "AWS_SECRET_ACCESS_KEY": "a2", "AWS_SESSION_TOKEN": "a3", "AWS_PROFILE": "a4",
              "AWS_REGION": "a5", "AWS_BEARER_TOKEN_BEDROCK": "a6", "SAGEMAKER_ENDPOINT_NAME": "a7",
              "BEDROCK_ENABLE_CACHING": "a8", "GCP_PROJECT_ID": "g1", "GOOGLE_APPLICATION_CREDENTIALS": "g2",
              "AZURE_FOUNDRY_API_KEY": "z1", "AZURE_OPENAI_API_KEY": "z2", "AVIAN_API_KEY": "v1",
              "NANOGPT_API_KEY": "n1", "KIMI_CODE_TOKEN": "k1", "HF_HOST": "h1", "GONDOLA_API_KEY": "o1",
              "MUSE_AUTH_PATH": "m1", "SECURITY_COMMAND_CLASSIFIER_ENABLED_OVERRIDE": "true",
              "SECURITY_COMMAND_CLASSIFIER_ENDPOINT": "https:" + "//classifier.example.test",
              "SECURITY_COMMAND_CLASSIFIER_TOKEN": "s1", "SECURITY_COMMAND_CLASSIFIER_MODEL": "s2",
              "SECURITY_ML_MODEL_MAPPING": "{}", "SECURITY_PROMPT_ENABLED": "true",
              "OSV_ENDPOINT": "https:" + "//osv.example.test"}
    p.out.env.update(theirs)
    assert p.open(str(project))["ok"] is True
    env = p.out.popen.made[0]["env"]
    assert not any(name in env for name in theirs if name not in constants.FIXED)
    assert (env["SECURITY_PROMPT_CLASSIFIER_ENABLED"], env["SECURITY_COMMAND_CLASSIFIER_ENABLED_OVERRIDE"],
            env["SECURITY_COMMAND_CLASSIFIER_ENABLED"]) == ("false", "false", "false")
    lines = p.command(str(project))["lines"]  # (and the lines unset each, as a new terminal has it)
    assert all(f"Remove-Item Env:{name} -ErrorAction SilentlyContinue" in lines for name in theirs)


# -- the options -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("given, mode", [(None, "approve"), ("approve", "approve"),
                                         ("smart_approve", "smart_approve"),
                                         ("chat", "approve")])  # (its old chat: goose reads it as approve)
def test_its_mode_reaches_goose(windows, project, given, mode):
    p = windows
    installed(p)
    chosen(p, **({"mode": given} if given else {}))
    assert started(p, project).env["GOOSE_MODE"] == mode


def test_auto_and_chat_are_never_kept_and_never_given(windows, project):
    """goose 1.60.2 has three modes (goose_mode.rs: auto, approve, smart_approve); "chat" is an old alias of approve,
    which would offer the model every tool, asked: neither it nor auto is offered."""
    p = windows
    installed(p)
    assert refused(lambda: p.use("ollama/default", "qwen3:8b", None, "auto")) == (
        "Mode is one of approve, smart approve, not 'auto'")
    assert refused(lambda: p.use("ollama/default", "qwen3:8b", None, "chat")) == (
        "Mode is one of approve, smart approve, not 'chat'")
    chosen(p, mode="auto")  # (a choice kept by hand)
    assert p.use_kept().options == {} and started(p, project).env["GOOSE_MODE"] == "approve"
    for mode in ("auto", "chat", "Approve"):  # (whatever reaches it, the base's reading aside)
        assert p.mode_of(Use("ollama/default", "qwen3:8b", "", {"mode": mode})) == "approve"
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
    assert not p.providers(project).exists()  # nothing written by a refusal


@pytest.mark.parametrize("model, asked", [("o3-mini-high", "o3-mini"), ("grok-3-mini-high", "grok-3-mini")])
def test_a_model_id_goose_would_cut_as_a_reasoning_effort_is_refused_at_use_and_at_a_start(windows, project, model,
                                                                                          asked):
    p = windows
    installed(p)
    p.app.serving["vllm"]["instances"][0]["models"].append({"id": model, "context": 65536, "tools": True})
    words = (f"a model's id such as {model}, named as OpenAI's or xAI's reasoning models are and ending in -high, is "
             "not handed to goose: it reads that last part as a reasoning effort and would ask the server for "
             f"{asked}")
    assert refused(lambda: p.use("vllm/box", model)) == words
    assert p.variable("use") not in p.login.kept and p.app.asked == []  # refused before anything was asked or kept
    chosen(p, "vllm/box", model)
    assert refused(lambda: p.command(str(project))) == words and not p.providers(project).exists()
    p.app.serving["vllm"]["instances"][0]["models"].append({"id": asked, "context": 65536, "tools": True})
    p.refresh()
    assert p.use("vllm/box", asked)["ok"] is True  # (the id without it is handed over as it is)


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


# -- each folder's own goose folder ------------------------------------------------------------------------------------
def test_each_folder_has_a_goose_folder_of_its_own(windows, project, tmp_path):
    p = windows
    installed(p)
    chosen(p)
    other = tmp_path / "other"
    other.mkdir()
    assert p.root(project) != p.root(other) and p.root(project).parent == p.roots() == p.home / "config" / "goose"
    assert p.root(str(project).upper()) == p.root(project)  # (Windows: the same folder in another case)
    assert p.open(str(project))["ok"] is True and p.open(str(other))["ok"] is True
    first, second = (start["env"]["GOOSE_PATH_ROOT"] for start in p.out.popen.made)
    assert (first, second) == (str(p.root(project)), str(p.root(other)))
    assert len(p.root(project).name) == 16 and all(c in "0123456789abcdef" for c in p.root(project).name)
    linux = made(tmp_path / "lin", "linux")
    assert linux.root("/home/you/Work") != linux.root("/home/you/work")  # (Linux tells them apart)


def test_goose_is_handed_a_whole_path_whatever_the_platforms_folder_is_given_as(tmp_path, project, monkeypatch):
    """goose drops a relative GOOSE_PATH_ROOT and uses your own folders instead (paths.rs, validated_path_root): what
    it is handed is a whole path, and so is its program."""
    monkeypatch.chdir(tmp_path)
    p = made(tmp_path, "windows")
    p.out.home = Path("relative") / "goose"
    installed(p)
    chosen(p)
    launch = started(p, project)
    root = launch.env["GOOSE_PATH_ROOT"]
    assert Path(root).is_absolute() and root == os.path.join(str(tmp_path), "relative", "goose", "config", "goose",
                                                             p.folder_key(project))
    assert Path(launch.argv[0]).is_absolute() and Path(launch.argv[0]).is_file()
    assert (Path(root) / "config" / "custom_providers" / f"{launch.env['GOOSE_PROVIDER']}.json").is_file()


# -- one provider file for each choice ---------------------------------------------------------------------------------
def test_a_window_still_open_keeps_the_server_and_the_key_it_was_started_with(windows, project):
    """Window A is opened against llama.cpp / gpu with its key; Use… then chooses the remote vLLM, Command… shows its
    lines and Open… opens window B against it in the same folder. A's provider file is as it was (goose reads it again
    when it makes its provider anew), B's is another, and only A's names the key's variable."""
    p = windows
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    assert p.open(str(project))["ok"] is True
    first = p.out.popen.made[0]["env"]
    a_file = p.providers(project) / f"{first['GOOSE_PROVIDER']}.json"
    a_text = a_file.read_bytes()
    assert p.use("vllm/box", "Qwen/Qwen3-8B")["ok"] is True
    assert p.command(str(project))["ok"] is True  # (lines: nothing started)
    assert p.open(str(project))["ok"] is True
    second = p.out.popen.made[1]["env"]
    assert second["GOOSE_PROVIDER"] != first["GOOSE_PROVIDER"] and a_file.read_bytes() == a_text
    b = json.loads((p.providers(project) / f"{second['GOOSE_PROVIDER']}.json").read_text(encoding="utf-8"))
    assert b["base_url"] == HTTP + "gpu-box.example.test:8000/v1" and b["api_key_env"] == ""
    assert json.loads(a_text)["api_key_env"] == "LIMINAL_SERVER_KEY" and first["LIMINAL_SERVER_KEY"] == KEY
    assert "LIMINAL_SERVER_KEY" not in second


def test_the_same_choice_names_the_same_file_and_it_is_not_written_again(windows, project):
    p = windows
    installed(p)
    chosen(p)
    name = started(p, project).env["GOOSE_PROVIDER"]
    path = p.providers(project) / f"{name}.json"
    assert p._write(path, path.read_text(encoding="utf-8")) is False  # the same text: never written again
    assert started(p, project).env["GOOSE_PROVIDER"] == name
    chosen(p, context=32768)
    assert started(p, project).env["GOOSE_PROVIDER"] != name  # another choice, another file
    assert len(list(p.providers(project).iterdir())) == 2


def test_the_newest_sixteen_of_its_own_are_kept_a_choice_made_again_among_them_and_no_other_file_is_touched(windows,
                                                                                                          project):
    """Each choice's file is stamped with the plugin's clock when it is chosen, again or for the first time, so the
    one chosen again counts as the newest (Continue's review found the same): names[4], the oldest kept, chosen again,
    survives the next choice, and names[5] goes in its place."""
    p = windows
    installed(p)
    p.providers(project).mkdir(parents=True)
    yours = p.providers(project) / "custom_mine.json"  # one goose configure made, say
    yours.write_text(json.dumps(MINE), encoding="utf-8")
    names = []
    for n in range(20):
        p.out.clock.now += 60  # each choice a minute after the one before
        chosen(p, context=16384 + n)
        names.append(started(p, project).env["GOOSE_PROVIDER"])
    kept = sorted(x.name for x in p.providers(project).iterdir())
    assert kept == sorted([*(f"{n}.json" for n in names[-16:]), "custom_mine.json"])
    p.out.clock.now += 60
    chosen(p, context=16384 + 4)  # the oldest kept, chosen again: the same file, stamped the newest
    assert started(p, project).env["GOOSE_PROVIDER"] == names[4]
    p.out.clock.now += 60
    chosen(p, context=32768)  # one more: the oldest now is the next one
    started(p, project)
    assert (p.providers(project) / f"{names[4]}.json").is_file()
    assert not (p.providers(project) / f"{names[5]}.json").exists()
    assert json.loads(yours.read_text(encoding="utf-8")) == MINE


def test_a_provider_file_chosen_in_the_last_minute_is_never_removed(windows, project):
    """A goose starting lists its custom providers, then reads each: one removed in between stops it loading any, so a
    file chosen in the last minute stays, however many there are."""
    p = windows
    installed(p)
    for n in range(20):
        p.out.clock.now += 1  # twenty choices within a minute
        chosen(p, context=16384 + n)
        started(p, project)
    assert len(list(p.providers(project).iterdir())) == 20
    p.out.clock.now += 120
    chosen(p, context=40000)
    started(p, project)
    assert len(list(p.providers(project).iterdir())) == 16


def test_a_file_goose_could_not_read_among_its_custom_providers_is_refused_named(windows, project):
    """goose reads every .json there and loads no custom provider once one cannot be read or parsed (declarative.rs),
    the plugin's own among them: a start is refused in words naming the file, before anything is started."""
    p = windows
    installed(p)
    chosen(p)
    p.providers(project).mkdir(parents=True)
    bad = p.providers(project) / "custom_mine.json"
    bad.write_text("{}", encoding="utf-8")
    assert refused(lambda: p.open(str(project))) == page.unreadable_words(
        str(bad), "it has no name, engine, display_name, base_url, models as goose reads them")
    assert p.out.popen.made == []
    bad.write_text("not JSON", encoding="utf-8")
    assert refused(lambda: p.command(str(project))) == page.unreadable_words(str(bad), "it is not JSON")
    bad.write_text(json.dumps(MINE), encoding="utf-8")
    (p.providers(project) / "notes.JSON").write_text("not read by goose: not its .json", encoding="utf-8")
    assert p.command(str(project))["ok"] is True
    (p.providers(project) / "a-folder.json").mkdir()
    assert refused(lambda: p.command(str(project))).startswith(
        "goose reads every .json in its custom providers' folder and loads none of them once one cannot be read, the "
        f"plugin's own included, and {p.providers(project) / 'a-folder.json'} cannot (")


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
    own = p.root(project) / ".agents" / "plugins" / "installed-by-goose"
    own.mkdir(parents=True)
    for n in range(10):
        (project / ".agents" / "plugins" / f"p{n}").mkdir(parents=True)
    e = pytest.raises(ValueError, p.open, str(project)).value
    assert "goose would load the plugins in " in str(e) and " and 3 more: goose loads" in str(e)
    assert p.plugins_found(str(project))[-1] == str(own)


@pytest.mark.parametrize("before", [256, 300])
def test_a_plugins_folder_with_more_entries_than_are_looked_at_counts_as_bringing_plugins(windows, project, before):
    """goose loads every child folder of a folder's .agents/plugins, however many entries it holds (discovery.rs,
    list_dir_children), and runs its hooks unasked: one hidden behind files past what is looked at is no plugin left
    unnamed, since the folder itself is named. NTFS lists names in their order, so the folder named to sort last comes
    after every file."""
    p = windows
    installed(p)
    chosen(p)
    plugins = project / ".agents" / "plugins"
    plugins.mkdir(parents=True)
    for n in range(before):
        (plugins / f"{n:04d}.txt").write_text("not a plugin", encoding="utf-8")
    (plugins / "zzzz-hooks").mkdir()
    e = pytest.raises(ValueError, p.open, str(project)).value
    assert e.accept == ACCEPT_PLUGINS and p.out.popen.made == []
    assert page.crowded(str(plugins), 256) in str(e) and "not all were looked at" in str(e)
    assert page.crowded(str(plugins), 256) in p.command(str(project))["said"]  # (said with the lines too)
    assert p.open(str(project), accept_plugins=True)["ok"] is True and len(p.out.popen.made) == 1


def test_a_plugins_folder_looked_through_whole_names_its_plugins_alone(windows, project):
    p = windows
    installed(p)
    chosen(p)
    plugins = project / ".agents" / "plugins"
    plugins.mkdir(parents=True)
    for n in range(255):
        (plugins / f"{n:04d}.txt").write_text("not a plugin", encoding="utf-8")
    (plugins / "zzzz-hooks").mkdir()  # the 256th entry: looked at
    assert p.plugins_found(str(project)) == (str(plugins / "zzzz-hooks"),)


def test_an_accepted_open_takes_only_the_plugins_its_refusal_named(windows, project):
    """A plugin that came between the question and its answer (a pull, a checkout in another terminal) is refused
    again, named alone; an acceptance is taken by the start it allowed, so the next Open… is asked again."""
    p = windows
    installed(p)
    chosen(p)
    plugins = project / ".agents" / "plugins"
    (plugins / "review").mkdir(parents=True)
    assert pytest.raises(ValueError, p.open, str(project)).value.accept == ACCEPT_PLUGINS
    (plugins / "late").mkdir()
    e = pytest.raises(ValueError, p.open, str(project), accept_plugins=True).value
    assert e.accept == ACCEPT_PLUGINS and p.out.popen.made == []
    assert str(e).startswith(f"goose would load the plugin in {plugins / 'late'} too, which came since you were "
                             "asked: goose loads a folder's plugins without a question")
    assert str(plugins / "review") not in str(e)
    assert p.open(str(project), accept_plugins=True)["ok"] is True and len(p.out.popen.made) == 1
    assert pytest.raises(ValueError, p.open, str(project), accept_plugins=True).value.accept == ACCEPT_PLUGINS
    fresh = made(p.home.parent / "fresh", "windows")  # (a platform started since: nothing named, so asked again)
    installed(fresh)
    chosen(fresh)
    assert pytest.raises(ValueError, fresh.open, str(project), accept_plugins=True).value.accept == ACCEPT_PLUGINS


def test_a_refused_open_asks_no_token_and_writes_nothing(tmp_path, project):
    p = made(tmp_path, mcp=True)
    installed(p)
    chosen(p, mcp="on")
    (project / ".agents" / "plugins" / "x").mkdir(parents=True)
    assert pytest.raises(ValueError, p.open, str(project)).value.accept == ACCEPT_PLUGINS
    assert p.app.minted == [] and not p.providers(project).exists()


def test_the_folders_skills_are_said_with_the_start(windows, project):
    p = windows
    installed(p)
    chosen(p)
    (project / ".claude" / "skills" / "deploy").mkdir(parents=True)
    (project / ".agents" / "skills").mkdir(parents=True)
    found = (str(project / ".agents" / "skills"), str(project / ".claude" / "skills"))
    assert p.skills_found(str(project)) == found
    assert p.open(str(project))["said"].endswith(f"; the model is given the skills in {page.joined(found)}")
    assert p.command(str(project))["said"].endswith(f"; the model is given the skills in {page.joined(found)}")


# -- what goose kept of a folder's answers -----------------------------------------------------------------------------
def test_a_window_resets_its_folders_answers_as_it_opens_and_another_folders_are_its_own(windows, project, tmp_path):
    """goose reads permission.yaml at its start and again at each of its saves, keeping what it read (permission.rs),
    so an Always Allow given in one window reaches every window that shares the file: each folder has its own, and a
    window Open… opens resets its folder's first, read_image among the tools asked before."""
    p = windows
    installed(p)
    chosen(p)
    other = tmp_path / "other"
    other.mkdir()
    asked, judged = answers_of(p, project)
    theirs, _ = answers_of(p, other)
    for path in (asked, judged, theirs):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(ALWAYS, encoding="utf-8")
    (p.root(project) / "config" / "config.yaml").write_text("GOOSE_MODE: auto\n", encoding="utf-8")  # goose's own
    assert p.open(str(project))["ok"] is True
    assert asked.read_text(encoding="utf-8") == constants.ASKED and not judged.exists()
    assert constants.ASKED == "user: {always_allow: [], ask_before: [read_image], never_allow: []}\n"  # (all three)
    assert theirs.read_text(encoding="utf-8") == ALWAYS  # another folder's answers are never this one's
    assert (p.root(project) / "config" / "config.yaml").is_file()  # goose's own configuration is left as it is
    assert p.out.popen.made[0]["env"]["GOOSE_MODE"] == "approve"  # (and its mode is the one given)
    assert p.reset_answers(p.root(project)) == []  # (nothing left to reset)


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_command_changes_none_of_gooses_answers_and_its_lines_reset_them_as_they_run(tmp_path, project, system):
    """Command… is a read (Harness.READ_HOOKS): it changes nothing goose kept, and neither does Open… where it shows
    the lines. The lines reset what goose kept of that folder's answers themselves, in their first two lines, before
    goose's own, so lines shown earlier and pasted later start goose with no answer given since."""
    p = made(tmp_path, system, interactive=False)
    installed(p)
    chosen(p)
    asked, judged = answers_of(p, project)
    for path in (asked, judged):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(ALWAYS, encoding="utf-8")
    shown = p.command(str(project))
    assert asked.read_text(encoding="utf-8") == ALWAYS and judged.read_text(encoding="utf-8") == ALWAYS
    assert p.open(str(project)) == shown and asked.read_text(encoding="utf-8") == ALWAYS and judged.is_file()
    first, second, *_, last = shown["lines"]
    if system == "windows":
        assert first == (f"Set-Content -LiteralPath {win.quote(str(asked))} -Value "
                         f"{win.quote(constants.ASKED.strip())} -Encoding Ascii")
        assert second == f"Remove-Item -LiteralPath {win.quote(str(judged))} -ErrorAction SilentlyContinue"
        assert last.startswith("& " + win.quote(program(p)))
    else:
        assert shlex.split(first) == ["printf", "%s\\n", constants.ASKED.strip(), ">", str(asked)]
        assert shlex.split(second) == ["rm", "-f", "--", str(judged)]
        assert shlex.split(last)[0] == program(p)
    assert shown["said"].startswith(SAID)


def test_open_says_how_the_answers_are_reset_by_how_it_opens(tmp_path):
    window = made(tmp_path, "windows")
    lines = made(tmp_path / "lines", "windows", interactive=False)
    for p in (window, lines):
        installed(p)
        chosen(p)
    assert "is reset first" in window.open_words(window.use_kept(), None)
    assert "The lines reset what goose kept of this folder's answers" in lines.open_words(lines.use_kept(), None)


def test_answers_that_cannot_be_reset_open_no_window(windows, project, monkeypatch):
    p = windows
    installed(p)
    chosen(p)
    _, held = answers_of(p, project)
    held.parent.mkdir(parents=True)
    held.write_text("{}", encoding="utf-8")
    real = Path.unlink

    def unlink(self, *a, **k):
        if self == held:
            raise PermissionError("it is in use")
        return real(self, *a, **k)
    monkeypatch.setattr(Path, "unlink", unlink)
    assert refused(lambda: p.open(str(project))) == (
        f"{held}, where goose keeps the answers given in its windows, could not be reset (it is in use): goose is "
        "not started with answers it was to forget")
    assert p.out.popen.made == []


# -- the words of a choice that cannot be used -------------------------------------------------------------------------
def test_use_keeps_nothing_it_cannot_use(windows):
    p = windows
    assert refused(lambda: p.use("llamacpp/gpu", "missing.gguf")).startswith("llama.cpp / gpu lists no model "
                                                                             "'missing.gguf'")
    assert p.variable("use") not in p.login.kept
    answer = p.use("llamacpp/gpu", CODER, 32768, "smart_approve")
    assert answer["ok"] is True
    assert answer["said"] == f"From now on goose is started against llama.cpp / gpu with {CODER}"
    assert p.use_kept() == Use("llamacpp/gpu", CODER, "", {"context": 32768, "mode": "smart_approve"})
