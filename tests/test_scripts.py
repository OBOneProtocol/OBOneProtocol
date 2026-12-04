"""Offline tests for the README scripts. All data is made up (tests/fixtures).

Run: python3 -m unittest discover -s tests
"""
import contextlib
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
        self.assertEqual(tiles[3], ("1", "fix in review", "1 authored"))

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
