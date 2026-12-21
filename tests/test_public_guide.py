"""Check the static guides without a browser, network or additional packages."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REPO = "https://github.com/phenomenoner/smart-agentic-engineering-toolkit"
SITE = "https://phenomenoner.github.io/smart-agentic-engineering-toolkit/"
PAGES = {"zh-Hant": SITE, "en": SITE + "en/"}


class Guide(HTMLParser):
    def __init__(self, source: str):
        super().__init__()
        self.links = []
        self.ids = set()
        self.resources = []
        self.alternates = {}
        self.canonical = None
        self.image = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            assert attr["id"] not in self.ids
            self.ids.add(attr["id"])
        if "src" in attr:
            self.resources.append(attr["src"])
        if tag == "a":
            self.links.append(attr["href"])
        if tag == "meta" and attr.get("property") == "og:image":
            self.image = attr["content"]
        if tag == "link":
            if attr["rel"] == "alternate":
                self.alternates[attr["hreflang"]] = attr["href"]
            elif attr["rel"] == "canonical":
                self.canonical = attr["href"]
            else:
                self.resources.append(attr["href"])


def test_sitemap_covers_both_languages():
    tree = ElementTree.parse(DOCS / "sitemap.xml")
    assert {loc.text for loc in tree.iterfind(".//{*}loc")} == set(PAGES.values())


@pytest.mark.parametrize("language", PAGES)
def test_guide_and_readme_match_distribution(language):
    url = PAGES[language]
    source = (DOCS / url.removeprefix(SITE) / "index.html").read_text(encoding="utf-8")
    guide = Guide(source)
    assert guide.canonical == url
    assert guide.alternates == {**PAGES, "x-default": SITE}
    for ref in guide.links:
        if ref.startswith("#"):
            assert ref[1:] in guide.ids
    for ref in [*guide.resources, guide.image]:
        target = urljoin(url, ref)
        assert target.startswith(SITE)
        assert (DOCS / target.removeprefix(SITE)).is_file()

    data = re.search(r'<script type="application/ld\+json">(.*?)</script>', source, re.DOTALL)
    graph = {obj["@type"]: obj for obj in json.loads(data.group(1))["@graph"]}
    page, toolkit = graph["WebPage"], graph["SoftwareSourceCode"]
    assert (page["url"], page["inLanguage"], page["image"]) == (url, language, guide.image)
    assert page["mainEntity"]["@id"] == toolkit["@id"]
    assert toolkit["codeRepository"] == REPO

    catalog = json.loads((ROOT / "catalog/skills.json").read_text(encoding="utf-8"))
    core = json.loads((ROOT / "profiles/core.json").read_text(encoding="utf-8"))
    version = catalog["toolkitVersion"]
    assert toolkit["version"] == version
    prefix = REPO + "/blob/main/skills/"
    assert {ref for ref in guide.links if ref.startswith(prefix)} == {
        f"{prefix}{item['name']}/SKILL.md" for item in catalog["skills"]
    }
    readme = ROOT / ("README.en.md" if language == "en" else "README.md")
    for text in (source, readme.read_text(encoding="utf-8")):
        assert url in text
        assert f"{REPO}/releases/tag/v{version}" in text
        assert f"git clone --branch v{version} {REPO}.git" in text
        assert re.search(rf"\b{len(catalog['skills'])} (?:個|(?:\w+ )*skills\b)", text, re.IGNORECASE)
        assert re.search(rf"\b{len(core['skills'])} (?:個核心技能|core skills\b)", text)
        assert "codex plugin marketplace add ." in text
        assert 'sh scripts/install.sh "$HOME/.hermes/skills" core --apply' in text
