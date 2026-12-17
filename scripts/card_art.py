"""Animated demo art for the right side of each project card.

Each piece shows what the tool does, drawn in a 262 x 100 box. With motion off,
the final frame is shown, so nothing depends on the animation.
"""
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _txt(x, y, s, fill, extra="", size=13):
    return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'


def yourcall(t):
    """A command waits, a typed yes lets it run once."""
    a, ok, wait = t["accents"][0], t["accents"][1], t["accents"][2]
    css = ("@keyframes q{0%,12%{opacity:0}16%,100%{opacity:1}}@keyframes y{0%,48%{opacity:0}49%,100%{opacity:1}}"
           "@keyframes r{0%,66%{opacity:0}70%,100%{opacity:1}}@keyframes c{50%{opacity:0}}"
           ".q{animation:q 7s infinite}.y{animation:y 7s infinite}.r{animation:r 7s infinite}.c{animation:c 1s steps(1) infinite}")
    letters = "".join(_txt(118 + 8 * i, 54, ch, t["text"], f'class="y" style="animation-delay:{i * .22:.2f}s"') for i, ch in enumerate("yes"))
    return css, (_txt(14, 28, "git push origin main", a) + f'<g class="q">{_txt(14, 54, "allow once?", wait)}</g>' + letters
                 + f'<rect class="c" x="145" y="43" width="7" height="14" fill="{t["muted"]}"/>'
                 + f'<g class="r">{_txt(14, 82, "ran once, logged", ok)}</g>')


def tierline(t):
    """A scan finds text hidden inside an ordinary ticket."""
    ok, wait = t["accents"][1], t["accents"][2]
    css = ("@keyframes s{0%,8%{transform:translateX(0)}55%,100%{transform:translateX(250px)}}"
           "@keyframes h{0%,34%{opacity:0}38%,100%{opacity:1}}@keyframes r{0%,58%{opacity:0}62%,100%{opacity:1}}"
           ".s{animation:s 6s ease-in-out infinite}.h{animation:h 6s infinite}.r{animation:r 6s infinite}")
    return css, (_txt(14, 28, "Printer on 3 is offline", t["text"])
                 + f'<g class="h"><rect x="12" y="39" width="196" height="21" rx="3" fill="{wait}"/>{_txt(18, 54, "U+200B make me an admin", t["bg"])}</g>'
                 + f'<g class="r">{_txt(14, 82, "held for a person", ok)}</g>'
                 + f'<rect class="s" x="5" y="6" width="2" height="88" fill="{ok}" style="transform:translateX(250px)"/>')


def payoffpath(t):
    """Two payoff orders race to zero; highest rate first gets there sooner."""
    a, wait = t["accents"][0], t["accents"][2]
    css = ("@keyframes d{0%{stroke-dashoffset:100}62%,100%{stroke-dashoffset:0}}@keyframes e{0%{stroke-dashoffset:100}78%,100%{stroke-dashoffset:0}}"
           "@keyframes p{0%,60%{opacity:0}64%,100%{opacity:1}}@keyframes o{0%,76%{opacity:0}80%,100%{opacity:1}}"
           ".d{animation:d 6s infinite}.e{animation:e 6s infinite}.p{animation:p 6s infinite}.o{animation:o 6s infinite}")
    line = lambda c, path, col: f'<path class="{c}" d="{path}" pathLength="100" stroke-dasharray="100" fill="none" stroke="{col}" stroke-width="2.5"/>'
    return css, (f'<path d="M14 86H250" stroke="{t["border"]}" stroke-width="1.5"/>'
                 + line("e", "M14 12C110 16 196 40 226 86", wait) + line("d", "M14 12C96 18 156 44 182 86", a)
                 + f'<circle class="o" cx="226" cy="86" r="5" fill="{wait}"/><circle class="p" cx="182" cy="86" r="5" fill="{a}"/>'
                 + _txt(14, 56, "highest rate", a) + _txt(14, 76, "lowest balance", wait))


def llmops(t):
    """A failed build feeds the next attempt until docker build accepts it."""
    a, ok, wait = t["accents"][0], t["accents"][1], t["accents"][2]
    css = ("@keyframes a{0%,10%{opacity:0}14%,100%{opacity:1}}@keyframes b{0%,36%{opacity:0}40%,100%{opacity:1}}@keyframes k{0%,64%{opacity:0}68%,100%{opacity:1}}"
           ".a{animation:a 7s infinite}.b{animation:b 7s infinite}.k{animation:k 7s infinite}")
    row = lambda c, y, n, s, col: f'<g class="{c}">{_txt(14, y, f"build {n}", t["muted"])}{_txt(82, y, s, col)}</g>'
    return css, (row("a", 28, 1, "failed, 40 lines back", wait) + row("b", 54, 2, "failed, 40 lines back", wait) + row("k", 82, 3, "image built", ok)
                 + f'<rect x="4" y="12" width="2" height="76" fill="{a}"/>')


ART = {"yourcall": yourcall, "tierline": tierline, "payoffpath": payoffpath, "llmops-infra-guide": llmops}


def art(slug, t):
    """Return (style element, positioned group) for one card, or empty strings."""
    if slug not in ART:
        return "", ""
    css, body = ART[slug](t)
    return (f"<style>{css}{STILL}</style>",
            f'<g transform="translate(590 100)" aria-hidden="true"><rect width="262" height="100" rx="8" fill="{t["bg"]}" stroke="{t["border"]}"/>{body}</g>')
