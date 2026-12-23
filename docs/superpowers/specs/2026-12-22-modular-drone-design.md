# Modular Drone: Design & Module Standard

**Date:** 2026-12-22 (rev 2: 5"/4S core for the $100–200 budget, FlySky radio, compute-module protocol) · **Status:** draft. Anything not stated by the group is marked *(call)*, so overrule freely.

## Intent
One drone "core" the group builds once, then extends with bolt-on modules without touching the core's wiring.

**Why (from the group):** to add **compute modules** (e.g. a Jetson) that can fly the drone, plus cameras and other sensors, over one standard connector.

## Goals / non-goals / anti-goals
- **Goals:** core flies reliably with zero modules; a module installs with ≤4 screws + 1 plug; any compute module that speaks the protocol below can control the drone; only the core needs soldering; core parts $100–200.
- **Non-goals (v1):** racing/freestyle performance, carbon fiber, custom PCBs, a built-in FPV video system, a dedicated module-to-module bus (modules can still talk via the flight controller, see protocol).
- **Anti-goals (failure even if it "works"):** a module that can take down the drone; two modules fighting over control; a core that must be rewired to add a module.

## Constraints
- Parts: **Micro Center (Paramus), Walmart (store + walmart.com incl. marketplace sellers) *(call: assumed to count)*, any shop in Bergen County, or printed.** Exceptions in the parts list.
- Budget: **core $100–200**, excluding filament and tools (printer, iron, charger *(call: charger counted as a tool)*).
- Radio: the group's **FlySky FS-i6** transmitter.
- Printer bed ≥ 220 × 220 mm *(assumed, confirm)*.
- US rules: FAA registration (>250 g), TRUST certificate per pilot, Remote ID (see safety plan).

## Approaches considered
1. **Printed frame + ArduPilot flight controller + compute modules over MAVLink**, **chosen**. Autonomy is ArduPilot config, and ArduPilot already understands commands and sensor data from companion computers.
2. Betaflight flight controller + custom serial protocol. Cheaper tuning, but no autonomy and we'd have to invent the control protocol. Rejected.
3. Compute module *as* the flight controller. Fragile, and swapping compute modules would mean swapping the drone's brain. Rejected.

**Protocol alternatives considered:** a CAN bus (DroneCAN) on the connector. That is the "proper" plug-in bus, but budget flight controllers and Jetson/Pi boards need extra adapters, and it costs more pins. Rejected for v1. MAVLink over UART, below, needs no extra hardware.

## Core spec *(calls)*
| Item | Choice |
|---|---|
| Layout | True-X quad, 225 mm motor-to-motor diagonal, 5" props |
| Frame | Printed PETG: 2-plate center hub + 4 bolt-on arms |
| Battery | 4S LiPo, 1500 mAh (2200 mAh for heavy modules like a Jetson), XT60 |
| Motors | 2207 size, 1900–2450 KV (4S rated), ×4 |
| Props | 5" 3-blade (5x4.3x3 class) |
| Flight controller + ESC | 30.5 mm stack, STM32F405 or H743, **must be an ArduPilot-listed board**, 4-in-1 ESC ≥45 A, 4S+ |
| Radio | FlySky FS-i6 (flashed to 10-channel firmware) + **FS-iA6B** receiver on iBUS |
| GPS | M10 GPS + compass, mast-mounted at rear |
| Firmware | ArduCopter, latest stable |
| Mass budget | core ≤650 g with 1500 mAh battery; modules ≤350 g total, ≤300 g each; all-up ≤1.0 kg |

Note: F405 boards have 1 MB flash, so ArduPilot leaves out some extras (e.g. Lua scripting). Guided control, GPS modes, and companion computers all work.

## Module standard

### Mechanical
- **Mount grid:** M3 clearance holes (Ø3.2 mm) on a **20 mm pitch**, centered on the frame center. Bottom plate: 5 × 5 holes (80 × 80 mm span). Top plate: 5 × 2 behind the battery.
- **Captured nuts:** hex pockets on the plate's inner face, 5.7 mm across flats × 2.5 mm deep.
- **Module adapter plate:** 3 mm thick, same 20 mm grid, ≥2 screws, M3 × 10 mm.
- **Envelope:** bottom bay ≤100 × 100 mm, ≤55 mm tall (landing gear 70 mm).
- **Mass:** see core spec. Combined module center of gravity within 15 mm of frame center.

### Electrical port (×4, labeled U1, U2, S1, S2)
Connector: **JST-XH 2.54 mm, 6-pin.** The core has housings on wire leads; the module has a matching pin header.

| Pin | Signal | Limit |
|---|---|---|
| 1 | VBAT (12.8–16.8 V) | fused 3 A per port |
| 2 | GND | |
| 3 | +5 V (core accessory regulator) | 1 A per port, 3 A total |
| 4 | GND | |
| 5 | SIG_A | 3.3 V logic only |
| 6 | SIG_B | 3.3 V logic only |

- **U1, U2 (UART, the compute/sensor ports):** SIG_A = flight controller TX → module RX; SIG_B = module TX → flight controller RX.
- **S1, S2 (servo/aux):** SIG_A / SIG_B = flight controller servo outputs (S1 = SERVO9/10, S2 = SERVO11/12).
- Which flight controller UART is U1/U2 is recorded in `docs/wiring-table.md`.
- **Rules:** never put 5 V logic on a signal pin. A module needing more than the limits brings its own regulator off VBAT. A Jetson or Pi always does: 3 A × 14.8 V ≈ 44 W available.

### Compute module protocol (U ports)
Any computer (Pi, Jetson, ESP32, laptop via USB-serial) can be a compute module if it follows these rules:

1. **Link:** **MAVLink 2** over the U port's UART. U1 at 921600 baud (fast, for compute modules), U2 at 115200 *(call)*.
2. **Identity:** system ID **1** (same as the drone). Component ID by port: **U1 = 191, U2 = 192**. Send a `HEARTBEAT` at 1 Hz with type `MAV_TYPE_ONBOARD_CONTROLLER`.
3. **One controller at a time:** exactly one compute module is configured as the **controller**. Only the controller may send motion commands: `SET_POSITION_TARGET_LOCAL_NED` (velocity, body frame) and `COMMAND_LONG` for servos/gripper. It sends them **only while the flight mode is GUIDED and the drone is armed**, it never changes mode or arms, and it obeys the speed clamps (2 m/s horizontal, 1 m/s vertical, 1 rad/s yaw). The pilot's Guided switch is the "permission" to fly autonomously.
4. **Everyone else is a sensor or helper:** non-controller modules may send sensor data ArduPilot already uses, e.g. `DISTANCE_SENSOR` (rangefinder), `OBSTACLE_DISTANCE` (obstacle avoidance), `VISION_POSITION_ESTIMATE` (indoor position), and app data such as `NAMED_VALUE_FLOAT`.
5. **Module-to-module talk:** ArduPilot forwards MAVLink between its serial ports, so U1 and U2 modules can message each other through the flight controller with no extra wires. Example: a Jetson on U2 detects a person and sends `NAMED_VALUE_FLOAT` "tgt_x"; the controller on U1 reads it.
6. **Safety backstop (not the module's job):** `GUID_TIMEOUT` = 1 s stops the drone if the controller goes quiet; the pilot can always flip out of Guided or hit emergency stop.

Plain sensors that don't speak MAVLink (e.g. a serial LiDAR rangefinder) can also use a U port with ArduPilot's own driver for that sensor; set the port's `SERIALn_PROTOCOL` to match.

### Module card (every module has one, in `docs/modules/<name>.md`)
Name · mass (g) · port(s) · current at 5 V / VBAT · role (controller / sensor / passive) · MAVLink component ID · ArduPilot params to set · the test that proves it works.

## Software architecture
- The **flight controller always flies.**
- Reference controller: Python "hub" on a Raspberry Pi (programming plan). A Jetson runs the same hub code, since it's plain Python + pymavlink.
- Hub apps are Python modules listed in `hub.toml`; the hub enforces rule 3 above.

## Left to the builder
CAD tool, exact part models (must meet the specs above), print colors, landing-gear shape.

## Open questions for the group
1. Confirm walmart.com marketplace sellers count (the parts list depends on it).
2. Do you already have an FS-iA6B receiver? (FS-i6 kits often include one; a plain FS-iA6 without iBUS won't work.)
3. Printer bed size?
4. Remote ID: buy an FAA-listed broadcast module (outside the store list) or fly only at an FAA-recognized field (FRIA)?
