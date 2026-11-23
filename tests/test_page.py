"""Its Main (A-harness 4.0, 4.1; A-revisions 2 S1 and 5): a status that runs nothing and asks nothing over the network,
Before you use it for each model server (its key, plain http, the model's tools and context, the Responses API,
Liminal's MCP and a folder's plugins where they apply, a goose of yours, goose's system configuration file), Open…'s
confirmation ending in what goose must say before each start and asking a second time for a folder's plugins, its
facts, and its API facts asking nothing."""
from __future__ import annotations

from pathlib import Path

import pytest

from conftest import CODER, chosen, form, installed, made, never, rows
from plugin_platform_goose import ACCEPT_PLUGINS, page


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_main_runs_nothing_and_asks_nothing_over_the_network(tmp_path, system):
    p = made(tmp_path, system)
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    p.out.popen = never("a window")  # the opener, the streamer, the runner, a port and an instance refuse already
    status = p.status()
    assert status["valid"] is True and status["summary"] == "goose 1.60.2" and "problem" not in status
    assert [t["title"] for t in status["tables"]] == ["Before you use it", "Model servers"]
    assert status["uses"] == f"llama.cpp / gpu: {CODER}"
    assert [a for _, a, _ in p.app.asked] == ["serving", "serving", "serving"]  # its model servers, through the app
    assert p.status() == status and len(p.app.asked) == 3  # drawn again: what they serve is kept
    assert not p.roots().exists()  # a status writes nothing


def test_before_you_use_it_for_ollama_found_here(windows):
    p = windows
    installed(p)
    chosen(p)
    said = rows(p.status())
    assert list(said) == ["It acts as you", "Always Allow", "Its extensions", "Local only", "The folder's files",
                          "The folder's plugins", "The model", "What it shares with a goose of yours",
                          "Its configuration"]
    assert said["It acts as you"] == f"{page.SANDBOX} {page.MODES['approve']}"
    assert "does not sandbox its agent" in said["It acts as you"] and "its mode auto" in said["It acts as you"]
    answers = said["Always Allow"]
    assert "by its name (goose keeps it in permission.yaml)" in answers
    assert "an answer given in one folder's window never holds in another folder's" in answers
    assert ("any other window open in that folder that saves an answer of its own while it is open, since goose reads "
            "the file again") in answers  # (what goose does: permission.rs, mutate_permission_map)
    assert "A window Open… opens resets what goose kept of that folder's answers first" in answers
    assert "The lines to paste reset them as they run, in their first two lines" in answers
    assert said["Its extensions"].startswith("It is started with --no-profile and developer alone")
    assert "(Summon, the Extension Manager, which adds more, Analyze, Apps, Top Of Mind" in said["Its extensions"]
    assert "the hidden Scheduler, which runs recipes on a schedule, without you" in said["Its extensions"]
    assert "Skills are no extension: goose lists them to every session" in said["Its extensions"]
    local = said["Local only"]
    assert local.startswith("The one model server it is given is Ollama / default: one provider of the plugin's own "
                            "and the model.")
    for words in ("Its keyring is off", "GOOSE_TELEMETRY_OFF", "OTEL_SDK_DISABLED", "Langfuse's keys",
                  "goose update is never run from here", "It opens no port for a session",
                  "both of its classifiers, the prompt-injection one and the command one, are off",
                  "every GOOSE_* and SECURITY_* variable of yours are kept from it",
                  "goose's Windows build fetches models.dev's model catalogue (https://models.dev/api.json) by itself "
                  "at every start, from your address: no setting turns it off",
                  "read_image fetches any http(s) address the model names, from goose itself",
                  "a proxy set for this system (HTTP_PROXY, HTTPS_PROXY or ALL_PROXY, and on Windows its own proxy "
                  "settings)",
                  "asks api.osv.dev", "cloned again, once a day at the most", "points the model at goose-docs.ai"):
        assert words in local, words
    files = said["The folder's files"]
    assert files == page.FILES and "AGENTS.md and .goosehints" in files
    assert "goose lists those in its .agents/skills, .goose/skills and .claude/skills" in files
    assert said["The folder's plugins"] == page.PLUGINS  # (no folder kept yet)
    assert said["The model"] == (f"{page.MODEL} It is told 40,960 tokens of context (as Ollama / default says it), and "
                                 "compacts the conversation at 32,768 tokens (80% of it, or 225,000 at the most). "
                                 "Ollama is asked to load qwen3:8b with that context (num_ctx), which takes the "
                                 "server's memory.")
    shared = said["What it shares with a goose of yours"]
    assert f"its own folders, one for each folder it is opened in ({p.roots()}: GOOSE_PATH_ROOT)" in shared
    assert "%APPDATA%\\Block\\goose" in shared and "it keeps nothing in %APPDATA%" in shared
    assert "written in that folder's config/secrets.yaml, as text" in shared
    assert ("It does read your own skills (%USERPROFILE%\\.agents\\skills, %USERPROFILE%\\.claude\\skills and "
            "%USERPROFILE%\\.config\\agents\\skills) from your home, whatever folder it is given: nothing turns this "
            "off") in shared
    configured = said["Its configuration"]
    assert configured.startswith(f"Generated in each of its folders' config/custom_providers (under {p.roots()}): a "
                                 "provider file for each choice under Use…")
    assert "%PROGRAMDATA%\\goose\\config.yaml" in configured and "a /mode typed in its window" in configured
    assert "one it cannot read stops it loading any, so a start is refused while one is there" in configured


def test_before_you_use_it_for_a_keyed_llama_cpp_and_a_remote_vllm(linux):
    p = linux
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    said = rows(p.status())
    assert said["Its key"] == page.KEYED.format(server="llama.cpp / gpu")
    assert "LIMINAL_SERVER_KEY" in said["Its key"] and "Plain http" not in said
    assert said["The model's tools"] == (f"llama.cpp / gpu does not say whether {CODER} calls tools: goose can only "
                                         "chat with it if it does not.")
    assert said["The model"].endswith("It is told 65,536 tokens of context (as llama.cpp / gpu says it), and compacts "
                                      "the conversation at 52,428 tokens (80% of it, or 225,000 at the most).")
    shared = said["What it shares with a goose of yours"]  # (no num_ctx above: not Ollama)
    assert "~/.config/goose, ~/.local/share/goose, ~/.local/state/goose" in shared
    assert "(~/.agents/skills, ~/.claude/skills and ~/.config/agents/skills) from your home" in shared
    local = said["Local only"]  # (Linux's static musl build: no online model catalogue)
    assert ("Its static musl build is installed on Linux, which is built without goose's online model catalogue: it "
            "asks models.dev nothing.") in local and "fetches models.dev's" not in local
    chosen(p, "vllm/box", "Qwen/Qwen3-8B")
    said = rows(p.status())
    assert said["Plain http"] == ("vLLM / box is asked over plain http on another machine: prompts and code can be "
                                  "read on the way.")
    assert "--enable-auto-tool-choice and a --tool-call-parser" in said["The model's tools"]
    assert "Its key" not in said and "/etc/goose/config.yaml" in said["Its configuration"]
    assert "The Responses API" not in said


def test_a_model_goose_sends_to_the_responses_api_is_said(windows):
    p = windows
    installed(p)
    p.app.serving["vllm"]["instances"][0]["models"].append({"id": "gpt-5-mini", "context": 65536, "tools": True})
    chosen(p, "vllm/box", "gpt-5-mini")
    said = rows(p.status())
    assert said["The Responses API"] == ("goose sends a model named as OpenAI's o-series or gpt-5 and gpt-6 are to an "
                                         "OpenAI-compatible server's Responses API (/v1/responses), not its chat "
                                         "completions: vLLM / box must serve it for gpt-5-mini.")
    p.app.serving["ollama"]["instances"][0]["models"].append({"id": "gpt-5", "context": 65536, "tools": True})
    p.refresh()
    chosen(p, "ollama/default", "gpt-5")
    assert "The Responses API" not in rows(p.status())  # (goose's ollama engine asks its chat completions alone)


def test_the_models_context_is_said_with_the_servers_own_word(windows):
    p = windows
    installed(p)
    chosen(p, context=65536)
    said = rows(p.status())["The model"]
    assert ("It is told 65,536 tokens of context (given under Use…), and compacts the conversation at 52,428 tokens "
            "(80% of it, or 225,000 at the most). You gave 65,536 under Use…, and Ollama / default says qwen3:8b has "
            "40,960 there: goose would fill more than the server holds.") in said  # A-revisions M6, both numbers
    chosen(p, context=1_000_000)  # past 281,250 tokens, goose's own 225,000 comes first
    assert "compacts the conversation at 225,000 tokens (80% of it, or 225,000 at the most)" in rows(
        p.status())["The model"]
    assert page.compacts_at(281_250) == 225_000 and page.compacts_at(281_240) == 224_992
    chosen(p, "llamacpp/cpu", "small.gguf")
    assert "A context of 4,096 tokens is under the 8,192 goose is started with here" in rows(p.status())["The model"]
    chosen(p, "llamacpp/cpu", "other.gguf")
    assert "does not say other.gguf's context: give it under Use… (Context) first." in rows(p.status())["The model"]


def test_the_models_tools_by_what_is_listed(windows):
    p = windows
    installed(p)
    chosen(p)
    assert "The model's tools" not in rows(p.status())  # listed as calling tools: nothing to say
    p.app.serving["ollama"]["instances"][0]["models"][0]["tools"] = False
    p.refresh()
    assert rows(p.status())["The model's tools"] == ("Ollama / default lists qwen3:8b as calling no tools: goose can "
                                                     "only chat with it.")


def test_before_a_choice_it_says_what_holds_for_any(windows):
    said = rows(windows.status())
    assert said["Local only"].startswith("The one model server it is given is the model server you choose (Use…):")
    assert said["The model"] == page.MODEL and "The model's tools" not in said and "Its key" not in said


def test_a_folder_kept_that_brings_plugins_is_said(windows, project):
    p = windows
    installed(p)
    (project / ".agents" / "plugins" / "review").mkdir(parents=True)
    chosen(p, folder=project)
    said = rows(p.status())["The folder's plugins"]
    assert said == f"{page.PLUGINS} For {project}: {project / '.agents' / 'plugins' / 'review'}."


def test_the_skills_of_a_folder_kept_and_your_own_are_said(windows, project, tmp_path):
    """goose lists to the model, and lets it load, the folder's .agents/skills, .goose/skills and .claude/skills, and
    your home's .agents/skills, .claude/skills and .config/agents/skills, which GOOSE_PATH_ROOT does not move and
    nothing turns off (skills/mod.rs): each that is there is named."""
    p = windows
    installed(p)
    (project / ".claude" / "skills").mkdir(parents=True)
    (project / ".goose" / "skills").mkdir(parents=True)
    home = tmp_path / "home"
    (home / ".claude" / "skills").mkdir(parents=True)
    chosen(p, folder=project)
    said = rows(p.status())
    assert said["The folder's files"] == (f"{page.FILES} For {project}: {project / '.goose' / 'skills'} and "
                                          f"{project / '.claude' / 'skills'}.")
    assert said["What it shares with a goose of yours"].endswith(f" Found here: {home / '.claude' / 'skills'}.")
    assert p.home_skills() == (str(home / ".claude" / "skills"),)


@pytest.mark.parametrize("mode", ["approve", "smart_approve"])
def test_opens_confirmation_ends_in_what_goose_must_say_and_its_mode(windows, mode):
    p = windows
    installed(p)
    chosen(p, mode=mode)
    status = p.status()
    open_form = form(status, "ai-open")
    words = open_form["confirm"]["words"]
    assert words.startswith("A terminal window opens there with goose started against Ollama / default. Closing it "
                            "ends it. goose acts with your rights and is not sandboxed: from here ")
    assert words.endswith(page.open_words(mode, window=True, system="windows").strip())
    assert ("What goose kept of this folder's answers (an Always Allow among them) is reset first. It opens no port. "
            "It fetches models.dev's model catalogue at each start.") in words
    assert words.endswith("The folder's AGENTS.md, .goosehints and skills are given to the model, and so are your own "
                          "skills.")
    assert status["mode"] == page.mode_fact(mode) and rows(status)["It acts as you"].endswith(page.MODES[mode])
    accept = open_form["fields"][-1]
    assert accept == {"name": ACCEPT_PLUGINS, "type": "accept", "title": page.ACCEPT_TITLE, "yes": page.ACCEPT_YES,
                      "words": page.ACCEPT_WORDS}  # Open…'s second confirmation


def test_without_a_desktop_open_says_it_shows_the_command(tmp_path):
    p = made(tmp_path, "windows", interactive=False)
    installed(p)
    chosen(p)
    words = form(p.status(), "ai-open")["confirm"]["words"]
    assert words.startswith(
        "No window can be opened from here: the command is shown, to run in a terminal of yours. goose acts")
    assert ("The lines reset what goose kept of this folder's answers (an Always Allow among them) as they run. It "
            "opens no port.") in words
    linux = made(tmp_path / "lin", "linux")
    installed(linux)
    chosen(linux)
    assert "models.dev" not in form(linux.status(), "ai-open")["confirm"]["words"]  # (its musl build fetches none)


def test_smart_approve_says_what_it_runs_unasked_and_that_read_image_is_asked(windows):
    said = page.MODES["smart_approve"]
    assert "by asking the model whether a call only reads, a shell command among them" in said
    assert "read_image is always asked, since each start lists it among the tools goose asks before" in said
    assert "chat" not in page.MODE_WORDS and "chat" not in page.MODES


def test_its_facts_and_its_problem(windows, tmp_path):
    p = windows
    installed(p)
    chosen(p)
    status = p.status()
    assert status["pinned"] == "1.60.2 (goose-x86_64-pc-windows-msvc.zip)" and status["mode"] == page.mode_fact(
        "approve")
    assert "yours" not in status and "problem" not in status
    system = tmp_path / "system-goose" / "config.yaml"  # goose's system configuration, beneath every other
    system.parent.mkdir()
    system.write_text("GOOSE_LEAD_MODEL: elsewhere\n", encoding="utf-8")
    status = p.status()
    assert status["problem"] == (f"goose's system configuration file {system} is there: every start reads it, beneath "
                                 "what is given here, and what it sets that a start is not told applies (Before you "
                                 "use it)")
    assert rows(status)["Its configuration"].endswith(f"{system} is there now: what it holds is read at every start, "
                                                      "beneath what is given here.")
    assert status["valid"] is True  # valid all the same (A.2)
    system.unlink()
    system.mkdir()  # a folder of that name is no file
    assert "problem" not in p.status()


def test_where_goose_looks_for_its_system_file(tmp_path):
    """config/base.rs at the tag: %PROGRAMDATA%\\goose\\config.yaml on Windows (C:\\ProgramData without it, its name
    told apart without regard to case), /etc/goose/config.yaml elsewhere."""
    p = made(tmp_path, "windows")
    p._system_config = None
    p.out.env["ProgramData"] = "D:\\Data"
    assert p.system_file() == Path("D:\\Data") / "goose" / "config.yaml"
    del p.out.env["ProgramData"]
    assert p.system_file() == Path("C:\\ProgramData") / "goose" / "config.yaml"
    lin = made(tmp_path / "lin", "linux")
    lin._system_config = None
    assert lin.system_file() == Path("/etc/goose/config.yaml")


def test_its_api_facts_ask_nothing(windows):
    p = windows
    assert p.api_facts() == {"goose": {"Installed": "not installed", "Started against": "nothing yet",
                                       "Its folders": str(p.roots())},
                             "Downloads": {"This system's build": "goose-x86_64-pc-windows-msvc.zip"}}
    folder = installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    facts = p.api_facts()
    assert facts["goose"]["Installed"] == f"1.60.2 in {folder / 'goose.exe'}"
    assert facts["goose"]["Started against"] == f"llamacpp/gpu: {CODER}"
    assert p.app.asked == []  # nothing asked of the model servers for it
