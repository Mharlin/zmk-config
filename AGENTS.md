# AGENTS.md - zmk-config (Piantor Pro BT, 36-key)

## What this is
ZMK firmware config for a Keebart **Piantor Pro BT, 36-key (5-column)** wireless split keyboard. The keymap is a port of the owner's QMK Kyria keymap (`keyboards/splitkb/kyria/keymaps/mharlin` in the `mharlin/qmk_firmware` fork): Colemak-DH, home row mods, 8 layers (Base, Nav, Mouse, Button, Num, Sym, Fun, Media) plus Game (QWERTY, lock with the J-position key on Num) and Spare (empty).

## Layout
- `config/piantor_pro_bt_5col.keymap` - the keymap (edit this)
- `config/piantor_pro_bt_5col.conf` - Kconfig options (pointing, sleep, BT power)
- `boards/` - vendor board definitions + `sharp_mip` display shield, copied from keebart/zmk-config. Don't edit unless necessary.
- `build.yaml` - CI build matrix: `piantor_pro_bt_5col_left/right` + `sharp_mip`, and `settings_reset` for each half.

## Git remotes
- `origin` = `Mharlin/zmk-config` (push here, branch `main`)
- `upstream` currently points to `zmkfirmware/unified-zmk-config-template`, not the vendor. Check remotes and live state before fetching or merging any vendor changes.
- With `gh`, always pass `-R Mharlin/zmk-config`; the default repo may resolve to the old upstream template.

## Building
- GitHub Actions: `gh workflow run "Build ZMK firmware" -R Mharlin/zmk-config`, then `gh run watch <id> -R Mharlin/zmk-config` and `gh run download <id> -R Mharlin/zmk-config`. ~3 min. Artifacts are the `.uf2` files.
- Local build (tested, verified byte-identical to CI): `scripts/build-firmware.sh` runs the same build in Docker (`zmkfirmware/zmk-build-arm:stable`), reading `build.yaml` via `scripts/zmk_matrix.py`.
  - Needs Docker running and python3. First run downloads ZMK + Zephyr (~1 GB, several minutes, more if any Zephyr HAL repo fetch is flaky and needs a retry) into `.build/` (gitignored, never commit it).
  - Flags: `--update` forces `west update`, `--clean` wipes `.build/` and rebuilds from scratch.
  - Output: `.build/firmware/*.uf2` (left/right + settings_reset). Confirmed `cmp`-identical to the artifacts from the matching GitHub Actions run.
  - Two container quirks the script works around: (1) `west update` hits a git "dubious ownership" error on the bind-mounted repo, fixed by `git config --global --add safe.directory '*'` on every container invocation; (2) `west zephyr-export` registers the Zephyr CMake package under `$HOME`, which doesn't persist across `--rm` containers unless `$HOME` is bind-mounted too (`.build/container-home/`) — without that, `west build` fails with `find_package(Zephyr)` not found.

## Flashing and hardware status
- Normal firmware flashes preserve Bluetooth and split pairings. Do not use settings-reset firmware without explicit authorization; it erases pairings as well as Studio settings.
- Connect a half with a USB-C data cable, double-press reset, and copy its matching UF2 to the mounted bootloader drive. Flash left (central) first when both need updates.
- Esc/Media + Q-position enters the left bootloader; Esc/Media + M-position enters the right bootloader. Only the half whose key is pressed resets.
- The left half was flashed on 30 November 2026 with the prepared Studio USB/BLE firmware and returned over USB; Studio access remains to be verified. Earlier Studio BLE readback and Backspace/Num tap-then-hold repeat were verified. Delete/Fun repeat was flashed but has not been hardware verified; it replaces F13. Central keymap changes need only a left flash.
- Studio saved bindings can override later firmware keymap defaults; inspect and preserve them before applying firmware. See README for restore implications.

## Layers added without flashing (2026-12-08)
- Game (id 8) and Spare (id 9) were added in Studio state with `zmk-studio-cli keymap add-layer`, `set-layer-props`, `set-layer-binding` (`&to` is behavior 16, param1 = layer id) and `save-changes`; the keymap mirrors them as `game_layer` / `spare_layer`. Two reserved slots are left (`available_layers: 2`), so more layers can be added the same way. Studio port on this Mac: `/dev/cu.usbmodem101`; Zen's ZMK Studio tab must be closed or it holds the port.
- Not hardware verified: Game typing, the lock key and the exit, and persistence across a power cycle.

## Still to verify on hardware
- Delete/Fun tap, hold and tap-then-hold repeat; home row mods and other thumb layer-taps
- Å/Ä/Ö on Num, pointing keys, Bluetooth profile selection and clearing
- Studio USB and a saved binding write and power-cycle persistence
- App launcher keys on the Nav layer send Hyper chords (see `docs/launcher/`): the Alfred workflow must be imported and each chord must open its app

## Conventions
- Keep README.md in sync with keymap/config changes.
- `TODO.md` holds open ideas and tasks. Tick or remove items there when done.
- After a keymap change, regenerate `docs/layout.html` with `python3 scripts/render_layout.py` and refresh `docs/layout.png` with `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --hide-scrollbars --force-device-scale-factor=1 --screenshot=docs/layout.png --window-size=1000,4200 file://$PWD/docs/layout.html`.
- ZMK Studio unlock is the W-position key on the Media layer. Studio is only enabled on the left half build (`snippet: studio-rpc-usb-uart` and `CONFIG_ZMK_STUDIO` in `build.yaml`).
- Tap-dance layer-lock keys: single tap does nothing, double tap = `&to <layer>`. A lock only sticks when it targets a different layer than the one held with a thumb (ZMK v0.3: `&to` and `&mo` share one on/off bit per layer, so releasing the thumb switches the lock off). Never put a `td_X` for layer X on layer X. Fun has no lock.

## Runbook: flash a new build and re-apply Studio state
1. `git pull`, then `gh run list -R Mharlin/zmk-config --limit 1` for the latest green run, `gh run download <id> -R Mharlin/zmk-config` for the `.uf2` files.
2. Flash the left half only (see Flashing above). Right half only for pairing or board-level changes.
3. Studio (or the CLI) `core reset-settings`, i.e. "Restore Stock Settings", once. The keyboard now runs the repo keymap, which mirrors the last Studio state, so nothing usually needs re-applying.
4. Check: unlock (Esc thumb + W-position key on the Media layer), plug the left half in, `zmk-studio-cli -p /dev/cu.usbmodem* keymap get-keymap` and diff against `docs/studio-keymap-dump.txt`. Re-apply any difference with `set-layer-binding` then `save-changes` (see Studio section for the encoding), and refresh the dump.
5. Press each Nav launcher key once to confirm the app opens.

## Runbook: Alfred launcher on another Mac
Ask the agent "install the Alfred launcher workflow". It runs, in a clone of this repo: `python3 scripts/build_alfred_workflow.py --install`. That writes the workflow into Alfred's sync folder (read from `defaults read com.runningwithcrayons.Alfred-Preferences syncfolder`), warns about any app missing at its path, and reloads Alfred. Needs the Alfred Powerpack and Alfred running. To change an app, edit `APPS` in that script and re-run it. Without a repo clone, double-click `docs/launcher/Piantor-Hyper-Launchers.alfredworkflow`. Details: `docs/launcher/README.md`.

## Studio is the master for bindings (decided 2026-12-01)
- **Default: always use Studio when it can do the change, and never add a new ZMK behavior, macro or flash for something Studio or the Mac side can do.** Order of preference: (1) Studio rebind to an existing behavior, (2) a Hyper chord from Studio plus an Alfred action on the Mac (`scripts/build_alfred_workflow.py`, e.g. typed text or a URL), (3) a keymap change, CI build and flash only when Studio cannot express it (new macro, tap-dance or hold-tap behavior, timings, layer count). Say in the reply which route was used and why, when it is not (1).
- The user makes all edits through the agent, even Studio ones. The keyboard (left half, flash settings) holds the Studio state, this repo mirrors it.
- Studio has no export. Mirroring = the user says what changed, or the agent reads it with `zmk-studio-cli` (https://github.com/electronicmaterialsoffice/zmk-studio-cli, MIT, Python, USB only) with the left half plugged into this computer: `get-keymap`, `set-layer-binding`, `save-changes`. Works on this hardware (2026-12-01): port `/dev/cu.usbmodem2101`, `core get-lock-state` must say UNLOCKED. Quirks: `set-layer-binding` needs `param2` (pass `0`), Base is layer id 0 and Nav is 1, a plain `&kp` is behavior 9 with `param1 = 0x07 << 16 | usage | mods << 24` (Hyper = `0x0F`), and `save-changes` persists. Installed on this Mac in `~/dev/zmk-studio-cli/.venv` (`.venv/bin/zmk-studio-cli`), elsewhere install in a venv from a clone with `uv pip install -e`. Nav layer id is 1, positions are row-major by Base letter (Z=20, X=21, D=23, Esc thumb=30), `td_base` is behavior 17. Last dump of the keyboard: `docs/studio-keymap-dump.txt`.
- Studio can only point a key at a behavior already in the firmware. Macro text, tap-dance and hold-tap settings and timings, and the layer count (2 reserved layers `extra_layer_1/2`) need a keymap change, a CI build and a flash.
- A keyboard that holds Studio state ignores `.keymap` edits until "Restore Stock Settings" in Studio. After flashing a keymap change: restore stock settings once, then re-apply the Studio edits. Plain `.uf2` flashes keep Studio state, `*_settings_reset.uf2` wipes it.
- Only the left half needs flashing for keymap changes (it is the central and holds all layers and behaviors). Flash the right half only for pairing or board-level changes.
- Whenever a Studio edit is mirrored, regenerate `docs/layout.html` and `docs/layout.png`. Also refresh the personal wiki pictures: `python3 scripts/render_wiki_svgs.py ~/work/llm-wiki/personal/attachments/piantor-keymap`, then commit and push them to `Mharlin/personlig-llm-wiki` (page `personal/tools/piantor-keymap.md`).
- Always name a key position by the letter it has on the Base layer (e.g. "the H-position key", "the Space thumb"), never by row/column counting or a numeric index. `scripts/render_layout.py` follows the same rule.
- Don't commit `*.uf2` (gitignored by the template).
