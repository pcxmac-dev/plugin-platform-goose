# Changelog

## 0.1.0 (2026-11-23)

The first release: goose as the fourth of the platform's top four open-source harnesses (the user, 2026-11-18: "top 4
inference engines, top 4 agentic harnesses (open source)", "both linux and windows compatibility"; 2026-11-23, when
Cline failed its check because its terminal client still used its hub: "Yes, Goose"). A harness on liminal-libs
1.66.0's AI bases (`Harness`, plugin API 2.2), `SECTION = "ai"`, `GROUP = "harness"`, `order = 525`,
`ICON = "goose"`: the standard interface of a harness, with no hook of its own.

- **Install, Update, Uninstall** from the page: goose 1.60.2's command-line program for this system (Windows x64;
  Linux x64 and ARM64, its glibc build on glibc 2.28 or newer, its static musl build on musl and older glibc), pinned
  by name, size and sha256 as GitHub's record of the release gives them (it publishes no sums file of its own),
  downloaded as a job with its licence (Apache-2.0) accepted first, checked, and unpacked into the plugin's own folder
  (`app/1.60.2`) as the release lays it out; put in use only once whole. Windows on ARM64 is said: goose builds no
  command-line program for it. A goose of yours is a fact, never run or touched. goose's own `update` and
  `configure`, its install scripts and its desktop app are never run.
- **Use…, Open…, Command…** (the base's): one inference plugin's instance and its model, with goose's options
  (Context; Mode: approve, smart approve or chat, never its own default auto; Liminal's MCP); `goose session
  --no-profile --with-builtin developer` in a window of its own, the lines to paste elsewhere.
- **Configured at launch**, nothing written into a goose of yours: its folders moved into the plugin's
  (`GOOSE_PATH_ROOT`); the instance as a custom provider of goose's in a file of the plugin's for each choice, named
  by its text, so a window still open keeps its server and lines shown earlier keep theirs (the newest 16 kept); for
  Ollama its own engine and the context Ollama loads the model with; its keyring off; its telemetry off twice, so it
  asks no consent question; OpenTelemetry's export and the prompt-injection classifier's endpoint off; its mode and
  its context; the key in its environment alone, named by the provider file; every `GOOSE_*` variable of yours, every
  hosted provider's key and every pair of Liminal's kept out of it.
- **Liminal's MCP** (off unless Use… turns it on): the MCP plugin's bridge as one stdio extension
  (`--with-extension "liminal:..."`, each word carried as goose's own splitter reads it back), each window's token in
  its environment alone; a bridge goose cannot be handed is refused and its token ended at once.
- **Each start forgets** what goose kept of the answers given in its windows (an Always Allow, which holds for every
  folder, and its judgements of earlier calls), so an Always Allow holds in its own window alone.
- **Refused in words** before a start: a context it is not told or under 8,192 tokens; what goose would read as more
  than text in a value it is given; a model's id goose would cut as a reasoning effort (`o3-mini-high`: it would ask
  for `o3-mini`); and, until a second confirmation (`accept_plugins`), a folder that brings goose plugins, whose hooks
  run commands without asking.
- **Before you use it** on Main, with its facts (the build pinned here, a goose of yours, its mode), the Responses API
  where a model's name sends it there, and goose's system configuration file, where there is one, as a problem.
- Its API: two cards (`apis.py`), goose and its Downloads, every address read on 2026-11-23; `api_facts()` asking
  nothing. The command line: `python -m plugin_platform_goose status | command [FOLDER] | install --force |
  uninstall --force`.

Against the plan of 2026-11-18 (its standby section, and its check C-G1, read here at the tag): its folder is moved
by `GOOSE_PATH_ROOT` rather than `XDG_CONFIG_HOME` and `APPDATA`; it is started with `--no-profile`, since goose
turns on extensions of its own (Summon, Skills, the Extension Manager, a hidden Scheduler of recipes) and loads
those of a configuration file and of its plugins; a folder's goose plugins are asked about a second time, since their
hooks run without asking; the provider is one file for each choice, named by its text, as Continue's review found
for its configurations; and what goose kept of earlier answers is forgotten at each start, since an Always Allow
holds for every folder. What only a real run shows is listed in the README under "Not yet confirmed by a real run".

Tests (`tests/`): the contract, the Internal API tab, the cards, the install over archives made in memory, the start
against golden provider files, Liminal's MCP, the generated texts and goose's splitter, the page, the command line,
the README; nothing started, installed, downloaded or asked over the network (the library's guard, autouse). Needs
liminal-libs>=1.66.0.
