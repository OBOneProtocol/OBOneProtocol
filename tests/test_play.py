"""The playable piece: pages are current, links resolve, every path ends somewhere."""
import os
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import play  # noqa: E402


class PlayTest(unittest.TestCase):
    def setUp(self):
        self.files, self.block = play.build()

    def test_committed_files_are_current(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "play.py"), ROOT, "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_local_link_resolves(self):
        pages = {"README.md": self.block, **{k: v for k, v in self.files.items() if k.endswith(".md")}}
        for name, body in pages.items():
            for url in re.findall(r'(?:href|src|srcset)="([^"]+)"|\]\(([^)]+)\)', body):
                url = url[0] or url[1]
                if not url.startswith("https://"):
                    target = os.path.normpath(os.path.join(os.path.dirname(name), url))
                    self.assertTrue(target in self.files or os.path.isfile(os.path.join(ROOT, target)), f"{name} links to {url}")

    def test_every_request_can_be_finished(self):
        for n in range(1, len(play.CASES) + 1):
            for pick in ("approve", "hold"):
                self.assertIn(f"{n}-{pick}.md", self.files["play/gate.md" if n == 1 else f"play/{n}.md"])
                self.assertIn("Back to my profile", self.files[f"play/{n}-{pick}.md"])

    def test_every_part_has_a_page_and_is_reachable(self):
        self.assertEqual(len(play.PARTS), 7)
        for key, label, _, _ in play.PARTS:
            self.assertIn(f'href="play/{key}.md"', self.block)
            self.assertTrue(self.files[f"play/{key}.md"].startswith(f"# {label}\n"))

    def test_film_matches_the_decision(self):
        """Green opens only for a right approval, red for a wrong one; holding never opens."""
        for n, c in enumerate(play.CASES, 1):
            want = "machine-open.gif" if c["right"] == "approve" else "machine-bad.gif"
            self.assertIn(want, self.files[f"play/{n}-approve.md"])
            self.assertIn("machine-hold.gif", self.files[f"play/{n}-hold.md"])

    def test_github_dark_theme_plays_the_film(self):
        """GitHub's dark theme forces on every source matching this text; only the film may match."""
        for scene in play.SCENES:
            media = re.findall(r'<source media="([^"]+)" srcset="([^"]+)"', play.film(scene, ""))
            forced = [src for rule, src in media if "prefers-color-scheme: dark" in rule]
            self.assertEqual(forced, [f"machine-{scene}.gif"])

    def test_graphics_parse_and_run_no_code(self):
        for name, body in self.files.items():
            if name.endswith(".svg"):
                ET.fromstring(body)
                self.assertNotRegex(body, r"<script|<image|<foreignObject|https?://(?!www\.w3\.org)")
                self.assertIn("prefers-reduced-motion", body) if "@keyframes" in body else None


if __name__ == "__main__":
    unittest.main()
