# plugin-platform-goose

goose for Liminal: goose, the open-source agent Block made and the Agentic AI Foundation (at the Linux Foundation) now
holds, its command-line program installed pinned into the platform's own folder, configured against one instance of an
inference plugin's (Ollama, llama.cpp, vLLM), and opened in a folder you pick, with its telemetry, traces, keyring,
classifiers and hosted providers switched off and every tool call asked first unless you choose otherwise. One call
goose makes by itself is not switched off: on Windows it fetches models.dev's model catalogue at every start (below).

The user's words: 2026-11-18, "top 4 inference engines, top 4 agentic harnesses (open source)", "all platform", "both
linux and windows compatibility"; 2026-11-23, when Cline failed its check (its terminal client still used its hub):
"Yes, Goose". And, of the harnesses before it (2026-11-16, 2026-11-17): "they will be classified as AI plugins", "all
three plugins need to allow installation and configuration of their respective code", "all plugins are middleware".

## What it does

A harness (`liminal_libs.machines.harness.Harness`, liminal-libs 1.66.0, plugin API 2.2), drawn under the platform's AI
plugins, Harnesses, at 525 (OpenCode 520, Aider 521, Continue 522; 523 and 524 are planned for Codex CLI and Pi), its
icon goose's goose in flight. It is middleware of that kind: the standard interface of a harness, with no hook of its
own. Valid wherever it runs: what a system lacks is a fact and a refusal in words.

- **Install, Update, Uninstall**, each from the page, Install a job with its size, its hosts and its licence said first
  and the licence accepted in a second confirmation, Uninstall asked twice. It downloads goose 1.60.2's command-line
  program for this system:
  - Windows x64: `goose-x86_64-pc-windows-msvc.zip` (52 MB), which holds `goose-package/goose.exe`. goose builds no
    command-line program for Windows on ARM64: there the page says so. `goose.exe` is linked against Microsoft's Visual
    C++ runtime (Rust's dynamic C runtime: `.cargo/config.toml` at the tag sets only link-args, `bundle-windows.yml`
    sets no RUSTFLAGS, and the zip holds `goose.exe` alone), which nothing of goose's installs: where
    `%SystemRoot%\System32\vcruntime140.dll` is missing, the page says as a problem that it needs Microsoft's Visual
    C++ 2015-2022 redistributable (x64), without which every window would end at once (0xC0000135). Installing it is
    yours.
  - Linux x64 and ARM64, on every Linux: the static musl builds, `goose-x86_64-unknown-linux-musl.tar.gz` and
    `goose-aarch64-unknown-linux-musl.tar.gz` (49 and 48 MB), each holding `./goose`, nothing needed first. They alone
    are built with `--no-default-features --features portable-default` (`build-cli-linux.yml`), which leaves goose's
    online model catalogue (`online-model-meta`) out; being static, they run on a glibc Linux too. The glibc builds
    are built with the default features, `online-model-meta` among them, which fetches models.dev at every start, and
    are not used. `portable-default` also leaves out `update`, `system-keyring`, `local-inference` and `code-mode`,
    none of which a start from here uses.

  Each is pinned in `constants.py` by name, size and sha256, as GitHub's record of the release gives them (the release
  publishes no sums file of its own, and is not marked immutable: a file replaced there no longer matches its pin and
  is refused), never read from a download, and checked against both before it is used (the GitHub provenance
  attestation the release's files carry is not what it checks). It comes from github.com, which sends it on to
  release-assets.githubusercontent.com. It lands in `<platform folder>/ai/goose/app/1.60.2`, put in use
  (`app/CURRENT`) only once it is whole; a cancel or a failure leaves the install in use as it was, and the archive is
  removed after a good install. Its -vulkan and -cuda builds (its own local inference on a GPU) are not used: an
  inference plugin serves the model. Never run from here: `goose update`, `goose configure`, its install scripts, its
  desktop app. A goose of your own (on your PATH, in `~/.local/bin`, or on Windows in `%USERPROFILE%\goose`, where
  `download_cli.sh` puts it under Git Bash) is a fact on the page, never run, read, configured, replaced or removed.
- **Use…**: one instance an inference plugin serves (asked of it through the platform, `serving`), a model it lists,
  and goose's options: Context (8,192 to 2,000,000 tokens, empty: the server's word), Mode (approve, smart approve;
  goose's own default, auto, which runs every tool call without asking, is not offered, and goose 1.60.2 has no chat
  mode: it reads `chat` as approve, which offers the model every tool), Liminal's MCP (off, on). Kept through your login
  as one pair, `LIMINAL_AI_GOOSE_USE`.
- **Open…**: a terminal window of its own in the folder you type (Windows with a desktop; Linux where a display and a
  terminal program are found), `goose session` held open by `python -m liminal_libs.console hold` until you have read
  how it ended; anywhere else the lines to paste into a terminal of yours. **Command…** shows those lines on both,
  starting nothing and changing nothing goose kept; a key is never among them, its placeholder is.
- **Before you use it**, a table on Main: what goose does as you and in which mode, the Always Allow answers it keeps,
  its extensions, what stays on this machine and what it still reaches, the folder's files and skills and its plugins,
  the model (its context, its tools, the Responses API where its name sends it there), what this copy shares with a
  goose of yours (your own skills among it), its configuration; its key, plain http and Liminal's MCP where they apply.

### How goose is started

`goose session --no-profile --with-builtin developer --provider <id> --model <model>` in the folder: a session with
goose's developer extension alone (its shell, file and image tools: `shell`, `write`, `edit`, `tree`, `read_image`), no
extension of a configuration file, no plugin's MCP server, and none of the extensions goose turns on by itself (Summon,
the Extension Manager, which adds more, Analyze, Apps, Top Of Mind, and the hidden Scheduler, which runs recipes on a
schedule, without you). Skills are no extension: goose lists them to every session and lets the model load any of
them (below). It is given, and nothing is written into a goose of yours:

- its folders moved into one of the plugin's for that folder
  (`GOOSE_PATH_ROOT=<platform folder>/ai/goose/config/goose/<16 hex digits of the folder's path>`, a whole path, since
  goose drops a relative one and falls back to your own folders): its configuration, its sessions with your prompts
  and code, its logs and its plugins, nothing of them in `~/.config/goose`, `~/.local/share/goose` or
  `%APPDATA%\Block\goose`. Each folder has its own, so what goose keeps of one folder's answers never reaches
  another's;
- the instance as a custom provider of goose's, in a file of the plugin's for each choice under Use…
  (`config/custom_providers/liminal-<12 hex digits>.json`, named by its text, the newest 16 kept and none chosen in the
  last minute removed): the OpenAI engine at the instance's `/v1` address, or for Ollama goose's ollama engine at
  Ollama's own address; its one model with its context; a static list (`dynamic_models` false: no `/v1/models`
  listing); a key asked only where one is kept, by its variable. A window still open keeps the server it was started
  against whatever is chosen after it, and lines shown earlier keep theirs: a later choice is another file. goose
  reads every `.json` there and loads no custom provider once one cannot be read or parsed (`declarative.rs`), so a
  start is refused in words naming such a file;
- its keyring off (`GOOSE_DISABLE_KEYRING`: no key a goose of yours keeps there is read, none is written; a secret
  goose keeps itself, an extension's sign-in say, goes in that folder's `config/secrets.yaml`, as text, and stays
  after an uninstall);
- its telemetry off twice (`GOOSE_TELEMETRY_OFF=1`, `GOOSE_TELEMETRY_ENABLED=false`: it is opt-in, and with a choice
  said it asks no consent question, so it sends nothing for one), OpenTelemetry's export off (`OTEL_SDK_DISABLED`,
  which the commands it runs inherit), and both of its classifiers off whatever a configuration file says: the
  prompt-injection one (`SECURITY_PROMPT_CLASSIFIER_ENABLED=false`) and the command one, which would be sent the command
  of every shell call (`SECURITY_COMMAND_CLASSIFIER_ENABLED_OVERRIDE=false`, read before any configuration, and
  `SECURITY_COMMAND_CLASSIFIER_ENABLED=false`);
- its mode (`GOOSE_MODE`: approve unless chosen otherwise), the context it is told (`GOOSE_CONTEXT_LIMIT`; it compacts
  the conversation at 80% of it or at 225,000 tokens, whichever comes first), and for Ollama the context Ollama is
  asked to load the model with (`GOOSE_INPUT_LIMIT`, Ollama's `num_ctx`);
- the instance's key, where its inference plugin keeps one, in `LIMINAL_SERVER_KEY` alone, which the provider file's
  `api_key_env` names: never on its command line, in a file or in a line shown;
- with Liminal's MCP on, the MCP plugin's bridge as one stdio extension (`--with-extension "liminal:<its command>"`,
  each word carried as goose's own splitter reads it back, any Unicode whitespace quoted, and the whole read back
  before it is handed over), and the window's token in `LIMINAL_MCP_TOKEN` alone, which the bridge's process inherits
  from goose; Command…'s lines carry no token. goose gives a call of it 300 s at the most, which `--with-extension`
  cannot change, so a start is refused while the MCP plugin's hold for goose is over 240 s (its hold and a minute).

Every pair of Liminal's, the keys and settings of the hosted providers goose 1.60.2 reads from its environment (among
them Bedrock's and SageMaker's `AWS_*`, Vertex AI's `GCP_*` and `GOOGLE_APPLICATION_CREDENTIALS`, `AZURE_*`,
`OPENAI_*`, `ANTHROPIC_*`, Avian's, NanoGPT's, Kimi Code's, Hugging Face's, Gondola's and Muse's), every variable of
goose's own (`GOOSE_*`, so no `GOOSE_PROVIDER`, `GOOSE_PATH_ROOT` or `GOOSE_ADDITIONAL_CONFIG_FILES` of yours brings
its own provider, folder or configuration in), every `SECURITY_*` (its classifiers' switches, models, endpoints and
tokens), the OSV check's `OSV_ENDPOINT`, the hint files' names (`CONTEXT_FILE_NAMES`) and Langfuse's and Typesafe's
keys and endpoints are taken out of what it inherits (`constants.DROP` and the base's `dropped()`); the lines to paste
unset them as a new terminal has them.

What goose keeps of the answers given in its windows: an Always Allow, by the tool's name, in `config/permission.yaml`,
and its judgements of earlier calls in `config/permissions/tool_permissions.json`. goose reads `permission.yaml` at its
start, and again at each of its saves, adding its answer to what it read and keeping the whole (`permission.rs`): an
Always Allow given in one window reaches every other window that shares the file and saves an answer while it is open.
So each folder has a goose folder of its own, and within a folder they are reset before each start: by a window Open…
opens, just before it opens, and by the lines to paste themselves, in their first two lines, as they run (never by
Command… itself, a read). Reset means `permission.yaml` written anew with `read_image` among the tools asked before
(`user: {always_allow: [], ask_before: [read_image], never_allow: []}`: goose asks it first, so smart approve never
runs it unasked) and `tool_permissions.json` removed. An Always Allow then holds in the window it was given in, and in
any other window open in that folder that saves an answer while it is; a goose started again in that terminal without
the lines' first two keeps what was kept since. A window is not opened when they cannot be reset.

Refused before a start, in words: a folder on another system's drive; a local instance that is stopped (Open… only:
Command…'s lines are for later); a context it is not told, or one under 8,192 tokens; what goose would read as more
than text (`${`, `$(`, `{env:`, `{file:`, `${{`, a leading `!`) in the model's id, the server's name or its address;
a model's id goose would cut (named as OpenAI's reasoning models are, `o3-mini-high` say, or as xAI's `grok-4.5`,
`grok-4.3` and `grok-3-mini` are, goose reads its last `-none`, `-low`, `-medium`, `-high` or `-xhigh` as a reasoning
effort and asks the server for the id without it); a bridge goose's `--with-extension` cannot carry (a first word
holding `=`, a word holding both quotes and whitespace); a hold of the MCP plugin's over 240 s; a file among the
folder's custom providers goose could not read; and a folder that brings goose plugins (its `.agents/plugins`), which
goose loads without a question, every child folder of it, and whose hooks run commands of their own when a session
starts and around its tool calls, without asking: Open… names each it finds (the first 256 entries are looked at; a
folder holding more is named as a whole, as bringing plugins), and Open… is refused until you accept them in a second
confirmation (`accept_plugins`), which takes only the plugins it named: one that came since is refused again, named.

### What it cannot make safe

goose's maker does not sandbox its agent: what you allow runs with your rights, and smart approve lets what goose
itself judges low-risk run without asking (a shell command among them, when the model says it only reads). goose's
system configuration file (`%PROGRAMDATA%\goose\config.yaml`, `/etc/goose/config.yaml`) is read beneath everything at
every start and cannot be switched off: what it sets that a start is not told applies (an allowlist's address, its
recipes' repository, its tool shim, its compaction), and the page says so as a problem whenever it is there. goose
gives the model its hints (the folder's `AGENTS.md` and `.goosehints`, up to its repository's top, and those of
folders it works in, an `@` in one bringing that file in) and its skills: the folder's `.agents/skills`,
`.goose/skills` and `.claude/skills` (and its plugins'), and yours in `~/.agents/skills`, `~/.claude/skills` and
`~/.config/agents/skills`, which it reads from your home whatever its folder (`dirs::home_dir()`, which
`GOOSE_PATH_ROOT` does not move) and nothing turns off. A key handed to it sits in its environment, where a shell
command its agent runs could read it, and so does a window's token for Liminal's MCP. `/extension`, `/builtin` and
`/mode`, typed in its window, add extensions or change its mode for that window.

What it still reaches beside the model server, by itself or through its tools:

- on Windows, models.dev: `goose.exe` fetches `https://models.dev/api.json` at every start, in the background, from
  your address (`model_catalog.rs`, its `If-None-Match` from `<root>/data/model_catalog`), and no setting turns it
  off; goose publishes no Windows build without `online-model-meta`. The only lever, a proxy pointed at a closed port
  (`HTTPS_PROXY`, with `NO_PROXY` naming the instance), would reach every command goose runs too (git, pip, curl), so
  it is not used. Linux's musl build fetches nothing of the kind;
- any http(s) address the model names, by the developer extension's `read_image`, fetched by goose itself (asked
  before each call from here unless you answer Always Allow for it, smart approve included);
- a proxy set for this system (`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, Windows' own settings: goose's HTTP client is
  built with `system-proxy`) carries what it asks the model server, your prompts and code among them;
- api.osv.dev, for the check of an `npx` or `uvx` extension typed with `/extension` (`extension_malware_check.rs`);
- a plugin goose installed from git with `auto_update`, cloned again (`git clone --depth 1`) once a day at the most, as
  skills are looked up (`plugins/mod.rs`);
- goose-docs.ai, where its built-in `goose-doc-guide` skill points the model.

## Its API

What it attaches to, as its page shows it (plugin API 2.2: `apis.py`, every address answering on 2026-11-23):

- **goose** (Block, Inc.; the Agentic AI Foundation): its
  [installation](https://goose-docs.ai/docs/getting-started/installation),
  [providers](https://goose-docs.ai/docs/getting-started/providers),
  [configuration files](https://goose-docs.ai/docs/guides/config-files),
  [environment variables](https://goose-docs.ai/docs/guides/environment-variables),
  [CLI commands](https://goose-docs.ai/docs/guides/goose-cli-commands),
  [permission modes](https://goose-docs.ai/docs/guides/managing-tools/goose-permissions),
  [extensions](https://goose-docs.ai/docs/getting-started/using-extensions), hints and skills pages, the
  [1.60.2 release](https://github.com/aaif-goose/goose/releases/tag/v1.60.2), its
  [repository](https://github.com/aaif-goose/goose), licence and security policy. Calls used: `goose session` as
  above, and `--with-extension` for Liminal's MCP; the rest named and not made (`run`, `configure`, `update`, which
  downloads the release archive itself and checks its GitHub provenance attestation with Sigstore before replacing
  the program, `serve`, `roam`, `gateway`, `schedule`), and the one goose makes by itself on Windows: models.dev's
  catalogue.
- **Downloads**: the command-line program's archives, a call used by Install and Update.

`api_facts()` says what it holds, asking nothing: the install, what it is started against, its folders, this system's
file. `LIMINAL_VENDOR_PAGES=1 pytest tests/test_apis.py` asks every address on the cards.

## Its hooks

The harness base's, none of its own: `present`, `status`, `refresh` (a read), `install(accept_licence=False, log=None)`
(a job, cancellable), `uninstall(accept_removal=False)`, `use(server, model, *values)`,
`open(folder=None, accept_plugins=False)` (its own, with the second confirmation), `command(folder=None)` (a read: it
changes nothing goose kept), `ask_models(server)` (a read). It asks the inference plugins `serving` and `models_of`
through the platform, and the MCP plugin `client_offer`, `ensure_client`, `launch_token` and `end_launch` where
Liminal's MCP is on; it keeps one pair (`LIMINAL_AI_GOOSE_USE`) and serves no other plugin (`READ_HOOKS = ()`,
`SERVICE_HOOKS = ()`, the base's `KEEPS`: the Internal API tab's words).

## From the command line

```
python -m plugin_platform_goose status              # its Main as JSON
python -m plugin_platform_goose command [FOLDER]    # the lines to paste: needs the platform (says so without it)
python -m plugin_platform_goose install --force     # the pinned copy, its lines as they come
python -m plugin_platform_goose uninstall --force
```

`--force` accepts what the page asks a second time; without it each says what it would do, and nothing is done.

## Where it is built

In the session's scratchpad (`new/plugin-platform-goose`), its own local git repository, where the platform's loader
does not look: it moves to `incoming/` only on the user's yes. No GitHub repository and no push yet: both need the
user's yes in words. Its CI needs liminal-libs 1.66.0 on `release/0.2.0`, which that branch holds.

## What was read in goose's sources

Answered at the tag `v1.60.2`, nothing run:

- That `goose.exe` needs the Visual C++ runtime: `.cargo/config.toml` sets only link-args for
  `x86_64-pc-windows-msvc`, `bundle-windows.yml` sets no RUSTFLAGS, the zip holds `goose.exe` alone, and neither
  `download_cli.ps1` nor `download_cli.sh` installs the redistributable.
- That a folder's plugins are looked for in that folder alone: hooks load from `HookManager::load(current_dir())`
  (`agents/services.rs`) and project plugins from `<folder>/.agents/plugins` (`plugins/discovery.rs`), with no walk up
  to the folders above it.
- That goose reads no plugins settings file of yours: with `GOOSE_PATH_ROOT` set, `plugins/discovery.rs` reads
  `<root>/.config/goose/settings.json`, never `~/.config/goose/settings.json` (and a folder's own
  `.config/goose/settings.json` and `settings.local.json`).
- That a call of a `--with-extension` stdio extension is given `DEFAULT_EXTENSION_TIMEOUT`, 300 s
  (`config/extensions.rs`; `session/mod.rs`, `parse_stdio_extension`, which takes no timeout).
- That goose's modes are auto, approve and smart approve alone, `chat` an alias of approve (`goose_mode.rs`).
- That the Windows build fetches models.dev's catalogue at every start (`goose-cli/src/main.rs`,
  `model_catalog::initialize()`) and the musl builds are built without it (`build-cli-linux.yml`,
  `goose-cli/Cargo.toml`).

## Not yet confirmed by a real run

Nothing was installed, downloaded or started while it was built: what follows is read from goose 1.60.2's own sources
and documentation at its tag, and is tried by the first real install and start on the user's own platform.

- Each archive's layout: Windows' zip holding `goose-package/goose.exe` alone, Linux's tar.gz `./goose` alone (read in
  the release's workflows, `bundle-windows.yml` and `build-cli-linux.yml`, not from the files).
- That the static musl build runs on the user's WSL Ubuntu (a glibc Linux) as it is built to.
- That goose reads the plugin's provider file from `GOOSE_PATH_ROOT`'s `config/custom_providers` when `--provider`
  names it, with no `config.yaml` there, and asks the instance at `/v1/chat/completions` (Ollama's engine too).
- That `--no-profile` loads none of goose's default extensions (Summon, the Extension Manager, Analyze, Apps, Top Of
  Mind, the Scheduler) and `--with-builtin developer` its developer extension alone.
- Whether a folder's goose plugins' hooks are loaded under `--no-profile` (read as so in `hooks/mod.rs` and
  `agents/services.rs`: the plugin asks a second time on that reading).
- That `GOOSE_TELEMETRY_OFF` keeps its consent question away and nothing is sent to PostHog, and that no update check
  runs: No update check was found in its command line's sources.
- That the bridge started by `--with-extension` inherits goose's environment, with its token (read in
  `extension_manager/stdio.rs`: nothing is cleared).
- That goose reads the `permission.yaml` the plugin writes (its three lists in flow style, the shape `permission.rs`
  needs, without which goose stops), asks before `read_image` in both modes, and that removing `tool_permissions.json`
  leaves goose judging again; and that the lines' `Set-Content ... -Encoding Ascii` and `printf ... >` write it so.
- Whether a start under these settings asks any host besides those named above: its OAuth callback for an extension
  that signs in, an allowlist a system configuration names.
- The window on Windows: goose's session in a console window of its own, held by the console's `hold`.

## Tests

`tests/`: the contract (its kind, section, group, order, icon, hooks, options, words for the Internal API tab, one run
state, its versions, a library below its floor); the cards (sound, their pages the makers', the calls they say it
makes exactly the ones it made); the install (the build each system gets, no glibc one on any Linux; the pin's
address, size, sum and hosts; the pins against the release's record in `tests/data`; real archives made in memory as
the release lays them out and unpacked; a wrong sum, a cancel, a missing file, an archive without its program, an
older folder that cannot be removed; the uninstall and what it leaves; a missing Visual C++ runtime said on Windows; a
goose of yours never run, `%USERPROFILE%\goose` among its places); the start (each server's provider file against
golden texts in `tests/data`, the exact command, environment and lines on both systems, the key in none of them, the
hosted providers' and the classifiers' variables kept out, every refusal, every option, each folder's own goose folder
as a whole path, a window still open keeping its server, the newest 16 files with one chosen again among them, none
chosen in the last minute removed, a file goose could not read refused, a folder's plugins asked a second time, one
hidden behind 256 files or 300, an acceptance taking only what it named, the folder's skills said, the answers reset by
a window and by the lines and never by Command…); Liminal's MCP (off, Use…, each window's token, Command…, bridges with
spaces and quotes, one it cannot carry, a hold longer than goose waits, no MCP plugin, a token ended); the generated
texts and goose's splitter (any Unicode whitespace, empty words, what is handed over read back); the page (nothing run
or asked, Before you use it, Open…'s words by mode and by how it opens, the facts, the problems, the API facts); the
command line; the README. Nothing is started, installed, downloaded or asked over the network: the shared guard of the
library's tests, autouse here, fails a test that starts a process, opens a connection or resolves a name.

```
cd plugin-platform-goose
PYTHONPATH=<liminal-libs>/src:src python -m pytest -q -p no:cacheprovider
```
