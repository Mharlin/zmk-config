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
- ZMK Studio (change key bindings without rebuilding, not yet tested on hardware): the left half is built with the `studio-rpc-usb-uart` snippet. Connect the left half over USB, hold the Esc thumb and press the W-position key (Media layer) to unlock, then open [zmk.studio](https://zmk.studio). Studio can only rebind a key to a behavior that already exists in the firmware, so it cannot change what a macro types.

## Layout
![Keymap, all layers](docs/layout.png)

All 8 layers with colour coding, how to reach each layer, and the real key positions. Open [docs/layout.html](docs/layout.html) locally for the live version. After changing the keymap, regenerate it with `python3 scripts/render_layout.py`. The PNG is a screenshot of that page.

## Local build
`scripts/build-firmware.sh` builds all targets from `build.yaml` in Docker (`zmkfirmware/zmk-build-arm:stable`) and writes `.uf2` files to `.build/firmware/` (gitignored). Needs Docker and python3; no local west/Zephyr SDK install required.

- First run clones ZMK + Zephyr into `.build/zmk-ws/` (several minutes, network-heavy); later runs reuse that workspace and are much faster.
- `--update`: re-run `west update` (e.g. after bumping `config/west.yml`).
- `--clean`: wipe `.build/` and start over.
- Output has been verified byte-for-byte identical to the GitHub Actions artifacts for the same commit.
