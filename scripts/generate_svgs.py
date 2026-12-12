#!/usr/bin/env python3
"""Generate the themed SVG assets used by README.md.

Theme matches khalidhasan.me: Instrument Serif display, JetBrains Mono labels,
warm near-black / cream palette with a coral accent. Fonts are subset through the
Google Fonts API (only the glyphs used) and embedded as base64, because GitHub
renders SVGs as images and blocks external font loading.

Run:  python3 scripts/generate_svgs.py
"""
import base64
import re
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

THEMES = {
    "dark": dict(bg="#141413", surface="#1b1b1a", alt="#242422", border="#2b2b29",
                 text="#f5f4f0", text2="#a8a59d", muted="#94918a", accent="#e8805a",
                 warm="#dfb978", ok="#4ade80"),
    "light": dict(bg="#faf7f2", surface="#ffffff", alt="#f1ede4", border="#e2ddd3",
                  text="#141413", text2="#575752", muted="#6b675e", accent="#a84d29",
                  warm="#b8862f", ok="#15803d"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# ---- content -----------------------------------------------------------------

HERO = dict(
    label="[ AI-DRIVEN FULL STACK DEVELOPER · AI ENGINEER ]",
    where="DHAKA, BD · WORKING WORLDWIDE",
    lines=["I’m Khalid.", "Tell me what", "you’re building."],
    sub=["I turn business problems into reliable, shipped products —",
         "designing the system, using AI to move faster, and owning it",
         "through launch and beyond."],
    status="AVAILABLE · REMOTE · FREELANCE · FULL-TIME",
    url="KHALIDHASAN.ME ↗",
)

# Narrow-screen copy (re-wrapped for a 420px-wide layout)
HERO_M_SUB = ["I turn business problems into reliable,", "shipped products — designing the system,",
              "using AI to move faster, and owning it", "through launch and beyond."]
CTA_M = dict(lines=["Have an idea, an AI", "feature, or a role", "to fill?"],
             accent=["Tell me what", "you’re building."])

SECTIONS = {
    "about": ("01", "ABOUT", "Who I am."),
    "services": ("02", "SERVICES", "Hire me to make it work."),
    "stack": ("03", "STACK", "Boring tech, shipped well."),
    "work": ("04", "SELECTED WORK", "Things I’ve shipped."),
    "experience": ("05", "EXPERIENCE", "Where I’ve worked."),
    "activity": ("06", "ACTIVITY", "Proof of work."),
}

CTA = dict(
    label="[ 07 · CONTACT ]",
    lines=["Have an idea, an AI feature,", "or a role to fill?"],
    accent="Tell me what you’re building.",
    note="DHAKA (GMT+6) · REMOTE · FREELANCE · FULL-TIME",
)

STACK = [
    ("LANGUAGES", ["TypeScript", "JavaScript", "SQL"]),
    ("FRONTEND", ["React", "Next.js", "Tailwind CSS", "Framer Motion", "Redux"]),
    ("BACKEND", ["Node.js", "Express.js", "NestJS", "Prisma ORM", "Socket.io"]),
    ("DATA & MESSAGING", ["PostgreSQL", "MongoDB", "Redis", "BullMQ"]),
    ("CLOUD & DEVOPS", ["AWS", "DigitalOcean", "Vercel", "Docker", "Nginx", "GitHub Actions", "Git", "Postman"]),
    ("PAYMENTS", ["Stripe", "PayPal", "SSLCommerz"]),
    ("AI-ASSISTED ENGINEERING", ["Claude Code", "LLM API Integration", "Groq", "Prompt Design"]),
    ("AUTOMATION", ["n8n", "Cron Jobs", "Background Workers"]),
]

# ---- fonts -------------------------------------------------------------------

def _chars(*groups):
    s = set()
    for g in groups:
        for item in g:
            s.update(item)
    return "".join(sorted(s))


def fetch_font(family_query, text):
    url = ("https://fonts.googleapis.com/css2?family=" + family_query
           + "&text=" + urllib.parse.quote(text) + "&display=block")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    css = urllib.request.urlopen(req, timeout=30).read().decode()
    font_url = re.search(r"url\((https://[^)]+)\)", css).group(1)
    data = urllib.request.urlopen(urllib.request.Request(font_url, headers={"User-Agent": UA}),
                                  timeout=30).read()
    return base64.b64encode(data).decode()


serif_text = _chars(HERO["lines"], [s[2] for s in SECTIONS.values()], CTA["lines"], [CTA["accent"]],
                    CTA_M["lines"], CTA_M["accent"])
mono_text = _chars([HERO["label"], HERO["where"], HERO["status"], HERO["url"], CTA["label"], CTA["note"]],
                   [f"[ {n} · {l} ]" for n, l, _ in SECTIONS.values()],
                   [c for c, _ in STACK], [x for _, items in STACK for x in items])

print("Fetching font subsets…")
SERIF = fetch_font("Instrument+Serif", serif_text)
MONO = fetch_font("JetBrains+Mono:wght@500", mono_text)


def style(t):
    return f"""<style>
@font-face{{font-family:'IS';src:url(data:font/woff2;base64,{SERIF}) format('woff2');}}
@font-face{{font-family:'JBM';src:url(data:font/woff2;base64,{MONO}) format('woff2');}}
.serif{{font-family:'IS',Georgia,'Times New Roman',serif;}}
.mono{{font-family:'JBM',ui-monospace,Menlo,monospace;letter-spacing:.14em;}}
.sans{{font-family:{SANS};}}
.chip{{font-family:'JBM',ui-monospace,Menlo,monospace;}}
.blink{{animation:blink 2s ease-in-out infinite;}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
</style>"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def corners(x, y, w, h, c, size=14):
    return "".join([
        f'<path d="M{x} {y+size}V{y}H{x+size}" stroke="{c}" fill="none" stroke-width="1.5"/>',
        f'<path d="M{x+w-size} {y}H{x+w}V{y+size}" stroke="{c}" fill="none" stroke-width="1.5"/>',
        f'<path d="M{x} {y+h-size}V{y+h}H{x+size}" stroke="{c}" fill="none" stroke-width="1.5"/>',
        f'<path d="M{x+w-size} {y+h}H{x+w}V{y+h-size}" stroke="{c}" fill="none" stroke-width="1.5"/>',
    ])


def dots(t, w, h):
    return (f'<defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="{t["border"]}"/></pattern></defs>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="url(#d)"/>')

# ---- builders ----------------------------------------------------------------

def hero(t):
    W, H = 900, 545
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'role="img" aria-label="Khalid Hasan — AI-Driven Full Stack Developer and AI Engineer">', style(t)]
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    o.append(dots(t, W, H))
    o.append(corners(24, 24, W - 48, H - 48, t["accent"]))
    o.append(f'<text class="mono" x="56" y="72" font-size="12.5" fill="{t["accent"]}">{esc(HERO["label"])}</text>')
    o.append(f'<text class="mono" x="{W-56}" y="72" font-size="12.5" fill="{t["muted"]}" text-anchor="end">{esc(HERO["where"])}</text>')
    y = 158
    for i, line in enumerate(HERO["lines"]):
        fill = t["accent"] if i == 2 else t["text"]
        o.append(f'<text class="serif" x="52" y="{y}" '
                 f'font-size="74" letter-spacing="-1.5" fill="{fill}">{esc(line)}</text>')
        y += 74
    y += 4
    for i, line in enumerate(HERO["sub"]):
        o.append(f'<text class="sans" x="56" y="{y + i*26}" '
                 f'font-size="17" fill="{t["text2"]}">{esc(line)}</text>')
    by = H - 56
    o.append(f'<line x1="56" y1="{by-26}" x2="{W-56}" y2="{by-26}" stroke="{t["border"]}"/>')
    o.append(f'<circle class="blink" cx="62" cy="{by-4}" r="4.5" fill="{t["ok"]}"/>')
    o.append(f'<text class="mono" x="76" y="{by}" font-size="12" fill="{t["text2"]}">{esc(HERO["status"])}</text>')
    o.append(f'<text class="mono" x="{W-56}" y="{by}" font-size="12" fill="{t["accent"]}" text-anchor="end">{esc(HERO["url"])}</text>')
    o.append("</svg>")
    return "".join(o)


def section(t, num, label, title):
    W, H = 900, 92
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">',
        style(t),
        f'<text class="mono" x="2" y="22" font-size="12.5" fill="{t["accent"]}">[ {num} · {esc(label)} ]</text>',
        f'<text class="serif" x="0" y="72" font-size="46" letter-spacing="-.5" fill="{t["text"]}">{esc(title)}</text>',
        f'<line x1="0" y1="90" x2="{W}" y2="90" stroke="{t["border"]}" stroke-width="1.5"/>',
        f'<rect x="0" y="88.5" width="56" height="3" fill="{t["accent"]}"/>',
        "</svg>",
    ])


def stack(t, W=900, cols=2, PAD=48, GAP=44):
    """Grid of categories with pill chips, like the portfolio's stack section."""
    col_w = (W - 2 * PAD - GAP * (cols - 1)) / cols
    fs, char_w, chip_h, chip_px, chip_gap, row_gap = 13, 13 * 0.6, 30, 13, 8, 9

    def layout(items):
        rows, x, y = [], 0, 0
        for it in items:
            w = len(it) * char_w + 2 * chip_px
            if x and x + w > col_w:
                x, y = 0, y + chip_h + row_gap
            rows.append((it, x, y, w))
            x += w + chip_gap
        return rows, y + chip_h

    blocks = []
    y = PAD
    for i in range(0, len(STACK), cols):
        pair = STACK[i:i + cols]
        laid = [layout(items) for _, items in pair]
        h = 46 + max(hh for _, hh in laid)
        blocks.append((y, pair, laid))
        y += h + 30
    H = int(y - 30 + PAD)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'role="img" aria-label="Tech stack by category">', style(t)]
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    for by, pair, laid in blocks:
        for ci, ((cat, _), (chips, _)) in enumerate(zip(pair, laid)):
            cx = PAD + ci * (col_w + GAP)
            o.append(f'<line x1="{cx}" y1="{by}" x2="{cx+col_w:.1f}" y2="{by}" stroke="{t["border"]}" stroke-width="1"/>')
            o.append(f'<text class="mono" x="{cx}" y="{by+26}" font-size="11.5" fill="{t["accent"]}">{esc(cat)}</text>')
            for it, x, yy, w in chips:
                rx, ry = cx + x, by + 42 + yy
                o.append(f'<rect x="{rx:.1f}" y="{ry}" width="{w:.1f}" height="{chip_h}" rx="{chip_h/2}" '
                         f'fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>')
                o.append(f'<text class="chip" x="{rx + w/2:.1f}" y="{ry + chip_h/2 + fs*0.36:.1f}" font-size="{fs}" '
                         f'fill="{t["text"]}" text-anchor="middle">{esc(it)}</text>')
    o.append("</svg>")
    return "".join(o)


def cta(t):
    W, H = 900, 300
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'role="img" aria-label="Contact — tell me what you are building">', style(t)]
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    o.append(dots(t, W, H))
    o.append(corners(24, 24, W - 48, H - 48, t["accent"]))
    o.append(f'<text class="mono" x="56" y="72" font-size="12.5" fill="{t["accent"]}">{esc(CTA["label"])}</text>')
    y = 128
    for line in CTA["lines"]:
        o.append(f'<text class="serif" x="52" y="{y}" font-size="44" fill="{t["text"]}">{esc(line)}</text>')
        y += 46
    o.append(f'<text class="serif" x="52" y="{y}" font-size="44" fill="{t["accent"]}">{esc(CTA["accent"])}</text>')
    o.append(f'<text class="mono" x="56" y="{H-50}" font-size="11.5" fill="{t["muted"]}">{esc(CTA["note"])}</text>')
    o.append("</svg>")
    return "".join(o)


# ---- narrow-screen variants (phones) -------------------------------------------

def hero_m(t):
    W, H = 420, 448
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'role="img" aria-label="Khalid Hasan — AI-Driven Full Stack Developer and AI Engineer">', style(t)]
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    o.append(dots(t, W, H))
    o.append(corners(14, 14, W - 28, H - 28, t["accent"], 12))
    o.append(f'<text class="mono" x="28" y="50" font-size="9.5" fill="{t["accent"]}">{esc(HERO["label"])}</text>')
    o.append(f'<text class="mono" x="28" y="70" font-size="9.5" fill="{t["muted"]}">{esc(HERO["where"])}</text>')
    y = 134
    for i, line in enumerate(HERO["lines"]):
        fill = t["accent"] if i == 2 else t["text"]
        o.append(f'<text class="serif" x="26" y="{y}" font-size="48" letter-spacing="-1" fill="{fill}">{esc(line)}</text>')
        y += 48
    y += 10
    for i, line in enumerate(HERO_M_SUB):
        o.append(f'<text class="sans" x="28" y="{y + i*22}" font-size="15" fill="{t["text2"]}">{esc(line)}</text>')
    by = y + 3 * 22 + 34
    o.append(f'<line x1="28" y1="{by-20}" x2="{W-28}" y2="{by-20}" stroke="{t["border"]}"/>')
    o.append(f'<circle class="blink" cx="32" cy="{by+4}" r="4" fill="{t["ok"]}"/>')
    o.append(f'<text class="mono" x="44" y="{by+8}" font-size="10" fill="{t["text2"]}">{esc(HERO["status"])}</text>')
    o.append(f'<text class="mono" x="28" y="{by+32}" font-size="10" fill="{t["accent"]}">{esc(HERO["url"])}</text>')
    o.append("</svg>")
    return "".join(o)


def section_m(t, num, label, title):
    W, H = 420, 76
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">',
        style(t),
        f'<text class="mono" x="1" y="16" font-size="10.5" fill="{t["accent"]}">[ {num} · {esc(label)} ]</text>',
        f'<text class="serif" x="0" y="56" font-size="33" letter-spacing="-.4" fill="{t["text"]}">{esc(title)}</text>',
        f'<line x1="0" y1="74" x2="{W}" y2="74" stroke="{t["border"]}" stroke-width="1.5"/>',
        f'<rect x="0" y="72.5" width="44" height="3" fill="{t["accent"]}"/>',
        "</svg>",
    ])


def cta_m(t):
    W, H = 420, 340
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'role="img" aria-label="Contact — tell me what you are building">', style(t)]
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    o.append(dots(t, W, H))
    o.append(corners(14, 14, W - 28, H - 28, t["accent"], 12))
    o.append(f'<text class="mono" x="28" y="50" font-size="10" fill="{t["accent"]}">{esc(CTA["label"])}</text>')
    y = 102
    for line in CTA_M["lines"]:
        o.append(f'<text class="serif" x="26" y="{y}" font-size="36" fill="{t["text"]}">{esc(line)}</text>')
        y += 38
    y += 8
    for line in CTA_M["accent"]:
        o.append(f'<text class="serif" x="26" y="{y}" font-size="36" fill="{t["accent"]}">{esc(line)}</text>')
        y += 38
    o.append(f'<text class="mono" x="28" y="{H-34}" font-size="9" fill="{t["muted"]}">{esc(CTA["note"])}</text>')
    o.append("</svg>")
    return "".join(o)


def main():
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"hero-{name}.svg").write_text(hero(t))
        (OUT / f"contact-{name}.svg").write_text(cta(t))
        (OUT / f"stack-{name}.svg").write_text(stack(t))
        (OUT / f"hero-{name}-mobile.svg").write_text(hero_m(t))
        (OUT / f"contact-{name}-mobile.svg").write_text(cta_m(t))
        (OUT / f"stack-{name}-mobile.svg").write_text(stack(t, W=420, cols=1, PAD=26))
        for key, (num, label, title) in SECTIONS.items():
            (OUT / f"section-{key}-{name}.svg").write_text(section(t, num, label, title))
            (OUT / f"section-{key}-{name}-mobile.svg").write_text(section_m(t, num, label, title))
    print("Wrote", len(list(OUT.glob("*.svg"))), "SVGs to", OUT)


if __name__ == "__main__":
    main()
