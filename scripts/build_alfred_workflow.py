#!/usr/bin/env python3
"""Build docs/launcher/Piantor-Hyper-Launchers.alfredworkflow: one Hyper+letter hotkey per app.

--install also writes the workflow straight into Alfred's workflows folder, so edits here need no manual import.
"""
import json
import plistlib
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path

HYPER = 131072 | 262144 | 524288 | 1048576  # shift | control | option | command
APPS = [
    # (letter, macOS virtual keycode, app path)
    ("S", 1, "/Applications/Slack.app"),
    ("H", 4, str(Path.home() / "Applications/Herdr.app")),
    ("V", 9, "/Applications/Visual Studio Code.app"),
    ("G", 5, "/Applications/Gemini.app"),
    ("Z", 6, "/Applications/Zen.app"),
    ("O", 31, "/Applications/Obsidian.app"),
    ("C", 8, "/Applications/Claude.app"),
]
URLS = [
    # (letter, macOS virtual keycode, url)
    ("D", 2, "http://127.0.0.1:7878/"),  # COS dashboard
]
TEXTS = [
    # (letter, macOS virtual keycode, text typed without Enter, so a stray press cannot fire into the wrong pane)
    ("W", 13, "/wrap"),
    ("X", 7, "/handoff"),
]

objects, connections, uidata = [], {}, {}
ACTIONS = [(l, k, "alfred.workflow.action.launchfiles", 1, {"paths": [p], "toggle": True}) for l, k, p in APPS] + [
    (l, k, "alfred.workflow.action.openurl", 1, {"openwith": "", "plusspaces": False, "url": u, "utf8": True}) for l, k, u in URLS]
ACTIONS += [(l, k, "alfred.workflow.action.script", 2, {
    "concurrent": False, "escaping": 102, "scriptargtype": 1, "scriptfile": "", "type": 0,
    # sleep lets the keyboard release the Hyper modifiers, or the typed letters would act as shortcuts
    "script": f"sleep 0.3; osascript -e 'tell application \"System Events\" to keystroke \"{t}\"'"}) for l, k, t in TEXTS]
for i, (letter, keycode, action_type, action_version, action_config) in enumerate(ACTIONS):
    trigger, action = str(uuid.uuid5(uuid.NAMESPACE_URL, f"trigger-{letter}")).upper(), str(uuid.uuid5(uuid.NAMESPACE_URL, f"action-{letter}")).upper()
    objects.append({
        "type": "alfred.workflow.trigger.hotkey", "uid": trigger, "version": 2,
        "config": {"action": 0, "argument": 0, "focusedappvariable": False, "focusedappvariablename": "",
                   "hotkey": keycode, "hotmod": HYPER, "hotstring": f"⌃⌥⇧⌘{letter}",
                   "leftcursor": False, "modsmode": 0, "relatedAppsMode": 0},
    })
    objects.append({
        "type": action_type, "uid": action, "version": action_version, "config": action_config,
    })
    connections[trigger] = [{"destinationuid": action, "modifiers": 0, "modifiersubtext": "", "vitoclose": False}]
    uidata[trigger] = {"xpos": 30, "ypos": 30 + 120 * i}
    uidata[action] = {"xpos": 300, "ypos": 30 + 120 * i}

info = {
    "bundleid": "com.mharlin.piantor-hyper-launchers", "name": "Piantor Hyper Launchers",
    "createdby": "Mharlin", "category": "Productivity", "disabled": False, "webaddress": "",
    "description": "Hyper+letter launches or toggles an app, sent by the Piantor Nav layer",
    "readme": "Hyper = Cmd+Opt+Ctrl+Shift. S Slack, H Herdr, V VS Code, G Gemini, Z Zen, O Obsidian, C Claude. Same key hides the app again. D opens the COS dashboard. W types /wrap, X types /handoff.",
    "connections": connections, "objects": objects, "uidata": uidata, "variables": {}, "variablesdontexport": [],
}

out = Path(__file__).resolve().parent.parent / "docs/launcher/Piantor-Hyper-Launchers.alfredworkflow"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("info.plist", plistlib.dumps(info))
print(out)

if "--install" in sys.argv:
    for _, _, app in APPS:
        if not Path(app).exists():
            print("warning: missing app", app)
    # Alfred 5/6 record the live preferences bundle in prefs.json ("current"); older setups use the
    # syncfolder default. Fall back to the default location.
    support = Path.home() / "Library/Application Support/Alfred"
    prefs_bundle = None
    try:
        current = json.loads((support / "prefs.json").read_text()).get("current")
        if current:
            prefs_bundle = Path(current).expanduser()
    except (OSError, ValueError):
        pass
    if prefs_bundle is None:
        sync = subprocess.run(["defaults", "read", "com.runningwithcrayons.Alfred-Preferences", "syncfolder"],
                              capture_output=True, text=True).stdout.strip()
        prefs_bundle = (Path(sync).expanduser() if sync else support) / "Alfred.alfredpreferences"
    folder = prefs_bundle / "workflows" / (
        "user.workflow." + str(uuid.uuid5(uuid.NAMESPACE_URL, info["bundleid"])).upper())
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "info.plist").write_bytes(plistlib.dumps(info))
    print(folder)
    subprocess.run(["osascript", "-e", 'tell application id "com.runningwithcrayons.Alfred" to reload workflow "%s"' % info["bundleid"]])
