# App launcher chords

Nav layer (hold the Space thumb) sends one plain Hyper chord per app. Hyper = Cmd+Opt+Ctrl+Shift, `LG(LA(LC(LS(<letter>))))` in ZMK. The Mac acts on the chord.

| Nav key position | App | Chord |
| --- | --- | --- |
| Q-position | Slack | Hyper+S |
| W-position | Herdr | Hyper+H |
| F-position | VS Code | Hyper+V |
| P-position | IntelliJ IDEA | Hyper+I |
| B-position | Zen | Hyper+Z |
| G-position | Logseq | Hyper+L |
| V-position | Claude | Hyper+C |

## Which tool owns the chords: Alfred

Alfred Powerpack is licensed on this Mac, so the Alfred workflow is the pick. Each chord is a Hotkey trigger wired to Launch Apps/Files with "Toggle visibility for apps" on, so the same key hides the app again. Karabiner's `open -a` can only launch or focus.

Do not enable both. Karabiner grabs the key before Alfred sees it, so with both installed Karabiner wins and the toggle never happens. `karabiner-launcher.json` is the fallback if Alfred is ever dropped.

## Files

- `Piantor-Hyper-Launchers.alfredworkflow`: import by double-click. Built by `scripts/build_alfred_workflow.py` (the Herdr path is `~/Applications/Herdr.app`, the rest are in `/Applications`). The plist keys for the hotkey and "toggle" option were written from the workflow format, not exported from Alfred, so check the 7 hotkeys and the toggle checkbox once after import and re-export from Alfred if anything is off.
- `karabiner-launcher.json`: Karabiner complex modifications, passes `karabiner_cli --lint-complex-modifications`. Import via Karabiner-Elements, Complex Modifications, Add predefined rule, Import from file.

## Conflict check against the existing Karabiner config

- `ctrl+cmd+opt+U` input-language rule: needs exactly those three modifiers, so Hyper+U does not match. No launcher uses U.
- Colemak remap rule: its `optional` modifiers do not include Shift, so it never matches a Hyper chord. Hyper chords pass through it untouched.
- That Colemak rule has no device condition and the Piantor (USB 1d50:615e) is not in Karabiner's ignored devices, only the old Kyria is. Letters from the Piantor are already Colemak-DH from the firmware, so this looks like a double remap. Not changed here, check by typing `rst` on the Piantor with Karabiner running.
