"""Offline tests for the README scripts. All data is made up (tests/fixtures).

Run: python3 -m unittest discover -s tests
"""
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import contributions as c  # noqa: E402
import impact_card  # noqa: E402
import projects_card as pc  # noqa: E402
import snake_frame  # noqa: E402

GITHUB = os.path.join(FIX, "github.json")
CONFIG = os.path.join(FIX, "contributions.json")
README_TEMPLATE = "# Profile\n\nIntro.\n\n{start}\nold\n{end}\n\n## After\n"


def quiet(fn, *args, **kwargs):
    """Run fn with stdout and stderr captured; return (result, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        result = fn(*args, **kwargs)
    return result, out.getvalue(), err.getvalue()


def fixture_prs():
    (prs, stars), _, err = quiet(c.collect, "someone", c.load_config(CONFIG), c.fixture_api(GITHUB))
    return prs, stars, err


def fixture_block():
    prs, stars, _ = fixture_prs()
    return c.table(prs, stars, c.load_config(CONFIG)["notes"])


def replace_merged_record(block, keys):
    return c.MERGED_RE.sub(f"<!-- merged: {' '.join(keys)} -->", block)


def drop_row(block, key):
    repo, n = key.split("#")
    return "\n".join(l for l in block.split("\n") if f"github.com/{repo}/pull/{n}\"><b>" not in l)


class Collect(unittest.TestCase):
    def test_unmapped_pr_gets_neutral_text_and_a_warning(self):
        prs, _, err = fixture_prs()
        open_pr = next(p for p in prs if p["number"] == 20)
        self.assertEqual(open_pr["impact"], c.NEUTRAL)
        self.assertIn("example-org/widget#20", err)
        self.assertNotIn("raw commit title", c.table(prs, fixture_prs()[1], {}))

    def test_mapped_prs_use_the_config_line(self):
        prs, _, err = fixture_prs()
        line = {f"{p['repo']}#{p['number']}": p["impact"] for p in prs}
        self.assertEqual(line["example-org/widget#12"], "Stale cache keys are dropped on reload.")
        self.assertNotIn("widget#12", err)

    def test_coauthored_closed_unmerged_is_skipped(self):
        prs, _, _ = fixture_prs()
        keys = {f"{p['repo']}#{p['number']}" for p in prs}
        self.assertIn("sample-labs/browser#40", keys)
        self.assertNotIn("sample-labs/browser#41", keys)

    def test_fixture_api_refuses_unknown_calls(self):
        with self.assertRaises(KeyError):
            c.fixture_api(GITHUB)("users/nobody")


class Table(unittest.TestCase):
    def setUp(self):
        self.block = fixture_block()
        self.rows, self.merged = c.parse_block(self.block)

    def test_one_row_per_pr_and_merged_record(self):
        self.assertEqual(len(self.rows), 5)
        self.assertEqual(self.merged, {"example-org/widget#12", "example-org/widget#15",
                                       "sample-labs/parser#7", "sample-labs/browser#40"})

    def test_repos_with_merged_work_come_first_then_by_stars(self):
        order = re.findall(r'<a href="https://github.com/([\w-]+/[\w-]+)"><b>', self.block)
        self.assertEqual(order, ["example-org/widget", "sample-labs/parser", "sample-labs/browser"])

    def test_text_is_escaped(self):
        self.assertIn("Inline &lt;b&gt; tags &amp; entities", self.block)
        self.assertIn("Made-up note &amp; &lt;markup&gt;.", self.block)
        self.assertNotIn("<markup>", self.block)

    def test_coauthor_cell_links_my_pr(self):
        self.assertIn('co-author, from my <a href="https://github.com/sample-labs/browser/pull/33">#33</a>',
                      self.block)


class Guard(unittest.TestCase):
    def setUp(self):
        self.prs, _, _ = fixture_prs()
        self.block = fixture_block()

    def test_same_table_passes(self):
        self.assertEqual(c.guard(self.block, self.block, self.prs), [])

    def test_empty_table_blocks(self):
        empty = c.table([], {}, {})
        with self.assertRaisesRegex(c.GuardError, "empty"):
            c.guard(self.block, empty)

    def test_missing_table_blocks(self):
        for bad in ("", "nothing here", "<!-- merged: -->"):
            with self.assertRaises(c.GuardError):
                c.guard(self.block, bad)

    def test_row_without_pr_link_blocks(self):
        bad = self.block.replace('"><b>#15</b></a>', '"><b>#16</b></a>')
        with self.assertRaisesRegex(c.GuardError, "pull request link"):
            c.guard(self.block, bad)

    def test_row_without_text_blocks(self):
        bad = self.block.replace("Stale cache keys are dropped on reload.", "")
        with self.assertRaisesRegex(c.GuardError, "what changed"):
            c.guard(self.block, bad)

    def test_missing_merged_record_blocks(self):
        with self.assertRaisesRegex(c.GuardError, "merged record"):
            c.guard(self.block, c.MERGED_RE.sub("", self.block))

    def test_row_count_must_match_the_prs(self):
        with self.assertRaisesRegex(c.GuardError, "rows for"):
            c.guard(self.block, self.block, self.prs[:-1])

    def test_lost_merged_row_blocks(self):
        new = drop_row(self.block, "example-org/widget#12")
        new = replace_merged_record(new, ["example-org/widget#15", "sample-labs/parser#7",
                                          "sample-labs/browser#40"])
        with self.assertRaisesRegex(c.GuardError, "example-org/widget#12"):
            c.guard(self.block, new)

    def test_merged_row_that_loses_its_status_blocks(self):
        new = replace_merged_record(self.block, ["example-org/widget#15", "sample-labs/parser#7",
                                                 "sample-labs/browser#40"])
        with self.assertRaisesRegex(c.GuardError, "disappear"):
            c.guard(self.block, new)

    def test_open_row_may_drop(self):
        new = drop_row(self.block, "example-org/widget#20")
        self.assertEqual(c.guard(self.block, new), [])

    def test_old_table_without_record_is_allowed_with_a_note(self):
        legacy = c.MERGED_RE.sub("", self.block)
        notes = c.guard(legacy, self.block, self.prs)
        self.assertTrue(any("starts next run" in n for n in notes))

    def test_unreadable_old_table_is_allowed_with_a_note(self):
        notes = c.guard("old", self.block, self.prs)
        self.assertTrue(any("skipped" in n for n in notes))


class Report(unittest.TestCase):
    def setUp(self):
        self.block = fixture_block()

    def test_no_changes(self):
        self.assertEqual(c.report(self.block, self.block), ["no row changes"])

    def test_added_removed_merged_and_new_text(self):
        old = drop_row(self.block, "sample-labs/parser#7")
        old = replace_merged_record(old, ["example-org/widget#15", "sample-labs/browser#40"])
        old = old.replace("A failed write no longer leaks a file handle.", "Older text.")
        old += "\n" + self.block.split("\n")[-2].replace("/20", "/99").replace("#20", "#99")
        lines = c.report(old, self.block)
        self.assertIn("added sample-labs/parser#7 (merged)", lines)
        self.assertIn("merged example-org/widget#12", lines)
        self.assertIn("new text for example-org/widget#15", lines)

    def test_never_raises_on_garbage(self):
        self.assertEqual(c.report("x", "y"), ["the new table can't be read"])
        self.assertTrue(c.report(None, self.block))


class Main(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.readme = os.path.join(self.tmp, "README.md")
        with open(self.readme, "w") as f:
            f.write(README_TEMPLATE.format(start=c.START, end=c.END))
        self.base = ["contributions.py", "someone", self.readme, "--fixture", GITHUB, "--config", CONFIG]

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def read(self):
        with open(self.readme) as f:
            return f.read()

    def test_writes_then_is_stable(self):
        code, _, _ = quiet(c.main, self.base)
        self.assertEqual(code, 0)
        first = self.read()
        self.assertIn("example-org/widget/pull/12", first)
        self.assertTrue(first.startswith("# Profile\n\nIntro.\n\n"))
        self.assertTrue(first.endswith(f"{c.END}\n\n## After\n"))
        code, _, _ = quiet(c.main, self.base)
        self.assertEqual((code, self.read()), (0, first))
        code, _, _ = quiet(c.main, self.base + ["--check"])
        self.assertEqual(code, 0)

    def test_check_reports_a_pending_change_without_writing(self):
        before = self.read()
        code, _, _ = quiet(c.main, self.base + ["--check"])
        self.assertEqual((code, self.read()), (1, before))

    def test_guard_failure_writes_nothing(self):
        quiet(c.main, self.base)
        good = self.read()
        with open(GITHUB) as f:
            data = json.load(f)
        data["search"]["is:merged"] = data["search"]["is:merged"][1:]  # widget#12 vanishes
        shrunk = os.path.join(self.tmp, "github.json")
        with open(shrunk, "w") as f:
            json.dump(data, f)
        argv = self.base[:]
        argv[argv.index(GITHUB)] = shrunk
        code, _, err = quiet(c.main, argv)
        self.assertEqual(code, 2)
        self.assertIn("example-org/widget#12", err)
        self.assertEqual(self.read(), good)

    def test_open_pr_closing_still_updates(self):
        quiet(c.main, self.base)
        with open(GITHUB) as f:
            data = json.load(f)
        data["search"]["is:open"] = []
        shrunk = os.path.join(self.tmp, "github.json")
        with open(shrunk, "w") as f:
            json.dump(data, f)
        argv = self.base[:]
        argv[argv.index(GITHUB)] = shrunk
        code, out, _ = quiet(c.main, argv)
        self.assertEqual(code, 0)
        self.assertIn("removed example-org/widget#20", out)
        self.assertNotIn("widget/pull/20", self.read())

    def test_apply_block_copies_only_the_block(self):
        source = os.path.join(self.tmp, "built.md")
        with open(source, "w") as f:
            f.write(f"# Something else entirely\n{c.START}\n{fixture_block()}\n{c.END}\ntrailing\n")
        code, _, _ = quiet(c.main, ["contributions.py", "--apply-block", source, self.readme])
        self.assertEqual(code, 0)
        text = self.read()
        self.assertTrue(text.startswith("# Profile\n\nIntro.\n\n"))
        self.assertNotIn("Something else", text)
        self.assertNotIn("trailing", text)
        self.assertEqual(c.block_of(text), fixture_block())

    def test_apply_block_refuses_a_bad_block(self):
        source = os.path.join(self.tmp, "built.md")
        with open(source, "w") as f:
            f.write(f"{c.START}\n<table></table>\n{c.END}\n")
        before = self.read()
        code, _, _ = quiet(c.main, ["contributions.py", "--apply-block", source, self.readme])
        self.assertEqual((code, self.read()), (2, before))


class NeutralCheck(unittest.TestCase):
    """--check-neutral reads the README block only: no network, no config."""

    def readme(self, impacts, merged):
        prs = [{"repo": "o/r", "number": n, "title": "t", "url": f"https://github.com/o/r/pull/{n}",
                "date": "2026-01-01T00:00:00Z", "status": "merged" if f"o/r#{n}" in merged else "open",
                "impact": text} for n, text in impacts.items()]
        block = c.table(prs, {"o/r": 1}, {})
        path = os.path.join(tempfile.mkdtemp(), "README.md")
        self.addCleanup(shutil.rmtree, os.path.dirname(path))
        with open(path, "w") as f:
            f.write(README_TEMPLATE.format(start=c.START, end=c.END).replace("old", block))
        return path

    def run_check(self, path, n):
        return quiet(c.main, ["contributions.py", "--check-neutral", str(n), path])

    def test_line_is_used_when_present_and_neutral_otherwise(self):
        prs, _, _ = fixture_prs()
        text = c.table(prs, fixture_prs()[1], {})
        self.assertIn("Stale cache keys are dropped on reload.", text)
        self.assertIn(c.NEUTRAL, text)

    def test_passes_when_open_rows_are_within_the_allowance(self):
        path = self.readme({1: "A real line.", 2: c.NEUTRAL, 3: c.NEUTRAL}, merged={"o/r#1"})
        code, out, _ = self.run_check(path, 2)
        self.assertEqual(code, 0)
        self.assertIn("o/r#2", out)

    def test_fails_above_the_allowance(self):
        path = self.readme({1: c.NEUTRAL, 2: c.NEUTRAL, 3: c.NEUTRAL}, merged=set())
        self.assertEqual(self.run_check(path, 2)[0], 1)
        self.assertEqual(self.run_check(path, 3)[0], 0)

    def test_a_neutral_merged_row_always_fails(self):
        path = self.readme({1: c.NEUTRAL, 2: "A real line."}, merged={"o/r#1"})
        code, out, _ = self.run_check(path, 99)
        self.assertEqual(code, 1)
        self.assertIn("merged, no line: o/r#1", out)

    def test_rejects_a_bad_limit(self):
        with self.assertRaises(SystemExit):
            quiet(c.main, ["contributions.py", "--check-neutral", "many", "README.md"])


class RealConfig(unittest.TestCase):
    """The live config: every PR line is written text, never a commit title."""

    def test_lines(self):
        config = c.load_config()
        self.assertIn("career-ops-hq/career-ops#8378", config["prs"])
        for key, line in config["prs"].items():
            self.assertRegex(key, r"^[\w.-]+/[\w.-]+#\d+$")
            self.assertTrue(line.strip(), key)
            self.assertNotRegex(line, r"^\w+(\([^)]*\))?!?: ", f"{key} reads like a commit title")
        for co in config.get("coauthored", []):
            self.assertIn(co["pr"], config["prs"])


class ImpactCard(unittest.TestCase):
    def test_stats_from_fixture(self):
        prs, stars, _ = fixture_prs()
        tiles = impact_card.stats(prs, stars)
        self.assertEqual(tiles[0][:2], ("4", "upstream PRs merged"))
        self.assertEqual(tiles[1][0], "3")
        self.assertEqual(tiles[2][0], "26K")  # 1200 + 300 + 25000
        self.assertEqual(tiles[3], ("1", "fix in review", "open upstream"))

    def test_short_numbers(self):
        self.assertEqual([impact_card.short(n) for n in (999, 1000, 1500, 12345)],
                         ["999", "1K", "1.5K", "12K"])

    def test_main_writes_valid_svg_offline(self):
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "card.svg")
            quiet(impact_card.main, ["impact_card.py", "someone", "dark", out, "--fixture", GITHUB, "--config", CONFIG])
            root = ET.parse(out).getroot()
            self.assertTrue(root.tag.endswith("svg"))
            self.assertIn("upstream PRs merged", ET.tostring(root, encoding="unicode"))
        finally:
            shutil.rmtree(tmp)


class SnakeFrame(unittest.TestCase):
    def setUp(self):
        self.total, self.weeks = snake_frame.load_calendar(os.path.join(FIX, "calendar.json"))
        with open(os.path.join(FIX, "snake.svg")) as f:
            self.svg = f.read()

    def test_calendar(self):
        self.assertEqual(self.total, 1234)
        self.assertEqual(self.weeks[0], date(2026, 1, 4))

    def test_month_labels(self):
        self.assertEqual(snake_frame.month_labels(self.weeks, 12), [(0, "Jan"), (4, "Feb"), (8, "Mar")])

    def test_hold_stretches_keyframes(self):
        css = snake_frame.stretch_keyframes("@keyframes a{0%{x:1}50%{x:2}100%{x:3}}b{d:1000ms}", 1000, 3000)
        self.assertEqual(css, "@keyframes a{0%,75.00%{x:1}87.50%{x:2}100.00%{x:3}}b{d:4000ms}")

    def test_frame_adds_labels_and_parses(self):
        out = snake_frame.frame(self.svg, "dark", self.total, self.weeks)
        self.assertIn("1,234 contributions in the last year", out)
        for word in ("Jan", "Mon", "Less", "More"):
            self.assertIn(f">{word}</text>", out)
        self.assertIn("--cs:#d2a8ff;", out)
        self.assertIn("4000ms", out)
        self.assertIn(f'viewBox="{snake_frame.VB_X} {snake_frame.VB_Y}', out)
        ET.fromstring(out)

    def test_main_refuses_to_frame_twice(self):
        tmp = tempfile.mkdtemp()
        try:
            path = os.path.join(tmp, "snake.svg")
            shutil.copy(os.path.join(FIX, "snake.svg"), path)
            cal = os.path.join(FIX, "calendar.json")
            quiet(snake_frame.main, ["snake_frame.py", cal, path, "light"])
            with self.assertRaises(SystemExit):
                quiet(snake_frame.main, ["snake_frame.py", cal, path, "light"])
        finally:
            shutil.rmtree(tmp)


PROJECTS_FIX = os.path.join(FIX, "projects_gh.json")
# Internal names are never written out here: only sha256 digests of the lowercased
# terms. The flag marks terms that are also ordinary words, matched only when upper case.
DENY_DIGESTS = {
    "480eb94d42ae9ffb647d8dd3cba6934f2ae388139910cdb2f1768023bb3147c4": False,
    "a39be28ab5e2b16889335d272b59da404e3cad1db877f8b536a23e2292cc3094": False,
    "56681010b753e1abe52c449d0aab291b28f1808a3a91b6baeaa726883baad4b0": True,
    "7fad9e0b48ce88608850be02c813654f5bf422b7257b77fbba8f43b02dfa14d0": False,
    "64897576f4fc55beb6937f39cbf5ea4f4dda3e79acedaff392403870b6ce833d": False,
    "71b41d6dd48dc58eba8f5cf9edf30fef6597fdf285a521bb8fcbad4b3d50887d": False,
    "c24e634b4715c17c726b3e994d7727ddfa39d2b9ccfcaedb2fc17a6e3b16ae6c": False,
    "5424626b932a2ff9d191f0982447a979fddd8b4be251e924370cb66900df018e": True,
    "63114a1e2c04058ef47bf4cac577d02657a33628f7362fdd5255a75f238beae0": False,
}
DENY = [r"co-authored-by", r"generated with", r"ai-generated", r"\bAI (wrote|built|made)\b",
        r"[\w.+-]+@[\w-]+\.\w+", r"/Users/", r"~/", r"C:\\"]


def denied_terms(text, digests=DENY_DIGESTS):
    """Words, and every run of words inside a hyphenated token, whose digest is denied."""
    hits = []
    for tok in re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", text):
        parts = tok.split("-")
        for i in range(len(parts)):
            for j in range(i + 1, len(parts) + 1):
                cand = "-".join(parts[i:j])
                upper_only = digests.get(hashlib.sha256(cand.lower().encode()).hexdigest())
                if upper_only is not None and (not upper_only or cand.isupper()):
                    hits.append(cand)
    return hits


def slurp(path):
    with open(path) as f:
        return f.read()


def project_source(**changes):
    """A Source over the fixture, with repos/counts/files overridden in memory."""
    with open(PROJECTS_FIX) as f:
        data = json.load(f)
    for key, value in changes.items():
        data[key].update(value)
    path = tempfile.NamedTemporaryFile("w", delete=False, suffix=".json")
    json.dump(data, path)
    path.close()
    return pc.Source(path.name), path.name


class ProjectsCard(unittest.TestCase):
    def setUp(self):
        self.cfg = pc.load_config()
        self.src = pc.Source(PROJECTS_FIX)
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def build(self, cfg=None, src=None):
        return pc.build(cfg or self.cfg, src or self.src)

    def readme(self, body="old", name="README.md"):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write(f"# P\n\n{pc.START}\n{body}\n{pc.END}\n\n## After\n")
        return path

    def test_svg_parses_in_both_themes_with_name_and_proofs(self):
        _, files, slugs = self.build()
        self.assertEqual(slugs, ["llmops-infra-guide", "tierline", "payoffpath", "yourcall"])
        for slug in slugs:
            proj = next(p for p in self.cfg["projects"] if p["slug"] == slug)
            f = pc.fields(proj, self.src)
            for theme in ("light", "dark"):
                root = ET.fromstring(files[f"project-{slug}-{theme}.svg"])
                text = "".join(root.itertext())
                self.assertIn(slug, text)
                for proof in f["proofs"]:
                    self.assertIn(proof, text)
                self.assertEqual(len(f["proofs"]), 3)

    def test_themes_come_from_impact_card(self):
        self.assertIs(pc.THEMES, impact_card.THEMES)
        _, files, _ = self.build()
        self.assertIn(impact_card.THEMES["dark"]["tile"], files["project-tierline-dark.svg"])
        self.assertIn(impact_card.THEMES["light"]["tile"], files["project-tierline-light.svg"])

    def test_counts_come_from_fixture_not_text(self):
        src, _ = project_source(counts={"tierline": 7, "llmops-infra-guide": 321})
        block, files, _ = self.build(src=src)
        self.assertIn("7 tests on Node 22 and 24", files["project-tierline-light.svg"])
        self.assertIn("321 offline tests", files["project-llmops-infra-guide-light.svg"])
        self.assertIn("7 tests on Node 22", block)
        for proj in self.cfg["projects"]:
            self.assertTrue(any("{N}" in p["text"] for p in proj["proofs"]), proj["slug"])

    def test_alt_equals_card_text(self):
        block, files, _ = self.build()
        for proj in self.cfg["projects"]:
            slug = proj["slug"]
            text = pc.card_text(pc.fields(proj, self.src))
            alt = re.search(rf'<img src="assets/project-{slug}-light\.svg" alt="([^"]+)"', block)[1]
            self.assertEqual(alt, pc.esc(text))
            for theme in ("light", "dark"):
                title = ET.fromstring(files[f"project-{slug}-{theme}.svg"]).find("{http://www.w3.org/2000/svg}title")
                self.assertEqual(title.text, text)

    def test_text_fit_caps(self):
        for proj in self.cfg["projects"]:
            f = pc.fields(proj, pc.Source(PROJECTS_FIX))
            pc.check_fit(f)
            self.assertLessEqual(len(f["value"]), 90)
            self.assertTrue(all(len(p) <= 70 for p in f["proofs"]))
        # the copy sized {N} at 3 digits for llmops and 2 for tierline: check live-size headroom
        for slug, big in (("llmops-infra-guide", 9999), ("tierline", 9999), ("payoffpath", 999)):
            src, _ = project_source(counts={slug: big})
            proj = next(p for p in self.cfg["projects"] if p["slug"] == slug)
            pc.check_fit(pc.fields(proj, src))
        long = dict(pc.fields(self.cfg["projects"][0], self.src))
        for key, value in (("value", "x" * 91), ("proofs", ["a", "b", "y" * 71]),
                           ("tech", ["t"] * 6)):
            with self.assertRaises(pc.GuardError):
                pc.check_fit({**long, key: value})
        with self.assertRaises(pc.GuardError):
            pc.svg({**long, "tech": ["a-very-long-technology-name"] * 5}, "dark")

    def test_private_missing_or_hold_emits_nothing(self):
        for repos in ({"OBOneProtocol/tierline": {"visibility": "PRIVATE", "licenseInfo": None}},
                      {"OBOneProtocol/tierline": {"visibility": "PUBLIC", "licenseInfo": None}},
                      {"OBOneProtocol/tierline": None}):
            src, _ = project_source(repos=repos)
            block, files, slugs = self.build(src=src)
            self.assertEqual(slugs, ["llmops-infra-guide", "payoffpath", "yourcall"])
            self.assertNotIn("tierline", block)
            self.assertFalse([n for n in files if "tierline" in n])
        cfg = json.loads(json.dumps(self.cfg))
        cfg["projects"][1]["state"] = "hold"
        block, files, slugs = self.build(cfg)
        self.assertEqual(slugs, ["llmops-infra-guide", "payoffpath", "yourcall"])
        self.assertNotIn("github.com/OBOneProtocol/tierline", block)
        cfg["projects"][0]["state"] = "hold"
        cfg["projects"][2]["state"] = "hold"
        cfg["projects"][3]["state"] = "hold"
        block, files, slugs = self.build(cfg)
        self.assertEqual((block, files, slugs), ("", {}, []))
        with self.assertRaises(pc.GuardError):
            pc.guard(block)

    def test_failed_proof_check_stops_the_run(self):
        src, _ = project_source(files={"OBOneProtocol/tierline:src/privileged.js": "nothing here"})
        with self.assertRaises(pc.GuardError):
            self.build(src=src)

    def test_denylist(self):
        block, files, _ = self.build()
        corpus = [block, json.dumps(self.cfg), *files.values()]
        for text in corpus:
            self.assertEqual(denied_terms(text), [])
            for pat in DENY:
                self.assertIsNone(re.search(pat, text, re.I), f"denylisted {pat!r}")
        # a planted hit must trip the same scan
        planted = block + " Generated with a tool"
        self.assertTrue(any(re.search(p, planted, re.I) for p in DENY))

    def test_denylist_catches_a_planted_term(self):
        word = "zzdummyterm"  # harmless; its digest is added only here, at runtime
        digests = {**DENY_DIGESTS, hashlib.sha256(word.encode()).hexdigest(): False}
        block, _, _ = self.build()
        self.assertEqual(denied_terms(block, digests), [])
        self.assertEqual(denied_terms(block + f" see {word.upper()}.", digests), [word.upper()])
        self.assertEqual(denied_terms(block + f" my-{word}-x", digests), [word])
        self.assertEqual(denied_terms(f"a {word}b c", digests), [])
        # case-sensitive entries only match upper case
        flagged = {hashlib.sha256(word.encode()).hexdigest(): True}
        self.assertEqual(denied_terms(f"{word} {word.upper()}", flagged), [word.upper()])

    def test_allowlist(self):
        for proj in self.cfg["projects"]:
            self.assertIn(proj["slug"], pc.ALLOWED)
            self.assertEqual(proj["repo"], f"OBOneProtocol/{proj['slug']}")
        self.assertEqual(set(pc.ALLOWED), {"llmops-infra-guide", "tierline", "payoffpath", "yourcall"})
        cfg = json.loads(json.dumps(self.cfg))
        cfg["projects"][0]["slug"] = "not-on-the-list"
        with self.assertRaises(pc.GuardError):
            self.build(cfg)
        block, _, _ = self.build()
        with self.assertRaises(pc.GuardError):
            pc.guard(block.replace("https://github.com/OBOneProtocol/", "https://example.com/"))

    def test_guard_refuses_injected_content(self):
        block, _, _ = self.build()
        cfg = self.cfg
        pc.guard(block, cfg)  # the real block passes the strict check
        link = "[click](https://example.com/x)"
        image = "![x](https://example.com/p.png)"
        for bad in (block + "\n" + link, block + "\n" + image,
                    block.replace("</p>", f'<a href="https://example.com/">x</a></p>', 1),
                    block.replace("</p>", '<img src="https://example.com/p.png" alt="x"></p>', 1),
                    block.replace("</p>", "<script>x</script></p>", 1),
                    block.replace("</p>", "<iframe src=\"assets/x\"></iframe></p>", 1),
                    block.replace("<br>", "<br><div>hi</div>", 1)):
            with self.assertRaises(pc.GuardError, msg=bad[-80:]):
                pc.guard(bad)
        for bad in (block.replace("</p>", "Buy now</p>", 1),
                    block.replace("Small tools", "Other tools", 1)):
            pc.guard(bad)  # shape alone cannot tell
            with self.assertRaises(pc.GuardError):
                pc.guard(bad, cfg)
        alt = re.search(r'alt="([^"]+)" width="880"', block).group(1)
        with self.assertRaises(pc.GuardError):
            pc.guard(block.replace(alt, alt + " extra", 1), cfg)

    def test_round_trip_and_guard(self):
        block, files, _ = self.build()
        path, assets = self.readme(), os.path.join(self.tmp, "assets")
        self.assertEqual(quiet(pc.run, path, block, files, assets, False)[0], 0)
        first = slurp(path)
        self.assertEqual(pc.block_of(first), block)
        self.assertEqual(quiet(pc.run, path, block, files, assets, False)[0], 0)
        self.assertEqual(slurp(path), first)
        self.assertEqual(pc.run(path, block, files, assets, True), 0)
        for bad in ("", "  \n", "no heading", "## T\n\nno cards"):
            with self.assertRaises(pc.GuardError):
                pc.guard(bad)
        with self.assertRaises(pc.GuardError):
            pc.guard(block.replace("</picture>", "", 1))
        self.assertEqual(slurp(path), first)

    def test_main_refuses_without_writing(self):
        path = self.readme()
        before = slurp(path)
        src, fixture = project_source(repos={"OBOneProtocol/llmops-infra-guide": {"visibility": "PRIVATE"},
                                             "OBOneProtocol/tierline": {"visibility": "PRIVATE"},
                                             "OBOneProtocol/payoffpath": {"visibility": "PRIVATE"},
                                             "OBOneProtocol/yourcall": {"visibility": "PRIVATE"}})
        code, _, err = quiet(pc.main, ["x", path, "--assets", os.path.join(self.tmp, "a"), "--fixture", fixture])
        self.assertEqual(code, 2)
        self.assertEqual(slurp(path), before)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "a")))

    def test_final_refuses_placeholders(self):
        cfg = json.loads(json.dumps(self.cfg))
        cfg["projects"][0]["value"] = "{{VALUE_LINE}}"
        cfgfile = os.path.join(self.tmp, "p.json")
        with open(cfgfile, "w") as fh:
            json.dump(cfg, fh)
        path = self.readme()
        argv = ["x", path, "--assets", os.path.join(self.tmp, "a"), "--fixture", PROJECTS_FIX, "--config", cfgfile]
        self.assertEqual(quiet(pc.main, argv + ["--final"])[0], 2)
        self.assertEqual(quiet(pc.main, argv)[0], 0)

    def test_apply_block_copies_only_named_cards(self):
        block, files, _ = self.build()
        src_readme, dest = self.readme(block), self.readme(name="dest.md")
        build_assets, out_assets = os.path.join(self.tmp, "ba"), os.path.join(self.tmp, "oa")
        os.makedirs(build_assets)
        for n, t in files.items():
            with open(os.path.join(build_assets, n), "w") as fh:
                fh.write(t)
        with open(os.path.join(build_assets, "project-evil-light.svg"), "w") as fh:
            fh.write("<svg/>")
        argv = ["x", "--apply-block", src_readme, dest, "--assets-from", build_assets, "--assets-to", out_assets]
        self.assertEqual(quiet(pc.main, argv)[0], 0)
        self.assertEqual(sorted(os.listdir(out_assets)), sorted(files))
        self.assertEqual(pc.block_of(slurp(dest)), block)

    def test_real_config(self):
        self.assertTrue(self.cfg["title"].strip() and self.cfg["intro"].strip())
        for proj in self.cfg["projects"]:
            self.assertEqual(len(proj["proofs"]), 3, proj["slug"])
            for p in proj["proofs"]:
                self.assertIn(p["check"]["type"], ("text", "count"), proj["slug"])
                if p["check"]["type"] == "text":
                    self.assertTrue(p["check"]["path"] and p["check"]["contains"])
                else:
                    self.assertIn("{N}", p["text"])
                    self.assertTrue(p["check"]["command"] and p["check"]["value"] > 0)
            self.assertIn(proj["state"], ("show", "hold"))
            self.assertTrue(proj["license"] and proj["workflow"].endswith(".yml"))
        block, _, _ = self.build()
        for proj in self.cfg["projects"]:
            repo, wf = proj["repo"], proj["workflow"]
            self.assertIn(f"https://github.com/{repo}/actions/workflows/{wf}/badge.svg", block)
            self.assertIn(f"https://img.shields.io/github/license/{repo}", block)
        self.assertEqual(block.count('height="20"'), 4 * 3)
        self.assertEqual(block.count("<picture>"), 4)

    def test_readme_block_matches_generator(self):
        with open(os.path.join(ROOT, "README.md")) as f:
            text = f.read()
        pc.guard(pc.block_of(text))
        self.assertLess(text.index(pc.START), text.index("## Upstream contributions"))
        self.assertNotIn("## My own work", text)
        for slug in pc.guard(pc.block_of(text)):
            for theme in ("light", "dark"):
                self.assertTrue(os.path.exists(os.path.join(ROOT, "assets", f"project-{slug}-{theme}.svg")))


class CommitMsgHook(unittest.TestCase):
    HOOK = os.path.join(ROOT, "scripts", "hooks", "commit-msg")

    def run_hook(self, message):
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
            f.write(message)
        try:
            return subprocess.run(["sh", self.HOOK, f.name], capture_output=True, text=True).returncode
        finally:
            os.unlink(f.name)

    def test_rejects_tool_credit(self):
        for msg in ("Fix\n\nCo-authored-by: Copilot <1+Copilot@users.noreply.github.com>\n",
                    "Fix\n\nco-authored-by: Claude <noreply@anthropic.com>\n",
                    "Fix\n\nAssisted-by: ChatGPT\n",
                    "Fix\n\n\U0001f916 Generated with [Claude Code](https://example.com)\n",
                    "Fix\n\nGenerated by AI\n"):
            self.assertEqual(self.run_hook(msg), 1, msg)

    def test_allows_normal_messages(self):
        for msg in ("Fix the cache\n",
                    "Fix\n\nCo-authored-by: Jane Doe <jane@example.com>\n",
                    "Regenerated with cursor pagination fixes\n",
                    "Fix\n\n# Co-authored-by: Copilot (a comment git strips)\n",
                    "Fix\n# ------------------------ >8 ------------------------\n"
                    "Co-authored-by: Copilot\n"):
            self.assertEqual(self.run_hook(msg), 0, msg)


if __name__ == "__main__":
    unittest.main()
