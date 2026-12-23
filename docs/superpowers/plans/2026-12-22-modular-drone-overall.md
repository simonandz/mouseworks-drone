# Modular Drone: Overall Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. (Only the programming plan is agent-executable; the rest is hands-on work for the group.)

**Goal:** A 450-size quad built entirely from parts bought in person in Bergen County, with a home-built ESP32-S3 flight controller, that accepts bolt-on compute (Pi, Jetson), camera, sensor, and mechanism modules through one mechanical grid and one electrical/protocol standard.

**Architecture:** Airplane motors/ESCs/props from an RC hobby shop; flight controller = ESP32-S3 + IMU from Micro Center running madflight plus our safety guard. Modules bolt to a 20 mm M3 grid and plug into 6-pin JST-XH ports (U1/U2 UART, S1/S2 PWM). Compute modules steer via MAVLink `MANUAL_CONTROL` in ASSIST mode; the pilot always keeps throttle and can override.

**Tech Stack:** madflight + PlatformIO (C++), Unity native tests, Python 3.11 + pymavlink + OpenCV on the Pi/Jetson, FlySky FS-i6 (PPM).

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

## Global Constraints
- Every part bought in person at a Bergen County store; no online orders.
- Core budget target $100–200 (filament and tools excluded); realistic ~$215+. Track it in `docs/bom.md`.
- All-up ≤1.5 kg; modules ≤500 g total, ≤350 g each.
- v1 flights: ≤5 m altitude, ≤40 m away, over grass (radio-loss failsafe = motors off).
- Only the U1 module steers, only in ASSIST; the pilot keeps throttle and overrides with >30% stick.

## Review Focus
1. **IMU mounted rotated or flipped.** Expected: caught on the bench before props go on (safety T1 tilt test). A wrong axis makes a DIY flight controller flip instantly on takeoff.
2. **Receiver signal lost.** Expected: disarm within 0.5 s. Tested on the bench (T1) and in firmware unit tests (P2).
3. **Controller module crashes or freezes mid-ASSIST.** Expected: FC reverts to pilot within 300 ms. Unit test in P2, bench test in P4.
4. **Two modules both trying to steer.** Expected: impossible; FC only accepts `MANUAL_CONTROL` from component 191 on U1. Unit test in P3.
5. **Plane ESCs with slow or uncalibrated throttle response.** Expected: all four calibrated to the same range; hover is stable in the tethered test. Electrical E4 + safety T2.

---

## Sub-plans
| Plan | Owner *(call)* | File |
|---|---|---|
| Parts list & store call-around | everyone | [parts list](2026-12-22-modular-drone-sourcing.md) |
| Mechanical | Mechanical lead | [mechanical](2026-12-22-modular-drone-mechanical.md) |
| Electrical | Electrical lead | [electrical](2026-12-22-modular-drone-electrical.md) |
| Programming (FC firmware + hub) | Software lead | [programming](2026-12-22-modular-drone-programming.md) |
| Safety, legal & flight testing | everyone (one designated pilot) | [safety & testing](2026-12-22-modular-drone-safety-testing.md) |

## Phases and gates
```
Phase 0  Call stores (S0) → GATE: motors, ESCs, pusher props, 3S LiPo found in Bergen
                                     ▼
Phase 1  Mechanical M1–M3 ║ Electrical E1 (FC board) ║ Programming P1–P3   ← parallel
                                     ▼
Phase 2  Core: M4, E2–E4, P4 → safety T1–T4      GATE: stable free hover, failsafes pass
                                     ▼
Phase 3  Simple modules: LED bar → dropper → (T5 each)
                                     ▼
Phase 4  Pi hub + ASSIST + marker follow: E5, P5–P7 → T6
                                     ▼
Phase 5  Jetson (or 2nd module) on U2, talking to the U1 hub through the FC
                                     ▼
v2       Barometer altitude hold, then GPS (separate design round)
```

- [ ] **Phase 0:** S0 call-around. **Gate:** items 1–4 available. If a store has a drone flight controller, switch to spec approach 2 before buying Micro Center FC parts.
- [ ] **Phase 1:** M1–M3, E1, P1–P3. **Done when:** frame dry-fits; FC board prints IMU + receiver data; guard unit tests pass.
- [ ] **Phase 2:** M4, E2–E4, P4, then T1–T4. **Gate:** 3 clean free hovers; radio-loss and arm-switch cutoffs pass.
- [ ] **Phase 3:** LED bar (S1), servo dropper (S2); each passes T5 and gets a module card.
- [ ] **Phase 4:** E5, P5–P7, T6. **Done when:** marker follow works in ASSIST with pilot on throttle.
- [ ] **Phase 5:** second compute module on U2 (component 192) sends `NAMED_VALUE_FLOAT`; the U1 hub receives it via the FC.

## Working rules
- Keep everything in this folder: `cad/`, `stl/`, `fc/`, `hub/`, `modules/`, `docs/`. `git init` once.
- Core changes go into `docs/wiring-table.md` or the spec. Modules never change the core.
- One designated pilot per session; a second person spots.
