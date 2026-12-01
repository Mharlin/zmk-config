#!/usr/bin/env python3
"""Build docs/launcher/Piantor-Hyper-Launchers.alfredworkflow: one Hyper+letter hotkey per app."""
import plistlib
import uuid
import zipfile
from pathlib import Path

HYPER = 131072 | 262144 | 524288 | 1048576  # shift | control | option | command
APPS = [
    # (letter, macOS virtual keycode, app path)
    ("S", 1, "/Applications/Slack.app"),
    ("H", 4, str(Path.home() / "Applications/Herdr.app")),
    ("V", 9, "/Applications/Visual Studio Code.app"),
    ("I", 34, "/Applications/IntelliJ IDEA.app"),
    ("Z", 6, "/Applications/Zen.app"),
    ("L", 37, "/Applications/Logseq.app"),
    ("C", 8, "/Applications/Claude.app"),
]

objects, connections, uidata = [], {}, {}
for i, (letter, keycode, path) in enumerate(APPS):
    trigger, action = str(uuid.uuid5(uuid.NAMESPACE_URL, f"trigger-{letter}")).upper(), str(uuid.uuid5(uuid.NAMESPACE_URL, f"action-{letter}")).upper()
    objects.append({
        "type": "alfred.workflow.trigger.hotkey", "uid": trigger, "version": 2,
        "config": {"action": 0, "argument": 0, "focusedappvariable": False, "focusedappvariablename": "",
                   "hotkey": keycode, "hotmod": HYPER, "hotstring": f"⌃⌥⇧⌘{letter}",
                   "leftcursor": False, "modsmode": 0, "relatedAppsMode": 0},
    })
    objects.append({
        "type": "alfred.workflow.action.launchfiles", "uid": action, "version": 1,
        "config": {"paths": [path], "toggle": True},
    })
    connections[trigger] = [{"destinationuid": action, "modifiers": 0, "modifiersubtext": "", "vitoclose": False}]
    uidata[trigger] = {"xpos": 30, "ypos": 30 + 120 * i}
    uidata[action] = {"xpos": 300, "ypos": 30 + 120 * i}

info = {
    "bundleid": "com.mharlin.piantor-hyper-launchers", "name": "Piantor Hyper Launchers",
    "createdby": "Mharlin", "category": "Productivity", "disabled": False, "webaddress": "",
    "description": "Hyper+letter launches or toggles an app, sent by the Piantor Nav layer",
    "readme": "Hyper = Cmd+Opt+Ctrl+Shift. S Slack, H Herdr, V VS Code, I IntelliJ, Z Zen, L Logseq, C Claude. Same key hides the app again.",
    "connections": connections, "objects": objects, "uidata": uidata, "variables": {}, "variablesdontexport": [],
}

out = Path(__file__).resolve().parent.parent / "docs/launcher/Piantor-Hyper-Launchers.alfredworkflow"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("info.plist", plistlib.dumps(info))
print(out)
