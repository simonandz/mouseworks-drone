# Modular Drone: Safety, Legal & Flight Testing

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

This is not legal advice. Confirm the current rules on the FAA site before the first flight. A home-built flight controller has no proven track record, so this ladder is stricter than it would be with an off-the-shelf one.

## Legal (US, recreational), before the first outdoor flight
- [ ] **TRUST certificate:** every person who will fly passes the free FAA TRUST test and carries proof.
- [ ] **Registration:** the drone is over 250 g, so register it on FAADroneZone (recreational, done online, no purchase involved) and put the number on the outside.
- [ ] **Remote ID:** a broadcast module probably isn't sold in Bergen stores, so **fly only at an FAA-Recognized Identification Area (FRIA)**, e.g. an AMA club field, unless a store turns one up.
- [ ] **Where/how:** check B4UFLY for airspace (Bergen County is close to Teterboro and Newark airspace, so a FRIA solves this too); keep it in sight; never over people or roads.

## Battery safety
- Charge in a LiPo bag on a non-flammable surface, never unattended. Store at ~3.8 V/cell. Retire puffed, dented, or hot packs.
- Land at 3.5 V/cell (10.5 V on 3S). v1 firmware has no low-battery failsafe, so **time your flights** (set the FS-i6 timer to the T4 result minus 1 minute).

## v1 flight limits
≤5 m altitude, ≤40 m away, over grass, no wind above light breeze. Radio loss = motors off, so altitude is the safety margin.

## Crew roles
- **Pilot:** thumb on the **ARM switch (SwA)**, which is also the emergency stop. Only the pilot arms.
- **Spotter:** watches the area, calls "people", "car", "land", and calls out the timer.

## Pre-flight checklist (print it)
Props tight, pushers on the right motors · battery strapped at the marked position · module screws tight · no wires near props · FC tray arrow pointing forward · ARM off before plugging in · ARM on/off cutoff tested on the ground · timer set · area clear.

## Test ladder (in order; a failed step blocks the next)

- [ ] **T1 — Bench, props off (most important test with a DIY FC).**
  (a) Arm at ~20% throttle, **tilt the drone right by hand**: the **right-side motors must speed up** (pushing back level). Tilt nose-down: front motors speed up. Yaw it clockwise by hand: the motors that resist clockwise rotation speed up. **Any wrong response = IMU orientation or motor order wrong. Do not put props on.**
  (b) ARM off → motors stop instantly. (c) Transmitter off → disarmed within 0.5 s. (d) Arm attempt with throttle up → refuses.
- [ ] **T2 — Tethered hover.** Tie each landing leg to a ground stake or a heavy weight with string (~30 cm slack). Lift off gently into the tethers. **Pass:** no oscillation or wobble; if it oscillates, lower the P gains in madflight and repeat. Tune until it holds level smoothly.
- [ ] **T3 — First free hover.** 1 m up, 30 s, three times, in ANGLE. **Pass:** stable, small corrections only.
- [ ] **T4 — Flight time.** Hover until 3.5 V/cell (no payload). Record minutes; set the FS-i6 timer 1 minute below it. **Gate: T1–T4 pass = core done.**
- [ ] **T5 — Every new module.** (1) SIG pins ≤3.4 V. (2) Weigh: modules total ≤500 g. (3) Balance check (mechanical M6). (4) Tethered hover, then 60 s free hover: no new wobble; throttle at hover ≤60% stick. (5) Function test. (6) Flight time with max payload to 3.5 V/cell, update timer. (7) Compute modules: heartbeat on the right component ID (191 U1 / 192 U2); only one module has `moves=True`. (8) Write results on the module card.
- [ ] **T6 — ASSIST / marker follow.** Only after programming P7 passes. (a) Bench, props off: P7 step 4. (b) Tethered: ASSIST on, marker in front, confirm it leans toward/away correctly. (c) Free flight at 2 m, marker on a person's back 3 m ahead, walking slowly. Pilot holds throttle and keeps a thumb on SwD. **Pass:** follows without oscillating (tune `kp`/`kd`); flipping ASSIST off or moving a stick >30% gives instant pilot control; covering the marker → drone stops being steered.
