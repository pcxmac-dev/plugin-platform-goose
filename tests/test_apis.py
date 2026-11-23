"""What the plugin attaches to (plugin API 2.2): its two cards are sound; each call belongs to one of its card's parts;
every page they link is on its maker's own host; the calls they say the plugin makes are exactly the address an
install asked and the command a start ran, read from the stand-ins as the plugin sent them; nothing costs. With
LIMINAL_VENDOR_PAGES=1 alone, every address on them is asked (the only test here that reaches the network)."""
from __future__ import annotations

import os
import urllib.parse

import pytest

import plugin_platform_goose as plugin
from conftest import archive, chosen, made, pin
from liminal_libs.machines.terminal import Output
from liminal_libs.sources import apis as A
from plugin_platform_goose import apis as cards
from plugin_platform_goose import constants


def test_its_cards_are_sound():
    assert A.problems(cards.APIS) == [] and plugin.MACHINE.apis is cards.APIS
    assert [a.name for a in cards.APIS] == ["goose", "Downloads"]
    for api in cards.APIS:
        assert api.verified == cards.VERIFIED == "2026-11-23" and api.docs.startswith("https://")
        assert all(c.area in {x.name for x in api.areas} for c in api.calls), api.name
        assert api.used and api.covered
    goose = cards.GOOSE_API
    assert len(goose.areas) > len(goose.covered) and len(goose.calls) > len(goose.used)  # more than it uses
    assert not any(c.costs for a in cards.APIS for c in a.calls)
    assert {c.name for c in goose.calls if c.writes} == {
        "goose session --no-profile --with-builtin developer --provider ID --model MODEL", "goose run",
        "goose configure", "goose update", "goose schedule"}


def test_every_page_they_link_is_its_makers_own():
    for api in cards.APIS:
        for url in A.urls((api,)):
            assert urllib.parse.urlsplit(url).hostname in constants.MAKERS, url
    links = {x.url for x in cards.GOOSE_API.links}
    for page in ("getting-started/installation", "getting-started/providers", "getting-started/using-extensions",
                 "guides/config-files", "guides/environment-variables", "guides/goose-cli-commands",
                 "guides/managing-tools/goose-permissions", "guides/context-engineering/using-goosehints",
                 "guides/context-engineering/using-skills"):  # each read on 2026-11-23
        assert "https:" + "//goose-docs.ai/docs/" + page in links, page
    for url in ("https:" + "//github.com/aaif-goose/goose/releases/tag/v1.60.2",
                "https:" + "//github.com/aaif-goose/goose/blob/v1.60.2/LICENSE",
                "https:" + "//github.com/aaif-goose/goose/blob/v1.60.2/SECURITY.md"):
        assert url in links, url
    assert "https:" + "//github.com/aaif-goose/goose/tree/v1.60.2/.github/workflows" in {
        x.url for x in cards.DOWNLOADS_API.links}


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_the_calls_it_says_it_makes_are_the_ones_it_makes(tmp_path, monkeypatch, system):
    p = made(tmp_path, system)
    p.out.opener = web = pin(monkeypatch, p.target(), archive(system))
    assert p.install(True, log=Output())["ok"] is True
    project = tmp_path / "project"
    project.mkdir()
    chosen(p)
    if system == "windows":
        assert p.open(str(project))["ok"] is True
        [start] = p.out.popen.made
        command = start["argv"][start["argv"].index("--") + 1:]
    else:  # (no display here: the lines to paste)
        launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
        command = list(launch.argv)
    asked = [urllib.parse.urlsplit(url) for url in web.asked]
    assert [(u.hostname, u.path.rsplit("/", 1)[0]) for u in asked] == [
        ("github.com", "/aaif-goose/goose/releases/download/v1.60.2")]
    assert asked[0].path.endswith("/" + constants.TARGETS[p.target()][0])
    assert {c.name for c in cards.DOWNLOADS_API.used} == {"GET goose-<target>.zip | .tar.gz"}
    assert [os.path.basename(command[0]), *command[1:6], command[7]] == [
        constants.PROGRAM[system], "session", "--no-profile", "--with-builtin", "developer", "--provider", "--model"]
    assert {c.name for c in cards.GOOSE_API.used} == {
        "goose session --no-profile --with-builtin developer --provider ID --model MODEL",
        "goose session --with-extension liminal:COMMAND"}


def test_its_hosts_are_the_ones_install_may_be_sent_to():
    """What Install says it downloads from (the Package's hosts) is what its pin may come from: github.com, and where
    it sends a release's file on to."""
    hosts = {urllib.parse.urlsplit(constants.FILES).hostname, *constants.ASSET_HOSTS}
    assert hosts == set(constants.HOSTS)
    assert constants.FILES.startswith("https:" + "//github.com/aaif-goose/goose/releases/download/v1.60.2/")


@pytest.mark.skipif(os.environ.get("LIMINAL_VENDOR_PAGES") != "1",
                    reason="reaches the makers' pages: LIMINAL_VENDOR_PAGES=1")
def test_every_address_on_its_cards_answers(monkeypatch):
    monkeypatch.undo()  # this test alone reaches the network (conftest refuses it to every other)
    assert A.dead_links(cards.APIS) == []
