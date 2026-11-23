"""What the goose plugin pins and every outside address it names (the library names none: A-revisions 0).

The pins are read from what goose's maker publishes about its release, never from a download (A-revisions 3), on
2026-11-23: GitHub's record of the release (api.github.com/repos/aaif-goose/goose/releases/tags/v1.60.2, read twice,
the two readings alike) and the workflows that build its files, at the tag.

- goose 1.60.2: the tag v1.60.2 of 2026-11-20, the newest stable release when this plugin was built. The release
  publishes no sums file of its own: each file's sha256 is the digest GitHub's record gives it. The release is not
  marked immutable, so a file replaced there would no longer match its pinned sha256 and is refused.
- Its command-line program, for each system it builds one for (TARGETS): Windows on x64 (MSVC) alone, a zip holding
  goose-package/goose.exe and nothing else (.github/workflows/bundle-windows.yml: `7z a -tzip ... goose-package/`);
  Linux on x64 and ARM64, a tar.gz holding ./goose alone (.github/workflows/build-cli-linux.yml: `tar -czf ... -C
  goose-package .`), built against glibc on manylinux_2_28 (so glibc 2.28 or newer) or against musl (static, with its
  "portable-default" features). Its -vulkan and -cuda builds (its own local inference on a GPU), the .tar.bz2 copies,
  the ACP program and the desktop packages are not used: a harness of the platform's is started against an inference
  plugin's server.
- It is fetched from github.com, which sends a release's file on to release-assets.githubusercontent.com.

What goose is given at a start is read in its sources at the tag (crates/goose and crates/goose-providers) and on its
documentation (goose-docs.ai), each step named where it is used (files.py, the plugin's launch)."""
from __future__ import annotations

import re

# -- goose -------------------------------------------------------------------------------------------------------------
PIN = "1.60.2"  # a pin moves only with a release of this plugin
TAG = "v1.60.2"
RELEASED = "2026-11-20"
LICENCE = "goose: Apache-2.0 (Block, Inc.; a project of the Agentic AI Foundation at the Linux Foundation)."
REPOSITORY = "aaif-goose/goose"  # its repository since it joined the Agentic AI Foundation (block/goose before)
FILES = "https://github.com/aaif-goose/goose/releases/download/v1.60.2/"
ASSET_HOSTS = ("release-assets.githubusercontent.com",)  # where github.com sends a release's file on to
HOSTS = ("github.com", "release-assets.githubusercontent.com")  # what Install downloads from
# its program for each system, as its release names it: (archive, bytes, sha256)
TARGETS: dict[str, tuple[str, int, str]] = {
    "windows-x64": ("goose-x86_64-pc-windows-msvc.zip", 54449330,
                    "5b838ab498f7a6b121fab621b99d39a480458c373f16be7f7ce7869e9bc54888"),
    "linux-x64": ("goose-x86_64-unknown-linux-gnu.tar.gz", 63566822,
                  "5f6e463621a8428617ae4870eecee7a00a253e9bbfccb6340dfaa4f0ec2aaf32"),
    "linux-arm64": ("goose-aarch64-unknown-linux-gnu.tar.gz", 64482004,
                    "7e74d796e93b89df374715dc669149cb634f74d778de0b87bb7c031b5b093731"),
    "linux-x64-musl": ("goose-x86_64-unknown-linux-musl.tar.gz", 51651514,
                       "20844fb828b43090bdf1c6f5931028695922843884e4f01083175dbdba0bd99f"),
    "linux-arm64-musl": ("goose-aarch64-unknown-linux-musl.tar.gz", 50227467,
                         "7445e977a9465189000d92c227c906d55833a6892f5999aadc97f0c6b0d15604"),
}
PROGRAM = {"windows": "goose.exe", "linux": "goose"}
STRIP = {"windows": 1, "linux": 0}  # the folders left out of each member's name: goose-package/ on Windows alone
# what its processor is called, by what Python says (platform.machine()), in this plugin's words
ARCHES = {"amd64": "x64", "x86_64": "x64", "x64": "x64", "arm64": "arm64", "aarch64": "arm64"}
GLIBC = (2, 28)  # its glibc build's least (manylinux_2_28); below it, and on musl, the static musl build
ALPINE = "/etc/alpine-release"  # a musl system's mark (with a C library Python does not name glibc)

# -- where it keeps what it keeps --------------------------------------------------------------------------------------
# GOOSE_PATH_ROOT, an absolute path, moves its configuration, data and state under it (config/, data/, state/) and its
# plugins and agents (.agents/): crates/goose/src/config/paths.rs. Under the plugin's own folder: home/config/goose.
ROOT = "goose"
PROVIDERS = "custom_providers"  # <root>/config/custom_providers/<id>.json: config/declarative_providers.rs
PROVIDER_STEM = "liminal-"  # the plugin's own provider files: liminal-<12 hex digits of their text's sha256>.json
PROVIDER_NAME = re.compile(r"^liminal-[0-9a-f]{12}\.json$")
PROVIDERS_KEPT = 16  # the plugin's provider files kept, the newest; an older one is removed
# what goose keeps of the answers given in its windows, under <root>: config/permission.yaml holds an Always Allow, by
# the tool's name, for every session and folder (config/permission.rs), and config/permissions/tool_permissions.json
# the judgements it keeps, by a tool and its arguments (permission/permission_store.rs): forgotten at each start
ANSWERS = (("config", "permission.yaml"), ("config", "permissions", "tool_permissions.json"))
PLUGINS = (".agents", "plugins")  # a folder's goose plugins (plugins/discovery.rs), and this copy's own under <root>
PLUGINS_LOOKED = 256  # entries of a plugins folder looked at, at the most
# goose's system configuration file, read beneath every other and never switched off (config/base.rs: Unix
# /etc/goose/config.yaml; Windows %PROGRAMDATA%\goose\config.yaml, else C:\ProgramData\goose\config.yaml)
SYSTEM_CONFIG = {"windows": ("PROGRAMDATA", "C:\\ProgramData"), "linux": "/etc/goose/config.yaml"}
SYSTEMS = {"windows": "%PROGRAMDATA%\\goose\\config.yaml", "linux": "/etc/goose/config.yaml"}
YOURS = (".local", "bin")  # where its install scripts put a goose of yours (~/.local/bin, %USERPROFILE%\.local\bin)

# -- what goose is given -----------------------------------------------------------------------------------------------
SECRET = "LIMINAL_SERVER_KEY"  # the one variable a kept key reaches goose by (its provider file's api_key_env names it)
FEWEST = 8_192  # the least context goose is started with (its maker calls Ollama's old 4,096 too low)
MOST = 2_000_000  # the most context typed under Use…
BUILTIN = "developer"  # the one extension of goose's own it is started with: its shell and file tools
EXTENSION = "liminal"  # the name Liminal's MCP is given among its extensions (its tools: liminal__<tool>)
MODES = ("approve", "smart_approve", "chat")  # GOOSE_MODE as offered under Use…; its own default, auto, is not
OLLAMA_NATIVE = "ollama"  # a `serving` row's `native` that is Ollama's own API: goose's ollama engine
# what every start is told, the same for each: its keyring off (no key of a goose of yours is read from it, and none
# is written to it), its telemetry off twice (opt-in, and forced off: no consent question, so no event for one), all
# OpenTelemetry export off, and the prompt-injection classifier's endpoint off whatever a configuration file says
FIXED = {"GOOSE_DISABLE_KEYRING": "1", "GOOSE_TELEMETRY_OFF": "1", "GOOSE_TELEMETRY_ENABLED": "false",
         "OTEL_SDK_DISABLED": "true", "SECURITY_PROMPT_CLASSIFIER_ENABLED": "false"}
# a model's id that goose sends to the Responses API (/v1/responses) of an OpenAI-compatible server whose path is the
# standard v1/chat/completions: its regex, crates/goose-provider-types/src/formats/openai.rs (is_openai_responses_model)
RESPONSES = re.compile(r"(?i)(?:^|[-/])(?:o\d+(?:$|-)|gpt-(?:5|6)(?:$|[-.]))")
# what goose reads at the end of such a model's id as a reasoning effort, and takes off the id it asks for
# (crates/goose-provider-types/src/model.rs, normalize_effort_suffix: the last part after a hyphen)
EFFORTS = ("none", "low", "medium", "high", "xhigh")
# the names never handed to goose from the platform's environment: the hosted providers' keys, every variable of
# goose's own (a GOOSE_PROVIDER, GOOSE_PATH_ROOT or GOOSE_ADDITIONAL_CONFIG_FILES of yours would bring its own
# provider, folder or configuration in), the hint files' names, the trace and classifier services' keys and
# endpoints, the tools' own settings; with every pair of Liminal's, which the harness base adds (AiPlugin.dropped)
DROP = ("ANTHROPIC_*", "OPENAI_*", "AZURE_OPENAI_*", "OPENROUTER_*", "GEMINI_*", "GOOGLE_API_KEY",
        "GOOGLE_GENERATIVE_AI_API_KEY", "MISTRAL_*", "GROQ_*", "DEEPSEEK_*", "XAI_*", "COHERE_*", "TOGETHER_*",
        "FIREWORKS_*", "PERPLEXITY_*", "HF_TOKEN", "OLLAMA_*", "LM_STUDIO_*", "HOSTED_VLLM_*", "LITELLM_*", "OTEL_*",
        "OPENCODE_*", "AIDER_*", "CONTINUE_*", "GOOSE_*", "CONTEXT_FILE_NAMES", "LANGFUSE_*", "SECURITY_PROMPT_*",
        "TYPESAFE_*", "DATABRICKS_*", "VENICE_*", "SNOWFLAKE_*", "TETRATE_*", "GITHUB_COPILOT_TOKEN")
MAKERS = ("goose-docs.ai", "github.com")  # the hosts of the pages its cards link (people's pages, never fetched)
