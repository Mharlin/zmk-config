# ZMK config - Piantor Pro BT

36-key (5-column) Piantor Pro BT. Port of my QMK Kyria keymap (Colemak-DH, home row mods, 8 layers plus Game and Spare) to ZMK.

- Ideas and things still to do (flash for Studio, Nav shortcuts review, better app launching): [TODO.md](TODO.md)
- Keymap: `config/piantor_pro_bt_5col.keymap`, options: `config/piantor_pro_bt_5col.conf`
- Board definition + display shield (from [keebart/zmk-config](https://github.com/keebart/zmk-config), the vendor repo): `boards/`
- Build: push, then download the `.uf2` artifacts from the GitHub Actions run.
- Flash: double-tap reset on a half, drag the matching `.uf2` onto the drive that appears. Normal flashes preserve pairings. Settings-reset firmware erases Bluetooth and split pairings and saved Studio settings; use it only if deliberately needed.
- Bluetooth: advertised as `Piantor Pro BT`. Hold the Del thumb (Fun layer): BT 1 is the first right top-row key, and BT 2–4 follow the Base-lock key. The key under BT 1 clears the current profile.
- Backspace (middle right thumb): tap for Backspace, hold for Num, or tap and hold again within 500 ms to repeat Backspace. This was flashed to the left half and verified on hardware.
- Delete (outer right thumb): tap for Delete, hold for Fun, or tap and hold again within 500 ms to repeat Delete. This change was flashed to the left half on 30 November 2026 but is not hardware verified; it replaces F13.

- Bootloader (no reset button needed): hold the Esc thumb (Media layer), then press the Q-position key to flash the left half or the M-position key to flash the right half. It resets the half the key sits on, so use the matching half's key.
- ZMK Studio (change key bindings without rebuilding, not yet tested on hardware): the left half is built with the `studio-rpc-usb-uart` snippet. Connect the left half over USB, hold the Esc thumb and press the W-position key (Media layer) to unlock, then open [zmk.studio](https://zmk.studio). Studio can only rebind a key to a behavior that already exists in the firmware, so it cannot change what a macro types. The Nav-layer app launchers are plain Hyper chords for that reason, see `docs/launcher/`.
- Nav layer, bottom row: Z-position sends Hyper+W (Alfred puts Herdr and Zen side by side) and X-position sends Hyper+X (Alfred makes Herdr fill the screen), D-position sends Hyper+D (COS dashboard). All three run in Alfred on this Mac. The double-tap lock back to Base sits on the Esc thumb of the Nav layer.
- Layer locks: double-tap a lock key on a layer you reach by holding a different thumb (hold the Backspace thumb, double-tap the comma-position key, to lock Nav). A lock key on the layer being held undoes itself when the thumb is released (ZMK v0.3 shares one on/off state per layer), so those keys are `&none`. Fun has no lock.
- Layers 9 and 10, Game and Spare, were added with `zmk-studio-cli` (`keymap add-layer`, no flash) on 2026-12-08 and mirrored in the keymap. Game is plain QWERTY without home row mods: Ctrl, Space, Shift left thumbs, Esc, Enter, Tab right thumbs. Tap the J-position key on the Num layer (hold the Backspace thumb) to lock to Game; double-tap the O-position key on Game to return to Base. Spare is empty (only a double-tap Base exit on the Esc thumb), reprogram it with Studio or the CLI. Two reserved slots remain for more layers.

## Studio and the repo
The Studio state (stored on the left half) is the master for key bindings and the repo keymap mirrors it. Studio has no export, so the mirror is updated by hand or with the [zmk-studio-cli](https://github.com/electronicmaterialsoffice/zmk-studio-cli) over USB (`keymap get-keymap`, `set-layer-binding`, `save-changes`). Edits to the `.keymap` file are ignored by a keyboard that already holds Studio state until "Restore Stock Settings" is run. Flash only for new behaviors, macros or timings, then restore stock settings once and re-apply the Studio edits. Workflow details and the flash and Alfred-on-another-Mac runbooks: `AGENTS.md`.

## Layout
![Keymap, all layers](docs/layout.png)

All 10 layers with colour coding, how to reach each layer, and the real key positions. Open [docs/layout.html](docs/layout.html) locally for the live version. After changing the keymap, regenerate it with `python3 scripts/render_layout.py`. The PNG is a screenshot of that page.

## Local build
`scripts/build-firmware.sh` builds all targets from `build.yaml` in Docker (`zmkfirmware/zmk-build-arm:stable`) and writes `.uf2` files to `.build/firmware/` (gitignored). Needs Docker and python3; no local west/Zephyr SDK install required.

- First run clones ZMK + Zephyr into `.build/zmk-ws/` (several minutes, network-heavy); later runs reuse that workspace and are much faster.
- `--update`: re-run `west update` (e.g. after bumping `config/west.yml`).
- `--clean`: wipe `.build/` and start over.
- Output has been verified byte-for-byte identical to the GitHub Actions artifacts for the same commit.

## Local build on Apple Silicon macOS

The workspace below is isolated under `.local-zmk/` and does not require Docker,
Homebrew installs, global Zephyr registration, or sudo. It uses Python 3.12,
ZMK v0.3 from `config/west.yml`, and the ARM-only Zephyr SDK 0.16.8. Install
Python 3.12 and the Xcode command-line tools first if they are not present.

To recreate the environment from the repository root:

```sh
mkdir -p .local-zmk/workspace/config
cp config/west.yml .local-zmk/workspace/config/west.yml
python3.12 -m venv .local-zmk/venv
.local-zmk/venv/bin/pip install 'west<2' 'cmake<4' ninja 'setuptools<81' 'protoc-wheel-0==25.3' 'protobuf>=4.25,<5'
.local-zmk/venv/bin/west init -l .local-zmk/workspace/config
cd .local-zmk/workspace
../venv/bin/west config manifest.project-filter -- '-.*,+zmk,+zephyr,+cmsis,+hal_nordic,+lvgl,+mbedtls,+tinycrypt,+zcbor,+nanopb,+zmk-studio-messages'
../venv/bin/west update --fetch-opt=--filter=tree:0
../venv/bin/pip install -r zephyr/scripts/requirements-base.txt
cd ..
curl -fL -o sdk.tar.xz https://github.com/zephyrproject-rtos/sdk-ng/releases/download/v0.16.8/zephyr-sdk-0.16.8_macos-aarch64_minimal.tar.xz
curl -fL -o arm.tar.xz https://github.com/zephyrproject-rtos/sdk-ng/releases/download/v0.16.8/toolchain_macos-aarch64_arm-zephyr-eabi.tar.xz
printf '%s\n' 'e1432a80ad9ec85dd3fdc5607b981ef66bc93ee383e47cac47527a5debd85361  sdk.tar.xz' '91986ff78f4de0c401de7fb8cb4094ea6dc5112a9e60c8c757372ac54516baa2  arm.tar.xz' | shasum -a 256 -c -
tar -xf sdk.tar.xz
tar -xf arm.tar.xz -C zephyr-sdk-0.16.8
cd ..
```

The project filter limits downloads to modules used by this keyboard; other
boards may need additional modules. If `config/west.yml` changes, copy it into
`.local-zmk/workspace/config/` again and run `west update` from the workspace.
The setup pins `setuptools` below 81 because this ZMK release uses
`pkg_resources`, and supplies `protoc` for nanopb.

To build the left half with the display shield, from the repository root:

```sh
cd .local-zmk/workspace
export PATH="$PWD/../venv/bin:$PATH"
export ZEPHYR_SDK_INSTALL_DIR="$PWD/../zephyr-sdk-0.16.8"
export Zephyr_DIR="$PWD/zephyr/share/zephyr-package/cmake"
west build -p always -s zmk/app -d ../build-left -b piantor_pro_bt_5col_left -- \
  -DSHIELD=sharp_mip -DZMK_CONFIG="$PWD/../../config" -DZMK_EXTRA_MODULES="$PWD/../.."
```

The firmware is `.local-zmk/build-left/zephyr/zmk.uf2` relative to the
repository root. The build only generates firmware; it does not flash it.

## Live keymap changes over Bluetooth (experimental)

The left firmware enables ZMK Studio over BLE and USB. The build puts
`&studio_unlock` on the Media layer at the left W position: hold the Esc thumb
and press that key. The left half was flashed with this build and its firmware
readback was verified on 27 November 2026.
The USB-enabled build with two extra reserved layers (`extra_layer_1/2`) was flashed to the left half on 30 November 2026; the keyboard returned over USB, but Studio access and extra layers still need verification. The right half does not need Studio enabled for central keymap changes. Normal firmware flashes retain
Bluetooth pairings; do not flash settings-reset firmware for this feature.

The `tools/studio_rpc/studio.py` client is an experimental macOS BLE client for
reading the live keymap and changing one existing binding. Reading a snapshot
over Bluetooth has been verified; writing a binding has not yet been tested on
hardware. It uses ZMK's Studio protocol; it cannot create
or change macro definitions, hold-tap settings, or other compiled behaviors.
The stock repository remains the source for those settings. Saved live keymaps
continue to override stock keymap bindings after regular firmware flashes.

On a Mac with Python 3.10 or newer, from this repository:

```sh
python3 -m venv .local-zmk/studio-venv
.local-zmk/studio-venv/bin/pip install -r tools/studio_rpc/requirements.txt
.local-zmk/studio-venv/bin/python tools/studio_rpc/studio.py snapshot piantor-before.json
```

Select the keyboard's paired Bluetooth profile and unlock when prompted.
The snapshot contains layer IDs, zero-based key positions (three rows of ten,
then six thumbs), and available behavior IDs and parameters. The device reports
six additional unused positions after the 36 physical keys. JSON omits fields
with the protobuf default value of zero. Save the file outside version control
if it contains information you don't want to publish. A snapshot is a record,
not a verified automatic restore mechanism.

To change one binding, inspect the snapshot and use:

```sh
.local-zmk/studio-venv/bin/python tools/studio_rpc/studio.py set piantor-before.json LAYER_ID POSITION BEHAVIOR_ID PARAM1 PARAM2
```

The client checks that the live state still matches the snapshot, asks for
`APPLY`, saves, and reads the binding back. Afterward take a new snapshot to a
new filename. It refuses to overwrite snapshots or change the Media-layer
unlock position and the Base-layer Media thumb. If a write, save or connection fails, inspect the keyboard in
Studio before trying again; do not assume a failed command made no changes.
Keep the Esc/Media thumb and the Media-layer unlock usable when remapping. If
locked out, reflashing alone will not clear saved Studio bindings: restoring
stock settings through Studio requires an unlock; a full settings reset is a
last resort and also erases Bluetooth and split pairings.

The prepared combined firmware is `.local-zmk/build-left-studio-prepared/zephyr/zmk.uf2`.
The build matrix enables the Studio USB snippet and Studio itself for the left half; the snippet also keeps compatible built-in behaviors for Studio. Four reserved layers can be enabled and populated in Studio after flashing. Existing eight layer numbers stay in order; verify the extra slots and any previously saved layer ordering in Studio after flashing. The binary is not flashed automatically.

### Studio scope and saved settings

[ZMK Studio capabilities](https://v0-3-branch.zmk.dev/docs/features/studio) include assigning available built-in and compiled custom behaviors, changing their binding parameters, renaming layers and enabling the reserved layers. It cannot create or edit macro definitions, hold-tap timing, tap dances, combos or conditional layers; these still require firmware changes. The stock map, generated layout and Studio snapshot may differ from the live saved map. New layers need an accessible layer-switch binding assigned in Studio. Avoid changing the Esc/Media thumb and Media W unlock, or provide a tested alternative first.

Before a future flash, capture and review the live map. A normal flash preserves saved Studio changes, so changed stock bindings may not appear. Studio’s **Restore Stock Settings** clears saved Studio keymap changes and returns to the flashed defaults; it is distinct from the full settings-reset firmware and, in the pinned ZMK source, does not clear Bluetooth pairings. It discards live customizations, so record them first. Neither restore nor a flash has been performed as part of this preparation. The experimental snapshot is not an automatic restore.
