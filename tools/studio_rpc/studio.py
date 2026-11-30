#!/usr/bin/env python3
"""Small ZMK Studio BLE client for inspecting and changing one binding."""
import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'generated'))
from bleak import BleakClient, BleakScanner
from google.protobuf.json_format import MessageToDict
import studio_pb2

CHARACTERISTIC = '00000001-0196-6107-c967-c5cfb1c2482a'
SERVICE = '00000000-0196-6107-c967-c5cfb1c2482a'
START, ESCAPE, END = 0xab, 0xac, 0xad

class Client:
    def __init__(self, ble):
        self.ble, self.sequence, self.buffer, self.escaped = ble, 0, None, False
        self.responses = asyncio.Queue()

    def receive(self, _sender, data):
        for byte in data:
            if self.escaped:
                if self.buffer is not None:
                    self.buffer.append(byte)
                self.escaped = False
            elif byte == START:
                self.buffer = bytearray()
            elif byte == ESCAPE:
                self.escaped = True
            elif byte == END:
                if self.buffer is not None:
                    response = studio_pb2.Response()
                    response.ParseFromString(bytes(self.buffer))
                    if response.HasField('request_response'):
                        self.responses.put_nowait(response.request_response)
                self.buffer = None
            elif self.buffer is not None:
                self.buffer.append(byte)

    async def call(self, subsystem, operation, value=True):
        self.sequence += 1
        request = studio_pb2.Request(request_id=self.sequence)
        target = getattr(getattr(request, subsystem), operation)
        if isinstance(value, dict):
            for key, val in value.items():
                if isinstance(val, dict):
                    for subkey, subval in val.items():
                        setattr(getattr(target, key), subkey, subval)
                else:
                    setattr(target, key, val)
        else:
            setattr(getattr(request, subsystem), operation, value)
        frame = bytearray([START])
        for byte in request.SerializeToString():
            if byte in (START, ESCAPE, END):
                frame.append(ESCAPE)
            frame.append(byte)
        frame.append(END)
        # Keep each write below the default ATT payload and RX buffer limits.
        for start in range(0, len(frame), 20):
            await self.ble.write_gatt_char(CHARACTERISTIC, frame[start:start + 20], response=True)
        while True:
            reply = await asyncio.wait_for(self.responses.get(), 15)
            if reply.request_id == self.sequence:
                break
        if reply.HasField('meta'):
            raise RuntimeError(f'Studio error: {reply.meta}')
        if not reply.HasField(subsystem):
            raise RuntimeError(f'Unexpected response: {reply}')
        return getattr(reply, subsystem)

async def main(args):
    device = None
    # On macOS an already-connected HID keyboard may no longer advertise.
    if sys.platform == 'darwin':
        from CoreBluetooth import CBUUID
        from bleak.backends.corebluetooth.CentralManagerDelegate import CentralManagerDelegate
        from bleak.backends.device import BLEDevice
        manager = CentralManagerDelegate.alloc().init()
        connected = manager.central_manager.retrieveConnectedPeripheralsWithServices_(
            [CBUUID.UUIDWithString_(SERVICE)])
        matching = [p for p in connected if args.device.lower() in (p.name() or '').lower()]
        if len(matching) > 1:
            raise RuntimeError('Multiple connected keyboards match the name; use a more specific --device value.')
        if matching:
            peripheral = matching[0]
            device = BLEDevice(str(peripheral.identifier().UUIDString()), str(peripheral.name()),
                               (peripheral, manager))
    if device is None:
        device = await BleakScanner.find_device_by_filter(
            lambda dev, adv: args.device.lower() in (dev.name or adv.local_name or '').lower(), timeout=12)
    if device is None:
        raise RuntimeError('Keyboard not found in BLE scan. Select its paired Bluetooth profile and try again.')
    async with BleakClient(device) as ble:
        client = Client(ble)
        await ble.start_notify(CHARACTERISTIC, client.receive)
        info = await client.call('core', 'get_device_info')
        print(f'Connected to {info.get_device_info.name}.', file=sys.stderr)
        state = await client.call('core', 'get_lock_state')
        if state.get_lock_state == 0:
            await asyncio.to_thread(input, 'Hold Esc/Media and press the left W-position key to unlock Studio, then press Enter: ')
            state = await client.call('core', 'get_lock_state')
            if state.get_lock_state == 0:
                raise RuntimeError('Keyboard is still locked.')
        unsaved = await client.call('keymap', 'check_unsaved_changes')
        if unsaved.check_unsaved_changes:
            raise RuntimeError('Keyboard has unsaved Studio changes. Resolve them in Studio first; nothing was changed.')
        keymap = (await client.call('keymap', 'get_keymap')).get_keymap
        behavior_ids = (await client.call('behaviors', 'list_all_behaviors')).list_all_behaviors.behaviors
        behaviors = []
        for behavior_id in behavior_ids:
            details = await client.call('behaviors', 'get_behavior_details', {'behavior_id': behavior_id})
            behaviors.append(MessageToDict(details.get_behavior_details, preserving_proto_field_name=True))
        snapshot = {'device_name': info.get_device_info.name,
                    'keymap': MessageToDict(keymap, preserving_proto_field_name=True), 'behaviors': behaviors}
        if args.command == 'snapshot':
            path = Path(args.output)
            with path.open('x', encoding='utf-8') as f:
                json.dump(snapshot, f, indent=2, ensure_ascii=False)
                f.write('\n')
            print(f'Snapshot saved to {path}')
            return
        baseline = json.loads(Path(args.baseline).read_text(encoding='utf-8'))
        if snapshot != baseline:
            raise RuntimeError('Live keymap or behavior list differs from snapshot. Take a fresh snapshot and review it.')
        layer = next((x for x in keymap.layers if x.id == args.layer), None)
        if layer is None or not 0 <= args.position < min(36, len(layer.bindings)):
            raise RuntimeError('Invalid layer ID or position.')
        if (args.layer, args.position) in ((0, 30), (7, 1)):
            raise RuntimeError('The Media layer entry and Studio unlock bindings are protected by this tool.')
        if args.behavior not in behavior_ids:
            raise RuntimeError('Behavior ID is not available on this firmware.')
        print(f'Changing layer {layer.name!r} position {args.position} to behavior {args.behavior}, parameters {args.param1}, {args.param2}.', file=sys.stderr)
        if await asyncio.to_thread(input, 'Type APPLY to change and save this binding: ') != 'APPLY':
            print('Cancelled; nothing changed.')
            return
        response = await client.call('keymap', 'set_layer_binding', {'layer_id': args.layer, 'key_position': args.position,
            'binding': {'behavior_id': args.behavior, 'param1': args.param1, 'param2': args.param2}})
        if response.set_layer_binding != 0:
            raise RuntimeError(f'Binding rejected: {response.set_layer_binding}')
        response = await client.call('keymap', 'save_changes')
        if not response.save_changes.ok:
            raise RuntimeError(f'Save failed: {response.save_changes}. Inspect in Studio before proceeding.')
        current = (await client.call('keymap', 'get_keymap')).get_keymap
        actual = next(x for x in current.layers if x.id == args.layer).bindings[args.position]
        if (actual.behavior_id, actual.param1, actual.param2) != (args.behavior, args.param1, args.param2):
            raise RuntimeError('Saved binding did not match on readback; inspect in Studio.')
        print('Saved and verified. Take a new snapshot to record the result.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', default='Piantor Pro BT', help='Bluetooth device name substring')
    sub = parser.add_subparsers(dest='command', required=True)
    snap = sub.add_parser('snapshot', help='Save a new snapshot (never overwrites)')
    snap.add_argument('output')
    change = sub.add_parser('set', help='Change one binding after comparing with a snapshot')
    change.add_argument('baseline')
    change.add_argument('layer', type=int, help='Layer ID from snapshot')
    change.add_argument('position', type=int, help='Zero-based key position')
    change.add_argument('behavior', type=int, help='Behavior ID from snapshot')
    change.add_argument('param1', type=int, nargs='?', default=0)
    change.add_argument('param2', type=int, nargs='?', default=0)
    try:
        asyncio.run(main(parser.parse_args()))
    except (RuntimeError, OSError, asyncio.TimeoutError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)
