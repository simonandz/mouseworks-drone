"""Generate a preliminary printable drone frame; dimensions in millimeters."""
import math
import struct
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / 'stl' / 'core'
STEP = 0.5


def mesh(name, bounds, thickness, solid, holes, feet=None, foot_height=0):
    xmin, xmax, ymin, ymax = bounds
    xs = np.arange(xmin, xmax, STEP) + STEP / 2
    ys = np.arange(ymin, ymax, STEP) + STEP / 2
    x, y = np.meshgrid(xs, ys, indexing='ij')
    cells = solid(x, y)
    for hx, hy, diameter in holes:
        cells &= (x - hx)**2 + (y - hy)**2 >= (diameter / 2)**2
    raised = cells & feet(x, y) if feet is not None else np.zeros_like(cells)
    triangles = []

    def quad(a, b, c, d):
        triangles.extend(((a, b, c), (a, c, d)))

    for i, j in np.argwhere(cells):
        a, b = xmin + i * STEP, ymin + j * STEP
        c, d, z = a + STEP, b + STEP, thickness
        quad((a,b,0),(a,d,0),(c,d,0),(c,b,0))
        top = z + foot_height if raised[i,j] else z
        quad((a,b,top),(c,b,top),(c,d,top),(a,d,top))
        if i == 0 or not cells[i-1,j]: quad((a,b,0),(a,b,z),(a,d,z),(a,d,0))
        if i == cells.shape[0]-1 or not cells[i+1,j]: quad((c,b,0),(c,d,0),(c,d,z),(c,b,z))
        if j == 0 or not cells[i,j-1]: quad((a,b,0),(c,b,0),(c,b,z),(a,b,z))
        if j == cells.shape[1]-1 or not cells[i,j+1]: quad((a,d,0),(a,d,z),(c,d,z),(c,d,0))
        if raised[i,j]:
            if not raised[i-1,j]: quad((a,b,z),(a,b,top),(a,d,top),(a,d,z))
            if not raised[i+1,j]: quad((c,b,z),(c,d,z),(c,d,top),(c,b,top))
            if not raised[i,j-1]: quad((a,b,z),(c,b,z),(c,b,top),(a,b,top))
            if not raised[i,j+1]: quad((a,d,z),(a,d,top),(c,d,top),(c,d,z))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open('wb') as f:
        f.write(b'Preliminary drone frame'.ljust(80, b'\0'))
        f.write(struct.pack('<I', len(triangles)))
        for triangle in triangles:
            f.write(struct.pack('<12fH', 0, 0, 0, *(v for p in triangle for v in p), 0))


arm_holes = [(10, 0, 3.4), (25, 0, 3.4)] + [(72.5 + x, y, 3.4) for x in (-8, 8) for y in (-8, 8)]
mesh('arm-print-four.stl', (0, 85, -12, 12), 6,
     lambda x, y: np.ones_like(x, dtype=bool), arm_holes)
mounts = [(s * r / math.sqrt(2), t * r / math.sqrt(2), 3.4)
          for s in (-1, 1) for t in (-1, 1) for r in (50, 65)]
corners = [(x, y, 3.4) for x in (-48, 48) for y in (-48, 48)]
stack = [(x, y, 3.4) for x in (-15.25, 15.25) for y in (-15.25, 15.25)]
mesh('bottom-plate.stl', (-53, 53, -53, 53), 4,
     lambda x, y: np.ones_like(x, dtype=bool), mounts + corners + stack)
mesh('top-ring.stl', (-53, 53, -53, 53), 4,
     lambda x, y: (np.abs(x) >= 38) | (np.abs(y) >= 38), corners)

# One-piece open electronics deck, printable flat without supports.
motor_holes = []
for sx in (-1, 1):
    for sy in (-1, 1):
        for u in (-8, 8):
            for v in (-8, 8):
                motor_holes.append((sx * (112.5 + u - v) / math.sqrt(2),
                                    sy * (112.5 + u + v) / math.sqrt(2), 3.4))

def assembled_outline(x, y):
    hub = (np.abs(x) < 53) & (np.abs(y) < 53)
    along = (np.abs(x) + np.abs(y)) / math.sqrt(2)
    across = np.abs(np.abs(x) - np.abs(y)) / math.sqrt(2)
    return hub | ((along >= 40) & (along < 125) & (across < 12))

mesh('one-piece-frame.stl', (-98, 98, -98, 98), 6,
     assembled_outline, stack + corners + motor_holes)


def strap_frame(x, y):
    battery_slots = (np.abs(np.abs(x) - 27) < 2.5) & (np.abs(np.abs(y) - 23) < 11)
    return assembled_outline(x, y) & ~battery_slots


# Print electronics-side down so the integral landing feet grow from the bed-supported deck.
def landing_feet(x, y):
    return (np.abs(np.abs(x) - 44) < 7) & (np.abs(np.abs(y) - 44) < 7)


shaft_clearance = [(sx * 112.5 / math.sqrt(2), sy * 112.5 / math.sqrt(2), 8)
                   for sx in (-1, 1) for sy in (-1, 1)]
board_tie_holes = [(x, y, 3.4) for x in (-47, -34, 34, 47) for y in (-16, 16)]
mesh('3s-strap-frame.stl', (-98, 98, -98, 98), 6,
     strap_frame, stack + motor_holes + shaft_clearance + board_tie_holes,
     feet=landing_feet, foot_height=52)
