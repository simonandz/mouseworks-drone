# Modular Drone: Mechanical Plan

**Goal:** A printed PETG true-X frame (225 mm diagonal, 5" props) with the module mount grid, plus a blank module template and the first three module mounts.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md). Mount grid, nut pockets, envelope, and mass limits are defined there.

## Global Constraints
- Every part prints **without supports** and fits a 220 × 220 mm bed.
- Arms bolt to the hub (2 × M3 each) so a crashed arm is a 2-hour reprint.
- PETG print settings *(call)*: 0.2 mm layers; **arms** 6 walls, 50% gyroid; **plates** 4 walls, 30% gyroid; everything else 3 walls, 20%.
- Files: source CAD in `cad/`, exports in `stl/core/` and `stl/modules/`, one STL per part, named for the part (`arm.stl`, `plate-bottom.stl`).

## Review Focus
- Prop tips hitting the GPS mast or each other under flex → clearance checks in M1.
- Arm snapping on a hard landing → strength test in M2.
- Module shifting center of gravity → balance check in M6.

---

### Task M1: CAD the core
**Files:** `cad/core.*` (any CAD tool; Onshape or Fusion are free for hobby use), export to `stl/core/`.

- [ ] Model **bottom plate**: 5 × 5 module grid (20 mm pitch, Ø3.2 mm) with nut pockets (5.7 mm across flats, 2.5 mm deep) on the inner face, 30.5 mm stack holes, 4 arm mounting points.
- [ ] Model **top plate**: battery strap slots (≥22 mm wide), 5 × 2 grid behind the battery, GPS mast mount at rear.
- [ ] Model **arm**: hub end with 2 × M3 holes, motor end matching the 2207 motor's 16 × 16 mm M3 pattern, wire channel along the arm.
- [ ] Model **landing gear**: 4 legs, 70 mm tall, bolt to bottom plate outside the 100 × 100 mm payload bay.
- [ ] Add 127 mm discs at each motor as prop stand-ins. **Check:** tip-to-tip clearance between neighboring props ≥25 mm; prop tip to any frame part or mast ≥10 mm; payload bay envelope (100 × 100 × 55 mm) stays clear of the landing gear.

### Task M2: Arm strength test
- [ ] Print one arm and one bottom plate.
- [ ] Bolt the arm on and clamp the plate to a table edge. Hang 1.5 kg at the motor mount. **Pass:** tip deflection ≤3 mm and no cracking or whitening.
- [ ] Drop the plate + arm from 1 m onto concrete, arm first, 3 times. **Pass:** no cracks. If it fails, thicken the arm walls and repeat. Don't move on until it passes.

### Task M3: Print and dry-fit the full set
- [ ] Print: 2 plates, 4 arms (+1 spare), 4 legs, standoffs if printing instead of using nylon.
- [ ] Press M3 nuts into every grid pocket. **Check:** each nut sits flush and doesn't spin when a screw is driven.
- [ ] Dry-assemble the frame with the flight controller/ESC stack on rubber grommets. **Check:** stack mounts, nothing touches the flight controller except its grommets, frame weighs ≤200 g.

### Task M4: GPS mast
- [ ] Print a mast that puts the GPS ≥80 mm above the top plate at the rear, arrow on the GPS facing forward.
- [ ] After electrical E5, run compass calibration and CompassMot in Mission Planner. **Pass:** calibration succeeds; CompassMot interference <30%. If it's higher, lengthen the mast or reroute battery wires away from it.

### Task M5: Module template + first three mounts
**Files:** `cad/module-blank.*`, `stl/modules/*.stl`

- [ ] **Blank module plate:** 3 mm thick, full 5 × 5 grid of Ø3.2 mm holes, so anyone can cut it down for a new module.
- [ ] **LED bar mount** (top or bottom, 2 screws).
- [ ] **Camera mount:** fits Pi Camera Module 3, tilt adjustable 0–45° down with an M3 pivot screw.
- [ ] **Servo dropper:** SG90 + printed pin-release hook. **Check:** releases a 100 g test weight every time in 5 tries.
- [ ] **Check, each mount:** installs with ≤4 screws in under 2 minutes; mass written on its module card.

### Task M6: Balance procedure
- [ ] With battery and modules installed, lift the drone by two fingertips under opposite arms, then the other pair. **Pass:** balanced within 15 mm of center in both directions. Fix by sliding the battery; write the battery position on each module card.
