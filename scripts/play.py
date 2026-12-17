#!/usr/bin/env python3
"""Build the playable "Your call" piece: graphics, buttons and the pages they link to.

GitHub runs no scripts in a README, so every choice is a link to a page that
shows the result. All three requests are invented.

usage: play.py ROOT [--check]     --check: exit 1 if a file would change, write nothing
"""
import os
import re
import sys

from impact_card import FONT

START, END = "<!-- play:start -->", "<!-- play:end -->"
W, H = 880, 180
# One look in both GitHub themes: the panels belong to the filmed machine.
BG, EDGE, INK, SOFT = "#050b14", "#6fe0ff", "#e8f7ff", "#9fc3d4"
GO, STOP, WAIT = "#5fe3a1", "#ff7d72", "#ffc061"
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
CSS = ("@keyframes in{from{opacity:0;transform:translateY(8px)}}.in{animation:in .5s both}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, size, fill, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{esc(s)}</text>'


def frame(title, body, edge):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">{esc(title)}</title>'
            f'<style>{CSS}</style><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="3" fill="{edge}"/>{body}</svg>\n')


def ask_svg(c):
    """The request and the three things the AI found, appearing one by one."""
    body = text(32, 56, c["ask"], 37, INK, 700)
    for i, (k, v, _) in enumerate(c["found"]):
        x = 32 + i * 280
        body += (f'<g class="in" style="animation-delay:{.4 + .5 * i:.1f}s"><rect x="{x}" y="84" width="4" height="72" fill="{EDGE}"/>'
                 + text(x + 16, 108, k, 28, SOFT) + text(x + 16, 148, v, 33, INK, 600) + "</g>")
    return frame(alt_ask(c), body, WAIT)


def result_svg(c, pick):
    color = WAIT if pick == "hold" else GO if pick == c["right"] else STOP
    return frame(alt_result(c, pick), text(32, 58, "Approved" if pick == "approve" else "On hold", 37, color, 700)
                 + "".join(text(32, 108 + 42 * i, line, 33, INK, 400, f'class="in" style="animation-delay:{.4 + .3 * i:.1f}s"') for i, line in enumerate(c[pick])), color)


def button_svg(label, kind):
    color, w = {"approve": GO, "hold": WAIT, "next": EDGE}[kind], 200
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="56" viewBox="0 0 {w} 56" role="img" aria-labelledby="t"><title id="t">{label}</title>'
            f'<path d="M12 0H{w}V44L{w - 12} 56H0V12Z" fill="{color}"/>' + text(w / 2, 36, label, 22, "#021019", 700, 'text-anchor="middle"') + "</svg>\n")


def alt_ask(c):
    return f"{c['ask']}. " + " ".join(f"{k}: {v}." for k, v, _ in c["found"]) + " The AI stops here until you decide."


def alt_result(c, pick):
    return f"{c['ask']}: {'approved' if pick == 'approve' else 'on hold'}. " + " ".join(c[pick])


SCENES = {"wait": "A holographic machine comes apart. Its gate is shut and amber, waiting for a decision.",
          "open": "The gate in the machine turns green and opens.",
          "bad": "The gate in the machine turns red and opens.",
          "hold": "The gate in the machine stays shut and amber."}


def film(scene, base):
    return (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{base}machine-{scene}-still.png">'
            f'<img src="{base}machine-{scene}.gif" alt="{SCENES[scene]}" width="880"></picture>')


def img(name, alt, width, base):
    return f'<img src="{base}{name}.svg" alt="{esc(alt)}" width="{width}">'


def ask_block(n, base, pages):
    c = CASES[n - 1]
    evidence = "\n".join(f"- **{k}:** {d}" for k, _, d in c["found"])
    return (f'<p align="center">{film("wait", base)}<br>{img(f"ask-{n}", alt_ask(c), 880, base)}</p>\n\n'
            f'<p align="center"><a href="{pages}{n}-approve.md">{img("btn-approve", "Approve", 160, base)}</a>&nbsp;&nbsp;'
            f'<a href="{pages}{n}-hold.md">{img("btn-hold", "Hold", 160, base)}</a></p>\n\n'
            f"<details>\n<summary><b>Inspect what the AI found first</b></summary>\n\n{evidence}\n\n</details>")


def build():
    files = {}
    for n, c in enumerate(CASES, 1):
        files[f"assets/play/ask-{n}.svg"] = ask_svg(c)
        for p in ("approve", "hold"):
            files[f"assets/play/{n}-{p}.svg"] = result_svg(c, p)
    for k, label in (("approve", "Approve"), ("hold", "Hold"), ("next", "Next request")):
        files[f"assets/play/btn-{k}.svg"] = button_svg(label, k)
    base, home = "../assets/play/", "[Back to my profile](https://github.com/OBOneProtocol)"
    for n, c in enumerate(CASES, 1):
        files[f"play/{n}.md"] = f"# Request {n} of {len(CASES)}\n\n{ask_block(n, base, '')}\n\n{home}\n"
        for p in ("approve", "hold"):
            other = "hold" if p == "approve" else "approve"
            scene = "hold" if p == "hold" else "open" if c["right"] == "approve" else "bad"
            if n < len(CASES):
                after = f'<p align="center"><a href="{n + 1}.md">{img("btn-next", "Next request", 160, base)}</a></p>\n\n[See what {"holding" if other == "hold" else "approving"} it does]({n}-{other}.md) · {home}'
            else:
                after = ("That pause is what I build. [yourcall](https://github.com/OBOneProtocol/yourcall) puts it in front of a coding agent, and "
                         "[tierline](https://github.com/OBOneProtocol/tierline) puts it in a service desk.\n\n"
                         f"[See what {'holding' if other == 'hold' else 'approving'} it does]({n}-{other}.md) · [Play again](1.md) · {home}")
            files[f"play/{n}-{p}.md"] = f'# {"Approved" if p == "approve" else "On hold"}\n\n<p align="center">{film(scene, base)}<br>{img(f"{n}-{p}", alt_result(c, p), 880, base)}</p>\n\n{after}\n'
    block = ("## Your call\n\nAn AI prepared this request and stopped for approval. Approve or hold it; each button opens the result. "
             "The requests are invented. The approval step is real: it's what [yourcall](https://github.com/OBOneProtocol/yourcall) "
             "and [tierline](https://github.com/OBOneProtocol/tierline) do.\n\n"
             + ask_block(1, "assets/play/", "play/"))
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
