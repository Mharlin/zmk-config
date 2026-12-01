# App launcher chords

Nav layer (hold the Space thumb) sends one plain Hyper chord per app. Hyper = Cmd+Opt+Ctrl+Shift, `LG(LA(LC(LS(<letter>))))` in ZMK. The Mac acts on the chord.

| Nav key position | App | Chord |
| --- | --- | --- |
| Q-position | Slack | Hyper+S |
| W-position | Herdr | Hyper+H |
| F-position | VS Code | Hyper+V |
| P-position | Gemini | Hyper+G |
| B-position | Zen | Hyper+Z |
| G-position | Obsidian | Hyper+O |
| V-position | Claude | Hyper+C |

## Which tool owns the chords: Alfred

Alfred Powerpack is licensed on this Mac, so the Alfred workflow is the pick. Each chord is a Hotkey trigger wired to Launch Apps/Files with "Toggle visibility for apps" on, so the same key hides the app again. Karabiner's `open -a` can only launch or focus.

Do not enable both. Karabiner grabs the key before Alfred sees it, so with both installed Karabiner wins and the toggle never happens. `karabiner-launcher.json` is the fallback if Alfred is ever dropped.

## Files

- `Piantor-Hyper-Launchers.alfredworkflow`: standalone export, only needed to set Alfred up on another Mac. Built by `scripts/build_alfred_workflow.py`.
- `python3 scripts/build_alfred_workflow.py --install` writes the workflow straight into Alfred's workflows folder (`~/.config/alfred/Alfred.alfredpreferences/workflows/`, the sync folder), then `osascript -e 'tell application id "com.runningwithcrayons.Alfred" to reload workflow "com.mharlin.piantor-hyper-launchers"'` reloads it. Changing an app means editing `APPS` in that script and re-running, with no manual import. Installed 2026-12-01.
- `karabiner-launcher.json`: Karabiner fallback, passes `karabiner_cli --lint-complex-modifications`. Not installed.
- The hotkey and "toggle" plist keys were written from the workflow format, not exported from Alfred. Alfred loads the workflow by its bundle id, but no chord has been pressed on a real keyboard yet. If one does nothing, open the workflow in Alfred, fix it, and re-export.

## Conflict check against the existing Karabiner config

- `ctrl+cmd+opt+U` input-language rule: needs exactly those three modifiers, so Hyper+U does not match. No launcher uses U.
- Colemak remap rule: its `optional` modifiers do not include Shift, so it never matches a Hyper chord. Hyper chords pass through it untouched.
- That Colemak rule has no device condition and the Piantor (USB 1d50:615e) is not in Karabiner's ignored devices, only the old Kyria is. Letters from the Piantor are already Colemak-DH from the firmware, so this looks like a double remap. Not changed here, check by typing `rst` on the Piantor with Karabiner running.
