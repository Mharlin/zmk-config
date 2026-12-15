"""One colour-coded SVG per Piantor layer, same parser and geometry as render_layout.py.

Usage: python3 scripts/render_wiki_svgs.py <output dir>   (wiki: ~/work/llm-wiki/personal/attachments/piantor-keymap)
"""
import pathlib
import sys
from xml.sax.saxutils import escape

REPO = pathlib.Path(__file__).resolve().parent.parent
src = (REPO / "scripts" / "render_layout.py").read_text().split("html = template_path")[0]
ns = {"__file__": str(REPO / "scripts" / "render_layout.py"), "__name__": "render"}
exec(compile(src, "render_layout.py", "exec"), ns)
layers = ns["layers"]

# ---- label fixes (the HTML renderer's labels are terse or ambiguous) ----
TAP = {"Click 1": "Left click", "Click 2": "Right click", "Click 3": "Middle click",
       "⏮": "Prev", "⏭": "Next", "⌥A": "Å"}
PLAIN_MOD = {"⌘": "Cmd", "⌥": "Option", "⌃": "Ctrl", "⇧": "Shift", "⌥R": "R Option"}
HOLD_MOD = {"⌘": "⌘ Cmd", "⌥": "⌥ Opt", "⌃": "⌃ Ctrl", "⇧": "⇧ Shift", "⌥R": "⌥R Opt"}
for L in layers:
    for k in L["keys"]:
        k["tap"] = TAP.get(k["tap"], k["tap"])
        if k["kind"] == "lock" and k["hold"].startswith("lock "):
            k["tap"], k["hold"] = k["hold"][5:], "tap to lock"
        if k["kind"] == "mod" and k["hold"] in HOLD_MOD:
            k["hold"] = HOLD_MOD[k["hold"]]
        elif k["kind"] == "key" and not k["hold"] and k["tap"] in PLAIN_MOD:
            k["hold"] = PLAIN_MOD[k["tap"]]

# ---- which Base key reaches each layer: derive it from Base, mark the matching held position ----
THUMB = {"⌫": "Backspace", "Esc": "Esc", "Space": "Space", "Tab": "Tab", "Enter": "Enter", "Del": "Delete"}
by_name = {L["name"]: L for L in layers}
reach = {}
for pos, k in enumerate(layers[0]["keys"]):
    if k["kind"] == "layer" and k["hold"] in by_name:
        by_name[k["hold"]]["keys"][pos]["held"] = True
        nm = THUMB.get(k["tap"], k["tap"])
        reach.setdefault(k["hold"], []).append(nm + " thumb" if pos >= 30 else nm + " key")

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

FILL = {"key": "#ffffff", "none": "#eef0f3", "mod": "#dbeafe", "layer": "#fde7c8", "lock": "#ede0fb",
        "bt": "#bfeccf", "boot": "#fbc9c9", "mouse": "#d2f1f1", "app": "#e5e7c8", "edit": "#f1e6d8"}
STROKE = {"none": "#c3c9d2"}
FONT = "-apple-system, 'Helvetica Neue', 'Segoe UI', 'Segoe UI Symbol', Arial, sans-serif"

COL_X = [0, 100, 200, 300, 400, 850, 950, 1050, 1150, 1250]
COL_Y = [100, 25, 0, 25, 35, 35, 25, 0, 25, 100]
GEO = [[COL_X[c], COL_Y[c] + r * 100, 0, 0, 0] for r in range(3) for c in range(10)]
GEO += [[280, 360, -5, 260, 350], [410, 350, 5, 400, 350], [545, 370, 15, 550, 350],
        [710, 389, -15, 725, 350], [845, 360, -5, 850, 350], [975, 350, 5, 975, 350]]
SIZE = 94
PAD_X, TOP = 30, 135
W, H = 1350 + 2 * PAD_X, 490 + TOP + 20


def text(x, y, s, size, weight, fill):
    return ('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="%s" fill="%s" text-anchor="middle">%s</text>'
            % (x, y, size, weight, fill, escape(s)))


def key_svg(k, g):
    ox, oy = g[0] + PAD_X, g[1] + TOP
    tf = ' transform="rotate(%s %s %s)"' % (g[2], g[3] + PAD_X, g[4] + TOP) if g[2] else ""
    kind = k["kind"]
    held = k.get("held")
    stroke = "#d97706" if held else STROKE.get(kind, "#aeb6c2")
    dash = ' stroke-dasharray="7 5"' if held else (' stroke-dasharray="5 4"' if kind == "none" else "")
    sw = 3 if held else 1.5
    out = ['<g%s>' % tf,
           '<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="%s" stroke="%s" stroke-width="%s"%s/>'
           % (ox, oy, SIZE, SIZE, FILL[kind], stroke, sw, dash)]
    if kind == "bt":
        out[-1] = out[-1].replace('stroke="%s"' % stroke, 'stroke="#2563eb"').replace('stroke-width="1.5"', 'stroke-width="3"')
    cx, cy = ox + SIZE / 2, oy + SIZE / 2
    lines = k["tap"].split(" ") if (" " in k["tap"] and len(k["tap"]) > 6) else [k["tap"]]
    lines = [l for l in lines if l]
    if lines:
        longest = max(len(l) for l in lines)
        size = min(26, 140 / longest)
        lh = size * 1.1
        block = lh * len(lines)
        has_hold = bool(k["hold"])
        shift = -10 if has_hold else 0
        top = cy + shift - block / 2
        for i, l in enumerate(lines):
            out.append(text(cx, top + lh * (i + 0.8), l, size, 700, "#1b1f24"))
    if k["hold"]:
        hs = min(16, 150 / max(len(k["hold"]), 1))
        out.append(text(cx, oy + SIZE - 14, k["hold"], hs, 600, "#5b6572"))
    if held:
        out.append('<text x="%d" y="%d" font-size="10" font-weight="800" fill="#d97706" text-anchor="end">HOLD</text>'
                   % (ox + SIZE - 7, oy + 14))
    out.append("</g>")
    return "\n".join(out)


def layer_svg(layer):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s">'
             % (W, H, W, H, FONT),
             '<rect width="%d" height="%d" rx="18" fill="#f6f7f9" stroke="#d5dae1"/>' % (W, H),
             '<text x="%d" y="52" font-size="34" font-weight="800" fill="#1b1f24">%s</text>' % (PAD_X, escape(layer["name"]))]
    n = layer["name"]
    if n == "Base":
        lines = [("Default layer", ""), ("Return: ", "double-tap the 2× Base key on any other layer")]
    else:
        if n in reach:
            first = ("Hold: ", " or ".join(reach[n]) + " on Base")
        elif n == "Game":
            first = ("Single tap: ", "the Game key on the Num layer (J-position key)")
        else:
            first = ("Reach: ", "no key yet, assign one in ZMK Studio")
        dt = [l for l in layer["locks"] if "single tap" not in l]
        lines = [first]
        if dt:
            lines.append(("Lock: ", "double-tap the 2× %s key on " % n + " | ".join(
                l.replace(" layer, ", " layer: ") for l in dt)))
    for i, (a, b) in enumerate(lines):
        parts.append('<text x="%d" y="%d" font-size="20" fill="#1b1f24"><tspan font-weight="700">%s</tspan>'
                     '<tspan fill="#3d4652">%s</tspan></text>' % (PAD_X, 86 + i * 28, escape(a), escape(b)))
    for k, g in zip(layer["keys"], GEO):
        parts.append(key_svg(k, g))
    parts.append("</svg>")
    return "\n".join(parts)


for l in layers:
    (OUT / (l["name"].lower() + ".svg")).write_text(layer_svg(l))

# legend
items = [("mod", "tap / hold modifier"), ("layer", "tap / hold layer"), ("lock", "double-tap layer lock"),
         ("bt", "Bluetooth"), ("boot", "bootloader / Studio"), ("mouse", "mouse"), ("app", "app launcher"),
         ("edit", "edit shortcut"), ("none", "no binding")]
LW, LH = 1500, 150
leg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s">'
       % (LW, LH, LW, LH, FONT),
       '<rect width="%d" height="%d" rx="18" fill="#f6f7f9" stroke="#d5dae1"/>' % (LW, LH)]
for i, (kind, name) in enumerate(items):
    x = 30 + (i % 5) * 270
    y = 40 + (i // 5) * 50
    dash = ' stroke-dasharray="4 3"' if kind == "none" else ""
    leg.append('<rect x="%d" y="%d" width="30" height="30" rx="7" fill="%s" stroke="%s" stroke-width="1.5"%s/>'
               % (x, y, FILL[kind], "#2563eb" if kind == "bt" else STROKE.get(kind, "#aeb6c2"), dash))
    leg.append('<text x="%d" y="%d" font-size="19" fill="#1b1f24">%s</text>' % (x + 42, y + 22, escape(name)))
x = 30 + 4 * 270
y = 40 + 50
leg.append('<rect x="%d" y="%d" width="30" height="30" rx="7" fill="#fff" stroke="#d97706" stroke-width="3" stroke-dasharray="6 4"/>' % (x, y))
leg.append('<text x="%d" y="%d" font-size="19" fill="#1b1f24">key you hold to reach the layer</text>' % (x + 42, y + 22))
leg.append("</svg>")
(OUT / "legend.svg").write_text("\n".join(leg))
print([p.name for p in sorted(OUT.iterdir())])
