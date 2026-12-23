# Modular Drone: Design & Module Standard

**Date:** 2026-12-22 (rev 4: in person; Bergen County stores + Micro Center Paterson) · **Status:** draft. Anything not stated by the group is marked *(call)*.

## Intent
One drone "core" the group builds once, then extends with bolt-on modules without touching the core's wiring.

**Why (from the group):** to add **compute modules** (e.g. a Jetson) that can fly the drone, plus cameras and other sensors, over one standard connector.

## Goals / non-goals / anti-goals
- **Goals:** core flies reliably with zero modules; a module installs with ≤4 screws + 1 plug; any compute module that speaks the protocol below can steer the drone; every part bought in person (Bergen County + Micro Center Paterson).
- **Non-goals (v1):** GPS position hold, return-to-home, altitude hold (v2), racing performance, custom PCBs.
- **Anti-goals:** a module that can take down the drone; two modules fighting over control; the pilot ever losing the ability to take over.

## Constraints
- **Parts: bought in person only. No online orders.** Bergen County stores (RC hobby shops, Walmart, hardware stores) plus one exception just outside the county: Micro Center North Jersey (263 McLean Blvd, Paterson). Bergen County blue laws close most retail on Sundays.
- Budget: core $100–200 excluding filament and tools. **At-risk:** in-store hobby prices put the realistic core at ~$215+ (see the build plan parts list).
- Radio: the group's FlySky FS-i6 (stock 6-channel firmware is enough).
- Printer bed ≥ 220 × 220 mm *(assumed)*.
- US rules: FAA registration (>250 g), TRUST certificate per pilot, Remote ID (see safety plan).

## What's actually buyable (research, Dec 2026)
- **Micro Center North Jersey (Paterson):** microcontrollers (ESP32, Raspberry Pi Pico, Raspberry Pi), sensor breakouts (IMUs, barometers), wire, connectors, regulators, tools, filament. No drone flight controllers, ESCs, or drone motors found.
- **RC hobby shops** (Bergen candidates to call: Nitro Hobbies in Ramsey, Cruizin' With R/C's in Waldwick, Ridgefield Hobby in Ridgefield): typically airplane brushless motors, ESCs, props, LiPos, chargers. **Stock unverified; call first.**
- **Walmart stores:** finished toy/camera drones only (closed, not reusable), plus straps, zip ties, scales.

## Approaches considered
1. **Airplane-parts 450 quad + our own flight controller (ESP32-S3 + IMU breakout from Micro Center, running the open-source madflight library)**, **chosen**. Every part is a common in-store item. Cost: more building, tuning and testing than a ready-made controller, and no GPS autonomy in v1.
2. **A hobby shop happens to stock a drone flight controller** (ArduPilot or Betaflight stack). If the call-around finds one, use it: better tested and simpler. The module standard and protocol below stay the same (ArduPilot also accepts `MANUAL_CONTROL`). This is the **upgrade path**, not the plan, since we can't count on it.
3. Small brushed drone from toy/Micro Center parts. Can't lift a compute module. Rejected.
4. Modify a store-bought drone (Holy Stone, DJI). Closed firmware and built-in electronics, so we can't add a controller. Rejected.

## Core spec *(calls)*
| Item | Choice |
|---|---|
| Layout | Quad X, 450 mm motor-to-motor diagonal, 10" props |
| Frame | Printed PETG: 2-plate center hub + 4 bolt-on arms |
| Motors | Airplane brushless outrunner, 2212–2216 size, 900–1100 KV, 3S-rated, ×4 same model |
| ESCs | 4 × 30 A brushless, 2–4S, standard servo-PWM input |
| Props | 10 × 4.5 (1045): **2 normal + 2 pusher/reverse** per set |
| Battery | 3S LiPo, 2200–3300 mAh, XT60 preferred (else match the ESC plugs) |
| Flight controller | ESP32-S3 dev board + IMU breakout (SPI MPU-6500/9250 or ICM-42688 preferred; MPU-6050 OK) on a perfboard carrier, soft-mounted |
| Firmware | madflight (Arduino library) + our additions: companion link and safety guard |
| Radio | FlySky FS-i6 + FS-iA6B receiver, **PPM** output |
| Mass budget | core ≤1.0 kg with battery; modules ≤500 g total, ≤350 g each; all-up ≤1.5 kg |

### Flight modes and switches (FS-i6, stock 6 channels)
- ch1–4 sticks.
- **ch5 = SwA: ARM.** Arming requires throttle low; flipping it off stops the motors instantly, so it doubles as the emergency stop.
- **ch6 = SwD: ASSIST.** Lets the controller module steer.
- **ANGLE** (default): self-leveling, pilot flies.
- **ASSIST:** the controller module sets roll/pitch/yaw; the **pilot always keeps throttle**; any pilot stick movement over 30% takes back full control instantly.
- **Radio loss:** no PPM frames for 0.5 s, or the receiver's failsafe puts ch5 at "off", means **disarm**. The motors stop, so v1 flights stay low (≤5 m) over grass.

## Module standard

### Mechanical
- **Mount grid:** M3 clearance holes (Ø3.2 mm), **20 mm pitch**, centered. Bottom plate 5 × 5 (80 × 80 mm span); top plate 5 × 2 behind the battery.
- **Captured nuts:** hex pockets on the inner face, 5.7 mm across flats × 2.5 mm deep.
- **Module adapter plate:** 3 mm thick, same grid, ≥2 screws, M3 × 10.
- **Envelope:** bottom bay ≤120 × 120 mm, ≤70 mm tall (landing gear 90 mm).
- **Mass:** see core spec; combined module center of gravity within 15 mm of frame center.

### Electrical port (×4: U1, U2, S1, S2)
Connector: **JST-XH 2.54 mm, 6-pin** (housing on the core's lead, pin header on the module).

| Pin | Signal | Limit |
|---|---|---|
| 1 | VBAT (9.9–12.6 V, 3S) | fused 3 A per port |
| 2 | GND | |
| 3 | +5 V (core regulator) | 1 A per port, 2 A total |
| 4 | GND | |
| 5 | SIG_A | 3.3 V logic only |
| 6 | SIG_B | 3.3 V logic only |

- **U1, U2 (UART):** SIG_A = FC TX → module RX; SIG_B = module TX → FC RX. ESP32-S3 UART1 = U1 (921600 baud), UART2 = U2 (115200).
- **S1, S2:** SIG_A/SIG_B = FC PWM outputs (servos, LEDs, triggers).
- **Rules:** never put 5 V logic on a signal pin. Modules needing more power bring their own regulator off VBAT (≈36 W available per port). A Pi or Jetson always does.

### Compute module protocol (MAVLink 2 on U ports)
1. **Identity:** system ID 1. Components: FC = 1, U1 module = **191**, U2 module = **192**. Every module sends `HEARTBEAT` at 1 Hz.
2. **FC status:** the FC sends `HEARTBEAT` at 1 Hz on both ports. `base_mode` has the armed flag; `custom_mode` 0 = ANGLE, 1 = ASSIST.
3. **One controller:** only the U1 module (component 191) may steer. It sends `MANUAL_CONTROL` (target system 1) at 10–50 Hz: `x` = pitch, `y` = roll, `r` = yaw, each −1000..1000. `z` is ignored in v1 because the pilot keeps throttle.
4. **FC guard (enforced in firmware, not trusted to modules):** controller input is used only when armed + ASSIST + input <300 ms old. Module input is scaled to ≤15° tilt and ≤90°/s yaw. Pilot stick >30% overrides. Anything else is ignored.
5. **Everyone else is a sensor/helper:** send app data such as `NAMED_VALUE_FLOAT`. The **FC forwards every MAVLink frame between U1 and U2 unchanged**, so modules talk to each other with no extra wires.
6. **Upgrade-compatible:** ArduPilot also understands `HEARTBEAT`/`MANUAL_CONTROL` and forwards between ports, so modules keep working if the FC is later swapped (approach 2).

### Module card (`docs/modules/<name>.md`)
Name · mass · port(s) · current at 5 V / VBAT · role (controller / sensor / passive) · component ID · settings needed · the test that proves it works.

## Software architecture
- **FC firmware** (`fc/`, PlatformIO + madflight): stabilization; our `guard` (pure logic, unit-tested) and `companion` (MAVLink parse/forward).
- **Hub** (`hub/`, Python + pymavlink) on the Pi/Jetson: loads modules from `hub.toml`, sends `MANUAL_CONTROL` only while the FC reports armed + ASSIST.

## Left to the builder
CAD tool, exact part models (must meet specs), pin assignments (recorded in `docs/wiring-table.md`), landing-gear shape.

## Open questions for the group
1. **Call the hobby shops (build plan, task S0).** Results decide whether this plan or approach 2 is used.
2. Which receiver came with your FS-i6: FS-iA6B (has PPM; good) or FS-iA6 (PWM only; need an FS-iA6B)?
3. Printer bed size?
4. Remote ID: no Bergen store is likely to sell a broadcast module, so plan to fly at an FAA-recognized field (FRIA, e.g. an AMA club field) unless one turns up.
