# Changelog

## 0.1.1 (2026-11-26)

Its floor is liminal-libs 1.99.0 (the user, 2026-11-26: "Raise goose to 1.99.0"), the release whose Harness base
names its change hooks page-only (Install, Update, Uninstall, Use, Open and the rest): on an older library those
hooks were open to any program on this machine. Nothing else changes; Codex CLI, Pi and LMDeploy take the same floor.

## 0.1.0 (2026-11-23)

The first release: goose as the fourth of the platform's top four open-source harnesses (the user, 2026-11-18: "top 4
inference engines, top 4 agentic harnesses (open source)", "both linux and windows compatibility"; 2026-11-23, when
Cline failed its check because its terminal client still used its hub: "Yes, Goose"). A harness on liminal-libs
1.66.0's AI bases (`Harness`, plugin API 2.2), `SECTION = "ai"`, `GROUP = "harness"`, `order = 525`,
`ICON = "goose"`: the standard interface of a harness, with no hook of its own.

- **Install, Update, Uninstall** from the page: goose 1.60.2's command-line program for this system (Windows x64;
  Linux x64 and ARM64, its static musl build on every Linux, the one build without goose's online model catalogue),
  pinned by name, size and sha256 as GitHub's record of the release gives them (it publishes no sums file of its
  own), downloaded as a job with its licence (Apache-2.0) accepted first, checked, and unpacked into the plugin's own
  folder (`app/1.60.2`) as the release lays it out; put in use only once whole. Windows on ARM64 is said: goose builds
  no command-line program for it; so is a missing Visual C++ runtime on Windows, which `goose.exe` is linked against.
  A goose of yours is a fact, never run or touched. goose's own `update` and `configure`, its install scripts and its
  desktop app are never run.
- **Use…, Open…, Command…** (the base's): one inference plugin's instance and its model, with goose's options
  (Context; Mode: approve or smart approve, never its own default auto; Liminal's MCP); `goose session
  --no-profile --with-builtin developer` in a window of its own, the lines to paste elsewhere.
- **Configured at launch**, nothing written into a goose of yours: its folders moved into one of the plugin's for
  each folder it is opened in (`GOOSE_PATH_ROOT`, a whole path); the instance as a custom provider of goose's in a
  file of the plugin's for each choice, named by its text, so a window still open keeps its server and lines shown
  earlier keep theirs (the newest 16 kept, none chosen in the last minute removed, every other file there checked as
  goose reads it); for Ollama its own engine and the context Ollama loads the model with; its keyring off; its
  telemetry off twice, so it asks no consent question; OpenTelemetry's export and both of its classifiers off; its
  mode and its context; the key in its environment alone, named by the provider file; every `GOOSE_*` and
  `SECURITY_*` variable of yours, the keys and settings of the hosted providers goose reads, and every pair of
  Liminal's kept out of it.
- **Liminal's MCP** (off unless Use… turns it on): the MCP plugin's bridge as one stdio extension
  (`--with-extension "liminal:..."`, each word carried as goose's own splitter reads it back, the whole read back
  first), each window's token in its environment alone; a bridge goose cannot be handed, or a hold longer than goose
  gives a call (300 s, less the base's minute), is refused and its token ended at once.
- **What goose kept of a folder's answers** (an Always Allow, which goose reads again at each of its saves, and its
  judgements of earlier calls) is reset by a window Open… opens, just before it opens, and by the lines to paste as
  they run, never by Command… itself: `permission.yaml` written anew with `read_image` asked before, its judgements
  removed. An Always Allow holds in its window, and in another window open in the same folder that saves an answer
  while it is; never in another folder's.
- **Refused in words** before a start: a context it is not told or under 8,192 tokens; what goose would read as more
  than text in a value it is given; a model's id goose would cut as a reasoning effort (`o3-mini-high`: it would ask
  for `o3-mini`; `grok-3-mini-high`, likewise); a file among its custom providers goose could not read; and, until a
  second confirmation (`accept_plugins`) that takes only the plugins it named, a folder that brings goose plugins,
  whose hooks run commands without asking (a plugins folder with more entries than are looked at is named as a
  whole).
- **Before you use it** on Main, with its facts (the build pinned here, a goose of yours, its mode), what goose still
  reaches by itself (on Windows models.dev's catalogue at every start, `read_image`'s addresses, a proxy of yours, the
  OSV check, a plugin's git updates, goose-docs.ai), the folder's skills and yours, the Responses API where a model's
  name sends it there, and goose's system configuration file, where there is one, as a problem.
- Its API: two cards (`apis.py`), goose and its Downloads, every address read on 2026-11-23; `api_facts()` asking
  nothing. The command line: `python -m plugin_platform_goose status | command [FOLDER] | install --force |
  uninstall --force`.

Against the plan of 2026-11-18 (its standby section, and its check C-G1, read here at the tag): its folder is moved
by `GOOSE_PATH_ROOT` rather than `XDG_CONFIG_HOME` and `APPDATA`; it is started with `--no-profile`, since goose
turns on extensions of its own (Summon, the Extension Manager, a hidden Scheduler of recipes) and loads those of a
configuration file and of its plugins; a folder's goose plugins are asked about a second time, since their hooks run
without asking; the provider is one file for each choice, named by its text, as Continue's review found for its
configurations; and what goose kept of earlier answers is reset before each start, since an Always Allow holds for
every session that reads its file. What only a real run shows is listed in the README under "Not yet confirmed by a
real run".

Its review (2026-11-23), read against goose's sources at the tag: Linux takes the musl build on every Linux, since
the glibc builds fetch models.dev at every start, and Windows' build, which does too, says so; goose's chat mode is
gone (it reads `chat` as approve), so the Mode offers approve and smart approve alone; the command classifier is off
too, and every `SECURITY_*` and `OSV_ENDPOINT` of yours dropped; skills are said as goose gives them (no extension:
the folder's and your own, which nothing turns off), and Skills is no longer named among the extensions left off; an
Always Allow is said as goose keeps it, each folder has its own goose folder, and the lines reset the answers
themselves, so Command… changes nothing; `read_image` is asked at every start and named where it reaches; the Visual
C++ runtime is looked for; the MCP plugin's hold is held to goose's 300 s; a plugins folder hidden behind 256 files
is named, and an acceptance takes only what it named; the provider files goose would stop at are refused, and none
chosen in the last minute is removed; `GOOSE_PATH_ROOT` and the program are whole paths; goose's splitter is modelled
on any Unicode whitespace and empty words, and what is handed over is read back; xAI's ids with an effort are
refused; the compaction is said as goose does it; Bedrock's, Vertex AI's, Azure's and the other providers' variables
are dropped; a goose of yours in `%USERPROFILE%\goose` is found; Uninstall names `secrets.yaml`; `goose update` is said
as it is (its own download, checked with Sigstore).

Tests (`tests/`): the contract, the Internal API tab, the cards, the install over archives made in memory, the start
against golden provider files, Liminal's MCP, the generated texts and goose's splitter, the page, the command line,
the README; nothing started, installed, downloaded or asked over the network (the library's guard, autouse). Needs
liminal-libs>=1.66.0.
