"""What the plugin generates for goose, as text: pure functions, nothing read or written here.

One file for each choice under Use…, a custom provider of goose's (its declarative providers: goose-providers'
declarative.rs at the tag v1.60.2), in the folder's own goose folder: <root>/config/custom_providers/<id>.json, its id
named by its text (`named`: liminal-<12 hex digits of its sha256>), so the file a start names is never written again
with another server in it. goose reads a provider's file when it makes that provider (at its start, and again for a
model's switch), so a window still open keeps the server it was started against whatever is chosen after it, and
lines shown earlier keep theirs. Nothing in it is a secret: a kept key is named by its variable (`api_key_env`), never
written. goose reads every *.json there and stops at the first it cannot read or parse, loading none (`unreadable`
says which would stop it).

`provider(...)`: the instance's address and its engine, its one model with its context, the static list goose is to
use as it is (`dynamic_models` false: no /v1/models listing; `skip_canonical_filtering`: kept whatever goose's own
catalogue knows), streaming, and whether a key is asked (`requires_auth`). The OpenAI engine takes the instance's /v1
address (goose appends chat/completions to a path ending in a version: openai.rs, derive_base_path), the Ollama engine
Ollama's own address (it asks v1/chat/completions, api/tags and api/show under it: ollama.rs).

`extension(...)`: Liminal's MCP bridge as `goose session --with-extension` takes a stdio extension: a name before a
colon, then the command as goose's own splitter reads it (crates/goose/src/utils.rs, split_command_args: no backslash
is an escape, a pair of double quotes holds spaces, so does a pair of single quotes opening a word, any Unicode
whitespace ends a word, an empty word is dropped; crates/goose-cli's session/mod.rs: leading words holding "=" are
taken for variables). A word it cannot carry as it is, is refused in words (ValueError), and so is a command the
splitter (`split_back`, the plugin's model of it) would not read back as it is."""
from __future__ import annotations

import hashlib
import json

from .constants import EFFORTS, EXTENSION, PROVIDER_KEYS, PROVIDER_STEM, RESPONSES, SECRET, XAI_EFFORTS

CONTROLS = "\x1c\x1d\x1e\x1f"  # whitespace to Python's str.isspace and not to Rust's char::is_whitespace


def space(c: str) -> bool:
    """Whether goose's splitter ends a word at `c`: Rust's char::is_whitespace, Unicode's White_Space (U+0085, U+00A0,
    U+2000 to U+200A, U+3000 among them)."""
    return c.isspace() and c not in CONTROLS


def provider(*, engine: str, display: str, base_url: str, model: str, context: int, keyed: bool) -> dict:
    """One instance as a custom provider of goose's, without its name (`named` gives it one): `engine` "openai" or
    "ollama", `display` its name on goose's page ("Liminal: llama.cpp / gpu"), `base_url` the address goose asks,
    `model` the id that server answers to, `context` the model's context there, `keyed` whether a key is kept for it
    (then named by its variable, LIMINAL_SERVER_KEY)."""
    if engine not in ("openai", "ollama"):
        raise ValueError(f"goose's engine for a model server is openai or ollama, not {engine!r}")
    return {
        "engine": engine,
        "display_name": display,
        "description": f"{display}, the model server chosen under Use… on Liminal's platform (its goose plugin's file)",
        "api_key_env": SECRET if keyed else "",
        "base_url": base_url,
        "models": [{"name": model, "context_limit": int(context)}],
        "supports_streaming": True,
        "requires_auth": bool(keyed),
        "dynamic_models": False,
        "skip_canonical_filtering": True,
    }


def unreadable(text: str) -> str:
    """Why goose would stop at a custom provider's file of this text, in words ("": it reads it): not JSON, not an
    object, or without one of the parts it needs as it needs it (name, engine, display_name and base_url as text, models
    as a list: declarative.rs)."""
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return "it is not JSON"
    if not isinstance(value, dict):
        return "it is not a JSON object"
    missing = [key for key, kind in PROVIDER_KEYS.items() if not isinstance(value.get(key), kind)]
    if missing:
        return f"it has no {', '.join(missing)} as goose reads them"
    return ""


def _ascii_lower(text: str) -> str:
    return "".join(c.lower() if "A" <= c <= "Z" else c for c in text)


def effort_taken(model: str) -> str:
    """The id goose asks a server for in place of `model` ("": `model` itself): for an id named as OpenAI's o-series
    or gpt-5 and gpt-6 are, or as xAI's grok-4.5, grok-4.3 and grok-3-mini are, goose reads a last -none, -low, -medium,
    -high or -xhigh as a reasoning effort and asks for the id without it (model.rs, normalize_effort_suffix, gated on
    is_openai_responses_model or supports_xai_reasoning_effort)."""
    text = str(model or "")
    if not RESPONSES.search(text) and not _ascii_lower(text).startswith(XAI_EFFORTS):
        return ""
    head, dash, last = text.rpartition("-")
    return head if dash and head and last.lower() in EFFORTS else ""


def text_of(value: dict) -> str:
    """A provider file's text: JSON, two spaces deep, ending in a line break."""
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def named(body: dict) -> tuple[str, str]:
    """A provider's id and its file's text: liminal-<12 hex digits of the sha256 of its text without the name>, the
    name first."""
    digest = hashlib.sha256(text_of(body).encode("utf-8")).hexdigest()[:12]
    name = PROVIDER_STEM + digest
    return name, text_of({"name": name, **body})


def _carried(word: str) -> str:
    """One word as goose's splitter reads it back as it is: bare where it holds no whitespace (any goose's splitter
    ends a word at: `space`) and does not open a quote; else in single quotes (which open a word), or in double quotes
    where it holds a single quote. ValueError for one it cannot carry: empty, a line break or a control character, or
    both quotes with whitespace."""
    text = str(word)
    if not text:
        raise ValueError("an empty word cannot be handed to goose's --with-extension")
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        raise ValueError(f"a word holding a line break or a control character ({text[:60]!r}) cannot be handed to "
                         "goose's --with-extension")
    spaced, single, double = any(space(c) for c in text), "'" in text, '"' in text
    if not spaced and not double and not text.startswith("'"):
        return text  # (an apostrophe inside a word is kept as it is)
    if double and (spaced or single or text.startswith("'")):
        raise ValueError(f"{text[:80]!r} holds a double quote with whitespace or a single quote: goose's "
                         "--with-extension cannot be handed it as one word")
    if double:  # (no whitespace, no single quote: a pair of single quotes holds it)
        return f"'{text}'"
    if single:
        return f'"{text}"'
    return f"'{text}'"


def extension(argv) -> str:
    """Liminal's MCP bridge as one stdio extension of `goose session --with-extension`: "liminal:" and its command,
    each word as goose's splitter reads it back. ValueError in words for a command it cannot carry: none, a first word
    holding "=" (goose takes it for a variable), a word it cannot carry (`_carried`), or a command goose's splitter
    would not read back as the words it is (`split_back`, checked on what is handed over)."""
    words = [str(w) for w in argv or ()]
    if not words:
        raise ValueError("the MCP plugin's bridge names no command")
    if "=" in words[0]:
        raise ValueError(f"the bridge's program {words[0][:80]!r} holds '=', which goose takes for a variable it sets: "
                         "it cannot be handed to goose's --with-extension")
    command = " ".join(_carried(w) for w in words)
    if split_back(command) != words:
        raise ValueError("goose's splitter would not read the bridge's command back as it is: it cannot be handed to "
                         "goose's --with-extension")
    return f"{EXTENSION}:{command}"


def split_back(text: str) -> list[str]:
    """`text` split as goose's own splitter splits a stdio extension's command (split_command_args at the tag): double
    quotes toggle (and are dropped) outside single quotes, a single quote toggles where it opens a word or closes one
    open (and is dropped), whitespace (`space`) outside quotes ends a word, no backslash escapes, and an empty word is
    dropped. The plugin's model of it: the tests check it against goose's own cases, and `extension` checks what it
    hands over against it. ValueError for a quote left open."""
    out: list[str] = []
    word, in_double, in_single = "", False, False
    for c in text:
        if c == '"' and not in_single:
            in_double = not in_double
            continue
        if c == "'" and not in_double and (in_single or not word):
            in_single = not in_single
            continue
        if space(c) and not in_double and not in_single:
            if word:
                out.append(word)
            word = ""
            continue
        word += c
    if in_double or in_single:
        raise ValueError("Unmatched quote in command")
    if word:
        out.append(word)
    return out
