#!/usr/bin/env python3
"""The two circuit boards as real component solids: power_board_real.stl, logic_board_real.stl.

power_board_model.py makes boxes from the .kicad_pcb with a height table. That is what CI can
do. This one starts from KiCad's own STEP export, so it has the true shapes: the Nano's
programming pins stand 5 mm above everything else on that board, and no table had them.

Needs KiCad 9 and build123d, so it is run by hand after a board change and the STLs are committed:
    kicad-cli pcb export step --subst-models -f -o power.step ../../pcb-mods/nova_pcb_v6_power_v2/nova_pcb_v6_power_v2.kicad_pcb
    kicad-cli pcb export step --subst-models -f -o logic.step ../../pcb-mods/nova_pcb_v6_logic/nova_pcb_v6_logic.kicad_pcb
    python board_solids.py --split power.step logic.step PARTS_DIR     # python with build123d
    python board_solids.py PARTS_DIR                                   # python with trimesh, fast_simplification
    python board_solids.py --check                                     # CI: made from the boards in this repo?
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = {'power': 'power_board_real.stl', 'logic': 'logic_board_real.stl'}
STAMP = HERE / 'board_solids.json'
sys.path.insert(0, str(HERE))


def digest():
    import power_board_model as b
    return {k: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
            for k, f in (('power', b.PCB_FILE), ('logic', b.LOGIC_PCB_FILE))}


def split(power, logic, out):
    from build123d import export_stl, import_step
    for k, f in (('power', power), ('logic', logic)):
        top = import_step(f)
        while len(top.children) == 1:
            top = top.children[0]
        d = pathlib.Path(out) / k
        d.mkdir(parents=True, exist_ok=True)
        for i, c in enumerate(top.children):
            export_stl(c, str(d / f"{i:03d}__{re.sub('[^A-Za-z0-9_.-]', '_', c.label)}.stl"), .12, .5)


def build(parts):
    import fast_simplification as fs
    import numpy as np
    import trimesh
    import power_board_model as b
    fps = {f['ref']: f for f in b._parse_footprints(b.PCB_FILE)}
    for k, z in (('power', b.BOARD_BOTTOM_Z), ('logic', b.LOGIC_BOARD_Z0)):
        # KiCad's STEP already has y up (= minus the board file's y), z out of the front face
        move = [-b.TRUNK_DX, b.TRUNK_DY, z]
        ms, xt60 = [], None
        for f in sorted((pathlib.Path(parts) / k).glob('*.stl')):
            m = trimesh.load(f)
            m.merge_vertices()
            lim = 5000 if 'PCB' in f.name else 6000 if len(m.faces) > 50000 else 700
            if len(m.faces) > lim:
                # body by body: reducing the whole module at once deleted the Nano's 6
                # programming pins, the very thing that hits the riser deck
                bodies = [q for q in m.split(only_watertight=False) if np.ptp(q.bounds, axis=0).max() > 1.6]   # no solder dots
                big = [q for q in bodies if len(q.faces) > 300]
                share = lim / sum(len(q.faces) for q in big)
                out = [q for q in bodies if len(q.faces) <= 300]
                for q in big:
                    keep = max(60, int(share * len(q.faces)))
                    v, t = fs.simplify(q.vertices.astype('f4'), q.faces.astype('i4'),
                                       target_reduction=max(0, 1 - keep / len(q.faces)))
                    w = trimesh.Trimesh(v, t)
                    out.append(w if len(t) and abs(w.bounds - q.bounds).max() < .3 else q)
                r = trimesh.util.concatenate(out)
                assert abs(r.bounds - m.bounds).max() < .3, (f.name, r.bounds - m.bounds)
                m = r
            m.apply_translation(move)
            # the library models solder the modules straight down; ours stand in 8.5 sockets
            if 'Nano' in f.name:
                m.apply_translation([0, 0, 1.5])          # its model sinks 1.5 into the socket
            if 'Teensy' in f.name:
                m.apply_translation([0, 0, 8.5])
                (x0, y0, _), (x1, y1, _) = m.bounds
                lo = b.LOGIC_BOARD_Z1
                if x1 - x0 > y1 - y0:
                    ms += [b.box(x0 + .5, x1 - .5, y - 1.27, y + 1.27, lo, lo + 8.5) for y in (y0 + 1.27, y1 - 1.27)]
                else:
                    ms += [b.box(x - 1.27, x + 1.27, y0 + .5, y1 - .5, lo, lo + 8.5) for x in (x0 + 1.27, x1 - 1.27)]
            if 'XT60' in f.name:
                xt60 = m
            ms.append(m)
        if k == 'power':
            # no model in KiCad's library: the footprint box
            ms += [b._component_mesh(fps[r])[0] for r in ('L1', 'SW1', 'SW2', 'U9', 'U10', 'U11', 'U12')]
            # the cans fitted are longer than the library's: a cylinder of the real length, same centre
            for r in ('C1', 'C2', 'C3', 'C4', 'C5', 'C8', 'C9'):
                x, y = fps[r]['x'] - b.TRUNK_DX, b.TRUNK_DY - fps[r]['y']
                can = min((q for q in ms if abs(np.ptp(q.bounds[:, 0]) - np.ptp(q.bounds[:, 1])) < .5
                           and 9 < np.ptp(q.bounds[:, 0]) < 14 and np.ptp(q.bounds[:, 2]) > 10),
                          key=lambda q: np.hypot(*(q.bounds.mean(0)[:2] - [x, y])))
                c, h = can.bounds.mean(0), b.HEIGHT_MM[r]
                assert np.hypot(c[0] - x, c[1] - y) < 3, (r, c, x, y)
                zc = b.BOARD_TOP_Z + h / 2 if fps[r]['layer'] == 'F.Cu' else b.BOARD_BOTTOM_Z - h / 2
                ms.append(trimesh.creation.cylinder(5., h, sections=32, transform=trimesh.transformations.translation_matrix([c[0], c[1], zc])))
                ms = [q for q in ms if q is not can]
            # the sign of y, proven on a part far from the middle: both ways must agree on J1
            assert abs(xt60.bounds.mean(0)[1] - (b.TRUNK_DY - fps['J1']['y'])) < 5, 'board mirrored'
        a = trimesh.util.concatenate(ms)
        a.export(HERE / OUT[k])
        print(k, a.bounds.round(1).tolist(), len(a.faces), 'faces')
    STAMP.write_text(json.dumps(digest(), indent=1) + '\n')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--split']:
        split(*sys.argv[2:5])
    elif sys.argv[1:] == ['--check']:
        ok = json.loads(STAMP.read_text()) == digest()
        print('board solids:', 'made from the boards in this repo' if ok
              else 'STALE, a .kicad_pcb changed since: see the docstring')
        sys.exit(not ok)
    else:
        build(sys.argv[1])
