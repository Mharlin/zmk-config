"""Render docs/layout.html (all layers, colour coded) from config/piantor_pro_bt_5col.keymap.

Usage: python3 scripts/render_layout.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
keymap_path = ROOT / "config" / "piantor_pro_bt_5col.keymap"
template_path = ROOT / "scripts" / "layout_template.html"
out_path = ROOT / "docs" / "layout.html"
text = keymap_path.read_text()

SYM = {
    "SQT": "'", "COMMA": ",", "DOT": ".", "FSLH": "/", "BSLH": "\\", "SEMI": ";", "EQUAL": "=",
    "GRAVE": "`", "LBKT": "[", "RBKT": "]", "LBRC": "{", "RBRC": "}", "AMPS": "&", "STAR": "*",
    "LPAR": "(", "RPAR": ")", "COLON": ":", "DLLR": "$", "PRCNT": "%", "CARET": "^", "PLUS": "+",
    "TILDE": "~", "EXCL": "!", "AT": "@", "HASH": "#", "PIPE": "|", "UNDER": "_", "MINUS": "-",
    "SPACE": "Space", "RET": "Enter", "BSPC": "⌫", "DEL": "Del", "TAB": "Tab", "ESC": "Esc",
    "LGUI": "⌘", "LALT": "⌥", "LCTRL": "⌃", "LSHFT": "⇧", "RALT": "⌥R",
    "LEFT": "←", "DOWN": "↓", "UP": "↑", "RIGHT": "→", "PG_DN": "PgDn", "PG_UP": "PgUp",
    "HOME": "Home", "END": "End", "INS": "Ins", "K_APP": "Menu", "PSCRN": "PrtSc", "SLCK": "ScrLk",
    "PAUSE_BREAK": "Pause", "C_PREV": "⏮", "C_NEXT": "⏭", "C_VOL_DN": "Vol−", "C_VOL_UP": "Vol+",
    "C_MUTE": "Mute",
}
MODS = {"LGUI": "⌘", "LALT": "⌥", "LCTRL": "⌃", "LSHFT": "⇧", "RALT": "⌥R"}
LAYERS = {"BASE": "Base", "NAV": "Nav", "MOUSE": "Mouse", "BUTTON": "Button", "NUM": "Num",
          "SYM": "Sym", "FUN": "Fun", "MEDIA": "Media", "GAME": "Game", "SPARE": "Spare"}
SC = {"SC_REDO": "Redo", "SC_PASTE": "Paste", "SC_COPY": "Copy", "SC_CUT": "Cut", "SC_UNDO": "Undo"}
TD = {"td_base": "Base", "td_num": "Num", "td_nav": "Nav", "td_sym": "Sym", "td_mouse": "Mouse",
      "td_fun": "Fun", "td_media": "Media"}


TD_KEYS = {"&" + k for k in TD}
HYPER = {"S": "Slack", "H": "Herdr", "V": "VS Code", "G": "Gemini", "Z": "Zen", "O": "Obsidian", "C": "Claude", "D": "COS", "W": "Split", "X": "Herdr full"}


def kp(name):
    m = re.fullmatch(r"L([AGSC])\((.+)\)", name)
    if m:
        mod = {"A": "⌥", "G": "⌘", "S": "⇧", "C": "⌃"}[m.group(1)]
        return mod + kp(m.group(2))[0]
    m = re.fullmatch(r"N(\d)", name)
    if m:
        return m.group(1)
    return SYM.get(name, name)


def label(b):
    """Return (tap, hold, kind)."""
    name, *p = b
    if name == "&none":
        return ("", "", "none")
    if name == "&kp":
        m = re.fullmatch(r"LG\(LA\(LC\(LS\((\w)\)\)\)\)", p[0])
        if m:
            return (HYPER[m.group(1)], "✦" + m.group(1), "app")
        return (kp(p[0]), "", "key")
    if name in ("&hml", "&hmr"):
        return (kp(p[1]), MODS[p[0]], "mod")
    if name == "&lt":
        return (kp(p[1]), LAYERS[p[0]], "layer")
    if name == "&bspc_num":
        return ("⌫", "Num", "layer")
    if name == "&del_fn":
        return ("Del", "Fun", "layer")
    if name == "&sk":
        return (kp(p[0]), "sticky", "mod")
    if name == "&to":
        return ("", "lock " + LAYERS[p[0]], "lock")
    if name.startswith("&td_"):
        return ("", "2× " + TD[name[1:]], "lock")
    if name == "&mmv":
        return ("Mouse " + p[0].replace("MOVE_", "").title(), "", "mouse")
    if name == "&msc":
        return ("Scroll " + p[0].replace("SCRL_", "").title(), "", "mouse")
    if name == "&mkp":
        return ("Click " + p[0].replace("MB", ""), "", "mouse")
    if name == "&bt":
        if p[0] == "BT_CLR":
            return ("BT clear", "", "bt")
        return ("BT " + str(int(p[1]) + 1), "profile " + str(int(p[1]) + 1), "bt")
    if name == "&bootloader":
        return ("Boot", "bootloader", "boot")
    if name == "&studio_unlock":
        return ("Studio", "unlock", "boot")
    if name == "&caps_word":
        return ("Caps Word", "", "key")
    if name == "&a_um_mm":
        return ("Ä", "", "key")
    if name == "&o_um_mm":
        return ("Ö", "", "key")
    return (name, "", "key")


def tokens(body):
    out = []
    for t in body.split():
        if t.startswith("&"):
            out.append([t])
        elif t in SC:
            out.append([t])
        else:
            out[-1].append(t)
    return out


def where(pos):
    base = {",": "comma", ".": "dot", "/": "slash", "'": "apostrophe"}.get(
        layers[0]["keys"][pos]["tap"], layers[0]["keys"][pos]["tap"])
    return "%s thumb" % base if pos >= 30 else "%s-position key" % base


layers = []
raw = []
for m in re.finditer(r'display-name = "(\w+)";\s*bindings = <(.*?)>;', text, re.S):
    body = re.sub(r"//.*", "", m.group(2))
    toks = tokens(body)
    keys = []
    for b in toks:
        if b[0] in SC:
            keys.append({"tap": SC[b[0]], "hold": "", "kind": "edit"})
        else:
            tap, hold, kind = label(b)
            keys.append({"tap": tap, "hold": hold, "kind": kind})
    assert len(keys) == 36, (m.group(1), len(keys))
    layers.append({"name": m.group(1), "keys": keys, "how": [], "locks": []})
    raw.append(toks)

by_name = {l["name"]: l for l in layers}
base = raw[0]
for pos, b in enumerate(base):
    if b[0] in ("&lt", "&del_fn"):
        target = by_name[LAYERS[b[1]]]
        target["how"].append("Hold the %s" % where(pos))
        target["keys"][pos]["held"] = True
for layer, toks in zip(layers, raw):
    for pos, b in enumerate(toks):
        if b[0] in TD_KEYS:
            by_name[TD[b[0][1:]]]["locks"].append("%s layer, %s" % (layer["name"], where(pos)))
for layer, toks in zip(layers, raw):
    for pos, b in enumerate(toks):
        if b[0] == "&to":
            by_name[LAYERS[b[1]]]["locks"].append("%s layer, %s (single tap)" % (layer["name"], where(pos)))
            layer["keys"][pos]["held"] = False
by_name["Base"]["how"].append("Default layer")

html = template_path.read_text().replace("__DATA__", json.dumps(layers, ensure_ascii=False))
out_path.write_text(html)
print("layers:", [l["name"] for l in layers])
