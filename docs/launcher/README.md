# App launcher chords

Nav layer (hold the Space thumb) sends one plain Hyper chord per action (apps, the COS URL, and two window layouts). Hyper = Cmd+Opt+Ctrl+Shift, `LG(LA(LC(LS(<letter>))))` in ZMK. The Mac acts on the chord.

| Nav key position | App | Chord |
| --- | --- | --- |
| Q-position | Slack | Hyper+S |
| W-position | Herdr | Hyper+H |
| F-position | VS Code | Hyper+V |
| P-position | Gemini | Hyper+G |
| B-position | Zen | Hyper+Z |
| G-position | Obsidian | Hyper+O |
| V-position | Claude | Hyper+C |
| D-position | COS dashboard (opens http://127.0.0.1:7878/) | Hyper+D |
| Z-position | Herdr left half, Zen right half on the main display | Hyper+W |
| X-position | Herdr fills the main display | Hyper+X |

## Which tool owns the chords: Alfred

Alfred Powerpack is licensed on this Mac, so the Alfred workflow is the pick. Each chord is a Hotkey trigger wired to Launch Apps/Files with "Toggle visibility for apps" on, so the same key hides the app again. Karabiner's `open -a` can only launch or focus.

Do not enable both. Karabiner grabs the key before Alfred sees it, so with both installed Karabiner wins and the toggle never happens. `karabiner-launcher.json` is the fallback if Alfred is ever dropped.

## Files

- `Piantor-Hyper-Launchers.alfredworkflow`: standalone export, only needed to set Alfred up on another Mac. Built by `scripts/build_alfred_workflow.py`.
- `python3 scripts/build_alfred_workflow.py --install` writes the workflow straight into Alfred's workflows folder (`~/.config/alfred/Alfred.alfredpreferences/workflows/`, the sync folder), then `osascript -e 'tell application id "com.runningwithcrayons.Alfred" to reload workflow "com.mharlin.piantor-hyper-launchers"'` reloads it. Changing an app means editing `APPS` in that script and re-running, with no manual import. The script finds Alfred's live preferences folder from `~/Library/Application Support/Alfred/prefs.json` (`current`), falling back to the `syncfolder` default. On this Mac that is `~/Library/Application Support/Alfred`, not `~/.config/alfred`; the dotfiles repo (chezmoi) also holds a copy of this workflow under `private_dot_config/alfred/`, which only takes effect if Alfred's preferences folder is set to `~/.config/alfred`. Gemini and Obsidian are not installed on this Mac, so Hyper+G and Hyper+O do nothing here. Installed 2026-12-01, all 7 chords confirmed working on the keyboard.
- `karabiner-launcher.json`: Karabiner fallback, passes `karabiner_cli --lint-complex-modifications`. Not installed.

## On another Mac

Tell the agent "install the Alfred launcher workflow". In a clone of this repo it runs `python3 scripts/build_alfred_workflow.py --install` (needs the Alfred Powerpack and Alfred running). The script finds Alfred's sync folder, writes the workflow there, warns if an app is not at its expected path, and reloads Alfred. Fix a warned path in `APPS` and re-run. The keyboard side needs nothing, the chords come from the keyboard itself.

## Conflict check against the existing Karabiner config

- `ctrl+cmd+opt+U` input-language rule: needs exactly those three modifiers, so Hyper+U does not match. No launcher uses U.
- Colemak remap rule: its `optional` modifiers do not include Shift, so it never matches a Hyper chord. Hyper chords pass through it untouched.
- That Colemak rule has no device condition and the Piantor (USB 1d50:615e) is not in Karabiner's ignored devices, only the old Kyria is. Letters from the Piantor are already Colemak-DH from the firmware, so this looks like a double remap. Not changed here, check by typing `rst` on the Piantor with Karabiner running.
