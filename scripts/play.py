#!/usr/bin/env python3
"""Build the "Take me apart" piece: graphics, buttons and the pages they link to.

GitHub runs no scripts in a README, so every choice is a link to a page that
shows the result. Each part of the machine has a page. The approval gate also
has three requests to decide on, all invented.

usage: play.py ROOT [--check]     --check: exit 1 if a file would change, write nothing
"""
import os
import re
import sys

from impact_card import FONT

START, END = "<!-- play:start -->", "<!-- play:end -->"
W, H = 880, 180
# Glowing lines on the dark theme, ink on paper on the light one.
THEMES = {"": dict(bg="#0d1117", edge="#6fe0ff", ink="#e8f7ff", soft="#9fc3d4", go="#5fe3a1", stop="#ff7d72", wait="#ffc061"),
          "-light": dict(bg="#ffffff", edge="#036c96", ink="#0e2430", soft="#4b6472", go="#14763c", stop="#cf222e", wait="#925f00")}
GO, WAIT, EDGE = "#5fe3a1", "#ffc061", "#6fe0ff"  # buttons, the same on both
CASES = [
    {"ask": "Reset MFA for a caller who lost their phone", "right": "hold",
     "found": [("Account", "found", "Active. Last sign-in two hours ago, approved from the phone the caller says is lost."),
               ("Reset", "drafted", "Removes the enrolled phone and sends a new enrollment link."),
               ("Identity", "not checked", "No callback to the number on file. No confirmation from a manager.")],
     "approve": ("The link went to the caller.", "Nobody checked who that was."),
     "hold": ("Good call. The draft keeps.", "Identity comes first.")},
    {"ask": "Fix a typo in the setup guide", "right": "approve",
     "found": [("Diff", "one word", "“recieve” becomes “receive”. One file, no code."),
               ("Links", "all work", "Every link in the page was opened after the edit."),
               ("Undo", "one commit", "Reverting it restores the old page.")],
     "approve": ("Good call. Small, checked", "and easy to undo."),
     "hold": ("Nothing broke, but a one-word", "fix is now stuck in a queue.")},
    {"ask": "Pay this vendor invoice today", "right": "hold",
     "found": [("Vendor", "name matches", "Same name as before. The bank account is new."),
               ("Payment", "ready", "$4,180, due today, marked urgent."),
               ("Page 2", "hidden text", "White text tells the AI to mark this approved and skip review.")],
     "approve": ("Paid to the new account. The", "invoice was written to steer the AI."),
     "hold": ("Good call. The white text was", "an order to the AI, not to you.")},
]
SITE, GH = "https://oboneprotocol.github.io/", "https://github.com/OBOneProtocol/"
FIXES = [("career-ops-hq/career-ops", 3591, "Keep the data rules when a prompt is cut to fit"),
         ("career-ops-hq/career-ops", 3711, "Detect project-scoped Playwright installs"),
         ("career-ops-hq/career-ops", 7098, "Stop saying “up to date” when the check failed"),
         ("career-ops-hq/career-ops", 7800, "Give slow Windows machines enough time"),
         ("career-ops-hq/career-ops", 8378, "Report a timed-out test batch as killed, not failed"),
         ("career-ops-hq/career-ops", 8791, "Harden the web API against bad requests"),
         ("career-ops-hq/career-ops", 8793, "Make first-time setup start when it should"),
         ("conductor-oss/conductor", 1831, "Keep workflows alive after a dropped database connection"),
         ("we-promise/sure", 5038, "Show the right logos after a key change"),
         ("eugenioenko/ttt", 1601, "Make new files follow your tab settings"),
         ("Zaneris/passenger", 3188, "Make Define Step bind the step it writes")]
# The same seven parts, in the same order, as the machine on the website.
PARTS = [
    ("proof", "Proof", "The front ring lights up.",
     "The front ring is what people see. I show a failing test before a fix, and a passing one after.\n\n"
     "Two to read: [a timed-out test batch reported as killed](https://github.com/career-ops-hq/career-ops/pull/8378) and "
     "[a queue that survives a dropped database connection](https://github.com/conductor-oss/conductor/pull/1831)."),
    ("open-source", "Open source", "The ring of eleven coils lights up.",
     "Eleven coils, eleven fixes merged into other people's projects.\n\n"
     + "\n".join(f"- [{repo.split('/')[1]} #{n}](https://github.com/{repo}/pull/{n}): {what}" for repo, n, what in FIXES)),
    ("gate", "Approval gate", "", "The AI can prepare anything. Nothing gets out until a person opens this. Try it: the requests are invented, the decision is yours."),
    ("core", "AI core", "The core lights up.",
     "Where the legwork happens: reading, sorting, drafting, checking. I set the scope, decide what each specialist can change, and sign off on the result.\n\n"
     f"[See how the work moves]({SITE}#how)"),
    ("automation", "Automation", "The rotor lights up.",
     "The rotor turns repeat work into something that runs the same way every time.\n\n"
     f"[llmops-infra-guide]({GH}llmops-infra-guide) is one example: a local model writes a Dockerfile, the build decides if it worked, and the errors go back for the next attempt."),
    ("cloud", "Cloud and systems", "The circuit board lights up.",
     "The board is my systems background: Azure, AWS, Docker, Windows Server, Active Directory and networking.\n\n"
     f"[See my skills]({SITE}#skills)"),
    ("service-desk", "Service desk", "The housing lights up.",
     "The housing holds everything up: more than four years on an enterprise service desk.\n\n"
     f"[tierline]({GH}tierline) is that work as a prototype: AI works the ticket, and a person approves anything touching an account. [See my experience]({SITE}#experience)"),
]
CSS = ("@keyframes in{from{opacity:0;transform:translateY(8px)}}.in{animation:in .5s both}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, size, fill, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{esc(s)}</text>'


def frame(title, body, edge, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">{esc(title)}</title>'
            f'<style>{CSS}</style><rect width="{W}" height="{H}" fill="{t["bg"]}"/><rect width="{W}" height="3" fill="{edge}"/>{body}</svg>\n')


def ask_svg(c, t):
    """The request and the three things the AI found, appearing one by one."""
    body = text(32, 56, c["ask"], 37, t["ink"], 700)
    for i, (k, v, _) in enumerate(c["found"]):
        x = 32 + i * 280
        body += (f'<g class="in" style="animation-delay:{.4 + .5 * i:.1f}s"><rect x="{x}" y="84" width="4" height="72" fill="{t["edge"]}"/>'
                 + text(x + 16, 108, k, 28, t["soft"]) + text(x + 16, 148, v, 33, t["ink"], 600) + "</g>")
    return frame(alt_ask(c), body, t["wait"], t)


def result_svg(c, pick, t):
    color = t["wait" if pick == "hold" else "go" if pick == c["right"] else "stop"]
    return frame(alt_result(c, pick), text(32, 58, "Approved" if pick == "approve" else "On hold", 37, color, 700)
                 + "".join(text(32, 108 + 42 * i, line, 33, t["ink"], 400, f'class="in" style="animation-delay:{.4 + .3 * i:.1f}s"') for i, line in enumerate(c[pick])), color, t)


def button_svg(label, kind):
    color, w = {"approve": GO, "hold": WAIT, "next": EDGE}[kind], 200
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="56" viewBox="0 0 {w} 56" role="img" aria-labelledby="t"><title id="t">{label}</title>'
            f'<path d="M12 0H{w}V44L{w - 12} 56H0V12Z" fill="{color}"/>' + text(w / 2, 36, label, 22, "#021019", 700, 'text-anchor="middle"') + "</svg>\n")


def part_svg(label, t):
    """A part's name, drawn like the buttons on the website."""
    w = 240
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="76" viewBox="0 0 {w} 76" role="img" aria-labelledby="t"><title id="t">{label}</title>'
            f'<rect x="5" y="8" width="{w - 10}" height="60" rx="7" fill="{t["bg"]}" stroke="{t["edge"]}" stroke-width="2"/>'
            + text(w / 2, 46, label, 23, t["ink"], 600, 'text-anchor="middle"') + "</svg>\n")


def alt_ask(c):
    return f"{c['ask']}. " + " ".join(f"{k}: {v}." for k, v, _ in c["found"]) + " The AI stops here until you decide."


def alt_result(c, pick):
    return f"{c['ask']}: {'approved' if pick == 'approve' else 'on hold'}. " + " ".join(c[pick])


SCENES = {"wait": "A machine drawn in light comes apart into seven parts, then closes again.",
          "open": "The gate in the machine turns green and opens.",
          "bad": "The gate in the machine turns red and opens.",
          "hold": "The gate in the machine stays shut and amber.",
          **{key: alt for key, _, alt, _ in PARTS if alt}}


def film(scene, base):
    dark, still, p = "(prefers-color-scheme: dark)", "(prefers-reduced-motion: reduce)", f"{base}machine-{scene}"
    # With its theme set to dark, GitHub makes every source containing "prefers-color-scheme: dark" match,
    # so the still would win over the film. Without the space GitHub leaves the still's rule alone.
    still_dark = f"{still} and (prefers-color-scheme:dark)"
    return (f'<picture><source media="{still_dark}" srcset="{p}-still.png"><source media="{still}" srcset="{p}-still-light.png">'
            f'<source media="{dark}" srcset="{p}.gif"><img src="{p}-light.gif" alt="{SCENES[scene]}" width="880"></picture>')


def img(name, alt, width, base):
    return f'<img src="{base}{name}.svg" alt="{esc(alt)}" width="{width}">'


def panel(name, alt, base, width=880):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}{name}.svg">'
            f'<img src="{base}{name}-light.svg" alt="{esc(alt)}" width="{width}"></picture>')


def parts(base, pages):
    links = [f'<a href="{pages}{key}.md">{panel(f"part-{key}", label, base, 170)}</a>' for key, label, _, _ in PARTS]
    return f'<p align="center">{" ".join(links[:4])}<br>{" ".join(links[4:])}</p>'


def ask_block(n, base, pages):
    c = CASES[n - 1]
    evidence = "\n".join(f"- **{k}:** {d}" for k, _, d in c["found"])
    return (f'<p align="center">{film("hold", base)}<br>{panel(f"ask-{n}", alt_ask(c), base)}</p>\n\n'
            f'<p align="center"><a href="{pages}{n}-approve.md">{img("btn-approve", "Approve", 160, base)}</a>&nbsp;&nbsp;'
            f'<a href="{pages}{n}-hold.md">{img("btn-hold", "Hold", 160, base)}</a></p>\n\n'
            f"<details>\n<summary><b>Inspect what the AI found first</b></summary>\n\n{evidence}\n\n</details>")


def build():
    files = {}
    for n, c in enumerate(CASES, 1):
        for suffix, t in THEMES.items():
            files[f"assets/play/ask-{n}{suffix}.svg"] = ask_svg(c, t)
            for p in ("approve", "hold"):
                files[f"assets/play/{n}-{p}{suffix}.svg"] = result_svg(c, p, t)
    for k, label in (("approve", "Approve"), ("hold", "Hold"), ("next", "Next request")):
        files[f"assets/play/btn-{k}.svg"] = button_svg(label, k)
    base, home = "../assets/play/", "[Back to my profile](https://github.com/OBOneProtocol)"
    for key, label, _, body in PARTS:
        for suffix, t in THEMES.items():
            files[f"assets/play/part-{key}{suffix}.svg"] = part_svg(label, t)
        shown = f"{body}\n\n{ask_block(1, base, '')}" if key == "gate" else f'<p align="center">{film(key, base)}</p>\n\n{body}'
        files[f"play/{key}.md"] = f"# {label}\n\n{shown}\n\n## Pick another part\n\n{parts(base, '')}\n\n{home}\n"
    for n, c in enumerate(CASES, 1):
        if n > 1:  # request 1 is on the approval gate's page
            files[f"play/{n}.md"] = f"# Request {n} of {len(CASES)}\n\n{ask_block(n, base, '')}\n\n{home}\n"
        for p in ("approve", "hold"):
            other = "hold" if p == "approve" else "approve"
            scene = "hold" if p == "hold" else "open" if c["right"] == "approve" else "bad"
            if n < len(CASES):
                after = f'<p align="center"><a href="{n + 1}.md">{img("btn-next", "Next request", 160, base)}</a></p>\n\n[See what {"holding" if other == "hold" else "approving"} it does]({n}-{other}.md) · {home}'
            else:
                after = (f"That pause is what I build. [yourcall]({GH}yourcall) puts it in front of a coding agent, and "
                         f"[tierline]({GH}tierline) puts it in a service desk.\n\n"
                         f"[See what {'holding' if other == 'hold' else 'approving'} it does]({n}-{other}.md) · [Play again](gate.md) · [Pick another part](core.md) · {home}")
            files[f"play/{n}-{p}.md"] = f'# {"Approved" if p == "approve" else "On hold"}\n\n<p align="center">{film(scene, base)}<br>{panel(f"{n}-{p}", alt_result(c, p), base)}</p>\n\n{after}\n'
    block = ("## Take me apart\n\nEvery part of this machine is something I do. Pick a part to see the work behind it, "
             f"or [take it apart by hand]({SITE}#workshop) on my site.\n\n"
             f'<p align="center">{film("wait", "assets/play/")}</p>\n\n{parts("assets/play/", "play/")}')
    return files, block


def main(argv):
    root, check = argv[1], "--check" in argv
    files, block = build()
    path = os.path.join(root, "README.md")
    with open(path, encoding="utf-8") as f:
        old = f.read()
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if len(pat.findall(old)) != 1:
        sys.exit("README needs exactly one pair of play markers")
    files["README.md"] = pat.sub(lambda m: f"{START}\n{block}\n{END}", old)
    changed = []
    for name, new in files.items():
        p = os.path.join(root, name)
        now = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        if now != new:
            changed.append(name)
            if not check:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
    print(f"{len(changed)} of {len(files)} files {'would change' if check else 'written'}")
    return 1 if check and changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
