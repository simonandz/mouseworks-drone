# Modular Drone: Mechanical Plan

**Goal:** A printed PETG quad-X frame (450 mm diagonal, 10" props) with the module mount grid, a soft-mounted flight-controller tray, a blank module template, and the first module mounts.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md). Grid, nut pockets, envelope, and mass limits are defined there.

## Global Constraints
- Every part prints **without supports** and fits a 220 × 220 mm bed (arms print diagonally or flat if needed).
- Arms bolt to the hub (2 × M3 each), so a crashed arm is a reprint.
- PETG *(call)*: 0.2 mm layers; **arms** 6 walls, 50% gyroid; **plates** 4 walls, 30% gyroid; rest 3 walls, 20%.
- Files: CAD in `cad/`, one STL per part in `stl/core/` and `stl/modules/`.

## Review Focus
- 10" prop tips hitting each other, the frame, or a module → clearance check in M1.
- Long printed arms flexing (causes wobble a DIY FC can't tune out) → stiffness test in M2.
- IMU not at the center or not aligned with the frame → FC tray in M1 puts it at the center with a forward arrow.

---

### Task M1: CAD the core
- [ ] **Bottom plate:** 5 × 5 module grid (20 mm pitch, Ø3.2 mm) with nut pockets (5.7 mm AF, 2.5 mm deep) on the inner face; 4 arm mounts; ESC wire pass-throughs.
- [ ] **Top plate:** battery strap slots (≥22 mm wide), 5 × 2 grid behind the battery.
- [ ] **FC tray:** sits on 4 rubber grommets (or foam tape) at the **exact frame center**, with a forward arrow molded in and a slot for the perfboard FC. IMU axes must line up with the arms' X.
- [ ] **Arm:** ~170 mm long, hollow box or I-beam section, hub end 2 × M3; motor end matches your motor's mount (2212s usually ship with an X-mount; measure it); ESC zip-tie flat underneath.
- [ ] **Landing gear:** 4 legs, 90 mm tall, outside the 120 × 120 mm payload bay.
- [ ] Add 254 mm discs at each motor as props. **Check:** tip-to-tip gap between neighbors ≥40 mm; tip to anything else ≥15 mm; payload envelope (120 × 120 × 70 mm) clear of legs.

### Task M2: Arm stiffness and strength
- [ ] Print one arm + bottom plate; clamp the plate to a table.
- [ ] Hang 1.5 kg at the motor mount. **Pass:** deflection ≤5 mm, no whitening or cracks. Then tap the arm tip: it should not keep vibrating visibly (if it does, add depth to the section).
- [ ] Drop plate + arm from 1 m onto concrete 3× arm-first. **Pass:** no cracks. Fix and repeat before moving on.

### Task M3: Print and dry-fit
- [ ] Print 2 plates, 4 arms (+1 spare), 4 legs, FC tray.
- [ ] Press nuts into every pocket. **Check:** flush, no spinning.
- [ ] Dry-assemble with motors and ESCs. **Check:** frame alone ≤250 g; motors bolt square; ESCs sit under arms clear of props.

### Task M4: Final assembly details
- [ ] Route motor and ESC wires inside or under arms; nothing within 15 mm of a prop disc.
- [ ] Battery strap position marked so the center of gravity sits at the frame center (balance check below).

### Task M5: Module template + first mounts
- [ ] **Blank module plate:** 3 mm, full 5 × 5 grid, cut down for new modules.
- [ ] **LED bar mount**, **servo dropper** (SG90 + pin-release hook; releases a 100 g weight 5/5 times), **Pi + camera mount** (camera tilt 0–45° down).
- [ ] **Check, each:** ≤4 screws, installs in <2 minutes; mass on its module card.

### Task M6: Balance procedure
- [ ] With battery and modules installed, lift by fingertips under opposite arms (both pairs). **Pass:** balanced within 15 mm of center both ways. Adjust the battery; record its position on the module card.
