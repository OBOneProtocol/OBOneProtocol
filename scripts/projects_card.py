#!/usr/bin/env python3
"""Build the "Projects I built" cards and the README block that shows them.

Reads projects.json. A project gets a card only when its state is "show" and
`gh repo view` says the repo is PUBLIC with the expected license, so a private
or unlicensed repo (or one on "hold") emits no card and no link. Every proof
point has a check (file text, or a test count); a failed check stops the run.
{N} in a proof is the test count: the fixture's number when one is given,
otherwise the value recorded next to the command that produced it.

The block between <!-- projects:start --> and <!-- projects:end --> is
guarded like the contributions table: an empty, malformed or unexpected block
is refused (exit 2) and nothing is written. Alt text is built from the same
fields as the card, so the two cannot drift.

usage: projects_card.py README --assets DIR [--fixture FILE] [--config FILE] [--check] [--final]
       projects_card.py --apply-block SOURCE_README README --assets-from DIR --assets-to DIR
  --fixture      canned answers for gh calls (offline); see tests/fixtures/projects_gh.json
  --check        exit 1 if README or the SVGs would change, write nothing
  --final        also refuse while any {{PLACEHOLDER}} copy is left (used by CI)
  --apply-block  copy only the projects block and its card files, after the guard; no network
Exit 2 means the guard or a check refused and nothing was written.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from urllib.parse import quote

from card_art import art
from impact_card import FONT, THEMES

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "<!-- projects:start -->", "<!-- projects:end -->"
ALLOWED = ("llmops-infra-guide", "tierline", "payoffpath", "yourcall")
TAGS = {"p", "a", "picture", "source", "img", "br", "sub", "sup", "b"}
W, H, PAD = 880, 224, 28
CAPS = {"value": 90, "proof": 70, "tech": 5, "name": 40}
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
SVG_NAME = re.compile(r"^project-([a-z0-9-]+)-(light|dark)\.svg$")


class GuardError(Exception):
    """The new block or card must not be written."""


def load_config(path=None):
    with open(path or os.path.join(HERE, "projects.json")) as f:
        return json.load(f)


def gh_view(repo):
    out = subprocess.run(["gh", "repo", "view", repo, "--json", "visibility,licenseInfo"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None  # missing or no access: treated as not public
    return json.loads(out.stdout)


def gh_file(repo, path):
    out = subprocess.run(["gh", "api", f"repos/{repo}/contents/{path}", "-H",
                          "Accept: application/vnd.github.raw"], capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


class Source:
    """Answers the questions the generator asks GitHub: live, or from a fixture."""

    def __init__(self, fixture=None):
        self.data = None
        if fixture:
            with open(fixture) as f:
                self.data = json.load(f)

    def view(self, repo):
        if self.data is not None:
            return self.data["repos"].get(repo)
        return gh_view(repo)

    def file(self, repo, path):
        if self.data is not None:
            return self.data.get("files", {}).get(f"{repo}:{path}")
        return gh_file(repo, path)

    def count(self, slug):
        return (self.data or {}).get("counts", {}).get(slug)


def public_and_licensed(project, src):
    info = src.view(project["repo"])
    if not info or info.get("visibility") != "PUBLIC":
        return False
    lic = (info.get("licenseInfo") or {}).get("key")
    return lic == project["license"]


def run_check(project, check, src):
    """Return None when the check holds, else a reason."""
    kind = check["type"]
    if kind == "count":
        return None
    text = src.file(project["repo"], check["path"])
    if text is None:
        return f"{check['path']} not found"
    missing = [s for s in check.get("contains", []) if s not in text]
    return f"{check['path']} lacks {missing}" if missing else None


def number(project, src):
    for p in project["proofs"]:
        if p["check"]["type"] == "count":
            n = src.count(project["slug"])
            return n if n is not None else p["check"]["value"]
    return None


def fill(text, n):
    return text.replace("{N}", str(n)) if n is not None else text


def fields(project, src):
    """The text of one card, in reading order. Everything else derives from this."""
    n = number(project, src)
    return {
        "name": project["slug"],
        "status": "Public",
        "value": project["value"],
        "proofs": [fill(p["text"], n) for p in project["proofs"]],
        "tech": project["tech"],
    }


def card_text(f):
    return (f"{f['name']}, {f['status']}. {f['value']}. " + ". ".join(f["proofs"])
            + ". Built with " + ", ".join(f["tech"]) + ".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def check_fit(f):
    """Raise GuardError if any text would run past the card."""
    if len(f["value"]) > CAPS["value"]:
        raise GuardError(f"{f['name']}: value line is {len(f['value'])} chars, cap {CAPS['value']}")
    if len(f["name"]) > CAPS["name"]:
        raise GuardError(f"{f['name']}: name too long")
    if len(f["proofs"]) != 3:
        raise GuardError(f"{f['name']}: needs exactly 3 proofs")
    for p in f["proofs"]:
        if len(p) > CAPS["proof"]:
            raise GuardError(f"{f['name']}: proof is {len(p)} chars, cap {CAPS['proof']}: {p}")
    if not 1 <= len(f["tech"]) <= CAPS["tech"]:
        raise GuardError(f"{f['name']}: needs 1 to {CAPS['tech']} tech tags")


def svg(f, theme):
    t = THEMES[theme]
    check_fit(f)
    inner = W - 2 * PAD
    chip_w = 8 * len(f["status"]) + 24
    style, group = art(f["name"], t)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
        f'<title id="t">{esc(card_text(f))}</title>',
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["tile"]}" stroke="{t["border"]}"/>',
        f'<rect x="{PAD}" y=".5" width="{inner}" height="3" rx="1.5" fill="{t["accents"][0]}"/>',
        f'<text x="{PAD}" y="42" font-family="{FONT}" font-size="20" font-weight="700" fill="{t["text"]}">{esc(f["name"])}</text>',
        f'<rect x="{W - PAD - chip_w}" y="24" width="{chip_w}" height="24" rx="12" fill="none" stroke="{t["accents"][1]}"/>',
        f'<text x="{W - PAD - chip_w / 2:.1f}" y="40" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="{t["accents"][1]}">{esc(f["status"])}</text>',
        f'<text x="{PAD}" y="70" font-family="{FONT}" font-size="14" fill="{t["muted"]}">{esc(f["value"])}</text>',
    ]
    for i, p in enumerate(f["proofs"]):
        y = 108 + i * 24
        out.append(f'<circle cx="{PAD + 4}" cy="{y - 4}" r="3.5" fill="{t["accents"][(i + 1) % 4]}"/>')
        out.append(f'<text x="{PAD + 18}" y="{y}" font-family="{FONT}" font-size="14" fill="{t["text"]}">{esc(p)}</text>')
    x = PAD
    for tag in f["tech"]:
        w = 6.9 * len(tag) + 16
        out.append(f'<rect x="{x:.1f}" y="176" width="{w:.1f}" height="24" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>')
        out.append(f'<text x="{x + w / 2:.1f}" y="192" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{t["muted"]}">{esc(tag)}</text>')
        x += w + 6
    if x - 6 > (582 if style else W - PAD):
        raise GuardError(f"{f['name']}: tech tags run past the card")
    if style:
        out[1:1] = [style]
        out.append(group)
    out.append("</svg>")
    return "\n".join(out) + "\n"


def badge_part(s):
    return quote(s.replace("-", "--").replace("_", "__").replace(" ", "_"), safe="_-")


def card_html(project, f):
    repo, slug, url = project["repo"], project["slug"], f"https://github.com/{project['repo']}"
    rt = project["runtime"]
    alt = card_text(f)
    runtime = (f"https://img.shields.io/badge/{badge_part(rt['label'])}-{badge_part(rt['value'])}-{rt['color']}"
               f"?style=flat&logo={rt['logo']}&logoColor=white")
    return "\n".join([
        '<p align="center">',
        f'  <a href="{url}"><picture>',
        f'    <source media="(prefers-color-scheme: dark)" srcset="assets/project-{slug}-dark.svg">',
        f'    <img src="assets/project-{slug}-light.svg" alt="{esc(alt)}" width="880">',
        "  </picture></a><br>",
        f'  <sup><a href="{url}"><b>{slug}</b></a>: {esc(project["caption"])}</sup><br>',
        f'  <a href="{url}/actions/workflows/{project["workflow"]}"><img src="{url}/actions/workflows/{project["workflow"]}/badge.svg" height="20" alt="{slug} CI status"></a>',
        f'  <img src="https://img.shields.io/github/license/{repo}?style=flat" height="20" alt="{slug} license">',
        f'  <img src="{runtime}" height="20" alt="{slug} runtime: {esc(rt["label"])} {esc(rt["value"])}">',
        "</p>",
    ])


def build(config, src):
    """Return (block, {filename: svg text}, slugs). Raises GuardError on a failed check."""
    cards, files, slugs = [], {}, []
    for project in config["projects"]:
        if project["slug"] not in ALLOWED:
            raise GuardError(f"{project['slug']} is not on the allowlist")
        if project["state"] != "show" or not public_and_licensed(project, src):
            continue
        for p in project["proofs"]:
            reason = run_check(project, p["check"], src)
            if reason:
                raise GuardError(f"{project['slug']}: proof check failed: {reason}")
        for c in (project["runtime"]["check"], project["caption_check"]):
            reason = run_check(project, c, src)
            if reason:
                raise GuardError(f"{project['slug']}: check failed: {reason}")
        f = fields(project, src)
        for theme in ("light", "dark"):
            files[f"project-{project['slug']}-{theme}.svg"] = svg(f, theme)
        cards.append(card_html(project, f))
        slugs.append(project["slug"])
    block = f"## {config['title']}\n\n{config['intro']}\n\n" + "\n\n".join(cards) if cards else ""
    return block, files, slugs


def block_of(text):
    m = re.search(re.escape(START) + r"\n?(.*?)\n?" + re.escape(END), text, re.S)
    return m.group(1) if m else None


def _url_ok(url):
    slugs = "|".join(re.escape(x) for x in ALLOWED)
    return bool(re.fullmatch(rf"https://github\.com/OBOneProtocol/(?:{slugs})(?:/[A-Za-z0-9_./-]*)?", url)
                or re.fullmatch(r"https://img\.shields\.io/[^\s\"'<>]*", url)
                or re.fullmatch(rf"assets/project-(?:{slugs})-(?:light|dark)\.svg", url))


def _alt_patterns(config):
    """Regexes for every alt text the generator can write; {N} is any number."""
    pats = []
    for proj in config["projects"]:
        slug, rt = proj["slug"], proj["runtime"]
        f = fields(proj, Source())
        f["proofs"] = [p["text"] for p in proj["proofs"]]
        card = re.escape(card_text(f)).replace(re.escape("{N}"), r"\d+")
        pats += [card, re.escape(f"{slug} CI status"), re.escape(f"{slug} license"),
                 re.escape(f"{slug} runtime: {rt['label']} {rt['value']}")]
    return [re.compile(x) for x in pats]


def guard_text(block, config):
    """Every visible word and alt text must come from projects.json."""
    ok = {f"## {config['title']}", config["intro"]}
    for proj in config["projects"]:
        ok |= {proj["slug"], f": {proj['caption']}"}
    for alt in re.findall(r'\balt="([^"]*)"', block):
        if not any(p.fullmatch(html.unescape(alt)) for p in _alt_patterns(config)):
            raise GuardError(f"alt text is not from projects.json: {alt[:60]}")
    for line in re.sub(r"<[^>]*>", "\n", block).splitlines():
        if line.strip() and html.unescape(line.strip()) not in ok:
            raise GuardError(f"text is not from projects.json: {line.strip()[:60]}")


def guard(block, config=None):
    """Raise GuardError unless block is a block this script could have made.

    With config (projects.json), also require that all text comes from it."""
    if not block or not block.strip():
        raise GuardError("the projects block is empty")
    if not block.startswith("## "):
        raise GuardError("the projects block has no heading")
    pics = re.findall(r'<img src="assets/project-([a-z0-9-]+)-light\.svg" alt="([^"]+)" width="880">', block)
    if not pics or block.count("<picture>") != len(pics) or block.count("</picture>") != len(pics):
        raise GuardError("the projects block has no well-formed card")
    seen = set()
    for slug, alt in pics:
        if slug not in ALLOWED:
            raise GuardError(f"{slug} is not on the allowlist")
        if slug in seen:
            raise GuardError(f"{slug} appears twice")
        seen.add(slug)
        if f'srcset="assets/project-{slug}-dark.svg"' not in block:
            raise GuardError(f"{slug} has no dark card")
        if not alt.strip():
            raise GuardError(f"{slug} has an empty alt text")
    for tag in re.findall(r"</?\s*([A-Za-z][^\s/>]*)", block):
        if tag.lower() not in TAGS:
            raise GuardError(f"unexpected tag <{tag}>")
    if re.search(r"\]\(|!\[|\]:", block):
        raise GuardError("markdown links and images are not allowed in the projects block")
    for url in re.findall(r'\b(?:src|srcset|href)="([^"]*)"', block):
        if not _url_ok(url):
            raise GuardError(f"unexpected link {url}")
    for url in re.findall(r"https?://[^\s\"'<>]+", block):
        if not _url_ok(url):
            raise GuardError(f"unexpected link {url}")
    if config is not None:
        guard_text(block, config)
    return seen


def render(text, block):
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pat.search(text):
        sys.exit("README has no projects markers")
    return pat.sub(lambda m: f"{START}\n{block}\n{END}", text, count=1)


def check_svgs(files):
    for name, text in files.items():
        if not SVG_NAME.match(name):
            raise GuardError(f"unexpected file name {name}")
        try:
            ET.fromstring(text)
        except ET.ParseError as e:
            raise GuardError(f"{name} does not parse: {e}")


def write_if_changed(path, text):
    old = open(path).read() if os.path.exists(path) else None
    if old == text:
        return False
    with open(path, "w") as f:
        f.write(text)
    return True


def run(readme, block, files, assets, check, config=None):
    guard(block, config)
    check_svgs(files)
    with open(readme) as f:
        text = f.read()
    if block_of(text) is None:
        sys.exit("README has no projects markers")
    new = render(text, block)
    changed = new != text or any(
        not os.path.exists(os.path.join(assets, n)) or open(os.path.join(assets, n)).read() != t
        for n, t in files.items())
    if check:
        return 1 if changed else 0
    os.makedirs(assets, exist_ok=True)
    for n, t in files.items():
        write_if_changed(os.path.join(assets, n), t)
    write_if_changed(readme, new)
    print(f"{readme}: {'updated' if changed else 'unchanged'} ({len(files) // 2} cards)")
    return 0


def main(argv):
    args = list(argv[1:])

    def opt(name):
        if name in args:
            i = args.index(name)
            value = args[i + 1]
            del args[i:i + 2]
            return value

    def flag(name):
        if name in args:
            args.remove(name)
            return True
        return False

    apply_src, fixture, config_path = opt("--apply-block"), opt("--fixture"), opt("--config")
    assets, a_from, a_to = opt("--assets"), opt("--assets-from"), opt("--assets-to")
    check, final = flag("--check"), flag("--final")
    try:
        if apply_src:
            with open(apply_src) as f:
                block = block_of(f.read())
            if block is None:
                sys.exit(f"{apply_src} has no projects markers")
            config = load_config(config_path)
            slugs = guard(block, config)
            files = {}
            for slug in slugs:
                for theme in ("light", "dark"):
                    name = f"project-{slug}-{theme}.svg"
                    with open(os.path.join(a_from, name)) as f:
                        files[name] = f.read()
            if PLACEHOLDER.search(block) and final:
                raise GuardError("placeholder copy is still in the block")
            return run(args[0], block, files, a_to, check, config)
        config = load_config(config_path)
        block, files, _ = build(config, Source(fixture))
        if final and PLACEHOLDER.search(block + json.dumps(config)):
            raise GuardError("placeholder copy is still in projects.json")
        return run(args[0], block, files, assets, check, config)
    except GuardError as e:
        print(f"error: nothing written: {e}", file=sys.stderr)
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error::projects not written: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
