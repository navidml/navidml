"""Generate the profile README artwork (light + dark SVG variants).

Run from the repository root:  python scripts/build_assets.py
Every SVG in assets/ is produced here, so edit text or colours in this file
and re-run instead of hand-editing the SVGs.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Inter, Roboto, Arial, sans-serif"
MONO = "'JetBrains Mono', SFMono-Regular, Consolas, Menlo, 'DejaVu Sans Mono', monospace"
MONO_CHAR = 0.61  # average monospace advance width, in em

THEMES = {
    "dark": dict(
        panel="#0E141D", panel2="#111925", border="#1E2938", grid="#1B2533",
        text="#E6EDF3", muted="#8B98A9", faint="#4F5D70",
        accent="#5EEAD4", accent_soft="#5EEAD4", accent_alpha="0.10",
        amber="#F6C177", term_bg="#0A0F16", term_border="#1E2938",
        term_text="#C9D4E1", term_muted="#5F6E82",
    ),
    "light": dict(
        panel="#FBFCFD", panel2="#F3F6F9", border="#E0E6ED", grid="#E3E9EF",
        text="#0F172A", muted="#526072", faint="#9AA7B6",
        accent="#0D9488", accent_soft="#0D9488", accent_alpha="0.09",
        amber="#C2780A", term_bg="#0F172A", term_border="#0F172A",
        term_text="#D6DEE8", term_muted="#6B7A8F",
    ),
}


def svg(width: int, height: int, title: str, body: str, style: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>
.sans{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
{style}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
{body}
</svg>
"""


def panel(w: int, h: int, t: dict, dots: bool = True) -> str:
    out = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="{t["panel"]}" stroke="{t["border"]}"/>'
    if dots:
        out = (
            f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="1.2" cy="1.2" r="1.2" fill="{t["grid"]}"/></pattern></defs>' + out +
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="url(#dots)"/>'
        )
    return out


def pill(x: float, y: float, label: str, t: dict, size: int = 13, pad: int = 14,
         h: int = 32, highlight: bool = False) -> tuple[str, float]:
    w = len(label) * size * MONO_CHAR + pad * 2
    fill = t["accent_soft"] if highlight else t["panel2"]
    fill_op = t["accent_alpha"] if highlight else "1"
    stroke = t["accent"] if highlight else t["border"]
    color = t["accent"] if highlight else t["text"]
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{fill}" '
         f'fill-opacity="{fill_op}" stroke="{stroke}" stroke-opacity="{0.55 if highlight else 1}"/>'
         f'<text x="{x + w/2:.1f}" y="{y + h/2 + size*0.36:.1f}" text-anchor="middle" class="mono" '
         f'font-size="{size}" fill="{color}">{escape(label)}</text>')
    return s, w


# --------------------------------------------------------------------------- hero
def hero(t: dict) -> str:
    W, H = 1000, 400
    rnd = random.Random(7)

    # plot frame
    fx, fy, fw, fh = 560, 52, 392, 296
    px0, px1, py0, py1 = fx + 34, fx + fw - 26, fy + 64, fy + fh - 40

    def f(u: float) -> float:
        return 0.50 + 0.26 * math.sin(2 * math.pi * (1.05 * u) + 0.55) * (1 - 0.3 * u) + 0.16 * u

    def X(u: float) -> float:
        return px0 + u * (px1 - px0)

    def Y(v: float) -> float:
        return py1 - v * (py1 - py0)

    pts = []
    for i in range(30):
        u = (i + 0.5 + rnd.uniform(-0.3, 0.3)) / 30
        pts.append((u, min(0.97, max(0.03, f(u) + rnd.gauss(0, 0.065)))))

    curve = [(X(i / 120), Y(f(i / 120))) for i in range(121)]
    curve_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in curve)
    upper = [(X(i / 60), Y(f(i / 60) + 0.09)) for i in range(61)]
    lower = [(X(i / 60), Y(f(i / 60) - 0.09)) for i in reversed(range(61))]
    band_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in upper + lower) + "Z"

    dots = "".join(
        f'<circle class="pt" style="animation-delay:{0.15 + i*0.035:.2f}s" cx="{X(u):.1f}" cy="{Y(v):.1f}" r="3.3" fill="{t["muted"]}" fill-opacity="0.85"/>'
        for i, (u, v) in enumerate(pts)
    )
    ex, ey = curve[-1]

    ticks = "".join(
        f'<line x1="{X(k/4):.1f}" y1="{py1}" x2="{X(k/4):.1f}" y2="{py1+5}" stroke="{t["faint"]}"/>' for k in range(5)
    ) + "".join(
        f'<line x1="{px0-5}" y1="{Y(k/4):.1f}" x2="{px0}" y2="{Y(k/4):.1f}" stroke="{t["faint"]}"/>' for k in range(5)
    ) + "".join(
        f'<line x1="{px0}" y1="{Y(k/4):.1f}" x2="{px1}" y2="{Y(k/4):.1f}" stroke="{t["grid"]}" stroke-dasharray="2 5"/>' for k in range(1, 5)
    )

    chips, x = "", 56.0
    for i, label in enumerate(["Python", "LLM", "Persian NLP", "Healthcare ML", "Vision"]):
        s, w = pill(x, 300, label, t, size=12, pad=12, h=30, highlight=(i == 0))
        chips += s
        x += w + 8

    # Resting state is the finished drawing; animations only add the entrance
    # (fill-mode "both"), so renderers that skip CSS animation still show everything.
    style = f"""
.pt{{animation:fade .5s ease-out both}}
.fit{{stroke-dasharray:900;animation:draw 2.4s cubic-bezier(.6,.05,.25,1) 1.1s both}}
.band{{animation:fade 1.2s ease 2.6s both}}
.end{{animation:fade .4s ease 3.4s both}}
.ring{{transform-origin:{ex:.1f}px {ey:.1f}px;animation:ring 2.4s ease-out 3.6s infinite}}
.rise{{animation:rise .9s ease-out both}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes draw{{from{{stroke-dashoffset:900}}to{{stroke-dashoffset:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes ring{{0%{{opacity:.7;transform:scale(1)}}80%,100%{{opacity:0;transform:scale(3.2)}}}}
"""
    body = panel(W, H, t) + f"""
<g class="rise" style="animation-delay:.05s">
  <circle cx="62" cy="88" r="4" fill="{t["amber"]}"/>
  <text x="76" y="93" class="mono" font-size="13" letter-spacing="2.6" fill="{t["accent"]}">AI ENGINEER / MD STUDENT</text>
</g>
<text x="54" y="166" class="sans rise" style="animation-delay:.15s" font-size="60" font-weight="700" letter-spacing="-1.8" fill="{t["text"]}">Navid Bordbar</text>
<g class="rise" style="animation-delay:.3s">
  <text x="56" y="218" class="sans" font-size="23" fill="{t["muted"]}">LLM applications, Persian NLP</text>
  <text x="56" y="250" class="sans" font-size="23" font-weight="600" fill="{t["text"]}">and <tspan fill="{t["accent"]}">healthcare</tspan> AI.</text>
</g>
<g class="rise" style="animation-delay:.45s">{chips}</g>

<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="16" fill="{t["panel2"]}" stroke="{t["border"]}"/>
<text x="{fx+20}" y="{fy+30}" class="mono" font-size="12" fill="{t["faint"]}">fig. 1</text>
<text x="{fx+66}" y="{fy+30}" class="mono" font-size="12" fill="{t["muted"]}">model.fit(X, y)</text>
<g transform="translate({fx+fw-112} {fy+20})" class="mono" font-size="11">
  <circle cx="0" cy="6" r="3.3" fill="{t["muted"]}"/><text x="8" y="10" fill="{t["faint"]}">data</text>
  <line x1="50" y1="6" x2="66" y2="6" stroke="{t["accent"]}" stroke-width="2.5" stroke-linecap="round"/><text x="72" y="10" fill="{t["faint"]}">fit</text>
</g>
<line x1="{fx+20}" y1="{fy+46}" x2="{fx+fw-20}" y2="{fy+46}" stroke="{t["border"]}"/>
{ticks}
<line x1="{px0}" y1="{py0-6}" x2="{px0}" y2="{py1}" stroke="{t["faint"]}"/>
<line x1="{px0}" y1="{py1}" x2="{px1+6}" y2="{py1}" stroke="{t["faint"]}"/>
<text x="{px1}" y="{py1+24}" text-anchor="end" class="mono" font-size="11" fill="{t["faint"]}">data →</text>
<text x="{px0+8}" y="{py0+4}" class="mono" font-size="11" fill="{t["faint"]}">insight ↑</text>
<path class="band" d="{band_d}" fill="{t["accent_soft"]}" fill-opacity="{t["accent_alpha"]}"/>
{dots}
<path class="fit" d="{curve_d}" fill="none" stroke="{t["accent"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="ring" opacity="0" cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="none" stroke="{t["amber"]}" stroke-width="1.5"/>
<circle class="end" cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="{t["amber"]}"/>
"""
    return svg(W, H, "Navid Bordbar — AI Engineer and MD student. LLM applications, Persian NLP and healthcare AI.", body, style)


# ----------------------------------------------------------------------- approach
def approach(t: dict) -> str:
    W, H = 1000, 232
    steps = [
        ("01", "Explore", ["Clean, profile and", "truly understand the data"], "bars"),
        ("02", "Model", ["Pick and train the right", "ML or deep-learning model"], "net"),
        ("03", "Evaluate", ["Measure honestly, on", "data the model never saw"], "check"),
        ("04", "Engineer", ["Ship it as reliable", "software and automation"], "code"),
    ]
    cy, cxs = 100, [125, 375, 625, 875]
    a, m = t["accent"], t["muted"]

    def glyph(kind: str, cx: float) -> str:
        if kind == "bars":
            return "".join(
                f'<rect x="{cx-11+i*8}" y="{cy+9-hh}" width="5" height="{hh}" rx="1.5" fill="{a}"/>'
                for i, hh in enumerate([9, 17, 12])
            )
        if kind == "net":
            n = [(cx-10, cy-7), (cx-10, cy+7), (cx+10, cy)]
            lines = "".join(f'<line x1="{n[i][0]}" y1="{n[i][1]}" x2="{n[2][0]}" y2="{n[2][1]}" stroke="{a}" stroke-width="1.6"/>' for i in range(2))
            return lines + "".join(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{a}"/>' for x, y in n)
        if kind == "check":
            return f'<path d="M{cx-10},{cy+1} L{cx-3},{cy+8} L{cx+11},{cy-8}" fill="none" stroke="{a}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        return (f'<path d="M{cx-6},{cy-8} L{cx-13},{cy} L{cx-6},{cy+8} M{cx+6},{cy-8} L{cx+13},{cy} L{cx+6},{cy+8} M{cx+3},{cy-10} L{cx-3},{cy+10}" '
                f'fill="none" stroke="{a}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')

    body = panel(W, H, t, dots=False)
    body += f'<text x="40" y="44" class="mono" font-size="12" letter-spacing="2.6" fill="{t["faint"]}">HOW I WORK</text>'
    for i in range(3):
        body += (f'<line class="flow" x1="{cxs[i]+34}" y1="{cy}" x2="{cxs[i+1]-34}" y2="{cy}" '
                 f'stroke="{t["faint"]}" stroke-width="1.5" stroke-dasharray="3 7"/>'
                 f'<path d="M{cxs[i+1]-40},{cy-4} L{cxs[i+1]-35},{cy} L{cxs[i+1]-40},{cy+4}" fill="none" stroke="{t["faint"]}" stroke-width="1.5"/>')
    for i, ((num, title, desc, kind), cx) in enumerate(zip(steps, cxs)):
        body += f'<g class="rise" style="animation-delay:{0.1 + i*0.18:.2f}s">'
        body += (f'<circle cx="{cx}" cy="{cy}" r="26" fill="{t["accent_soft"]}" fill-opacity="{t["accent_alpha"]}" '
                 f'stroke="{a}" stroke-opacity="0.5"/>' + glyph(kind, cx))
        body += (f'<text x="{cx}" y="{cy+62}" text-anchor="middle" class="sans" font-size="19" font-weight="600" fill="{t["text"]}">'
                 f'<tspan class="mono" font-size="13" font-weight="400" fill="{t["amber"]}">{num}  </tspan>{title}</text>')
        for j, line in enumerate(desc):
            body += f'<text x="{cx}" y="{cy+90+j*21}" text-anchor="middle" class="sans" font-size="14.5" fill="{m}">{escape(line)}</text>'
        body += "</g>"
    style = """
.flow{animation:flow 1.6s linear infinite}
.rise{animation:rise .8s ease-out both}
@keyframes flow{to{stroke-dashoffset:-20}}
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
"""
    return svg(W, H, "How I work: 01 Explore the data, 02 Model, 03 Evaluate honestly, 04 Engineer reliable software.", body, style)


# ------------------------------------------------------------------------ project
def project(t: dict) -> str:
    W, H = 1000, 262
    body = panel(W, H, t)
    label = "FEATURED PROJECT"
    body += f'<text x="48" y="58" class="mono" font-size="12" letter-spacing="2.6" fill="{t["accent"]}">{label}</text>'
    pill_x = 48 + len(label) * 12 * MONO_CHAR + len(label) * 2.6 + 14
    s, _ = pill(pill_x, 41, "v0.5.1 on PyPI", t, size=11, pad=10, h=24)
    body += s
    body += f'<text x="46" y="110" class="sans" font-size="42" font-weight="700" letter-spacing="-1" fill="{t["text"]}">NaviLib</text>'
    for i, line in enumerate([
        "Readable, reproducible workflows for tabular analysis",
        "and machine learning — from data-quality checks to",
        "fitted models and shareable offline HTML reports.",
    ]):
        body += f'<text x="48" y="{146 + i*24}" class="sans" font-size="16.5" fill="{t["muted"]}">{escape(line)}</text>'
    x = 48.0
    for label_ in ["pandas", "scikit-learn", "statsmodels", "pytest · CI"]:
        s, w = pill(x, 206, label_, t, size=12, pad=11, h=28)
        body += s
        x += w + 8

    tx, ty, tw, th = 556, 40, 404, 182
    body += f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{t["term_bg"]}" stroke="{t["term_border"]}"/>'
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        body += f'<circle cx="{tx+20+i*16}" cy="{ty+18}" r="4.5" fill="{c}" fill-opacity="0.85"/>'
    body += f'<text x="{tx+tw-16}" y="{ty+22}" text-anchor="end" class="mono" font-size="11" fill="{t["term_muted"]}">python</text>'
    lines = [
        ("$ ", "pip install navilib"),
        (">>> ", "import NaviLib as nv"),
        (">>> ", "issues = nv.audit_data(df)"),
        (">>> ", "report = nv.create_report(df)"),
        (">>> ", 'report.to_html("report.html")'),
    ]
    for i, (prompt, code) in enumerate(lines):
        body += (f'<text x="{tx+20}" y="{ty+56+i*26}" class="mono line" style="animation-delay:{0.3+i*0.45:.2f}s" font-size="13">'
                 f'<tspan fill="{t["accent"] if i == 0 else t["term_muted"]}">{escape(prompt)}</tspan>'
                 f'<tspan fill="{t["term_text"]}">{escape(code)}</tspan></text>')
    cursor_x = tx + 20 + (4 + len(lines[-1][1])) * 13 * MONO_CHAR
    body += f'<rect class="cursor" x="{cursor_x:.1f}" y="{ty+56+4*26-12}" width="8" height="15" fill="{t["accent"]}"/>'
    body += f'<text x="{tx+tw}" y="{ty+th+28}" text-anchor="end" class="mono" font-size="12" fill="{t["muted"]}">pypi.org/project/navilib  <tspan fill="{t["accent"]}">→</tspan></text>'
    style = """
.line{animation:show .01s linear both}
.cursor{animation:blink 1.1s steps(1) 2.4s infinite}
@keyframes show{from{opacity:0}to{opacity:1}}
@keyframes blink{0%{opacity:1}50%{opacity:0}}
"""
    return svg(W, H, "Featured project: NaviLib — readable, reproducible workflows for tabular analysis and machine learning. pip install navilib", body, style)


# ------------------------------------------------------------------------ toolkit
def toolkit(t: dict) -> str:
    rows = [
        ("ENGINEERING", ["Python", "SQL", "FastAPI", "Docker", "Git", "Linux"]),
        ("LLM & NLP", ["RAG", "AI agents", "LLM gateways", "Speech-to-text", "Persian OCR"]),
        ("ML & DL", ["PyTorch", "TensorFlow", "scikit-learn", "XGBoost", "Hugging Face", "OpenCV"]),
        ("DATA", ["NumPy", "pandas", "SciPy", "statsmodels", "Matplotlib", "Streamlit"]),
    ]
    W, H = 1000, 40 + len(rows) * 54
    body = panel(W, H, t, dots=False)
    for r, (label, items) in enumerate(rows):
        y = 26 + r * 54
        if r:
            body += f'<line x1="40" y1="{y-11}" x2="{W-40}" y2="{y-11}" stroke="{t["border"]}" stroke-dasharray="2 5"/>'
        body += f'<circle cx="46" cy="{y+16}" r="3.5" fill="{t["amber"] if r == 0 else t["accent"]}"/>'
        body += f'<text x="60" y="{y+20.5}" class="mono" font-size="12" letter-spacing="2.2" fill="{t["muted"]}">{escape(label)}</text>'
        x = 232.0
        for item in items:
            s, w = pill(x, y, item, t)
            body += s
            x += w + 10
    return svg(W, H, "Toolkit: " + "; ".join(f"{l}: {', '.join(i)}" for l, i in rows), body)


# ------------------------------------------------------------------------ buttons
BUTTONS = {
    "email": ("@", "Email"),
    "linkedin": ("in", "LinkedIn"),
    "kaggle": ("k", "Kaggle"),
    "huggingface": ("hf", "Hugging Face"),
}


def button(t: dict, glyph: str, label: str) -> str:
    W = int(50 + len(label) * 15 * 0.56 + 44)
    H = 48
    body = (f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{H/2-0.5}" fill="{t["panel"]}" stroke="{t["border"]}"/>'
            f'<circle cx="25" cy="24" r="15" fill="{t["accent_soft"]}" fill-opacity="{t["accent_alpha"]}" stroke="{t["accent"]}" stroke-opacity="0.45"/>'
            f'<text x="25" y="28.5" text-anchor="middle" class="mono" font-size="{13 if len(glyph) < 2 else 11.5}" font-weight="700" fill="{t["accent"]}">{escape(glyph)}</text>'
            f'<text x="50" y="29.5" class="sans" font-size="15" font-weight="600" fill="{t["text"]}">{escape(label)}</text>'
            f'<text x="{W-20}" y="29.5" text-anchor="end" class="sans" font-size="15" fill="{t["muted"]}">↗</text>')
    return svg(W, H, label, body)


# ------------------------------------------------------------------------- footer
def footer(t: dict) -> str:
    W, H = 1000, 96
    # a damped oscillation settling down, like a training loss converging
    pts = [(40 + i * 920 / 160, 42 + 22 * math.sin(i / 160 * 2 * math.pi * 3.5) * math.exp(-i / 70)) for i in range(161)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    body = (f'<path id="wave" d="{d}" fill="none" stroke="{t["faint"]}" stroke-width="1.4" stroke-opacity="0.8"/>'
            f'<circle r="4" fill="{t["amber"]}"><animateMotion dur="7s" repeatCount="indefinite" rotate="0"><mpath href="#wave"/></animateMotion></circle>'
            f'<text x="{W/2}" y="88" text-anchor="middle" class="mono" font-size="12" letter-spacing="2.4" fill="{t["muted"]}">'
            f'DATA  <tspan fill="{t["accent"]}">→</tspan>  MODELS  <tspan fill="{t["accent"]}">→</tspan>  SYSTEMS</text>')
    return svg(W, H, "Data, models, systems.", body)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        files = {
            f"hero-{name}.svg": hero(t),
            f"approach-{name}.svg": approach(t),
            f"project-navilib-{name}.svg": project(t),
            f"toolkit-{name}.svg": toolkit(t),
            f"footer-{name}.svg": footer(t),
            **{f"btn-{key}-{name}.svg": button(t, g, l) for key, (g, l) in BUTTONS.items()},
        }
        for fname, content in files.items():
            (ASSETS / fname).write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {len(list(ASSETS.glob('*.svg')))} SVGs to {ASSETS}")


if __name__ == "__main__":
    main()
