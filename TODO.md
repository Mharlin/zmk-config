# TODO

Ideas and things to implement for the Piantor Pro BT keymap. Plain checklist, newest ideas at the bottom of each group.

## 1. Flash the latest firmware and use ZMK Studio

Goal: change key bindings over USB with [ZMK Studio](https://zmk.studio), with no rebuild, no Bluetooth and no reflash for every tweak.

- [ ] Flash the latest build (GitHub Actions run 46642144295, all green, includes the Nav /wrap, /handoff and Hyper+D changes) from a computer that allows USB drives. Left half first, then right. See "Flashing" in `AGENTS.md`.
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
- [x] `zmk-studio-cli get-keymap` works, dump in `docs/studio-keymap-dump.txt`.
- Studio is built into the left half only, so USB must go to the left half.
- Studio over Bluetooth only works with the Linux web app or the native apps. On macOS use USB (Chrome/Edge web app or the native macOS app).
- If the keyboard is connected over USB and Bluetooth at once, set the output to USB (`&out OUT_USB`) while using Studio.

## 2. Review the Nav-layer shortcuts

Current Nav layer (hold the left-middle thumb, Space). Proposal column is a suggestion, decide per row.

| Key group | Current | Proposal |
| --- | --- | --- |
| Left top row | Slack, Herdr, VS Code, Gemini launcher chords (Zen is in the inner column) | Keep, now Hyper chords (item 3) |
| Left inner column | Zen (top), Obsidian (home), Claude (bottom) launcher chords | Keep, same |
| Left home row | GUI, Alt, Ctrl, Shift as plain held modifiers | Keep. Note they are plain `&kp`, not sticky, despite older notes |
| Left bottom row | `/wrap` (Z), `/handoff` (X), `td_num` lock (C), Hyper+D COS dashboard (D). `td_base` moved to the Esc thumb, it is the only way out of a locked Nav layer | Keep, check `td_num` is actually used |
| Left thumbs | all `&none` | Candidate slots for Esc, Tab or Cmd+Tab |
| Right top row | Redo, Paste, Copy, Cut, Undo | Keep. The same five keys are duplicated on the Mouse, Button and Media layers, so remove them there if the slots are needed |
| Right home row | Left, Down, Up, Right, Caps Word | Keep arrows. Check Caps Word is used on Nav |
| Right bottom row | Ins, Home, PgDn, PgUp, End | Ins is rarely useful, candidate to replace |
| Right thumbs | Enter, Backspace, Delete | Keep |

- [ ] Decide keep, change or remove for each row above.
- [ ] Missing shortcuts worth considering: word jump (Alt+Left/Right), line start/end (Cmd+Left/Right), Cmd+Tab app switcher, Cmd+` window cycling, tab switching (Ctrl+Tab), screenshot.

## 3. Launch apps with Hyper chords (config done, live Mac config pending)

Done: the 7 Nav launcher keys are plain `&kp LG(LA(LC(LS(<letter>))))` Hyper chords in the keymap, the `app_*` macros are removed, and `docs/launcher/` holds the Alfred workflow (the pick, Powerpack is licensed) and a Karabiner fallback. Chords and conflict check: `docs/launcher/README.md`.

- [x] Alfred workflow installed straight into Alfred's sync folder (`scripts/build_alfred_workflow.py --install`). Chords confirmed working. Do not also enable the Karabiner file.
- [x] Nav keys rebound to the Hyper chords with `zmk-studio-cli` and saved (2026-12-01). Confirmed working.
- [ ] After the next flash and Restore Stock Settings, confirm the keymap's chords are what the keyboard holds.
- [x] Hyper+D (D-position, COS dashboard) and `/wrap` + `/handoff` macros (Z- and X-position) added to the keymap and Alfred workflow, pending flash (bead users-planning-1mp95). Then re-apply the Studio Nav launcher edits only if they differ from the keymap.
- [ ] Karabiner check: type `rst` on the Piantor with Karabiner running. `prb` means the Colemak rule double-remaps it, add a `device_unless` for vendor 7504 / product 24926, never `ignore: true`.

## Ideas

- [ ] Add more items here as they come up.
