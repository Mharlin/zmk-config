# TODO

Ideas and things to implement for the Piantor Pro BT keymap. Plain checklist, newest ideas at the bottom of each group.

## 1. Flash the latest firmware and use ZMK Studio

Goal: change key bindings over USB with [ZMK Studio](https://zmk.studio), with no rebuild, no Bluetooth and no reflash for every tweak.

- [ ] Flash the latest build (GitHub Actions run 46372199009, all green) from a computer that allows USB drives. Left half first, then right. See "Flashing" in `AGENTS.md`.
- [ ] If pairing misbehaves, flash `*_settings_reset.uf2` to both halves first.
- [ ] Connect the left half over USB, unlock Studio (Esc thumb + W-position key on the Media layer), open Studio and confirm the keymap loads.
- [ ] Rebind one key in Studio and confirm it survives a power cycle.

What Studio can and cannot do (from the [ZMK Studio docs](https://zmk.dev/docs/features/studio)):

| Studio can | Studio cannot (yet) |
| --- | --- |
| Rebind any key to a behavior that already exists in the firmware, including the `app_*` macros, `&kp`, `&lt`, `&mo`, `&td_*` | Edit what a macro types (macro and tap-dance properties are planned, not available) |
| Rename layers, switch the physical layout | Create new behaviors, combos or conditional layers |
| | Add more layers than the keymap defines |

Caveats to know before relying on it:

- After the first Studio change, edits to `config/piantor_pro_bt_5col.keymap` are ignored by the keyboard until "Restore Stock Settings" is run in Studio. Pick one source of truth per change, Studio for quick binding tweaks, keymap for anything structural, and restore settings before flashing a keymap change.
- Decided 2026-12-01: Studio is the master for bindings, the repo mirrors it, and the agent does all edits (see "Studio is the master for bindings" in `AGENTS.md`).
- [ ] Plug the left half into this computer over USB, find the serial port (`ls /dev/cu.usbmodem*`), try `zmk-studio-cli` `get-keymap` and store the dump in the repo if it works.
- Studio is built into the left half only, so USB must go to the left half.
- Studio over Bluetooth only works with the Linux web app or the native apps. On macOS use USB (Chrome/Edge web app or the native macOS app).
- If the keyboard is connected over USB and Bluetooth at once, set the output to USB (`&out OUT_USB`) while using Studio.

## 2. Review the Nav-layer shortcuts

Current Nav layer (hold the left-middle thumb, Space). Proposal column is a suggestion, decide per row.

| Key group | Current | Proposal |
| --- | --- | --- |
| Left top row | Slack, Herdr, VS Code, IntelliJ launcher macros (Zen is in the inner column) | Keep the keys, change how they launch (item 3) |
| Left inner column | Zen (top), Logseq (home), Claude (bottom) launcher macros | Keep the keys, same change as above |
| Left home row | GUI, Alt, Ctrl, Shift as plain held modifiers | Keep. Note they are plain `&kp`, not sticky, despite older notes |
| Left bottom row | `td_base`, `td_num` layer-lock double-taps (the D-position `td_nav` self-lock was removed, it could not work) | Keep, check both are actually used |
| Left thumbs | all `&none` | Candidate slots for Esc, Tab or Cmd+Tab |
| Right top row | Redo, Paste, Copy, Cut, Undo | Keep. The same five keys are duplicated on the Mouse, Button and Media layers, so remove them there if the slots are needed |
| Right home row | Left, Down, Up, Right, Caps Word | Keep arrows. Check Caps Word is used on Nav |
| Right bottom row | Ins, Home, PgDn, PgUp, End | Ins is rarely useful, candidate to replace |
| Right thumbs | Enter, Backspace, Delete | Keep |

- [ ] Decide keep, change or remove for each row above.
- [ ] Missing shortcuts worth considering: word jump (Alt+Left/Right), line start/end (Cmd+Left/Right), Cmd+Tab app switcher, Cmd+` window cycling, tab switching (Ctrl+Tab), screenshot.
- [ ] The keymap comment above the `app_*` macros says "Spotlight/Raycast", the launcher is Alfred. Fix when the keymap is next edited.

## 3. Better way to launch apps than typing into Alfred

Today each launcher key presses Cmd+Space, waits 200 ms, types the app name and presses Enter. Downsides: depends on a fixed delay, breaks if Alfred is slow or its hotkey changes, changing a name needs a firmware rebuild, and the typed text cannot be changed in Studio.

Recommendation: send one unique chord per app with a plain `&kp`, and let the Mac act on the chord.

- Use a Hyper chord (Cmd+Opt+Ctrl+Shift+letter, `LG(LA(LC(LS(S))))` in ZMK) per app. No app binds it, and Alfred accepts it as a hotkey.
- F14-F19 chords also work for Karabiner, but F13-F19 as Alfred hotkeys are not verified, so Hyper is the safer default.
- Because each key becomes a plain `&kp`, Studio can rebind it (a typing macro cannot be edited in Studio, a `&kp` can), and the 200 ms wait and typed text go away.

Two ways to act on the chord:

| Option | How | Pros | Cons |
| --- | --- | --- | --- |
| A. Alfred workflow | One workflow, per app a Hotkey trigger connected to a Launch Apps/Files action ([Alfred help](https://www.alfredapp.com/help/workflows/getting-started/hotkey-to-action-to-notification/)). The action has a "Toggle visibility for apps" option, so the same key can hide the app again | Global hotkey, no Alfred window shown first, toggle show/hide | Needs the Alfred Powerpack, config lives in Alfred outside this repo |
| B. Karabiner-Elements | One rule per chord with `to: [{ "shell_command": "open -a 'Herdr.app'" }]` ([docs](https://karabiner-elements.pqrs.org/docs/json/complex-modifications-manipulator-definition/to/shell-command/)). Karabiner is already used here (F13 to Fn) | No Alfred dependency, plain JSON that can be stored in this repo and linted with `karabiner_cli --lint-complex-modifications` | `open -a` only launches or focuses, no toggle. A second shell command terminates a still-running first one |

Recommended: option A if the Powerpack is installed (toggle visibility is the nicer behaviour), otherwise option B. Option B's JSON can live in this repo, option A's workflow can be exported as an `.alfredworkflow` file and committed the same way.

- [ ] Check the Alfred Powerpack is active on this Mac.
- [ ] Pick the chord scheme (Hyper + letter) and write the app to chord table here.
- [ ] Build the Alfred workflow or Karabiner rule file, store the export or JSON in the repo (for example `docs/launcher/`).
- [ ] Replace the `app_*` macros in the keymap with the chord `&kp` bindings, regenerate `docs/layout.html` and `docs/layout.png` (see `AGENTS.md`), then rebuild and flash.
- [ ] Remove the unused `app_*` macros from the keymap once the new keys work.

## Ideas

- [ ] Add more items here as they come up.
