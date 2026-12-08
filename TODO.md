# TODO

Ideas and things to implement for the Piantor Pro BT keymap. Plain checklist, newest ideas at the bottom of each group.

## 0. New layers

- [ ] Hardware-check Game: tap the J-position key on Num to lock, type, double-tap the O-position key to leave. Check it survives a power cycle.
- [ ] Decide what the Spare layer (id 9) is for, and add an entry key for it.

## 1. Verify the prepared Studio build

- [x] Flash the prepared combined Studio USB/BLE build to the left half; it returned over USB on 30 November 2026. The right half does not need a flash for central keymap changes.
- [ ] Verify USB Studio connection and a binding write, readback and power-cycle persistence. BLE readback was verified previously; writes remain untested.
- [ ] Verify Delete/Fun tap-then-hold repeat. Backspace/Num repeat was confirmed on hardware.
- [ ] Before changing firmware or restoring stock, capture and review saved Studio bindings. Restore Stock Settings discards those bindings; do not use full settings-reset firmware casually because it also erases pairings.

- [ ] Flash the latest build (GitHub Actions run 46642144295, all green) from a computer that allows USB drives. Left half first, then right. See "Flashing" in `AGENTS.md`.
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
| Left bottom row | Hyper+W types `/wrap` (Z), Hyper+X types `/handoff` (X), `td_num` lock (C), Hyper+D COS dashboard (D). `td_base` moved to the Esc thumb, it is the only way out of a locked Nav layer | Keep, check `td_num` is actually used |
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
- [x] Hyper+D (D), Hyper+W (Z) and Hyper+X (X) on Nav, Alfred actions installed, applied to the keyboard through Studio with no flash (bead users-planning-1mp95).
- [x] Karabiner check: `rst` typed on the Piantor came out as `rst` (2026-12-01), no change to Karabiner needed.

## Open bug: fast "th" hides Herdr and opens a tab (seen several times, 2026-12-03)

- [ ] Cause not found. The matching Herdr binds are `cmd-h` (hide), `cmd-m` (minimize) and `cmd-t` (new tab), but the T-position key is a Shift hold-tap and the keymap sends no Cmd. Karabiner EventViewer shows only `t`, `h`.
- Karabiner's Colemak-DH rule has no device condition and the Piantor (vendor 7504) is not in the profile's device list, yet `rst` passes unchanged, so the rule is probably not applied.
- Next: capture events after Karabiner with modifier flags. An event tap from a terminal logged nothing, so grant Input Monitoring to the terminal first. Then repeat while the misfire happens, and compare with the live Studio state (`zmk-studio-cli get-keymap`, needs USB).

## Ideas

- [ ] Add more items here as they come up.
