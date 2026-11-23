"""What the goose plugin attaches to (plugin API 2.2; the user, 2026-11-11: "each plugin should reflect the the API its
attached to, and present links that provide documentation ... it should also expose more of what the API is about"):
goose itself, the command it starts, and the file Install downloads. Each part of each is named with what the plugin
does with it, each call it makes with what it makes it for, and the notable calls it does not make. The pages are the
maker's own (goose's documentation, its release at v1.60.2, its repository), each answering on 2026-11-23
(liminal_libs.sources.apis.dead_links checks them, LIMINAL_VENDOR_PAGES=1)."""
from __future__ import annotations

from liminal_libs.sources.apis import Api, Area, Call, Link

from .constants import PIN, TAG

VERIFIED = "2026-11-23"
GOOSE = "goose"
DOWNLOADS = "Downloads"

_DOCS = "https://goose-docs.ai/docs/"
_REPO = "https://github.com/aaif-goose/goose"
_RELEASE = _REPO + "/releases/tag/" + TAG
_INSTALL = _DOCS + "getting-started/installation"
_PROVIDERS = _DOCS + "getting-started/providers"
_EXTENSIONS = _DOCS + "getting-started/using-extensions"
_CONFIG = _DOCS + "guides/config-files"
_ENV = _DOCS + "guides/environment-variables"
_CLI = _DOCS + "guides/goose-cli-commands"
_PERMISSIONS = _DOCS + "guides/managing-tools/goose-permissions"
_HINTS = _DOCS + "guides/context-engineering/using-goosehints"
_SKILLS = _DOCS + "guides/context-engineering/using-skills"

GOOSE_API = Api(
    name=GOOSE, maker="Block, Inc.; the Agentic AI Foundation at the Linux Foundation", kind="command",
    about=("goose, an open-source AI agent: a session in the terminal whose agent runs commands and edits files in a "
           "folder through a model of a provider's, with extensions (MCP servers) for more tools. The plugin starts "
           "its own pinned copy in the folder you pick against one model server's instance, as a custom provider of "
           "goose's, with its developer extension alone (and Liminal's MCP, where Use… turns it on), asking before "
           "every tool call unless chosen otherwise. Its telemetry, its traces and both of its classifiers are "
           "switched off; one call it makes by itself is not: on Windows, whose build has goose's online model "
           "catalogue, it fetches models.dev's at every start, which no setting turns off (Linux's static musl build "
           "has none). It never runs goose's own update, configure, serve, roam or gateway commands."),
    base="goose (app/1.60.2/goose.exe on Windows, app/1.60.2/goose on Linux, in the plugin's folder)",
    version=f"{PIN}, the tag {TAG} of 2026-11-20",
    auth=("none of its own toward the model server but the server's key, where one is kept, handed over in its "
          "environment (LIMINAL_SERVER_KEY, which its provider file names) and sent as a bearer token"),
    limits=("it compacts the conversation at 80% of the context it is told or at 225,000 tokens, whichever comes "
            "first, runs at most 1,000 turns without your input, and gives a call of an extension 300 s"),
    costs="free (Apache-2.0); the hosted providers it can use are paid, and none is given from here",
    links=(
        Link("Installing goose", _INSTALL, "docs"),
        Link("Providers (custom providers among them)", _PROVIDERS, "reference"),
        Link("Configuration files", _CONFIG, "reference"),
        Link("Environment variables", _ENV, "reference"),
        Link("CLI commands", _CLI, "reference"),
        Link("Permission modes", _PERMISSIONS, "guide"),
        Link("Using extensions", _EXTENSIONS, "guide"),
        Link("Hints files (.goosehints, AGENTS.md)", _HINTS, "guide"),
        Link("Skills", _SKILLS, "guide"),
        Link("goose 1.60.2", _RELEASE, "changelog"),
        Link("aaif-goose/goose", _REPO, "source"),
        Link("Its licence (Apache-2.0)", _REPO + "/blob/v1.60.2/LICENSE", "terms"),
        Link("Its security policy", _REPO + "/blob/v1.60.2/SECURITY.md", "terms"),
    ),
    areas=(
        Area("Sessions", "goose session: its agent at work in the folder it is started in, in the terminal", _CLI,
             covered=("started in the folder you pick, in a window of its own or by the lines you paste, with "
                      "--no-profile, its developer extension, the provider and the model named")),
        Area("Providers and models", "the providers it may use, a custom provider's file, each model's context",
             _PROVIDERS,
             covered=("one custom provider of the plugin's for each choice under Use…: the instance's address, its "
                      "one model and its context, a key named by its variable and never written")),
        Area("Configuration and its folders", "its config.yaml and secrets, its system file, GOOSE_PATH_ROOT",
             _CONFIG,
             covered=("its folders moved into one of the plugin's for each folder it is opened in (GOOSE_PATH_ROOT, "
                      "a whole path), its keyring off, its custom providers' files checked as it reads them, its "
                      "system configuration file said on the page where there is one")),
        Area("Permissions", "its modes (auto, approve, smart approve) and an Always Allow", _PERMISSIONS,
             covered=("approve unless chosen otherwise under Use… (auto is not offered); what it kept of a folder's "
                      "answers reset by each window Open… opens and by the lines to paste as they run, read_image "
                      "among the tools asked before")),
        Area("Extensions", "the MCP servers it starts or reaches: its own, stdio, streamable HTTP", _EXTENSIONS,
             covered=("its developer extension alone, and Liminal's MCP's bridge as one stdio extension where Use… "
                      "turns it on, refused while the MCP plugin would hold a call longer than goose waits; none of a "
                      "configuration file's")),
        Area("Hints and skills", "AGENTS.md and .goosehints; skills from folders, plugins and your home", _HINTS,
             covered=("the folder's hints and skills given to the model as goose gives them, and your own skills "
                      "from your home, which nothing turns off: said on the page, with those found")),
        Area("Plugins and hooks", "plugins in a folder's .agents/plugins and its own, whose hooks run commands",
             covered=("a folder's plugins named before Open… (its first 256 entries looked at, the folder named as a "
                      "whole when it holds more), and loaded only once you accept those named a second time")),
        Area("Telemetry and traces", "its opt-in usage data, OpenTelemetry's export and Langfuse's", _ENV,
             covered="all off: GOOSE_TELEMETRY_OFF, OTEL_SDK_DISABLED, Langfuse's keys kept from it"),
        Area("Its classifiers", "the prompt-injection and command classifiers its security scanner may send to", _ENV,
             covered=("both off whatever a configuration file says (SECURITY_PROMPT_CLASSIFIER_ENABLED, "
                      "SECURITY_COMMAND_CLASSIFIER_ENABLED and its override false), every SECURITY_* of yours kept "
                      "from it")),
        Area("Its model catalogue", "models.dev's catalogue of models, which a build with goose's online-model-meta "
                                    "fetches by itself at every start",
             covered=("Linux's static musl build, the one installed there, has none; Windows' build fetches it, said "
                      "on the page: no setting turns it off")),
        Area("Updates", "goose update: the release archive downloaded and its GitHub provenance attestation (Sigstore) "
                        "checked before the program is replaced", _CLI),
        Area("Configure", "goose configure: its providers, keys and extensions set as it asks them", _CLI),
        Area("Automation", "goose run: instructions run without a session; recipes and their schedules", _CLI),
        Area("Its servers and sharing", "goose serve (ACP over HTTP and WebSocket), goose roam (peer to peer), "
                                        "goose gateway (Telegram and the like)"),
    ),
    calls=(
        Call("goose session --no-profile --with-builtin developer --provider ID --model MODEL",
             "a session in the working folder, against one provider's model, with its developer extension alone",
             "Sessions", used="what Open… starts, in the folder you pick (Command… shows the same lines)", docs=_CLI,
             writes=True),
        Call("goose session --with-extension liminal:COMMAND", "a stdio extension for that session alone",
             "Extensions", used="Liminal's MCP's bridge, where Use… turns it on", docs=_EXTENSIONS),
        Call("goose run", "instructions from a file or a text, run without a session", "Automation", docs=_CLI,
             writes=True),
        Call("goose configure", "its providers, keys and extensions set as it asks them, into its configuration",
             "Configure", docs=_CLI, writes=True),
        Call("goose update", "the newest release's archive downloaded from GitHub and its provenance attestation "
                             "checked with Sigstore before the running program is replaced (not in Linux's musl build)",
             "Updates", docs=_CLI, writes=True),
        Call("GET models.dev/api.json", "models.dev's model catalogue, fetched by goose itself at every start where it "
                                        "is built with online-model-meta: Windows' build, which no setting stops",
             "Its model catalogue"),
        Call("goose serve", "its ACP server over HTTP and WebSocket, on a port of its own", "Its servers and sharing"),
        Call("goose roam", "an agent shared or reached peer to peer", "Its servers and sharing"),
        Call("goose gateway", "its gateways to other platforms, Telegram among them", "Its servers and sharing"),
        Call("goose schedule", "recipes run on a schedule, without you", "Automation", writes=True),
    ),
    verified=VERIFIED,
)

DOWNLOADS_API = Api(
    name=DOWNLOADS, maker="Block, Inc.; the Agentic AI Foundation (its releases on GitHub)", kind="feed",
    about=("What Install downloads, pinned in the plugin by its name, its size and its sha256 and checked against both "
           "before it is used: goose's command-line program for this system, from its release on GitHub."),
    base=f"github.com/aaif-goose/goose/releases/download/{TAG}/",
    version=f"goose {PIN}",
    auth="none: public files",
    limits="none named; a download is asked only when you click Install… or Update…",
    costs="free: Apache-2.0",
    links=(
        Link("Installing goose", _INSTALL, "docs"),
        Link("goose 1.60.2 and its files", _RELEASE, "changelog"),
        Link("The workflows that build them", _REPO + "/tree/v1.60.2/.github/workflows", "source"),
    ),
    areas=(
        Area("The command-line program's archives", "a zip on Windows (goose-package/goose.exe) and a tar.gz on "
                                                    "Linux (./goose), for each system; each carries GitHub's "
                                                    "provenance attestation too", _RELEASE,
             covered=("this system's archive (on Linux the static musl one), downloaded as a job, checked against its "
                      "pinned sha256 (not its attestation), unpacked into app/1.60.2")),
        Area("Its install scripts", "download_cli.sh and download_cli.ps1: the newest stable release, unchecked, "
                                    "then goose configure", _INSTALL),
        Area("The desktop app's packages", "its installer, .deb, .rpm, .flatpak and zips", _RELEASE),
    ),
    calls=(
        Call("GET goose-<target>.zip | .tar.gz", "goose's program for one system, from its release on GitHub",
             "The command-line program's archives", used="Install and Update, as a job", docs=_RELEASE),
        Call("GET download_cli.sh", "its install script: the newest stable release, unchecked, then goose configure",
             "Its install scripts", docs=_INSTALL),
    ),
    verified=VERIFIED,
)

APIS = (GOOSE_API, DOWNLOADS_API)
