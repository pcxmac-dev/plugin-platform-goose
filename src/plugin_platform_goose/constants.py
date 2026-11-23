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
  goose-package .`), its static musl build on every Linux: it alone is built with `--no-default-features --features
  portable-default`, which leaves goose's online-model-meta out (crates/goose-cli/Cargo.toml), so it never fetches
  models.dev's model catalogue; its glibc builds are built with the default features, online-model-meta among them
  (crates/goose-cli/src/main.rs: model_catalog::initialize() at every start), and are not used. portable-default also
  leaves out update, system-keyring, local-inference and code-mode, none of which a start from here uses. Its -vulkan
  and -cuda builds (its own local inference on a GPU), the .tar.bz2 copies, the ACP program and the desktop packages
  are not used: a harness of the platform's is started against an inference plugin's server. Windows has no build
  without online-model-meta: goose.exe fetches the catalogue at every start, which is said wherever it applies.
- goose.exe is built for x86_64-pc-windows-msvc with Rust's dynamic C runtime (.cargo/config.toml at the tag sets only
  link-args; bundle-windows.yml sets no RUSTFLAGS; the zip holds goose.exe alone): it needs Microsoft's Visual C++
  2015-2022 redistributable (x64), which nothing of goose's installs (download_cli.ps1 and download_cli.sh check none).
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
# its program for each system, as its release names it: (archive, bytes, sha256). Linux takes the static musl build on
# every Linux, glibc's among them: the glibc builds fetch models.dev's catalogue at every start (online-model-meta)
TARGETS: dict[str, tuple[str, int, str]] = {
    "windows-x64": ("goose-x86_64-pc-windows-msvc.zip", 54449330,
                    "5b838ab498f7a6b121fab621b99d39a480458c373f16be7f7ce7869e9bc54888"),
    "linux-x64": ("goose-x86_64-unknown-linux-musl.tar.gz", 51651514,
                  "20844fb828b43090bdf1c6f5931028695922843884e4f01083175dbdba0bd99f"),
    "linux-arm64": ("goose-aarch64-unknown-linux-musl.tar.gz", 50227467,
                    "7445e977a9465189000d92c227c906d55833a6892f5999aadc97f0c6b0d15604"),
}
PROGRAM = {"windows": "goose.exe", "linux": "goose"}
STRIP = {"windows": 1, "linux": 0}  # the folders left out of each member's name: goose-package/ on Windows alone
# what its processor is called, by what Python says (platform.machine()), in this plugin's words
ARCHES = {"amd64": "x64", "x86_64": "x64", "x64": "x64", "arm64": "arm64", "aarch64": "arm64"}
# what goose's Windows build fetches at every start, by itself (crates/goose/src/model_catalog.rs, CATALOG_URL: a GET
# with an If-None-Match from <root>/data/model_catalog, 15 s at the most): no setting turns it off
CATALOG = "https://models.dev/api.json"
# the Visual C++ runtime goose.exe is linked against, where Windows keeps it (%SystemRoot%\System32): looked at only
VC_RUNTIME = "vcruntime140.dll"
SYSTEM_ROOT = "C:\\Windows"  # %SystemRoot% where the environment does not say it
VC_REDIST = "Microsoft's Visual C++ 2015-2022 redistributable (x64)"

# -- where it keeps what it keeps --------------------------------------------------------------------------------------
# GOOSE_PATH_ROOT, an absolute path, moves its configuration, data and state under it (config/, data/, state/) and its
# plugins and agents (.agents/), all together; a relative or empty one is dropped, and goose then uses your own folders
# (crates/goose/src/config/paths.rs, validated_path_root). Under the plugin's own folder, home/config/goose, one for
# each folder it is started in (named by FOLDER_DIGITS hex digits of the sha256 of that folder's path), so that what
# goose keeps of the answers given in one folder's windows never reaches another folder's.
ROOT = "goose"
FOLDER_DIGITS = 16
PROVIDERS = "custom_providers"  # <root>/config/custom_providers/<id>.json: config/declarative_providers.rs
PROVIDER_STEM = "liminal-"  # the plugin's own provider files: liminal-<12 hex digits of their text's sha256>.json
PROVIDER_NAME = re.compile(r"^liminal-[0-9a-f]{12}\.json$")
PROVIDERS_KEPT = 16  # the plugin's provider files kept in each folder, the newest; an older one is removed
PROVIDER_AGE_S = 60  # a provider file chosen within this long is never removed (a goose starting may be reading it)
# what goose needs of every *.json in custom_providers (goose-providers' declarative.rs: one it cannot read or parse
# stops it loading any, the plugin's included)
PROVIDER_KEYS = {"name": str, "engine": str, "display_name": str, "base_url": str, "models": list}
# what goose keeps of the answers given in its windows, under <root>: config/permission.yaml holds an Always Allow, by
# the tool's name, for every session that reads it (config/permission.rs: read at its start, and read again, changed
# and written back at each of its saves), and config/permissions/tool_permissions.json the judgements it keeps, by a
# tool and its arguments (permission/permission_store.rs). Reset at each start: the first written anew with the
# developer extension's read_image asked before (the first check goose makes, so smart approve never runs it unasked;
# goose needs all three lists, or it stops), the second removed.
PERMISSIONS = ("config", "permission.yaml")
JUDGEMENTS = ("config", "permissions", "tool_permissions.json")
ASKED = "user: {always_allow: [], ask_before: [read_image], never_allow: []}\n"
PLUGINS = (".agents", "plugins")  # a folder's goose plugins (plugins/discovery.rs), and this copy's own under <root>
PLUGINS_LOOKED = 256  # entries of a plugins folder looked at, at the most: past it, the folder counts as bringing some
# the skills goose lists to the model and lets it load (crates/goose/src/skills/mod.rs): a folder's own, and yours in
# your home (dirs::home_dir(), which GOOSE_PATH_ROOT does not move), which nothing turns off
SKILLS = ((".agents", "skills"), (".goose", "skills"), (".claude", "skills"))
HOME_SKILLS = ((".agents", "skills"), (".claude", "skills"), (".config", "agents", "skills"))
# goose's system configuration file, read beneath every other and never switched off (config/base.rs: Unix
# /etc/goose/config.yaml; Windows %PROGRAMDATA%\goose\config.yaml, else C:\ProgramData\goose\config.yaml)
SYSTEM_CONFIG = {"windows": ("PROGRAMDATA", "C:\\ProgramData"), "linux": "/etc/goose/config.yaml"}
SYSTEMS = {"windows": "%PROGRAMDATA%\\goose\\config.yaml", "linux": "/etc/goose/config.yaml"}
# where its install scripts put a goose of yours, under your home: ~/.local/bin, and on Windows download_cli.sh's
# %USERPROFILE%\goose (Git Bash's, which the docs advise there) beside download_cli.ps1's %USERPROFILE%\.local\bin
YOURS = {"windows": ((".local", "bin"), ("goose",)), "linux": ((".local", "bin"),)}

# -- what goose is given -----------------------------------------------------------------------------------------------
SECRET = "LIMINAL_SERVER_KEY"  # the one variable a kept key reaches goose by (its provider file's api_key_env names it)
FEWEST = 8_192  # the least context goose is started with (its maker calls Ollama's old 4,096 too low)
MOST = 2_000_000  # the most context typed under Use…
# when goose compacts the conversation: whichever comes first, this share of the context it is told
# (GOOSE_AUTO_COMPACT_THRESHOLD) or this many tokens (GOOSE_AUTO_COMPACT_TOKEN_LIMIT), its defaults
COMPACT_SHARE = 0.8
COMPACT_MOST = 225_000
BUILTIN = "developer"  # the one extension of goose's own it is started with: shell, write, edit, tree and read_image
EXTENSION = "liminal"  # the name Liminal's MCP is given among its extensions (its tools: liminal__<tool>)
# what goose gives a call of a stdio extension of --with-extension before it fails it, in seconds: its
# DEFAULT_EXTENSION_TIMEOUT (crates/goose/src/config/extensions.rs), which the flag cannot change (crates/goose-cli's
# session/mod.rs, parse_stdio_extension)
EXTENSION_TIMEOUT_S = 300
# GOOSE_MODE as offered under Use…: its own default, auto, is not; its old "chat" is read as approve (goose_mode.rs)
MODES = ("approve", "smart_approve")
OLLAMA_NATIVE = "ollama"  # a `serving` row's `native` that is Ollama's own API: goose's ollama engine
# what every start is told, the same for each: its keyring off (no key of a goose of yours is read from it, and none
# is written to it), its telemetry off twice (opt-in, and forced off: no consent question, so no event for one), all
# OpenTelemetry export off, and both of its security classifiers off whatever a configuration file says: the prompt's
# (an environment variable comes before any file), and the command's, whose override is read before anything else
# (crates/goose/src/security/mod.rs, get_override)
FIXED = {"GOOSE_DISABLE_KEYRING": "1", "GOOSE_TELEMETRY_OFF": "1", "GOOSE_TELEMETRY_ENABLED": "false",
         "OTEL_SDK_DISABLED": "true", "SECURITY_PROMPT_CLASSIFIER_ENABLED": "false",
         "SECURITY_COMMAND_CLASSIFIER_ENABLED_OVERRIDE": "false", "SECURITY_COMMAND_CLASSIFIER_ENABLED": "false"}
# a model's id that goose sends to the Responses API (/v1/responses) of an OpenAI-compatible server whose path is the
# standard v1/chat/completions: its regex, crates/goose-provider-types/src/formats/openai.rs (is_openai_responses_model)
RESPONSES = re.compile(r"(?i)(?:^|[-/])(?:o\d+(?:$|-)|gpt-(?:5|6)(?:$|[-.]))")
# what goose reads at the end of such a model's id as a reasoning effort, and takes off the id it asks for
# (crates/goose-provider-types/src/model.rs, normalize_effort_suffix: the last part after a hyphen), and the xAI ids it
# does the same for (formats/openai.rs, supports_xai_reasoning_effort: their start, its ASCII letters in lower case)
EFFORTS = ("none", "low", "medium", "high", "xhigh")
XAI_EFFORTS = ("grok-4.5", "grok-4.3", "grok-3-mini")
# the names never handed to goose from the platform's environment: the keys and settings of the hosted providers goose
# 1.60.2 reads (crates/goose/src/providers and crates/goose-providers at the tag: Bedrock's and SageMaker's AWS_*,
# Vertex AI's GCP_* and Google's credentials file, Azure's, Avian's, NanoGPT's, Kimi Code's, Hugging Face's,
# Gondola's, Muse's among them), every variable of goose's own (a GOOSE_PROVIDER, GOOSE_PATH_ROOT or
# GOOSE_ADDITIONAL_CONFIG_FILES of yours would bring its own provider, folder or configuration in), the hint files'
# names, every SECURITY_* (its classifiers' switches, models, endpoints and tokens), the OSV check's endpoint, the trace
# services' keys and endpoints, the tools' own settings; with every pair of Liminal's, which the harness base adds
# (AiPlugin.dropped)
DROP = ("ANTHROPIC_*", "OPENAI_*", "AZURE_*", "OPENROUTER_*", "GEMINI_*", "GOOGLE_API_KEY",
        "GOOGLE_GENERATIVE_AI_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS", "GCP_*", "AWS_*", "BEDROCK_*", "SAGEMAKER_*",
        "MISTRAL_*", "GROQ_*", "DEEPSEEK_*", "XAI_*", "COHERE_*", "TOGETHER_*", "FIREWORKS_*", "PERPLEXITY_*",
        "HF_TOKEN", "HF_HOST", "AVIAN_*", "NANOGPT_*", "KIMI_CODE_*", "GONDOLA_*", "MUSE_*", "OLLAMA_*", "LM_STUDIO_*",
        "HOSTED_VLLM_*", "LITELLM_*", "OTEL_*", "OPENCODE_*", "AIDER_*", "CONTINUE_*", "GOOSE_*", "CONTEXT_FILE_NAMES",
        "LANGFUSE_*", "SECURITY_*", "OSV_ENDPOINT", "TYPESAFE_*", "DATABRICKS_*", "VENICE_*", "SNOWFLAKE_*",
        "TETRATE_*", "GITHUB_COPILOT_TOKEN")
MAKERS = ("goose-docs.ai", "github.com")  # the hosts of the pages its cards link (people's pages, never fetched)
