# Licence requirements: plugin-platform-goose

What the licences of this repository, and of what it uses, ask of anyone who copies, ships or runs it.

## This repository's code

Everything in this repository that is not listed under the next heading is Liminal's own code, released under the
BSD Zero Clause License (0BSD, SPDX `0BSD`). The full text is in [LICENSE](LICENSE). In short: use it for anything,
copy it, change it, ship it or sell it, with or without credit. There are no conditions, and there is no warranty.

The copyright holder (the Liminal authors, pcxmac-dev) may release future versions under a stricter licence if that
is ever needed. Every version already released stays 0BSD: what you have under 0BSD, you keep under 0BSD.

Outside contributions are accepted only under 0BSD, on terms that keep that freedom: by sending one, you release it
under 0BSD and agree that the copyright holder may release later versions, your contribution included, under a
stricter licence.

## Third-party parts in this repository

None. The files under `tests/data/` are Liminal's own; `release-v1.60.2.json` records the facts GitHub's API gave about
goose's release (file names, sizes, digests).

## Dependencies (installed, not included)

- **liminal-libs** (`liminal-libs>=1.99.0`): Liminal's own library (pcxmac-dev/liminal-libs). It is 0BSD under the same
  decision (D21) as this repository. Its own bundled parts and dependencies are listed in its LICENSE.md.
- **pytest** (the `dev` extra, for the tests only; not needed to run the plugin): MIT.

These are installed by pip beside this package. None of them is included in this repository. They are notice-only: if
you redistribute one, keep its licence notice with it.

## Software and services it drives

- **goose** 1.60.2 (Block, Inc.; the Agentic AI Foundation at the Linux Foundation): Apache-2.0. Downloaded from its
  GitHub releases on your machine, checked against its pinned digest, and run as a child process.
- **Microsoft Visual C++ 2015-2022 Redistributable** (x64), which goose.exe needs on Windows: the Microsoft Software
  License Terms for it (proprietary). You install it; the plugin only checks that `vcruntime140.dll` is there.
- goose's Windows build fetches the models.dev catalogue by itself at every start (sst/models.dev: MIT).
- The hosted model providers goose can use are paid, under their own terms; none is configured from here.

The model it talks to is served by a model-server plugin (Ollama, llama.cpp, vLLM, LMDeploy). Model weights carry their
own licences, and some (Llama, Gemma, older Qwen releases) restrict use: see that plugin's LICENSE.md and the model's
own card.

None of this is shipped by Liminal. You install it, or the plugin installs it on your machine when you ask, and you
accept its licence or terms. Liminal runs it as a separate program or talks to it through its API; nothing of it is
copied into this repository or linked into its code. So its licence puts no requirement on this repository's code. It
binds whoever installs, runs or redistributes that software.

Liminal's master licence summary: https://github.com/pcxmac-dev/liminal/blob/main/LICENSES.md
