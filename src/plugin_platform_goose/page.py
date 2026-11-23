"""What the goose plugin says on its page: constants and pure functions, nothing read, run or asked here.

`rows(...)` is the table "Before you use it" (what goose does that a user should know before a start, each in a row
of its own), `open_words(...)` the sentences Open…'s confirmation ends with, and the rest the words of a fact, a
refusal or the install. Each sentence follows what was read in goose 1.60.2's sources and on its maker's pages
(constants.py names them)."""
from __future__ import annotations

from typing import Iterable

from liminal_libs.machines.harness import MCP_SLACK_S

from .constants import (BUILTIN, CATALOG, COMPACT_MOST, COMPACT_SHARE, EXTENSION, EXTENSION_TIMEOUT_S, FEWEST, PIN,
                        SECRET, SYSTEMS, VC_REDIST)

HOLD_MOST_S = EXTENSION_TIMEOUT_S - MCP_SLACK_S  # the longest hold of the MCP plugin's a call of goose's outlasts

ABOUT = "goose, the Agentic AI Foundation's open-source agent in the terminal, started against a local model server"
TABLE = "Before you use it"
COLUMNS = [{"title": "What"}, {"title": "Said"}]
CHECKED = ("It is checked against the sha256 pinned in this plugin, as GitHub's record of the release gives it (the "
           "release publishes no sums file of its own).")
NO_SERVER = "the model server you choose (Use…)"
ACCEPT_TITLE = "Open goose with those plugins loaded?"
ACCEPT_YES = "Open it anyway"
ACCEPT_WORDS = "goose is started with those plugins loaded: their hooks run without asking you."
MODE_WORDS = {
    "approve": "approve: it asks before every tool call",
    "smart_approve": "smart approve: what goose judges low-risk runs without asking, the rest is asked",
}
SANDBOX = ("goose's maker does not sandbox its agent: what you allow runs with your rights. Its developer extension "
           "runs shell commands (cmd on Windows, bash or sh elsewhere), writes files and reads images; out of the box "
           "goose runs every tool call without asking (its mode auto), which is not offered here.")
MODES = {
    "approve": ("Started from here it asks before every tool call (Mode: approve, under Use…): each shell command, "
                "each edit and each read."),
    "smart_approve": ("Started from here in its smart approve mode (under Use…): what goose itself judges low-risk "
                      "runs without asking (by the tool's own word, or by asking the model whether a call only "
                      "reads, a shell command among them), and the rest is asked; read_image is always asked, since "
                      "each start lists it among the tools goose asks before."),
}
ANSWERS = ("An answer of Always Allow lets that tool run without asking from then on, by its name (goose keeps it in "
           "permission.yaml). Each folder opened from here has a goose folder of its own, so an answer given in one "
           "folder's window never holds in another folder's. Within a folder it holds in the window it was given in, "
           "and in any other window open in that folder that saves an answer of its own while it is open, since "
           "goose reads the file again, adds its answer and keeps what it read, at each save. A window Open… opens "
           "resets what goose kept of that folder's answers first: permission.yaml written anew, read_image among "
           "the tools asked before, and the judgements it kept of earlier calls removed (tool_permissions.json). The "
           "lines to paste reset them as they run, in their first two lines; a goose started again in that terminal "
           "without them keeps what was kept since. A /mode typed in its window changes that window's mode.")
EXTENSIONS = (f"It is started with --no-profile and {BUILTIN} alone of goose's own extensions (its shell, file and "
              "image tools): no extension of a configuration file, no plugin's MCP server, and none of the others "
              "goose turns on by itself (Summon, the Extension Manager, which adds more, Analyze, Apps, Top Of Mind, "
              "and the hidden Scheduler, which runs recipes on a schedule, without you). /extension and /builtin, "
              "typed in its window, add more: yours to type. Skills are no extension: goose lists them to every "
              "session and lets the model load any of them (The folder's files; What it shares with a goose of "
              "yours).")
LOCAL = ("The one model server it is given is {server}: one provider of the plugin's own and the model. Its keyring "
         "is off (no key a goose of yours keeps is read, none is written there), and the keys and settings of the "
         "hosted providers goose reads from its environment (AWS_*, GCP_*, AZURE_*, OPENAI_*, ANTHROPIC_* and the "
         "others the plugin names) and every GOOSE_* and SECURITY_* variable of yours are kept from it. Its telemetry "
         "is opt-in, and forced off here (GOOSE_TELEMETRY_OFF), so it asks no consent question and sends nothing for "
         "one; OpenTelemetry's export is off (OTEL_SDK_DISABLED, which the commands it runs inherit), Langfuse's keys "
         "are kept from it, and both of its classifiers, the prompt-injection one and the command one, are off "
         "whatever a configuration file says, so no command it is to run is sent to one. {catalog} What it can still "
         "reach besides: its developer extension's read_image fetches any http(s) address the model names, from "
         "goose itself (asked before each call unless you answer Always Allow for it, smart approve included); a "
         "proxy set for this system (HTTP_PROXY, HTTPS_PROXY or ALL_PROXY, and on Windows its own proxy settings) "
         "carries what it asks {server}, your prompts and code among them; the check of an npx or uvx extension typed "
         "with /extension asks api.osv.dev; a plugin goose installed from git with auto_update is cloned again, once "
         "a day at the most, as skills are looked up; and its built-in goose-doc-guide skill points the model at "
         "goose-docs.ai. goose update is never run from here. It opens no port for a session: goose serve, goose roam "
         "and goose gateway are never started, and a local port opens only for an extension that asks you to sign "
         "in.")
CATALOGS = {
    "windows": (f"goose's Windows build fetches models.dev's model catalogue ({CATALOG}) by itself at every start, "
                "from your address: no setting turns it off, and goose publishes no Windows build without it."),
    "linux": ("Its static musl build is installed on Linux, which is built without goose's online model catalogue: "
              "it asks models.dev nothing."),
}
FILES = ("goose gives the model the folder's AGENTS.md and .goosehints, from the folder up to its repository's top, "
         "and those of folders it works in; an @ in one brings that file in too. The folder's skills reach it as its "
         "hints do: goose lists those in its .agents/skills, .goose/skills and .claude/skills, and its plugins' "
         "skills, to the model, which may load any of them. They are words for the model, asked like any other "
         "before it acts on them.")
PLUGINS = ("A folder's .agents/plugins holds goose plugins, which goose loads without a question, and whose hooks "
           "run commands of their own when a session starts and around its tool calls, without asking: Open… looks "
           "for them first, names each it finds and asks you a second time, and asks again if more come before it "
           "starts.")
MODEL = ("It needs a model that calls tools (without them goose can only chat) and a context it is told correctly; "
         "under 32,000 tokens leaves little room for its instructions and its tools.")
SHARED = ("This copy has its own program and its own folders, one for each folder it is opened in ({roots}: "
          "GOOSE_PATH_ROOT), each holding its configuration, its sessions with your prompts and code (data), its logs "
          "(state) and its plugins: it keeps nothing in {theirs}, and reads no key from the goose entries of your "
          "system's keyring; with its keyring off, a secret it keeps (an extension's sign-in, say) is written in that "
          "folder's config/secrets.yaml, as text. It does read your own skills ({skills}) from your home, whatever "
          "folder it is given: nothing turns this off, and their names and descriptions are listed to the model, "
          "which may load any of them.")
THEIRS = {"windows": "%APPDATA%\\Block\\goose", "linux": "~/.config/goose, ~/.local/share/goose, ~/.local/state/goose"}
HOME_SKILLS = {"windows": "%USERPROFILE%\\.agents\\skills, %USERPROFILE%\\.claude\\skills and "
                          "%USERPROFILE%\\.config\\agents\\skills",
               "linux": "~/.agents/skills, ~/.claude/skills and ~/.config/agents/skills"}
CONFIGURED = ("Generated in each of its folders' config/custom_providers (under {roots}): a provider file for each "
              "choice under Use…, named by its text, the newest 16 kept and none chosen in the last minute removed, so "
              "a window still open never finds its own changed, and lines shown earlier keep theirs; every .json "
              "there is read by goose, and one it cannot read stops it loading any, so a start is refused while one "
              "is there. What a start is told besides is handed to it alone, in its environment and on its command "
              "line; a config.yaml beside them is goose's own (a /mode typed in its window is kept there), read "
              "beneath what a start is told. goose's system configuration file ({system}), where there is one, is "
              "read beneath everything, at every start: what it sets that a start is not told applies (its "
              "extensions excepted: none of a file's is loaded).")
PLAIN = "{server} is asked over plain http on another machine: prompts and code can be read on the way."
KEYED = ("{server}'s key reaches goose in its environment alone (" + SECRET + ", which its provider file names), "
         "never in a file or on its command line; a shell command its agent runs could read it there.")
MCP = (f"With Liminal's MCP on (under Use…), each window reaches it by the MCP plugin's bridge, started by goose as "
       f"one extension of its own ({EXTENSION}: its tools named {EXTENSION}__<tool>), with a token for that window "
       "alone in its environment, ended once the window is gone; the commands goose runs inherit that environment. "
       "What it may list and call is granted on the MCP plugin's page. goose gives a call of it "
       f"{EXTENSION_TIMEOUT_S} s at the most, which nothing changes, so a start is refused while the MCP plugin would "
       f"hold goose's calls longer than {HOLD_MOST_S} s for your answer.")
RESPONSES = ("goose sends a model named as OpenAI's o-series or gpt-5 and gpt-6 are to an OpenAI-compatible server's "
             "Responses API (/v1/responses), not its chat completions: {server} must serve it for {model}.")
SYSTEM_WORDS = {"windows": SYSTEMS["windows"], "linux": SYSTEMS["linux"]}
RESET = ("its first two lines reset what goose kept of this folder's answers (an Always Allow among them) as they "
         "run, before goose's own")


def effort_words(model: str, asked: str) -> str:
    """Why a model's id goose would cut is not handed to it."""
    return (f"a model's id such as {model}, named as OpenAI's or xAI's reasoning models are and ending in "
            f"-{model.rpartition('-')[2]}, is not handed to goose: it reads that last part as a reasoning effort and "
            f"would ask the server for {asked}")


def row(what: str, said: str) -> list[str]:
    return [what, said]


def joined(names: Iterable[str]) -> str:
    """Names in words: "a", "a and b", "a, b and c"."""
    shown = [str(n) for n in names if str(n)]
    return shown[0] if len(shown) < 2 else ", ".join(shown[:-1]) + " and " + shown[-1]


def compacts_at(context: int) -> int:
    """The tokens at which goose compacts the conversation: 80% of the context it is told, or 225,000, whichever comes
    first (GOOSE_AUTO_COMPACT_THRESHOLD and GOOSE_AUTO_COMPACT_TOKEN_LIMIT, as goose sets them)."""
    return min(int(context * COMPACT_SHARE), COMPACT_MOST)


def context_words(server: str, model: str, *, typed: int | None, known: int | None, used: int | None,
                  ollama: bool) -> str:
    """What goose is told of the model's context, in words, after MODEL: the context it is given and where it comes
    from, when it compacts, or why it cannot be started; the server's own word beside a larger one typed under Use…
    (A-revisions M6); for Ollama, the context it is asked to load the model with."""
    if used is None:
        return f"{server} does not say {model}'s context: give it under Use… (Context) first."
    if used < FEWEST:
        return (f"A context of {used:,} tokens is under the {FEWEST:,} goose is started with here: give the real one "
                f"under Use…, or start {server} with more.")
    whence = "given under Use…" if typed else f"as {server} says it"
    said = (f"It is told {used:,} tokens of context ({whence}), and compacts the conversation at {compacts_at(used):,} "
            f"tokens (80% of it, or {COMPACT_MOST:,} at the most).")
    if typed and known and typed > known:
        said += (f" You gave {typed:,} under Use…, and {server} says {model} has {known:,} there: goose would fill "
                 "more than the server holds.")
    if ollama:
        said += f" Ollama is asked to load {model} with that context (num_ctx), which takes the server's memory."
    return said


def tools_words(server: str, model: str, *, listed: bool | None, native: str) -> str:
    """Why the model may not act as goose's agent, in words ("": nothing to say): what its server lists of its tools
    (`listed`: True, False or None for not said)."""
    if listed is True:
        return ""
    more = (" (vLLM's server calls tools only with --enable-auto-tool-choice and a --tool-call-parser: its plugin's "
            "settings)") if native == "vllm" else ""
    if listed is False:
        return f"{server} lists {model} as calling no tools: goose can only chat with it{more}."
    return f"{server} does not say whether {model} calls tools: goose can only chat with it if it does not{more}."


def plugins_row(folder: str, found: Iterable[str]) -> str:
    """Before you use it's sentence for the folder kept, when goose plugins are there."""
    shown = [str(p) for p in found]
    return f" For {folder}: {joined(shown)}." if shown else ""


def skills_row(folder: str, found: Iterable[str]) -> str:
    """The folder files' sentence for the folder kept, when skills are there."""
    shown = [str(s) for s in found]
    return f" For {folder}: {joined(shown)}." if shown else ""


def rows(*, server: str, model: str, mode: str, system: str, roots: str, typed: int | None, known: int | None,
         used: int | None, listed: bool | None, native: str, keyed: bool, plain: bool, yours: str,
         system_config: str, chosen: bool, folder: str = "", found: tuple[str, ...] = (),
         skills: tuple[str, ...] = (), home_skills: tuple[str, ...] = (), mcp: bool = False,
         responses: bool = False) -> list[list[str]]:
    """The rows of Before you use it, in the order a user reads them: what goose may do as you and in which mode, the
    answers it keeps, its extensions, what stays on this machine and what it still reaches, the folder's files
    (`skills`: the folder's skill folders found) and plugins, the model, what it shares with a goose of yours
    (`home_skills`: your own skill folders found), its configuration (with goose's system configuration file,
    `system_config`, where there is one); a key, plain http, the model's tools, the Responses API, Liminal's MCP and a
    goose of yours only where they apply."""
    catalog = CATALOGS.get(system, CATALOGS["linux"])
    out = [row("It acts as you", f"{SANDBOX} {MODES.get(mode, MODES['approve'])}"),
           row("Always Allow", ANSWERS),
           row("Its extensions", EXTENSIONS),
           row("Local only", LOCAL.format(server=server, catalog=catalog)),
           row("The folder's files", FILES + (skills_row(folder, skills) if folder else "")),
           row("The folder's plugins", PLUGINS + (plugins_row(folder, found) if folder else ""))]
    if chosen:
        said = context_words(server, model, typed=typed, known=known, used=used, ollama=native == "ollama")
        out.append(row("The model", f"{MODEL} {said}"))
        tools = tools_words(server, model, listed=listed, native=native)
        if tools:
            out.append(row("The model's tools", tools))
        if responses:
            out.append(row("The Responses API", RESPONSES.format(server=server, model=model)))
    else:
        out.append(row("The model", MODEL))
    if keyed:
        out.append(row("Its key", KEYED.format(server=server)))
    if plain:
        out.append(row("Plain http", PLAIN.format(server=server)))
    if mcp:
        out.append(row("Liminal's MCP", MCP))
    shared = SHARED.format(roots=roots, theirs=THEIRS.get(system, THEIRS["linux"]),
                           skills=HOME_SKILLS.get(system, HOME_SKILLS["linux"]))
    if home_skills:
        shared += f" Found here: {joined(home_skills)}."
    if yours:
        shared += f" {yours} is yours and is left as it is: never run, read, configured, replaced or removed from here."
    out.append(row("What it shares with a goose of yours", shared))
    configured = CONFIGURED.format(roots=roots, system=SYSTEM_WORDS.get(system, SYSTEM_WORDS["linux"]))
    if system_config:
        configured += (f" {system_config} is there now: what it holds is read at every start, beneath what is given "
                       "here.")
    out.append(row("Its configuration", configured))
    return out


def table(rows_: list[list[str]]) -> dict:
    return {"title": TABLE, "columns": [dict(c) for c in COLUMNS], "rows": rows_}


def open_words(mode: str, *, window: bool, system: str) -> str:
    """What Open…'s confirmation ends with (after a space): goose acts with your rights, unsandboxed; its mode; what
    goose kept of the folder's answers reset (by the window, or by the lines as they run: `window`); its model
    catalogue on Windows; the folder's files and skills, and yours."""
    asks = {"approve": "it asks before every tool call",
            "smart_approve": "what it judges low-risk runs without asking, and the rest is asked"}.get(
        mode, "it asks before every tool call")
    reset = ("What goose kept of this folder's answers (an Always Allow among them) is reset first" if window else
             "The lines reset what goose kept of this folder's answers (an Always Allow among them) as they run")
    catalog = " It fetches models.dev's model catalogue at each start." if system == "windows" else ""
    return (f" goose acts with your rights and is not sandboxed: from here {asks}. {reset}. It opens no port."
            f"{catalog} The folder's AGENTS.md, .goosehints and skills are given to the model, and so are your own "
            "skills.")


def parts(asset: str) -> str:
    """What Install downloads, in words (the install's confirmation goes on "… is downloaded from")."""
    return f"goose {PIN}'s command-line program for this system ({asset})"


def keeps(roots: str) -> str:
    """What an uninstall leaves, in words."""
    return (f"What it kept stays: its folders under {roots}, with its sessions (your prompts and code), its logs, the "
            "provider files generated for it and the secrets it keeps itself, as text (config/secrets.yaml: an "
            "extension's sign-in, say).")


def pinned(asset: str) -> str:
    return f"{PIN} ({asset})"


def yours_fact(path: str) -> str:
    return f"{path} is yours: left as it is, not used from here"


def mode_fact(mode: str) -> str:
    return MODE_WORDS.get(mode, MODE_WORDS["approve"])


def too_small(server: str, context: int) -> str:
    return (f"goose is started with a context of {FEWEST:,} tokens at the least, and {context:,} leaves its "
            f"instructions and its tools no room (give the real one under Use…, or start {server} with more)")


def plugins_words(found: Iterable[str], most: int, *, more: bool = False) -> str:
    """The goose plugins a start would load, in words (a whole sentence or two); `more`: they came since the plugins
    named before."""
    shown = [str(p) for p in found]
    named = joined(shown[:most]) + (f" and {len(shown) - most:,} more" if len(shown) > most else "")
    one = len(shown) == 1
    since = " too, which came since you were asked" if more else ""
    return (f"goose would load {'the plugin' if one else 'the plugins'} in {named}{since}: goose loads a folder's "
            f"plugins without a question, and {'its' if one else 'their'} hooks run commands of their own when a "
            "session starts and around its tool calls, without asking you. Look at what "
            f"{'it holds' if one else 'they hold'} first.")


def crowded(place: str, most: int) -> str:
    """A plugins folder holding more entries than were looked at, as it is named among the plugins."""
    return (f"{place} (it holds more than {most:,} entries: not all were looked at, and goose loads every folder "
            "among them)")


def bridge_words(why: str) -> str:
    return f"Liminal's MCP cannot be handed to goose: {why}. Nothing was started"


def held_words(hold: int, timeout: int) -> str:
    """Why a start is refused while the MCP plugin holds goose's calls longer than goose waits for one."""
    return (f"goose gives a call of Liminal's MCP {EXTENSION_TIMEOUT_S} s at the most, which nothing changes, and the "
            f"MCP plugin holds goose's calls up to {hold} s for your answer (a call may take {timeout} s): set goose's "
            f"hold to {HOLD_MOST_S} s or less on the MCP plugin's page. Nothing was started")


def unforgotten(path: str, why: str) -> str:
    return (f"{path}, where goose keeps the answers given in its windows, could not be reset ({why}): goose is not "
            "started with answers it was to forget")


def unreadable_words(path: str, why: str) -> str:
    return (f"goose reads every .json in its custom providers' folder and loads none of them once one cannot be read, "
            f"the plugin's own included, and {path} cannot ({why}): move it out of there, then start again")


def system_problem(path: str) -> str:
    return (f"goose's system configuration file {path} is there: every start reads it, beneath what is given here, "
            "and what it sets that a start is not told applies (Before you use it)")


def runtime_problem(path: str) -> str:
    return (f"{VC_REDIST} is not installed here ({path} is missing): goose.exe is linked against it and ends at once "
            "without it (0xC0000135). Installing it is yours: Microsoft publishes it")
