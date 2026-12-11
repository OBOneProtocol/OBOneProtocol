#!/usr/bin/env python3
"""Rebuild the upstream contributions table in README.md from live GitHub data.

Finds my merged and open pull requests in repos I don't own, adds the
co-authored PRs listed in contributions.json, and rewrites the block between
<!-- contributions:start --> and <!-- contributions:end -->. Closed-unmerged
PRs never appear. Star counts and PR states are live shields.io badges, so
the markdown only changes when the set of PRs or their status changes.

A PR with no line in contributions.json gets neutral text and a warning,
never its raw title. Before writing, a guard refuses a table that is empty or
malformed, or that loses a merged row (open rows may drop: a PR closed
without merging leaves the table). The block records its merged PRs in an
HTML comment so the next run can check that. A short report of what changed
is printed and never blocks the write.

usage: contributions.py LOGIN README [--check] [--fixture FILE] [--config FILE]
       contributions.py --apply-block SOURCE_README README
       contributions.py --check-neutral N README
  --check        exit 1 if README would change, write nothing
  --fixture      answer API calls from a JSON file instead of GitHub (offline)
  --config       use this contributions.json instead of the one next to the script
  --apply-block  copy only the contributions block from SOURCE_README into
                 README, after the same guard; no network
  --check-neutral  no network: count the rows in README's table that still show
                 the neutral text. Any merged row with it fails; so do more than
                 N open or co-authored rows. Exit 1 on failure, with the keys.
Exit 2 means the guard refused the new table and nothing was written.
Needs the gh CLI with a token (GH_TOKEN in CI) unless --fixture is given.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "<!-- contributions:start -->", "<!-- contributions:end -->"
RANK = {"merged": 0, "coauthored": 1, "open": 2}
NEUTRAL = "Details in the pull request."
MERGED_RE = re.compile(r"<!-- merged:([^>]*?)-->")
ROW_RE = re.compile(r"<tr>(.*?)</tr>", re.S)
PR_LINK_RE = re.compile(r'<a href="https://github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)"><b>#(\d+)</b></a>')
CELL_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
HEADER = ('<tr><th align="left">Project</th><th align="left">Pull request</th>'
          '<th align="left">What changed for users</th></tr>')


class GuardError(Exception):
    """The new table must not replace the old one."""


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning::{msg}")


def gh(*args):
    out = subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def fixture_api(path):
    """An offline stand-in for gh(): answers the three calls collect() makes."""
    with open(path) as f:
        data = json.load(f)

    def api(*args):
        if "search/issues" in args:
            q = next(a for a in args if a.startswith("q="))
            state = "is:merged" if "is:merged" in q else "is:open"
            return {"items": data["search"].get(state, [])}
        endpoint = args[0]
        m = re.fullmatch(r"repos/([^/]+/[^/]+)/pulls/(\d+)", endpoint)
        if m:
            return data["pulls"][f"{m[1]}#{m[2]}"]
        m = re.fullmatch(r"repos/([^/]+/[^/]+)", endpoint)
        if m:
            return data["repos"][m[1]]
        raise KeyError(f"fixture has no answer for {args}")

    return api


def load_config(path=None):
    with open(path or os.path.join(HERE, "contributions.json")) as f:
        return json.load(f)


def search(login, state, api=gh):
    q = f"author:{login} type:pr {state} -user:{login}"
    data = api("-X", "GET", "search/issues", "-f", f"q={q}", "-f", "per_page=100")
    rows = []
    for it in data["items"]:
        repo = it["repository_url"].split("/repos/", 1)[1]
        rows.append({
            "repo": repo, "number": it["number"], "title": it["title"],
            "url": it["html_url"],
            "date": (it.get("pull_request") or {}).get("merged_at") or it["created_at"],
        })
    return rows


def collect(login, config=None, api=gh):
    """Return (prs, stars). Each PR: repo, number, url, status, impact, from_pr."""
    if config is None:
        config = load_config()
    prs = []
    for state, status in (("is:merged", "merged"), ("is:open", "open")):
        for p in search(login, state, api):
            p["status"] = status
            prs.append(p)
    for co in config.get("coauthored", []):
        repo, num = co["pr"].split("#")
        pr = api(f"repos/{repo}/pulls/{num}")
        if pr["state"] == "closed" and not pr.get("merged_at"):
            continue  # folded PR was closed without merging: nothing to show
        prs.append({
            "repo": repo, "number": int(num), "title": pr["title"], "url": pr["html_url"],
            "date": pr.get("merged_at") or pr["created_at"],
            "status": "coauthored", "merged": bool(pr.get("merged_at")),
            "from_pr": co.get("mine"),
        })
    lines = config.get("prs", {})
    for p in prs:
        key = f"{p['repo']}#{p['number']}"
        if lines.get(key):
            p["impact"] = lines[key]
        else:
            p["impact"] = NEUTRAL
            warn(f"{key} has no line in contributions.json; showing neutral text until one is added")
    stars = {r: api(f"repos/{r}")["stargazers_count"] for r in dict.fromkeys(p["repo"] for p in prs)}
    return prs, stars


def is_merged(p):
    return p["status"] == "merged" or (p["status"] == "coauthored" and bool(p.get("merged")))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(prs, stars, notes):
    by_repo = {}
    for p in prs:
        by_repo.setdefault(p["repo"], []).append(p)
    for rows in by_repo.values():
        rows.sort(key=lambda p: (RANK[p["status"]], -_ts(p["date"])))
    order = sorted(by_repo, key=lambda r: (min(RANK[p["status"]] for p in by_repo[r]), -stars[r]))

    merged = sorted(f"{p['repo']}#{p['number']}" for p in prs if is_merged(p))
    out = [f"<!-- merged: {' '.join(merged)} -->", "<table>", HEADER]
    for repo in order:
        owner, name = repo.split("/")
        rows = by_repo[repo]
        note = notes.get(repo)
        project = (
            f'<img src="https://github.com/{owner}.png?size=40" width="20" height="20" alt="{owner} avatar">'
            f' <a href="https://github.com/{repo}"><b>{name}</b></a><br>'
            f'<img src="https://img.shields.io/github/stars/{repo}?style=flat&label=stars&logo=github&color=555"'
            f' height="20" alt="{name} GitHub stars">'
            + (f"<br><sub>{esc(note)}</sub>" if note else "")
        )
        for i, p in enumerate(rows):
            n = p["number"]
            badge = (f'<img src="https://img.shields.io/github/pulls/detail/state/{repo}/{n}?style=flat&label=PR"'
                     f' height="20" alt="PR #{n} live state">')
            cell = f'<a href="{p["url"]}"><b>#{n}</b></a><br>{badge}'
            if p["status"] == "coauthored":
                mine = p.get("from_pr") or ""
                mine_n = mine.split("#")[1] if "#" in mine else ""
                cell += "<br><sub>co-author" + (
                    f', from my <a href="https://github.com/{repo}/pull/{mine_n}">#{mine_n}</a>' if mine_n else "") + "</sub>"
            tds = []
            if i == 0:
                span = f' rowspan="{len(rows)}"' if len(rows) > 1 else ""
                tds.append(f'<td{span} valign="top">{project}</td>')
            tds.append(f'<td valign="top" nowrap>{cell}</td>')
            tds.append(f'<td valign="top">{esc(p["impact"])}</td>')
            out.append("<tr>" + "".join(tds) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


def _ts(iso):
    return int(re.sub(r"\D", "", iso)[:14] or 0)


def block_of(readme_text):
    """The text between the markers, or None if the markers are missing."""
    m = re.search(re.escape(START) + r"\n?(.*?)\n?" + re.escape(END), readme_text, re.S)
    return m.group(1) if m else None


def parse_block(block):
    """Read a generated block back: ({'repo#n': impact text}, merged set or None).

    The merged set is None when the block predates the merged record.
    Raises GuardError when the block isn't a table this script could have made.
    """
    if not block or "<table>" not in block or "</table>" not in block:
        raise GuardError("no <table> in the contributions block")
    body = block[block.index("<table>"):block.rindex("</table>")]
    rows = ROW_RE.findall(body)
    if not rows or "<th" not in rows[0]:
        raise GuardError("the table has no header row")
    found = {}
    for i, row in enumerate(rows[1:], start=1):
        link = PR_LINK_RE.search(row)
        if not link or link.group(2) != link.group(3):
            raise GuardError(f"row {i} has no pull request link")
        cells = CELL_RE.findall(row)
        if len(cells) not in (2, 3) or not cells[-1].strip():
            raise GuardError(f"row {i} ({link.group(1)}#{link.group(2)}) has no 'what changed' text")
        key = f"{link.group(1)}#{link.group(2)}"
        if key in found:
            raise GuardError(f"{key} appears twice")
        found[key] = cells[-1].strip()
    m = MERGED_RE.search(block)
    merged = set(m.group(1).split()) if m else None
    return found, merged


def guard(old_block, new_block, prs=None):
    """Raise GuardError if new_block must not replace old_block.

    Blocks: an empty or malformed new table, a row count that doesn't match
    the PRs collected, or a merged PR that was in the old table and is gone or
    no longer marked merged. Open PRs may drop. Returns a list of warnings.
    """
    new_rows, new_merged = parse_block(new_block)
    if not new_rows:
        raise GuardError("the new table is empty")
    if new_merged is None:
        raise GuardError("the new table has no merged record")
    unknown = new_merged - set(new_rows)
    if unknown:
        raise GuardError(f"merged record lists PRs that have no row: {', '.join(sorted(unknown))}")
    if prs is not None and len(new_rows) != len(prs):
        raise GuardError(f"the new table has {len(new_rows)} rows for {len(prs)} pull requests")
    notes = []
    try:
        _, old_merged = parse_block(old_block)
    except GuardError as e:
        notes.append(f"current table can't be read ({e}); the merged-row check is skipped this run")
        return notes
    if old_merged is None:
        notes.append("current table has no merged record yet; the merged-row check starts next run")
        return notes
    lost = old_merged - new_merged
    if lost:
        raise GuardError(f"merged rows would disappear: {', '.join(sorted(lost))}")
    return notes


def report(old_block, new_block):
    """What changed between two blocks, one line each. Never raises."""
    try:
        new_rows, new_merged = parse_block(new_block)
    except GuardError:
        return ["the new table can't be read"]
    try:
        old_rows, old_merged = parse_block(old_block)
    except GuardError:
        old_rows, old_merged = {}, None
    lines = []
    for key in new_rows.keys() - old_rows.keys():
        lines.append(f"added {key}" + (" (merged)" if key in new_merged else ""))
    for key in old_rows.keys() - new_rows.keys():
        lines.append(f"removed {key}")
    for key in new_rows.keys() & old_rows.keys():
        if old_merged is not None and key in new_merged and key not in old_merged:
            lines.append(f"merged {key}")
        if new_rows[key] != old_rows[key]:
            lines.append(f"new text for {key}")
    return sorted(lines) or ["no row changes"]


def neutral_rows(block):
    """Keys of rows showing the neutral text, as (merged, not_merged) sorted lists."""
    rows, merged = parse_block(block)
    merged = merged or set()
    hit = [k for k, text in rows.items() if text == esc(NEUTRAL)]
    return sorted(k for k in hit if k in merged), sorted(k for k in hit if k not in merged)


def check_neutral(readme, allowed):
    """Exit code: 1 if a merged row is neutral or more than `allowed` others are."""
    with open(readme) as f:
        block = block_of(f.read())
    if block is None:
        sys.exit(f"{readme} has no contributions markers")
    try:
        merged, other = neutral_rows(block)
    except GuardError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"neutral rows: {len(merged)} merged, {len(other)} open (allowed {allowed})")
    for key in other:
        print(f"  open, no line yet: {key}")
    for key in merged:
        print(f"  merged, no line: {key}")
    if merged or len(other) > allowed:
        print("error: add a line to contributions.json for these PRs", file=sys.stderr)
        return 1
    return 0


def render(readme_text, block):
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pat.search(readme_text):
        sys.exit("README has no contributions markers")
    return pat.sub(lambda m: f"{START}\n{block}\n{END}", readme_text, count=1)


def publish_report(lines):
    print("contributions table changes:")
    for line in lines:
        print(f"  - {line}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a") as f:
                f.write("### Contributions table\n\n" + "".join(f"- {l}\n" for l in lines) + "\n")
        except OSError:
            pass


def update(readme, block, prs=None, check=False):
    """Guard, report and write. Returns the process exit code."""
    with open(readme) as f:
        text = f.read()
    old_block = block_of(text)
    if old_block is None:
        sys.exit("README has no contributions markers")
    try:
        for note in guard(old_block, block, prs):
            warn(note)
    except GuardError as e:
        print(f"error: README not written: {e}", file=sys.stderr)
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error::README not written: {e}")
        return 2
    try:
        publish_report(report(old_block, block))
    except Exception as e:  # the report must never stop the update
        warn(f"change report failed: {e}")
    new = render(text, block)
    if check:
        return 0 if new == text else 1
    if new != text:
        with open(readme, "w") as f:
            f.write(new)
    print(f"{readme}: {'updated' if new != text else 'unchanged'}")
    return 0


def main(argv):
    args = list(argv[1:])

    def opt(name):
        if name in args:
            i = args.index(name)
            value = args[i + 1]
            del args[i:i + 2]
            return value
        return None

    neutral_max = opt("--check-neutral")
    if neutral_max is not None:
        try:
            limit = int(neutral_max)
            if limit < 0:
                raise ValueError
        except ValueError:
            sys.exit("--check-neutral takes a number of rows, 0 or more")
        return check_neutral(args[0], limit)

    apply_src = opt("--apply-block")
    fixture = opt("--fixture")
    config_path = opt("--config")
    check = "--check" in args
    if check:
        args.remove("--check")

    if apply_src:
        readme = args[0]
        with open(apply_src) as f:
            block = block_of(f.read())
        if block is None:
            sys.exit(f"{apply_src} has no contributions markers")
        return update(readme, block, check=check)

    login, readme = args[0], args[1]
    config = load_config(config_path)
    api = fixture_api(fixture) if fixture else gh
    prs, stars = collect(login, config, api)
    block = table(prs, stars, config.get("notes", {}))
    code = update(readme, block, prs, check=check)
    counts = {s: sum(p["status"] == s for p in prs) for s in RANK}
    print(f"pull requests: {counts}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
