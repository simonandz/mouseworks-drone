# Modular Drone: Safety, Legal & Flight Testing

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

This is not legal advice. Confirm the current rules on the FAA site before the first flight.

## Legal (US, recreational), before the first outdoor flight
- [ ] **TRUST certificate:** every person who will fly passes the free FAA TRUST test and carries proof.
- [ ] **Registration:** the drone will be over 250 g, so register it on FAADroneZone (recreational) and put the registration number on the outside of the drone.
- [ ] **Remote ID:** either fit an FAA-listed Remote ID broadcast module, or fly only at an FAA-Recognized Identification Area (FRIA, often a model-aircraft club field).
- [ ] **Where/how:** check the B4UFLY app for airspace; get LAANC approval for controlled airspace; stay ≤400 ft (our fence caps at 30 m); keep the drone in sight; don't fly over people or moving vehicles.

## Battery safety
- Charge on a non-flammable surface, in a LiPo bag, never unattended.
- Store at ~3.8 V/cell (charger "storage" mode). Retire any puffed, dented, or hot battery.
- Land at 3.5 V/cell under load (that's `BATT_LOW_VOLT 14.0` on 4S).

## Crew roles (every flight session)
- **Pilot:** holds the transmitter, thumb near the **ch7 emergency stop**. Only the pilot arms.
- **Spotter:** watches the drone and the area and calls "people", "car", "land".
- **Ground station** (optional): reads voltage, GPS, and mode out loud.

## Pre-flight checklist (print it)
Props tight & right direction · battery strapped · modules ≤4 screws each tight · no loose wires near props · GPS 3D fix, ≥10 sats · compass healthy (no Mission Planner errors) · fence enabled · area clear · ch7 stop tested on the ground.

## Test ladder (do in order; don't skip a failed step)

- [ ] **T1 — Bench, props off.** Electrical E5 passed; arming works; ch7 stop cuts motors instantly.
- [ ] **T2 — Failsafes, props off.** (a) Transmitter off → mode becomes RTL (or Land without GPS). (b) Temporarily set `BATT_LOW_VOLT` above the current voltage → RTL triggers; restore 14.0. (c) Fence enabled in the Mission Planner messages. **Pass:** all three.
- [ ] **T3 — First hover.** Open field, no wind, Stabilize, 1 m up, 30 s, three times. **Pass:** no oscillation; holding position needs only small stick input. Download the log: **VIBE X/Y/Z < 30 m/s²** and no clipping. If vibration is high, check the flight controller grommets and prop balance before going further.
- [ ] **T4 — AutoTune.** In AltHold on a calm day, run ArduPilot AutoTune (assign it to a switch). **Pass:** completes; land in AutoTune mode to save.
- [ ] **T5 — GPS modes.** Loiter holds within 2 m for 30 s. RTL from 30 m away returns and lands within 3 m of home.
- [ ] **T6 — Fence.** Fly slowly toward the 60 m edge. **Pass:** RTL triggers at the fence. **Gate: 3 clean flights + T2 + T6 = core done.**
- [ ] **T7 — Every new module, every time.** (1) Multimeter-check its SIG pins ≤3.4 V. (2) Weigh it; total modules ≤350 g. (3) Balance check (mechanical M6). (4) 60 s hover: hover throttle <60% (`MOT_THST_HOVER` < 0.6 after a flight). (5) Function test. (6) With the Pi hub: GPS satellite count with hub on vs off drops ≤2. (7) Write the results on the module card. At max payload, also time a flight to 3.5 V/cell. **Pass:** ≥4 minutes on a 2200 mAh pack. (8) Compute modules: confirm its heartbeat shows the right component ID (191 on U1, 192 on U2) and that only one module is configured as controller.
- [ ] **T8 — Autonomy.** Only after the programming plan's P7 SITL test passes. Marker taped to a person's back, follow at 3 m, open field. Pilot holds the ch6 Guided switch and flips it off if anything looks wrong. **Pass:** follows at ≤2 m/s; flipping out of Guided gives the pilot control within 1 s; covering the marker stops the drone.
