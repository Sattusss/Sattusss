#!/usr/bin/env python3
"""Build the animated SVGs used by README.md. Standard library only.

    python3 scripts/build_assets.py

GitHub shows README images through <img>, where an SVG may animate (SMIL) but cannot run
scripts or load web fonts. So every text run is pinned to a monospace grid with textLength:
the typing reveals line up with the characters whatever monospace font the viewer has.
"""
from __future__ import annotations

import math
import os
import random
import re
from xml.sax.saxutils import escape

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
C = {
    "bg": "#0d1117", "chrome": "#161b22", "border": "#30363d", "line": "#1f242c",
    "text": "#c9d1d9", "bright": "#f0f6fc", "dim": "#8b949e", "faint": "#6e7681",
    "green": "#7ee787", "blue": "#79c0ff", "teal": "#2dd4bf", "violet": "#d2a8ff",
    "red": "#ff7b72", "orange": "#ffa657", "string": "#a5d6ff",
}
VIRIDIS = ["#440154", "#482475", "#414487", "#355f8d", "#2a788e", "#21918c",
           "#22a884", "#44bf70", "#7ad151", "#bddf26", "#fde725"]


# ----------------------------------------------------------------- helpers
def viridis(v: float) -> str:
    v = min(max(v, 0.0), 1.0) * (len(VIRIDIS) - 1)
    i = min(int(v), len(VIRIDIS) - 2)
    f = v - i
    a, b = VIRIDIS[i], VIRIDIS[i + 1]
    rgb = [round(int(a[k:k + 2], 16) * (1 - f) + int(b[k:k + 2], 16) * f) for k in (1, 3, 5)]
    return "#" + "".join(f"{c:02x}" for c in rgb)


def tokens(s: str):
    """Split a line into (column, text) runs without whitespace, so nothing depends on how a
    renderer treats spaces; each run is placed at its own column."""
    return [(m.start(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", s)]


def run(x, y, col, s, fill, size, cw, weight=None, style=None):
    attrs = [f'x="{x + col * cw:.1f}"', f'y="{y:.1f}"', f'fill="{fill}"', f'font-size="{size}"',
             f'textLength="{len(s) * cw:.1f}"', 'lengthAdjust="spacingAndGlyphs"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if style:
        attrs.append(f'font-style="{style}"')
    return f'<text {" ".join(attrs)}>{escape(s)}</text>'


def line(x, y, s, fill, size, cw, col0=0, weight=None):
    return "".join(run(x, y, col0 + c, t, fill, size, cw, weight) for c, t in tokens(s))


def fade(start, inner, dur=0.35, attrs=""):
    return (f'<g opacity="0"{attrs}><animate attributeName="opacity" from="0" to="1" '
            f'begin="{start:.2f}s" dur="{dur:.2f}s" fill="freeze"/>{inner}</g>')


class Typer:
    """Typing reveal: a clip rectangle grows one character at a time while a block cursor moves."""

    def __init__(self):
        self.defs: list[str] = []
        self.n = 0

    def __call__(self, x, y, s, fill, size, cw, start, per_char, col0=0, weight=None):
        self.n += 1
        uid = f"type{self.n}"
        n = len(s)
        dur = n * per_char
        x1 = x + col0 * cw
        keys = ";".join(f"{k / n:.4f}" for k in range(n + 1))
        widths = ";".join(f"{k * cw:.1f}" for k in range(n + 1))
        xs = ";".join(f"{x1 + k * cw:.1f}" for k in range(n + 1))
        self.defs.append(
            f'<clipPath id="{uid}"><rect x="{x1:.1f}" y="{y - size:.1f}" width="0" height="{size * 1.5:.1f}">'
            f'<animate attributeName="width" values="{widths}" keyTimes="{keys}" calcMode="discrete" '
            f'begin="{start:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>')
        body = f'<g clip-path="url(#{uid})">{line(x, y, s, fill, size, cw, col0, weight)}</g>'
        cursor = (
            f'<rect x="{x1:.1f}" y="{y - size * 0.82:.1f}" width="{cw * 0.62:.1f}" height="{size * 1.02:.1f}" '
            f'fill="{C["text"]}" visibility="hidden">'
            f'<set attributeName="visibility" to="visible" begin="{start:.2f}s"/>'
            f'<animate attributeName="x" values="{xs}" keyTimes="{keys}" calcMode="discrete" '
            f'begin="{start:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
            f'<set attributeName="visibility" to="hidden" begin="{start + dur + 0.2:.2f}s"/></rect>')
        return body + cursor, start + dur


def window(w, h, title, tabs=None):
    """A dark terminal/editor window with traffic lights."""
    out = [
        f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="16" fill="{C["bg"]}" stroke="{C["border"]}" stroke-width="1.5"/>',
        f'<path d="M8 56V24a16 16 0 0 1 16-16h{w - 48}a16 16 0 0 1 16 16v32z" fill="{C["chrome"]}"/>',
        f'<line x1="8" y1="56" x2="{w - 8}" y2="56" stroke="{C["border"]}" stroke-width="1.5"/>',
        '<circle cx="40" cy="32" r="7" fill="#ff5f57"/><circle cx="64" cy="32" r="7" fill="#febc2e"/>'
        '<circle cx="88" cy="32" r="7" fill="#28c840"/>',
    ]
    if tabs:
        x = 116
        for i, name in enumerate(tabs):
            tw = 30 + len(name) * 9
            if i == 0:
                out.append(f'<path d="M{x} 56V22a6 6 0 0 1 6-6h{tw - 12}a6 6 0 0 1 6 6v34z" fill="{C["bg"]}"/>')
                out.append(f'<rect x="{x}" y="16" width="{tw}" height="2" fill="{C["teal"]}"/>')
            out.append(run(x + 15, 42, 0, name, C["bright"] if i == 0 else C["dim"], 15, 9))
            x += tw + 6
    else:
        out.append(f'<text x="{w / 2:.0f}" y="38" fill="{C["dim"]}" font-size="15" text-anchor="middle">{escape(title)}</text>')
    return "".join(out)


def svg(w, h, title, desc, defs, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t d" font-family="{MONO}">'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
        f'<defs>{"".join(defs)}</defs>{body}</svg>\n')


# ----------------------------------------------------------------- header: terminal
def header() -> str:
    W, H = 1200, 516
    size, cw, x0 = 21, 12.6, 46
    typer = Typer()
    body = [window(W, H, "satyam@greater-tokyo: ~/research")]
    defs = [
        '<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#2dd4bf"/>'
        '<stop offset=".5" stop-color="#79c0ff"/><stop offset="1" stop-color="#d2a8ff"/></linearGradient>',
        '<linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="46" x2="522" y1="0" y2="0">'
        '<stop offset="0" stop-color="#2dd4bf"/><stop offset=".55" stop-color="#79c0ff"/>'
        '<stop offset="1" stop-color="#d2a8ff"/></linearGradient>',
    ]

    def prompt(y, start):
        p = run(x0, y, 0, "➜", C["green"], size, cw, "700") + run(x0, y, 3, "~", C["blue"], size, cw, "700")
        return p if start == 0 else fade(start, p, 0.01)

    # whoami
    y = 100
    body.append(prompt(y, 0))
    t, end = typer(x0, y, "whoami", C["bright"], size, cw, 0.5, 0.07, col0=5)
    body.append(t)
    body.append(fade(end + 0.15, run(x0, 146, 0, "Satyam Tiwari", "url(#name)", 34, 20.4, "800")))
    role = (run(x0, 182, 0, "Senior AI Research Engineer", C["bright"], 19, 11.4, "600")
            + line(x0, 182, "·  Greater Tokyo, Japan  ·  open to India", C["dim"], 19, 11.4, col0=29))
    body.append(fade(end + 0.4, role))

    # cat focus.txt
    y = 226
    s = 1.8
    body.append(prompt(y, s - 0.05))
    t, end = typer(x0, y, "cat focus.txt", C["bright"], size, cw, s, 0.05, col0=5)
    body.append(t)
    focus = [("speech recognition", C["teal"]), ("audio-visual ASR", C["blue"]), ("LLM agents", C["violet"]),
             ("RAG", C["green"]), ("research → production", C["orange"])]
    col, start = 0, end + 0.15
    for i, (word, color) in enumerate(focus):
        piece = run(x0, 262, col, word, color, size, cw, "600")
        if i < len(focus) - 1:
            piece += run(x0, 262, col + len(word) + 1, "·", C["faint"], size, cw)
        body.append(fade(start + i * 0.14, piece))
        col += len(word) + 3

    # python transcribe.py
    y = 306
    s = 3.55
    body.append(prompt(y, s - 0.05))
    t, end = typer(x0, y, "python transcribe.py --target-speaker meeting.mp4", C["bright"], size, cw, s, 0.032, col0=5)
    body.append(t)
    band = end + 0.15

    # waveform: speech-like syllables, each bar breathing at its own pace
    rng = random.Random(11)
    sylls = [(0.07, .05, .5), (0.19, .06, .95), (0.31, .05, .7), (0.45, .07, 1.0),
             (0.6, .05, .62), (0.73, .06, .9), (0.88, .05, .55)]

    def env(u):
        return min(1.0, 0.07 + sum(h * math.exp(-((u - c) / w) ** 2) for c, w, h in sylls))

    n, xl, xr, cy, amp = 52, 46, 522, 358, 31
    pitch = (xr - xl) / n
    bw = pitch * 0.56
    bars = []
    for i in range(n):
        a = env((i + .5) / n) * (0.72 + 0.28 * rng.random())
        hs = [max(3.0, 2 * amp * a * f) for f in (0.45, 1.0, 0.68, 0.94, 0.52, 0.86, 0.45)]
        dur = 1.0 + rng.random() * 0.8
        x = xl + i * pitch + (pitch - bw) / 2
        hv = ";".join(f"{h:.1f}" for h in hs)
        yv = ";".join(f"{cy - h / 2:.1f}" for h in hs)
        b0 = band + i * 0.012
        bars.append(
            f'<rect x="{x:.1f}" y="{cy - hs[0] / 2:.1f}" width="{bw:.1f}" height="{hs[0]:.1f}" rx="{bw / 2:.1f}">'
            f'<animate attributeName="height" values="{hv}" begin="{b0:.2f}s" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{yv}" begin="{b0:.2f}s" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
    body.append(fade(band, f'<g fill="url(#wave)">{"".join(bars)}</g>', 0.3))

    # log-mel spectrogram, revealed left to right behind a playhead
    sx, sw, cols, rows, top = 550, 606, 38, 8, 324
    cpw, rh = sw / cols, 68 / rows
    cells = []
    for c in range(cols):
        u = (c + .5) / cols
        e = env(u)
        f2 = 3.1 + 1.3 * math.sin(2 * math.pi * (u * 2.2 + .1))
        for r in range(rows):  # r = 0 is the top row (high frequency)
            v = e * (0.95 * math.exp(-((r - 6.3) / 1.3) ** 2) + 0.7 * math.exp(-((r - f2) / 0.9) ** 2) + 0.18)
            v = v + 0.07 * rng.random()
            cells.append(f'<rect x="{sx + c * cpw:.1f}" y="{top + r * rh:.1f}" width="{cpw - 1.4:.1f}" '
                         f'height="{rh - 1.4:.1f}" rx="1.5" fill="{viridis(v)}"/>')
    reveal = band + 0.15
    defs.append(f'<clipPath id="spec"><rect x="{sx}" y="{top - 4}" width="0" height="80">'
                f'<animate attributeName="width" values="0;{sw}" begin="{reveal:.2f}s" dur="1.8s" fill="freeze"/>'
                f'</rect></clipPath>')
    body.append(f'<g clip-path="url(#spec)">{"".join(cells)}</g>')
    body.append(
        f'<line x1="{sx}" y1="{top - 6}" x2="{sx}" y2="{top + 74}" stroke="{C["bright"]}" stroke-width="2" opacity="0">'
        f'<set attributeName="opacity" to=".85" begin="{reveal:.2f}s"/>'
        f'<animate attributeName="x1" values="{sx};{sx + sw}" begin="{reveal:.2f}s" dur="1.8s" fill="freeze"/>'
        f'<animate attributeName="x2" values="{sx};{sx + sw}" begin="{reveal:.2f}s" dur="1.8s" fill="freeze"/>'
        f'<animate attributeName="opacity" to="0" begin="{reveal + 1.8:.2f}s" dur=".3s" fill="freeze"/></line>')
    caps = (line(x0, 412, "16 kHz audio", C["faint"], 13, 7.8)
            + line(sx, 412, "log-mel spectrogram", C["faint"], 13, 7.8))
    body.append(fade(band + 0.2, caps))

    # transcript
    y = 450
    s = reveal + 1.95
    body.append(fade(s, run(x0, y, 0, "▸ target speaker:", C["violet"], 19, 11.4, "600")))
    t, end = typer(x0, y, '"let\'s take it from research to production."', C["string"], 19, 11.4, s + 0.2, 0.04, col0=18)
    body.append(t)

    # final prompt with a blinking cursor
    y = 488
    s = end + 0.3
    body.append(prompt(y, s))
    body.append(
        f'<rect x="{x0 + 5 * cw:.1f}" y="{y - size * 0.82:.1f}" width="{cw * 0.62:.1f}" height="{size * 1.02:.1f}" '
        f'fill="{C["text"]}" opacity="0"><animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" '
        f'begin="{s:.2f}s" dur="1.1s" repeatCount="indefinite"/></rect>')

    return svg(W, H, "Satyam Tiwari: terminal",
               "A terminal types whoami (Satyam Tiwari, Senior AI Research Engineer, Greater Tokyo), the focus areas "
               "(speech recognition, audio-visual ASR, LLM agents, RAG), then transcribes a meeting: a waveform becomes "
               "a log-mel spectrogram and a transcript.",
               defs + typer.defs, "".join(body))


# ----------------------------------------------------------------- stack.py: editor
CODE = [
    "# stack.py: what I reach for, day to day",
    "",
    'speech   = ["NVIDIA NeMo", "ESPnet", "Lhotse", "Whisper", "AV-HuBERT", "pyannote"]',
    'models   = ["PyTorch", "Lightning", "Hugging Face", "scikit-learn", "TensorFlow"]',
    'llm      = ["vLLM", "LangChain", "DSPy", "RAG", "agents", "OpenAI", "Claude", "Gemini"]',
    'train    = {"gpus": "8× NVIDIA H100", "parallel": "DDP", "precision": "bf16"}',
    'evaluate = ["WER / cpWER", "paired tests", "bootstrap CIs", "error analysis"]',
    'ship     = ["FastAPI", "Django", "Docker", "Linux", "AWS", "Azure", "Google Cloud"]',
    "",
    'if __name__ == "__main__":',
    '    print("research → production")',
]
PY = re.compile(r'(?P<com>#.*)|(?P<str>"[^"]*")|(?P<kw>\b(?:if|def|class|return|import|from|for|in)\b)'
                r'|(?P<dunder>__\w+__)|(?P<fn>\bprint\b)|(?P<name>[A-Za-z_]\w*)|(?P<op>[^\s\w"]+)')
PY_COLOR = {"com": C["faint"], "str": C["string"], "kw": C["red"], "dunder": C["violet"],
            "fn": C["violet"], "name": C["orange"], "op": C["text"]}


def stack() -> str:
    W, H = 1200, 480
    size, cw, x0, gx, top, step = 19, 11.4, 108, 84, 104, 33
    body = [window(W, H, "", tabs=["stack.py", "README.md"])]
    last = len(CODE) - 1
    body.append(f'<rect x="10" y="{top + last * step - 23}" width="{W - 20}" height="{step}" fill="{C["line"]}"/>')
    for i, src in enumerate(CODE):
        y = top + i * step
        num = f'<text x="{gx}" y="{y}" fill="{C["faint"]}" font-size="16" text-anchor="end">{i + 1}</text>'
        parts = []
        for m in PY.finditer(src):
            kind = m.lastgroup
            col = m.start()
            if kind == "com":  # keep a comment's words apart, as everywhere else
                parts += [run(x0, y, col + c, t, C["faint"], size, cw, style="italic") for c, t in tokens(m.group())]
            elif kind == "str":
                parts += [run(x0, y, col + c, t, C["string"], size, cw) for c, t in tokens(m.group())]
            else:
                parts.append(run(x0, y, col, m.group(), PY_COLOR[kind], size, cw))
        start = 0.25 + i * 0.11
        body.append(num)
        body.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{start:.2f}s" dur=".35s" fill="freeze"/>'
                    f'<animateTransform attributeName="transform" type="translate" from="-12 0" to="0 0" '
                    f'begin="{start:.2f}s" dur=".35s" fill="freeze"/>{"".join(parts)}</g>')
    end_col = len(CODE[-1])
    yl = top + last * step
    blink = 0.25 + len(CODE) * 0.11 + 0.2
    body.append(f'<rect x="{x0 + end_col * cw + 2:.1f}" y="{yl - size * 0.82:.1f}" width="2.4" height="{size * 1.05:.1f}" '
                f'fill="{C["bright"]}" opacity="0"><animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" '
                f'begin="{blink:.2f}s" dur="1.1s" repeatCount="indefinite"/></rect>')
    return svg(W, H, "stack.py",
               "Tools, as a Python file. Speech: NVIDIA NeMo, ESPnet, Lhotse, Whisper, AV-HuBERT, pyannote. Models: PyTorch, "
               "Lightning, Hugging Face, scikit-learn, TensorFlow. LLM: vLLM, LangChain, DSPy, RAG, agents, OpenAI, Claude, "
               "Gemini. Training: 8 NVIDIA H100 GPUs, DDP, bf16. Evaluation: WER and cpWER, paired tests, bootstrap confidence "
               "intervals, error analysis. Shipping: FastAPI, Django, Docker, Linux, AWS, Azure, Google Cloud.",
               [], "".join(body))


# ----------------------------------------------------------------- divider: audio meter
def divider() -> str:
    W, H, n = 1200, 40, 100
    rng = random.Random(5)
    pitch = W / n
    bw = 4.0
    bars = []
    for i in range(n):
        u = i / (n - 1)
        a = 0.25 + 0.75 * math.sin(math.pi * u) ** 1.6   # taller in the middle, quiet at the edges
        hs = [max(2.0, 30 * a * f) for f in (rng.uniform(.15, .5), rng.uniform(.6, 1), rng.uniform(.3, .7), rng.uniform(.7, 1), rng.uniform(.15, .5))]
        hs.append(hs[0])
        dur = rng.uniform(0.9, 1.8)
        x = i * pitch + (pitch - bw) / 2
        hv = ";".join(f"{h:.1f}" for h in hs)
        yv = ";".join(f"{H / 2 - h / 2:.1f}" for h in hs)
        bars.append(f'<rect x="{x:.1f}" y="{H / 2 - hs[0] / 2:.1f}" width="{bw}" height="{hs[0]:.1f}" rx="2">'
                    f'<animate attributeName="height" values="{hv}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{yv}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
    defs = ['<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#2dd4bf"/>'
            '<stop offset=".5" stop-color="#79c0ff"/><stop offset="1" stop-color="#d2a8ff"/></linearGradient>']
    return svg(W, H, "divider", "An animated audio level meter.", defs, f'<g fill="url(#g)" opacity=".9">{"".join(bars)}</g>')


# ----------------------------------------------------------------- link buttons
def button(label: str, icon: str) -> str:
    size, cw = 15, 9
    w = 50 + len(label) * cw + 16
    body = (f'<rect x=".75" y=".75" width="{w - 1.5}" height="38.5" rx="10" fill="{C["bg"]}" stroke="{C["border"]}" stroke-width="1.5"/>'
            f'{icon}{run(46, 25, 0, label, C["bright"], size, cw, "600")}')
    return svg(w, 40, label, f"Link: {label}", [], body)


ICONS = {
    "portfolio": ("satyam-tiwari.com",
                  f'<g fill="none" stroke="{C["teal"]}" stroke-width="1.7"><circle cx="25" cy="20" r="9"/>'
                  f'<ellipse cx="25" cy="20" rx="3.8" ry="9"/><path d="M16 20h18M17.5 15.5h15M17.5 24.5h15"/></g>'),
    "linkedin": ("LinkedIn",
                 '<rect x="15" y="10" width="20" height="20" rx="4" fill="#0a66c2"/>'
                 '<text x="25" y="25" fill="#fff" font-size="13" font-weight="800" text-anchor="middle" '
                 "font-family=\"-apple-system,'Segoe UI',Helvetica,Arial,sans-serif\">in</text>"),
    "email": ("Email",
              f'<g fill="none" stroke="{C["red"]}" stroke-width="1.8" stroke-linejoin="round">'
              f'<rect x="15" y="12.5" width="20" height="15" rx="2.5"/><path d="M15.8 13.6 25 21l9.2-7.4"/></g>'),
    "x": ("@_satyam_345",
          f'<path d="M16.5 11.5h4.6l12.4 17h-4.6zM33 11.5l-6.9 7.6M17 28.5l6.9-7.6" fill="none" stroke="{C["bright"]}" '
          f'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'),
    "medium": ("Medium",
               f'<g fill="{C["bright"]}"><circle cx="20.5" cy="20" r="6"/><ellipse cx="29.6" cy="20" rx="3" ry="5.7"/>'
               f'<ellipse cx="34.2" cy="20" rx="1.2" ry="5.3"/></g>'),
}


def main() -> None:
    os.makedirs(os.path.join(ASSETS, "links"), exist_ok=True)
    files = {"header.svg": header(), "stack.svg": stack(), "divider.svg": divider()}
    files.update({f"links/{k}.svg": button(label, icon) for k, (label, icon) in ICONS.items()})
    for name, content in files.items():
        with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
            f.write(content)
        print(f"assets/{name:<20} {len(content.encode()) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
