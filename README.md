# ZMK config - Piantor Pro BT

36-key (5-column) Piantor Pro BT. Port of my QMK Kyria keymap (Colemak-DH, home row mods, 8 layers) to ZMK.

- Ideas and things still to do (flash for Studio, Nav shortcuts review, better app launching): [TODO.md](TODO.md)
- Keymap: `config/piantor_pro_bt_5col.keymap`, options: `config/piantor_pro_bt_5col.conf`
- Board definition + display shield (from [keebart/zmk-config](https://github.com/keebart/zmk-config), the vendor repo): `boards/`
- Build: push, then download the `.uf2` artifacts from the GitHub Actions run.
- Flash: double-tap reset on a half, drag the matching `.uf2` onto the drive that appears. First time (or if halves won't pair), flash the `*_settings_reset` file to both halves, then the normal files.
- Bluetooth: hold the Del thumb (Fun layer). On the top row of the right half, BT 1 is the first key and BT 2-4 are the three keys after the Base-lock key. The key under BT 1 (M position) clears the current profile.
- Double-tap Del sends F13 (map F13 to Fn in Karabiner-Elements).
- Bootloader (no reset button needed): hold the Esc thumb (Media layer), then press the Q-position key to flash the left half or the M-position key to flash the right half. It resets the half the key sits on, so use the matching half's key.
- ZMK Studio (change key bindings without rebuilding, not yet tested on hardware): the left half is built with the `studio-rpc-usb-uart` snippet. Connect the left half over USB, hold the Esc thumb and press the W-position key (Media layer) to unlock, then open [zmk.studio](https://zmk.studio). Studio can only rebind a key to a behavior that already exists in the firmware, so it cannot change what a macro types. The Nav-layer app launchers are plain Hyper chords for that reason, see `docs/launcher/`.
- Nav layer, bottom row: Z-position sends Hyper+W (Alfred types `/wrap`) and X-position sends Hyper+X (Alfred types `/handoff`), both without Enter, D-position sends Hyper+D (COS dashboard). All three run in Alfred on this Mac. The double-tap lock back to Base sits on the Esc thumb of the Nav layer.
- Layer locks: double-tap a lock key on a layer you reach by holding a different thumb (hold the Backspace thumb, double-tap the comma-position key, to lock Nav). A lock key on the layer being held undoes itself when the thumb is released (ZMK v0.3 shares one on/off state per layer), so those keys are `&none`. Fun has no lock.
- Two reserved layers (`extra_layer_1`, `extra_layer_2`) are built in so Studio can add layers without a reflash.

## Studio and the repo
The Studio state (stored on the left half) is the master for key bindings and the repo keymap mirrors it. Studio has no export, so the mirror is updated by hand or with the [zmk-studio-cli](https://github.com/electronicmaterialsoffice/zmk-studio-cli) over USB (`keymap get-keymap`, `set-layer-binding`, `save-changes`). Edits to the `.keymap` file are ignored by a keyboard that already holds Studio state until "Restore Stock Settings" is run. Flash only for new behaviors, macros or timings, then restore stock settings once and re-apply the Studio edits. Workflow details and the flash and Alfred-on-another-Mac runbooks: `AGENTS.md`.

## Layout
![Keymap, all layers](docs/layout.png)

All 8 layers with colour coding, how to reach each layer, and the real key positions. Open [docs/layout.html](docs/layout.html) locally for the live version. After changing the keymap, regenerate it with `python3 scripts/render_layout.py`. The PNG is a screenshot of that page.

## Local build
`scripts/build-firmware.sh` builds all targets from `build.yaml` in Docker (`zmkfirmware/zmk-build-arm:stable`) and writes `.uf2` files to `.build/firmware/` (gitignored). Needs Docker and python3; no local west/Zephyr SDK install required.

- First run clones ZMK + Zephyr into `.build/zmk-ws/` (several minutes, network-heavy); later runs reuse that workspace and are much faster.
- `--update`: re-run `west update` (e.g. after bumping `config/west.yml`).
- `--clean`: wipe `.build/` and start over.
- Output has been verified byte-for-byte identical to the GitHub Actions artifacts for the same commit.
