#!/usr/bin/env python3
"""Build trunk.stl — the DERIVED trunk (stock Nova-SM3 geometry, PRINTED
fastener holes). See trunk.scad for the full per-hole documentation/sourcing
(BATT_*/RIB_*/CORNER_* constants there are the source of truth this script mirrors).

WHY trimesh, not OpenSCAD: trunk.scad's `import()+difference()` renders fast
(~0.15s) and OpenSCAD's own CGAL check reports "manifold, NoError" -- but the
exported STL is NOT watertight under trimesh's stricter edge-manifold check
(mesh_health.py): 8 degenerate near-zero-area sliver triangles appear at the
side-wall-top notch edge (x~13-16, y~+/-49.27, z~28.97) -- nowhere near any
of the modeled holes (battery holes at bx +/-40/0, end ribs). This is OpenSCAD's Nef-polyhedron -> STL re-triangulation
touching the WHOLE mesh during any boolean, a known fragility on complex
imported meshes (12446 stock faces, genus 152). Falling back to the plan's
documented alternative: boolean the ORIGINAL watertight mesh directly via
trimesh + the manifold3d engine (built for guaranteed-manifold output on
manifold input), which is confirmed installed in .venv. Run:
  ../../../.venv/bin/python trunk_build.py
"""
import pathlib
import re
import sys

import numpy as np
import trimesh

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from cad_assets import asset  # noqa: E402  (path insert must come first)

# The stock trunk, already vendored for the URDF at nova_description/meshes.
# chassis/check_fit.py imports this module, so the absolute path this replaces
# pinned the whole chassis gate to one machine (#166).
TRUNK_STL = str(asset('SM3_Frame_ChassisTrunk.stl'))
OUT = 'trunk.stl'

# ---- SET 1: battery mount, 6x M3 clearance through the floor ----------
# battery_pocket.scad BOSS_X=[-40,0,40], BOSS_Y=27.5, M3_CLEAR=3.4.
# AUD-11 fix, 2026-07-10 (was 26.5): the old axis put the nut-trap bore
# flush on the cavity wall's outer face -- a 0.0mm breach into the LiPo
# bay. Moved +1.0 outboard to seal a >=1.5mm wall for the new heat-set
# mount; this bore must keep tracking BOSS_Y 1:1.
BATT_BOSS_X = [-35, 0, 40]   # #68 fix 2026-07-12: -x col -40->-35 (== floor_plate BAT_X + battery_pocket BOSS_X)
BATT_BOSS_Y = 27.5
BATT_CLEAR_D = 3.4
BATT_BORE_Z0 = -2
BATT_BORE_H = 8

# ---- SET 2: shoulder lower screws, 4x M3 through the end ribs ----------
# ---- SET 4: end-corner cut, 4x (knee-arm sweep). Rationale: trunk.scad. ----
RIB_Y = 42.5
RIB_Z = 11
RIB_D = 3.4
NUT_Y0 = 48.4   # inner end of the upper nut slots, SET 3
CORNER_X0 = 43.5
SLAB_X, SLAB_Y0, SLAB_Y1, SLAB_Z0 = -60.5, 28.5, 46, 24.5   # SET 5
STK_X, STK_Y, STK_D = [-40.5, 33.5], 33, 3.4                # SET 6
STK_CSK_D = 6.2
STK_TAB = [-45, -37, 9, 5]
CORNER_TOP = [(43.5, 6.2), (47, 8.9), (49, 9.8), (55.1, 12.2)]

# SET 3, upper shoulder screws: the bores are ALREADY STOCK, only their nut slots
# are cut deeper (NUT_Y0). See trunk.scad.


def assert_mirrors_scad():
    """Fail loudly if the constants above have drifted from trunk.scad's.

    WHY THIS EXISTS (#321). The docstring says this script "mirrors" trunk.scad,
    and that mirroring was a HAND COPY that nothing checked:

      * trunk.stl -- the part that gets printed -- is built HERE, in Python.
      * check_hole_breakout.py parses trunk.SCAD to find the holes it tests.
      * check_stl_fresh.py has SKIP = {"trunk.stl"} (trunk.scad renders only a
        preview), so it never compared the two either.

    So the gate could pass on one geometry while the printed part had another.
    That is not hypothetical: taking FOOT_CSK_D 6.4 -> 6.0 in trunk.scad alone
    left trunk.stl BYTE-IDENTICAL while the breakout gate started reporting the
    new r=3.00 hole and went green. A false pass, caught only because the STL
    hash did not move. Two copies of a dimension with no check between them is
    the whole bug; this is the check.

    Regex-matched rather than reading the .scad symbolically: it only has to
    catch a NUMBER changing on one side, and a parser that can be wrong in its
    own right would just move the problem.
    """
    scad = (pathlib.Path(__file__).parent / 'trunk.scad').read_text()
    mirrored = {
        'RIB_Y': RIB_Y,
        'RIB_Z': RIB_Z,
        'RIB_D': RIB_D,
        'NUT_Y0': NUT_Y0,
        'CORNER_X0': CORNER_X0,
        'BATT_CLEAR_D': BATT_CLEAR_D,
        'BATT_BORE_Z0': BATT_BORE_Z0,
        'BATT_BORE_H': BATT_BORE_H,
        'BATT_BOSS_Y': BATT_BOSS_Y,
        'SLAB_X': SLAB_X,
        'SLAB_Y0': SLAB_Y0,
        'SLAB_Y1': SLAB_Y1,
        'SLAB_Z0': SLAB_Z0,
        'STK_Y': STK_Y,
        'STK_D': STK_D,
        'STK_CSK_D': STK_CSK_D,
    }
    bad = []
    for name, here in mirrored.items():
        hit = re.search(rf'^\s*{name}\s*=\s*(-?[\d.]+)\s*;', scad, re.M)
        if hit is None:
            bad.append(f'{name}: not found in trunk.scad (renamed or removed?)')
        elif abs(float(hit.group(1)) - float(here)) > 1e-9:
            bad.append(f'{name}: trunk.scad has {hit.group(1)}, this file has {here}')
    # lists: compare number by number
    lists = {'CORNER_TOP': np.ravel(CORNER_TOP), 'STK_X': STK_X, 'BATT_BOSS_X': BATT_BOSS_X,
             'STK_TAB': STK_TAB}
    for name, here in lists.items():
        hit = re.search(rf'^\s*{name}\s*=\s*\[(.+?)\]\s*;', scad, re.M | re.S)
        nums = [float(v) for v in re.findall(r'-?[\d.]+', hit.group(1))] if hit else None
        if nums != [float(v) for v in here]:
            bad.append(f'{name}: trunk.scad has {nums}, this file has {list(here)}')
    if bad:
        raise SystemExit(
            'trunk_build.py has DRIFTED from trunk.scad (#321):\n  '
            + '\n  '.join(bad)
            + '\n\ntrunk.stl is built from THIS file, but check_hole_breakout.py'
              ' tests the holes it parses out of trunk.scad. While these two'
              ' disagree, a green gate says nothing about the printed part.'
              ' Fix both, then re-run.')
    print(f'constants mirror trunk.scad: {len(mirrored) + len(lists)} checked, all agree')


def straight_bore(d, z0, h, sections=48):
    return trimesh.creation.cylinder(
        radius=d / 2, height=h, sections=sections,
        transform=trimesh.transformations.translation_matrix([0, 0, z0 + h / 2]))


def corner_cut(sx, sy):
    """Swept-corner wedge: CORNER_TOP profile at the end face, z 0 at CORNER_X0."""
    y0, y1 = CORNER_TOP[0][0], CORNER_TOP[-1][0]
    pts = [(63.7, y, z) for y, top in CORNER_TOP for z in (-1, top)]
    pts += [(CORNER_X0, y, z) for y in (y0, y1) for z in (-1, 0)]
    return trimesh.convex.convex_hull(np.array(pts) * [sx, sy, 1])


def main():
    assert_mirrors_scad()
    trunk = trimesh.load(TRUNK_STL)
    assert trunk.is_watertight, 'stock trunk mesh is not watertight -- abort'

    tools = []
    for bx in BATT_BOSS_X:
        for sy in (1, -1):
            m = straight_bore(BATT_CLEAR_D, BATT_BORE_Z0, BATT_BORE_H)
            m.apply_translation([bx, sy * BATT_BOSS_Y, 0])
            tools.append(m)

    for sy in (1, -1):
        m = trimesh.creation.box([8, SLAB_Y1 - SLAB_Y0, 24])
        m.apply_translation([SLAB_X + 4, sy * (SLAB_Y0 + SLAB_Y1) / 2, SLAB_Z0 + 12])
        tools.append(m)
        for bx in STK_X:
            # bore and flush head from below, one turned tool
            r, q = STK_CSK_D / 2 + .1, STK_D / 2
            m = trimesh.creation.revolve([[0, -.1], [r, -.1], [q, r - q - .1], [q, 4.], [0, 4.]], sections=48)
            m.apply_translation([bx, sy * STK_Y, 0])
            tools.append(m)

    for sx in (1, -1):
        for sy in (1, -1):
            m = trimesh.creation.cylinder(radius=RIB_D / 2, height=3.7, sections=48)
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
            m.apply_translation([sx * 61.75, sy * RIB_Y, RIB_Z])
            n = trimesh.creation.box([3, 52 - NUT_Y0, 5.8])
            n.apply_translation([sx * 58.5, sy * (NUT_Y0 + 52) / 2, 24])
            tools += [m, n, corner_cut(sx, sy)]

    print(f'trunk: watertight={trunk.is_watertight} faces={len(trunk.faces)}')
    print(f'subtracting {len(tools)} tool solids (6 battery + 2 slab + 4 standoff + 4 rib + 4 nut slot + 4 corner)')

    tab = trimesh.creation.box([*STK_TAB[2:], 3.75])
    tab.apply_translation([STK_TAB[0] + STK_TAB[2] / 2, STK_TAB[1] + STK_TAB[3] / 2, 0.05 + 3.75 / 2])
    trunk = trimesh.boolean.union([trunk, tab], engine='manifold')
    result = trimesh.boolean.difference([trunk] + tools, engine='manifold')
    result.update_faces(result.nondegenerate_faces())
    result.remove_unreferenced_vertices()

    # manifold3d 4 leaves two flat slivers (0.0000 mm3) of the stock mesh's own bad spot
    # as separate bodies; manifold3d 3 kept them attached. Anything with volume stays an error.
    bodies = [b for b in result.split(only_watertight=False) if abs(b.volume) > 1e-3]
    if len(bodies) == 1:
        result = bodies[0]
    print(f'result: watertight={result.is_watertight} bodies={len(bodies)} '
          f'volume={result.volume / 1000:.1f}cm3 euler={result.euler_number}')
    assert result.is_watertight, 'boolean result is not watertight'
    assert len(bodies) == 1, f'boolean result split into {len(bodies)} bodies'
    assert result.volume > 0

    result.export(OUT)
    print(f'{OUT} written, bounds={np.round(result.bounds, 2).tolist()}')


if __name__ == '__main__':
    main()
