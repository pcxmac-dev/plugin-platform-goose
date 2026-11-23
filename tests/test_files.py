"""What the plugin generates for goose, as pure functions (files.py): a provider's text and its name, Liminal's MCP's
bridge as goose's --with-extension takes it (each word carried as goose's own splitter, crates/goose/src/utils.rs
split_command_args at the tag, reads it back: cases of the kinds its own tests check), and the model ids goose sends to
an OpenAI-compatible server's Responses API (formats/openai.rs, is_openai_responses_model). Nothing is read or
written."""
from __future__ import annotations

import json

import pytest

from plugin_platform_goose import constants, files


def body(**given):
    out = dict(engine="openai", display="Liminal: llama.cpp / gpu", base_url="http:" + "//127.0.0.1:9931/v1",
               model="m", context=32768, keyed=False)
    out.update(given)
    return files.provider(**out)


def test_a_provider_is_named_by_its_text_and_holds_no_key():
    name, text = files.named(body())
    assert name.startswith("liminal-") and constants.PROVIDER_NAME.fullmatch(name + ".json")
    assert json.loads(text)["name"] == name and text.endswith("}\n") and text.startswith('{\n  "name": ')
    assert files.named(body()) == (name, text)  # the same choice, the same name
    assert files.named(body(context=32769))[0] != name and files.named(body(model="n"))[0] != name
    keyed = json.loads(files.named(body(keyed=True))[1])
    assert (keyed["api_key_env"], keyed["requires_auth"]) == ("LIMINAL_SERVER_KEY", True)
    with pytest.raises(ValueError, match="goose's engine for a model server is openai or ollama"):
        body(engine="anthropic")


@pytest.mark.parametrize("word, carried", [
    ("C:\\tools\\mcp.exe", "C:\\tools\\mcp.exe"),  # a backslash is no escape to it
    ("O'Reilly", "O'Reilly"), ("don't", "don't"),  # an apostrophe inside a word is kept
    ("C:\\Program Files\\x.exe", "'C:\\Program Files\\x.exe'"),
    ("it's here", "\"it's here\""),
    ('say"x', "'say\"x'"),
    ("'quoted", "\"'quoted\""),  # a single quote opening a word
    ("C:\\path\\", "C:\\path\\"),
    ("C:\\my path\\", "'C:\\my path\\'"),  # a trailing backslash before a closing quote: still no escape
])
def test_each_word_is_carried_as_goose_reads_it_back(word, carried):
    assert files._carried(word) == carried
    assert files.split_back(carried) == [word]


@pytest.mark.parametrize("word", ["", "a\nb", "tab\there\x07", 'both " and \' and space'])
def test_a_word_it_cannot_carry_is_refused(word):
    with pytest.raises(ValueError):
        files._carried(word)


def test_the_extension_names_liminal_and_refuses_what_goose_would_read_otherwise():
    assert files.extension(["python", "-I", "bridge.py"]) == "liminal:python -I bridge.py"
    with pytest.raises(ValueError, match="names no command"):
        files.extension([])
    with pytest.raises(ValueError, match="holds '=', which goose takes for a variable"):
        files.extension(["KEY=value", "python"])
    assert files.extension(["python", "--port=8775"]) == "liminal:python --port=8775"  # (later words may hold one)


def test_the_splitter_is_goose_s_own():
    """What goose's own tests of it check at the tag (utils.rs: test_split_command_args_windows_paths, _quotes,
    _apostrophes_in_unquoted_words, _unmatched_quote), in cases of the same kinds."""
    assert files.split_back("C:\\tools\\mcp.exe --arg value") == ["C:\\tools\\mcp.exe", "--arg", "value"]
    assert files.split_back('"C:\\path\\" next') == ["C:\\path\\", "next"]
    assert files.split_back('"C:\\Program Files\\x.exe" --y') == ["C:\\Program Files\\x.exe", "--y"]
    assert files.split_back("echo 'say \"hi\"'") == ["echo", 'say "hi"']
    assert files.split_back("O'Reilly don't") == ["O'Reilly", "don't"]
    for text in ('"open', "'open"):
        with pytest.raises(ValueError, match="Unmatched quote"):
            files.split_back(text)


@pytest.mark.parametrize("model, responses", [
    ("o3", True), ("o4-mini", True), ("gpt-5", True), ("gpt-5.4", True), ("GPT-6-x", True), ("openai/gpt-5", True),
    ("databricks-gpt-5.4", True),  # (a match begins at the start, or after a hyphen or a slash)
    ("gpt-oss:20b", False), ("openai/gpt-oss-120b", False), ("gpt-4o", False), ("qwen3:8b", False),
    ("o1x", False), ("gpt-50", False), ("solo3", False), ("Qwen3-Coder-30B-A3B-Q4_K_M", False),
])
def test_the_models_goose_sends_to_the_responses_api(model, responses):
    assert bool(constants.RESPONSES.search(model)) is responses


@pytest.mark.parametrize("model, asked", [
    ("o3-mini-high", "o3-mini"), ("gpt-5.4-xhigh", "gpt-5.4"), ("openai/gpt-5-Low", "openai/gpt-5"),
    ("o4-mini-medium", "o4-mini"), ("gpt-5-none", "gpt-5"),
    ("gpt-5-mini", ""), ("o3", ""), ("qwen3-coder-high", ""), ("gpt-oss-20b-high", ""), ("o3-minimal", ""),
])
def test_the_ids_goose_would_cut_as_a_reasoning_effort(model, asked):
    """model.rs at the tag (normalize_effort_suffix): for an id the Responses regex matches, a last -none, -low,
    -medium, -high or -xhigh is taken off the id goose asks for; any other id is left as it is."""
    assert files.effort_taken(model) == asked
