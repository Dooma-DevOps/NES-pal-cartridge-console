"""Recreate the A0-P1 placement locally from separate KiCad sources. Python 3.9+."""
import csv
from pathlib import Path
import re
import shutil
from uuid import uuid5, NAMESPACE_URL

ROOT = Path(__file__).resolve().parent
CAD = ROOT / 'hardware' / 'kicad'
OUTPUT = ROOT / 'build' / 'kicad'
BOARD = 'PAL-Console.kicad_pcb'
SOCKET = 'NES_Cart_72_2.50mm'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def table(filename):
    with (CAD / filename).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def socket(ref, board):
    """Handle the fixed A0-P1 footprint format only. Stop on unexpected changes."""
    mod = (CAD / 'PAL_Console.pretty' / (SOCKET + '.kicad_mod')).read_text()
    nets = {v: k for k, v in re.findall(r'^\t\(net (\d+) "([^"]+)"\)', board, re.M)}
    pins = {r['Pad']: r['Net'] for r in table('pin-map.csv') if r['Reference'] == ref}
    check(len(pins) == 72 and sum(bool(n) for n in pins.values()) == 58, ref + ' pin map')
    row = next(r for r in table('placement.csv') if r['Reference'] == ref)
    check(row['Rotation degrees'] == '180', 'A0-P1 assumes rotated sockets')
    x, y = (20 + int(row['Board ' + axis + ' mm']) for axis in 'XY')
    parent = (CAD / 'PAL-Console.kicad_sch').read_text().split('"Sheetfile" "cartridge.kicad_sch"')[0]
    sheet = re.findall(r'\(uuid ([0-9a-f-]{36})\)', parent)[-1]
    sch = (CAD / 'cartridge.kicad_sch').read_text().split('(symbol (lib_id "PAL_Console:' + ref + '")')[1]
    part = re.search(r'\(uuid ([0-9a-f-]{36})\)', sch)[1]
    value = re.search(r'\(property "Value" "([^"]+)"', sch)[1]

    def uid(tag):
        return f'(uuid "{uuid5(NAMESPACE_URL, "pal-a0-p1/" + ref + "/" + tag)}")'

    lines = [f'(footprint "PAL_Console:{SOCKET}" (layer "F.Cu") {uid("footprint")} (at {x} {y} 180)',
             f'(path "/{sheet}/{part}")']
    for line in mod.splitlines()[1:]:
        if line.startswith('(property '):
            name = line.split('"')[1]
            line = line.replace('REF**', ref).replace('"' + SOCKET + '"', '"' + value + '"')
            line = re.sub(r'\(at 0 (-?6)\)', r'(at 0 \1 180)', line)
            if name == 'Reference':
                line = line.replace('(size 1 1) (thickness 0.15)', '(size 0.9 0.9) (thickness 0.14)')
            else:
                line = line.replace('(effects ', '(hide yes) (effects ')
            line = line[:-1] + ' ' + uid(name) + ')'
        elif line.startswith('(fp_rect '):
            line = line[:-1] + ' ' + uid(str(len(lines))) + ')'
        elif line.startswith('(pad '):
            pin = line.split('"')[1]
            signal = pins.pop(pin)
            net = f' (net {nets[signal]} "{signal}")' if signal else ''
            line = re.sub(r'\(at ([^)]*)\)', r'(at \1 180)', line)
            line = line[:-1] + net + ' ' + uid('pad-' + pin) + ')'
        elif not line.startswith(('(descr ', '(attr ', ')')):
            raise ValueError('Unexpected footprint record')
        lines.append(line)
    check(not pins, 'Missing pads')
    return '\n'.join(lines)


def main():
    board = (CAD / BOARD).read_text().rstrip()
    check(board.count('(footprint "') == 261 and board.endswith(')'), 'Expected A0-P1 base')
    added = [socket(ref, board) for ref in ('J101', 'J102')]
    board = board[:-1] + '\n'.join(added) + '\n)\n'
    board = board.replace('A0-P1-base', 'A0-P1-local').replace(
        '2026-12-16: sockets separated. Run assemble.py. Do not fabricate.',
        '2026-12-16: TinyNES sockets CC BY-SA 4.0. See CREDITS.md. Unrouted.')
    check(not OUTPUT.exists(), 'Move your existing build/kicad folder before regenerating')
    shutil.copytree(CAD, OUTPUT)
    (OUTPUT / BOARD).write_text(board)
    (OUTPUT / 'NOTICE.txt').write_text(
        'Local unrouted review copy. FPGA-DENDY by Andrei Korzh (GPL v2), '
        'TinyNES socket by Daniel Gilbert / Tall Dog Electronics (CC BY-SA 4.0).\n'
        'See ../../CREDITS.md, ../../LICENSE.md and licenses/. Check rights before redistribution.\n'
    )
    print('Open build/kicad/PAL-Console.kicad_pro in KiCad 9. Unrouted. Do not fabricate.')


if __name__ == '__main__':
    main()
