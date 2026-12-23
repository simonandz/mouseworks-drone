# Modular Drone: Overall Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. (Only the programming plan is agent-executable; the rest is hands-on work for the group.)

**Goal:** A flying 5" ArduPilot quad core ($100–200 in parts) that accepts bolt-on compute (Pi, Jetson), camera, sensor, and mechanism modules through one mechanical grid and one electrical port standard.

**Architecture:** Flight-critical core (printed frame, F405/H743 flight controller + 4-in-1 ESC stack, GPS, FlySky FS-iA6B on iBUS) never changes. Modules attach to a 20 mm M3 grid and plug into 6-pin JST-XH ports (U1/U2 UART, S1/S2 servo). Compute modules speak MAVLink 2 on the U ports under the spec's compute-module protocol (one controller, others sensors).

**Tech Stack:** ArduCopter, Mission Planner/QGroundControl, FlySky FS-i6 (10-ch firmware), PETG printing, Python 3.11 + pymavlink + OpenCV on Raspberry Pi OS (or Jetson), ArduPilot SITL.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

## Global Constraints
- Parts only from Micro Center, Walmart (incl. walmart.com), Bergen County shops, or printed; exceptions listed in the parts list.
- Core parts budget $100–200 (filament and tools excluded).
- All-up mass ≤1.0 kg; modules ≤350 g total, ≤300 g each.
- Exactly one compute module is the controller; others only send sensor/app data (spec: compute module protocol).
- Port signals are 3.3 V logic; VBAT fused 3 A/port; 5 V limited to 1 A/port.
- Hub never changes flight mode; it commands only in Guided, which the pilot selects.
- Speed caps in autonomy: 2 m/s horizontal, 1 m/s vertical. Geofence: 60 m radius, 30 m altitude.
- Nothing flies autonomously on the real drone before passing the same test in SITL.

## Review Focus
1. **5 V logic module on a signal pin.** Expected: never happens. Each module card states 3.3 V; tested in electrical E4 with a multimeter on the module's SIG pins before first plug-in.
2. **Pi hub USB 3 / Wi-Fi jamming GPS.** Expected: satellite count drops ≤2 with the hub running. Tested in safety T7 (hub on vs off).
3. **Max payload (e.g. a Jetson) makes it sluggish or drains battery early.** Expected: hover throttle <60%, ≥4 min flight with 350 g on a 2200 mAh pack. Tested in safety T7.
4. **Laptop Wi-Fi drops mid-autonomy.** Expected: the hub keeps running (it lives on the Pi); RC link and pilot remain in control. Tested in programming P7.
5. **Printed frame vibration.** Expected: ArduPilot VIBE < 30 m/s² on all axes. Tested in safety T3.

---

## Sub-plans

| Plan | Owner *(call)* | File |
|---|---|---|
| Preliminary parts list & budget | everyone | [parts list](2026-12-22-modular-drone-sourcing.md) |
| Mechanical | Mechanical lead | [mechanical](2026-12-22-modular-drone-mechanical.md) |
| Electrical | Electrical lead | [electrical](2026-12-22-modular-drone-electrical.md) |
| Programming | Software lead | [programming](2026-12-22-modular-drone-programming.md) |
| Safety, legal & flight testing | everyone (one designated pilot) | [safety & testing](2026-12-22-modular-drone-safety-testing.md) |

## Phases and gates

```
Phase 0  Decide + order ─────────────┐
                                     ▼
Phase 1  Mechanical M1–M3 ║ Electrical E1 ║ Programming P1–P2 (SITL)   ← in parallel
                                     ▼
Phase 2  Core integration: M4, E2–E5 → flight tests T1–T6
                                     ▼  GATE: 3 clean flights, all failsafes pass
Phase 3  First modules: LED bar (validates S port) → camera → dropper (M5, T7)
                                     ▼
Phase 4  Pi hub + autonomy: E6, P3–P7 → T8
                                     ▼
Phase 5  Second compute module (e.g. Jetson) on U2 as a sensor/helper, then optionally as the controller
```

- [ ] **Phase 0 — Decide & order.** Answer the spec's open questions; complete sourcing S1–S3. **Done when:** every BOM line has a confirmed source and is ordered.
- [ ] **Phase 1 — Parallel prep.** Mechanical M1–M3, electrical E1, programming P1–P2. **Done when:** full frame printed and dry-fitted, flight controller talks to Mission Planner with GPS fix and RC input, SITL loads `core.param` and flies.
- [ ] **Phase 2 — Core.** M4, E2–E5, then T1–T6. **Gate:** 3 consecutive clean flights; radio, battery, and fence failsafes each pass once.
- [ ] **Phase 3 — First modules.** Build in this order (cheapest way to prove each part of the standard): LED bar on S1 → camera → servo dropper on S2. Each passes T7 and gets a module card. **Done when:** 3 module cards exist.
- [ ] **Phase 4 — Hub + autonomy.** E6, P3–P7, then T8. **Done when:** marker-follow works in SITL and then on the real drone at capped speed.
- [ ] **Phase 5 — Second compute module.** Jetson (or second Pi) on U2 with component ID 192, sending `NAMED_VALUE_FLOAT` detections that the U1 controller reads (protocol rule 5). Passes T7 (weight, power, GPS interference). **Done when:** the U1 hub logs values sent by the U2 module through the flight controller. To make the Jetson the controller instead, move it to U1 and disable the Pi's moving modules; never run two controllers.

## Working rules
- Keep everything in this folder: `cad/`, `stl/`, `firmware/`, `hub/`, `docs/`. Use git (`git init` once) so CAD exports and params have history.
- Every change to the core gets written into `docs/wiring-table.md` or the spec. Modules never change the core.
- One designated pilot per session; a second person watches the drone and calls hazards.
