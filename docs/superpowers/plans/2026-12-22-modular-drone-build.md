# Modular Drone: Build Plan

Hands-on work for the group: parts, frame, wiring, safety and flight tests. The firmware and hub code are in the [programming plan](2026-12-22-modular-drone-programming.md), which agents can execute. Task IDs (S, M, E, P, T) are shared across both plans.

**Goal:** A 450-size quad built from parts bought in person (Bergen County stores plus Micro Center in Paterson). It uses a home-built ESP32-S3 flight controller, and bolt-on compute (Pi, Jetson), camera, sensor and mechanism modules connect through one mechanical grid and one electrical and protocol standard.

**Architecture:** The motors, ESCs and props are airplane parts from an RC hobby shop. The flight controller is an ESP32-S3 plus an IMU from Micro Center, running madflight and our safety guard. Modules bolt to a 20 mm M3 grid and plug into 6-pin JST-XH ports (U1/U2 UART, S1/S2 PWM). Compute modules steer through MAVLink `MANUAL_CONTROL` in ASSIST mode. The pilot always keeps throttle and can override.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md). It defines the port pinout, grid, nut pockets, envelope, mass limits and switch map. **Wiring diagram:** [../../electrical-diagram.html](../../electrical-diagram.html).

## Global constraints
- **Parts are bought in person only, with no online orders:** Bergen County stores plus Micro Center North Jersey (Paterson). Most Bergen retail is closed on Sundays (blue laws).
- The core budget target is $100–200, excluding filament and tools. A realistic figure is about $215 or more.
- All-up weight is ≤1.5 kg. The core is ≤1.0 kg with battery, and the frame is ≤250 g. Modules are ≤500 g in total and ≤350 g each.
- v1 flights: ≤5 m altitude, ≤40 m away, over grass. On radio loss the motors turn off, so altitude is the safety margin.
- Only the U1 module steers, and only in ASSIST mode. The pilot keeps throttle and overrides with >30% stick.
- **Props stay off** for all bench and electrical work. The first power-up of anything new goes through a smoke stopper or an inline 5 A fuse.
- Wire: 14 AWG for battery/ESC power, 22 AWG through a 3 A fuse for port VBAT, 26–28 AWG for signals. Signal pins are 3.3 V logic only.
- Every part prints **without supports** on a 220 × 220 mm bed. Arms bolt to the hub with 2 × M3 each, so a crashed arm only needs a reprint.
- Record every ESP32 pin used in `docs/wiring-table.md`. Core changes go into that file or into the spec. Modules never change the core.
- Folders: `cad/`, `stl/core/`, `stl/modules/`, `fc/`, `hub/`, `modules/`, `docs/`. `archive/rev-b/` holds an earlier 225 mm prototype that is **not** this design.

## Review focus
1. **IMU mounted rotated or flipped.** A wrong axis makes a DIY flight controller flip instantly on takeoff. The FC tray (M1) puts the IMU at the center with a forward arrow, and the T1 tilt test catches errors before props go on.
2. **Receiver signal lost.** The drone must disarm within 0.5 s. This is checked by the E1 transmitter failsafe, the P2 unit tests and T1.
3. **Controller module crashes mid-ASSIST.** The FC must revert to the pilot within 300 ms (P2, P4).
4. **Two modules both trying to steer.** This must be impossible: only component 191 on U1 is accepted (P3).
5. **Plane ESCs with uneven throttle response.** All four must be calibrated to the same range (E4), and the tethered hover must be stable (T2).
6. **ESC BEC red wires fighting the 5 V regulator.** Remove the red wires (E2).
7. **Long printed arms flexing,** which causes wobble a DIY FC can't tune out. Check with the stiffness test (M2). **10" prop tips hitting things:** check clearances in M1.

---

## Phases and gates
```
Phase 0  Call stores (S0) → GATE: motors, ESCs, pusher props, 3S LiPo found
                                     ▼
Phase 1  Mechanical M1–M3 ║ Electrical E1 (FC board) ║ Programming P1–P3   ← parallel
                                     ▼
Phase 2  Core: M4, E2–E4, P4 → safety T1–T4      GATE: stable free hover, failsafes pass
                                     ▼
Phase 3  Simple modules: LED bar → dropper (M5, T5 each)
                                     ▼
Phase 4  Pi hub + ASSIST + marker follow: E5, P5–P7 → T6
                                     ▼
Phase 5  Jetson (or 2nd module) on U2, talking to the U1 hub through the FC
                                     ▼
v2       Barometer altitude hold, then GPS (separate design round)
```

- [ ] **Phase 0:** S0 call-around. **Gate:** parts 1–4 are available. If a store has a drone flight controller, switch to spec approach 2 before buying the Micro Center FC parts.
- [ ] **Phase 1:** M1–M3, E1, P1–P3. **Done when** the frame dry-fits, the FC board prints IMU and receiver data, and the guard unit tests pass.
- [ ] **Phase 2:** M4, E2–E4 and P4, then T1–T4. **Gate:** 3 clean free hovers, and the radio-loss and arm-switch cutoffs pass.
- [ ] **Phase 3:** LED bar (S1) and servo dropper (S2). Each passes T5 and gets a module card.
- [ ] **Phase 4:** E5, P5–P7, T6. **Done when** marker follow works in ASSIST with the pilot on throttle.
- [ ] **Phase 5:** A second compute module on U2 (component 192) sends `NAMED_VALUE_FLOAT`, and the U1 hub receives it through the FC.

## Owners *(call)*
| Area | Owner |
|---|---|
| Parts and store call-around | everyone |
| Mechanical | Mechanical lead |
| Electrical | Electrical lead |
| Programming (firmware + hub) | Software lead |
| Safety and flight testing | everyone (one designated pilot per session, one spotter) |

---

## 1. Parts (S)

### Stores
| Store | For | Notes |
|---|---|---|
| **Micro Center North Jersey**, 263 McLean Blvd, Paterson | Flight-controller parts, sensors, wire, connectors, regulators, tools, filament, Pi/Jetson | Just outside Bergen County, allowed as the one exception |
| **Nitro Hobbies**, 50 Spring St, Suite 22, Ramsey | Motors, ESCs, props, LiPos, charger | Walk-in pickup. Its website's Add to Cart status shows stock. **Check or call first.** |
| **Cruizin' With R/C's**, 10 Franklin Turnpike, Waldwick, 201-445-8080 | Same | Second RC lead, also handles special orders. Stock unverified. |
| **Ridgefield Hobby**, 508 Broad Ave, Ridgefield | Same | Only a 2017 listing was found. **Call to confirm it's open.** |
| Home Depot Paramus (#904), Walmart, Lowe's | M3 screws (hardware drawers), straps, zip ties, heat shrink, scale | |

### Task S0: Call the hobby shops first (this decides the whole plan)
Ask each shop whether they have these **in store** right now:
1. **4 matching brushless outrunner motors**, 2212–2216 size, 900–1100 KV (airplane motors are fine). Also ask about "quadcopter/F450 power combos": motor + ESC + prop bundles are often cheaper.
2. **4 brushless ESCs, 30 A**, 2–4S.
3. **10 × 4.5 props in both normal and pusher/reverse** ("1045 CW/CCW"). A quad can't fly without pushers.
4. **3S LiPo, 2200–3300 mAh**, and which plug it uses (XT60 is best).
5. **Any multirotor flight controller** (Pixhawk/ArduPilot, Betaflight F4 stack)? If yes, switch to approach 2 in the spec.
6. **FlySky FS-iA6B receiver** (only if yours isn't one).

**Gate:** if items 1–4 are available somewhere, proceed. If not, stop and rethink, because without motors, ESCs and pusher props there's no drone.

### Core parts (fill in the last column during S0–S3)
| # | Item | Spec | Where | In-store est. $ | Found: store / $ / grams |
|---|---|---|---|---|---|
| 1 | Motors ×4 | outrunner 2212–2216, 900–1100 KV, 3S, all the same model | hobby shop | 60–120 | |
| 2 | ESCs ×4 | 30 A, 2–4S, servo-PWM input | hobby shop | 60–120 | |
| 3 | Props | 1045 normal + pusher, 2 sets | hobby shop | 10–20 | |
| 4 | Battery | 3S 2200–3300 mAh LiPo | hobby shop | 25–45 | |
| 5 | Flight controller MCU | ESP32-S3 dev board (USB-C, ≥8 MB flash) | Micro Center | 10–20 | |
| 6 | IMU | breakout: MPU-6500/9250 or ICM-42688 (SPI) preferred; MPU-6050 OK | Micro Center | 8–20 | |
| 7 | Receiver | FS-iA6B. **$0 if yours is one** | owned / hobby shop | 0–30 | |
| 8 | 5 V regulator | DC-DC buck, 5 V 3 A, input ≥15 V | Micro Center | 5–10 | |
| 9 | Power wiring | XT60 pair (or a matching plug), 14 AWG silicone wire, heat shrink | hobby shop / Micro Center | 10–15 | |
| 10 | Ports + FC board | perfboard, pin headers, JST-XH kit, 4 × 3 A fuses (PTC) | Micro Center | 15–20 | |
| 11 | Hardware | M3 screws + nuts, rubber grommets or foam tape, battery strap, zip ties | Home Depot / Walmart / Micro Center | 10–15 | |
| | **Core total** | | | **≈ $215–425** | |

**Budget reality:** hobby-shop shelf prices are higher than online prices. The low end (about $215–230) needs a combo pack or cheap motors and ESCs, plus an FS-iA6B you already own. Ways to cut cost: buy the motor + ESC + prop **combo** if one is offered, skip the barometer and GPS (v1 doesn't use them), and reuse the connectors included with the ESCs.

### Tools and one-time items (not in the budget)
LiPo balance charger for 3S and a LiPo bag (hobby shop) · soldering iron, solder, flux, multimeter, hex drivers, wire strippers, JST crimper (Micro Center) · smoke stopper or inline 5 A fuse · PETG filament (Micro Center) · kitchen scale (Walmart) · stakes and string for tethered tests.

### Modules (later)
| Module | Parts | Where | ~$ |
|---|---|---|---|
| LED bar (tests the S port) | WS2812 strip | Micro Center | 5–10 |
| Servo dropper | SG90 / MG90S | Micro Center | 5 |
| Pi hub (controller) | Raspberry Pi 5 4 GB, microSD, 5 V 5 A buck, Pi Camera Module 3 | Micro Center | 100–115 |
| Jetson | Jetson Orin Nano dev kit + a regulator for its input | Micro Center (check stock) | ~250 |
| Barometer (v2 altitude hold) | BMP390 / BMP280 breakout | Micro Center | 10 |
| GPS (v2) | GPS breakout with UART | Micro Center | 25–30 |
| 3.3 V USB-serial adapter | port testing | Micro Center | 8 |

- [ ] **S0: Call-around** (above). Write the results in the last column of the core parts table.
- [ ] **S1: Micro Center trip:** items 5, 6, 8 and 10, plus tools. Before buying the IMU, check it's on madflight's supported list (MPU-6050/6500/9250, ICM-42688 and BMI270 are).
- [ ] **S2: Hobby shop trip:** items 1–4, plus 7 and the charger. The motors must be 4 of the same model.
- [ ] **S3: Check in:** weigh everything and record it in the table. **Done when** the core is ≤1.0 kg with battery.

---

## 2. Mechanical (M)

PETG settings *(call)*: 0.2 mm layers. Arms: 6 walls, 50% gyroid. Plates: 4 walls, 30% gyroid. Everything else: 3 walls, 20%. CAD goes in `cad/`, with one STL per part in `stl/core/` and `stl/modules/`.

### Task M1: CAD the core
- [ ] **Bottom plate:** 5 × 5 module grid (20 mm pitch, Ø3.2 mm) with nut pockets on the inner face (5.7 mm across flats, 2.5 mm deep), 4 arm mounts and pass-throughs for the ESC wires.
- [ ] **Top plate:** battery strap slots (≥22 mm wide) and a 5 × 2 grid behind the battery.
- [ ] **FC tray:** sits on 4 rubber grommets (or foam tape) at the **exact frame center**, with a forward arrow molded in and a slot for the perfboard FC. The IMU axes must line up with the arms' X.
- [ ] **Arm:** about 170 mm long, with a hollow box or I-beam section. The hub end takes 2 × M3. The motor end matches your motor's mount (2212s usually ship with an X-mount, so measure it). A flat area underneath takes a zip-tied ESC.
- [ ] **Landing gear:** 4 legs, 90 mm tall, outside the 120 × 120 mm payload bay.
- [ ] Add 254 mm discs at each motor to stand in for the props. **Check:** tip-to-tip gap between neighbors ≥40 mm, tip to anything else ≥15 mm, and the payload envelope (120 × 120 × 70 mm) is clear of the legs.

### Task M2: Arm stiffness and strength
- [ ] Print one arm and the bottom plate, then clamp the plate to a table.
- [ ] Hang 1.5 kg at the motor mount. **Pass:** deflection ≤5 mm, with no whitening or cracks. Then tap the arm tip. It should not keep vibrating visibly. If it does, make the section deeper.
- [ ] Drop the plate and arm from 1 m onto concrete, arm first, 3 times. **Pass:** no cracks. Fix and repeat before moving on.

### Task M3: Print and dry-fit
- [ ] Print 2 plates, 4 arms (+1 spare), 4 legs and the FC tray.
- [ ] Press nuts into every pocket. **Check:** each nut is flush and doesn't spin.
- [ ] Dry-assemble with motors and ESCs. **Check:** the frame alone is ≤250 g, the motors bolt on square, and the ESCs sit under the arms clear of the props.

### Task M4: Final assembly details
- [ ] Route the motor and ESC wires inside or under the arms, with nothing within 15 mm of a prop disc.
- [ ] Mark the battery strap position so the center of gravity sits at the frame center (see M6).

### Task M5: Module template and first mounts
- [ ] **Blank module plate:** 3 mm thick with the full 5 × 5 grid, to be cut down for new modules.
- [ ] Mounts:
  - **LED bar mount.**
  - **Servo dropper:** an SG90 with a pin-release hook. It must release a 100 g weight 5 times out of 5.
  - **Pi + camera mount:** camera tilt adjustable from 0 to 45° down.
- [ ] **Check, each mount:** ≤4 screws and installs in under 2 minutes. Record its mass on its module card.

### Task M6: Balance procedure
- [ ] With the battery and modules installed, lift the drone by your fingertips under opposite arms, for both pairs. **Pass:** balanced within 15 mm of center both ways. Adjust the battery position and record it on the module card.

---

## 3. Electrical (E)

### Task E1: Flight controller board (USB power only)
- [ ] On perfboard, fit:
  - the ESP32-S3 dev board in headers, so it can be swapped,
  - the IMU breakout next to it (SPI if the IMU supports it, else I²C),
  - labeled headers for PPM in, 4 motor outputs (M1–M4), U1 (UART1), U2 (UART2), S1/S2 (2 PWM each) and 5 V in.
- [ ] Use madflight's default pin map for the ESP32-S3 where possible, since that means fewer config changes. Write the final map in `docs/wiring-table.md`.
- [ ] Set the FS-iA6B to **PPM output**: bind it with the FS-i6, then on the transmitter go to *RX setup → Output mode* and choose PPM. Wire the PPM signal, 5 V and GND to the board.
- [ ] Set the transmitter failsafe (*System → RX setup → Failsafe*): ch5 (ARM, SwA) to the **off** position and ch3 (throttle) to minimum. Signal loss then disarms even if the receiver keeps sending frames.
- [ ] **Check** (with the P1 firmware):
  - IMU data on the USB serial console is steady at rest.
  - Tilting the board changes the right axis with the right sign.
  - All 6 channels read about 1000–2000 µs.
  - Turning the transmitter off shows ch5 at "off" or no frames.

### Task E2: Power system
- [ ] Build the power distribution: XT60 (or the battery's plug) → 14 AWG pigtail → a soldered distribution point → 4 ESC power leads, the 5 V buck input and the port fuses. The distribution point can be a printed holder with a copper bus, or a hobby-shop PDB if they have one.
- [ ] Solder bullet connectors between the ESCs and the motors, or solder them directly.
- [ ] **Pull the red (+5 V BEC) wire out of all four ESC signal plugs** and insulate it. The FC is powered from the buck regulator.
- [ ] Connect the ESC signal wires to FC board M1–M4. For motor order, see P1 and madflight's quad X layout.
- [ ] **Check:** the multimeter shows no short between battery + and − (no beep, >1 kΩ). Power up the first time through a smoke stopper. **Pass:** no smoke, nothing hot after 60 s, and the buck output reads 4.9–5.2 V.

### Task E3: The four ports
- [ ] Make 4 harnesses ending in 6-pin JST-XH housings: 1 VBAT (through a 3 A fuse), 2 GND, 3 +5 V, 4 GND, 5 SIG_A, 6 SIG_B.
- [ ] Connect U1 → UART1 and U2 → UART2 (SIG_A = ESP32 TX, SIG_B = ESP32 RX). Connect S1 and S2 to two PWM pins each. Label each housing.
- [ ] **Check, pins:** with the battery on, pin 1 reads battery voltage and pin 3 reads 5 V on every port.
- [ ] **Check, UART:** with the P3 firmware, a 3.3 V USB-serial adapter on U1 receives the FC's heartbeat (P3 step 5). Repeat for U2.
- [ ] **Rule for every new module:** measure its SIG pins with a multimeter first. If either reads more than 3.4 V, don't plug it in.

### Task E4: ESC calibration and motor direction (props off)
- [ ] Calibrate all 4 ESCs to the same throttle range. Either use the firmware's ESC calibration mode (P1), or do it per ESC through the receiver: throttle high → plug in the battery → wait for the beeps → throttle low. **Check:** at the same low throttle, all four motors start together.
- [ ] Spin each motor with the P1 motor test. **Pass:** the order and direction match madflight's quad X diagram. To reverse a motor, swap any two of its three wires.
- [ ] Zip-tie all wires clear of the prop discs.

### Task E5: Compute module power and data (Pi hub in Phase 4, Jetson in Phase 5)
- [ ] On perfboard, wire:
  - power: JST-XH header pin 1 VBAT → 5 V 5 A buck → Pi GPIO 5 V/GND (pins 2, 6),
  - data: SIG_A → Pi GPIO15 (RX), SIG_B → Pi GPIO14 (TX),
  - ground: header pins 2/4 → Pi GND.
- [ ] Pi 5: add `usb_max_current_enable=1` to `/boot/firmware/config.txt`. Enable the hardware UART (raspi-config: serial login **no**, hardware **yes**).
- [ ] **Check:** with the camera running for 5 min and the hub on U1, `vcgencmd get_throttled` prints `throttled=0x0`.
- [ ] Jetson: feed VBAT through a regulator that matches its board's input spec. Connect the 40-pin header UART (3.3 V) to SIG_A/SIG_B. Plug it into **U2** unless it's the controller.

---

## 4. Safety, legal and flight testing (T)

This is not legal advice. Confirm the current rules on the FAA site before the first flight. A home-built flight controller has no proven track record, so this test ladder is stricter than it would be with an off-the-shelf one.

### Legal (US, recreational), before the first outdoor flight
- [ ] **TRUST certificate:** everyone who will fly passes the free FAA TRUST test and carries proof. ([FAA TRUST and registration](https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates))
- [ ] **Registration:** the drone is over 250 g, so register it on FAADroneZone (recreational, done online, no purchase involved) and put the number on the outside.
- [ ] **Remote ID:** a broadcast module probably isn't sold in Bergen stores, so **fly only at an FAA-Recognized Identification Area (FRIA)**, such as an AMA club field, unless a store turns one up. ([Remote ID](https://www.faa.gov/uas/getting_started/remote_id) · [FRIA rules](https://www.faa.gov/uas/getting_started/remote_id/fria))
- [ ] **Where and how:** check B4UFLY for airspace (Bergen County is close to Teterboro and Newark airspace, so a FRIA solves this too). Keep the drone in sight. Never fly over people or roads.

### Battery safety
- Charge in a LiPo bag on a non-flammable surface, and never leave it unattended. Store packs at about 3.8 V per cell. Retire puffed, dented or hot packs.
- Land at 3.5 V per cell (10.5 V on 3S). v1 firmware has no low-battery failsafe, so **time your flights**: set the FS-i6 timer to the T4 result minus 1 minute.

### Crew roles
- **Pilot:** keeps a thumb on the **ARM switch (SwA)**, which is also the emergency stop. Only the pilot arms.
- **Spotter:** watches the area, calls "people", "car" and "land", and calls out the timer.

### Pre-flight checklist (print it)
Props tight, pushers on the right motors · battery strapped at the marked position · module screws tight · no wires near props · FC tray arrow pointing forward · ARM off before plugging in · ARM on/off cutoff tested on the ground · timer set · area clear.

### Test ladder (in order; a failed step blocks the next)
- [ ] **T1: Bench, props off. This is the most important test with a DIY FC.**
  - (a) Arm at about 20% throttle and **tilt the drone right by hand**: the **right-side motors must speed up**, pushing back toward level.
    - Tilt nose-down: the front motors speed up.
    - Yaw it clockwise by hand: the motors that resist clockwise rotation speed up.
    - **Any wrong response means the IMU orientation or motor order is wrong. Do not put props on.**
  - (b) ARM off → motors stop instantly.
  - (c) Transmitter off → disarmed within 0.5 s.
  - (d) An arm attempt with the throttle up is refused.
- [ ] **T2: Tethered hover.** Tie each landing leg to a ground stake or a heavy weight with string, leaving about 30 cm of slack. Lift off gently into the tethers. **Pass:** no oscillation or wobble. If it oscillates, lower the P gains in madflight and repeat until it holds level smoothly.
- [ ] **T3: First free hover.** 1 m up for 30 s, three times, in ANGLE mode. **Pass:** stable, with only small corrections.
- [ ] **T4: Flight time.** Hover with no payload until 3.5 V per cell. Record the minutes and set the FS-i6 timer 1 minute below that. **Gate: when T1–T4 pass, the core is done.**
- [ ] **T5: Every new module.** Run these 8 steps for each module:
  1. SIG pins read ≤3.4 V.
  2. Weigh it: modules total ≤500 g.
  3. Balance check (M6).
  4. Tethered hover, then a 60 s free hover, with no new wobble and throttle at hover ≤60% stick.
  5. Function test.
  6. Flight time with max payload down to 3.5 V per cell. Update the timer.
  7. Compute modules: heartbeat on the right component ID (191 on U1, 192 on U2), and only one module has `moves=True`.
  8. Write the results on the module card.
- [ ] **T6: ASSIST / marker follow.** Do this only after P7 passes.
  - (a) Bench, props off: run P7 step 4.
  - (b) Tethered: with ASSIST on and the marker in front, confirm the drone leans toward and away from it correctly.
  - (c) Free flight at 2 m with the marker on a person's back, 3 m ahead and walking slowly. The pilot holds throttle and keeps a thumb on SwD.
  - **Pass:**
    - The drone follows without oscillating (tune `kp`/`kd` until it does).
    - Flipping ASSIST off or moving a stick past 30% gives the pilot control instantly.
    - Covering the marker stops the module steering.

Sources: [Yelp Bergen County hobby shops](https://www.yelp.com/search?cflt=hobbyshops&find_loc=Bergen+County%2C+NJ), [Ridgefield Hobby 2017 listing](https://www.pressreader.com/usa/new-york-daily-news/20171116/282093457030929), [Nitro Hobbies store](https://nitrohobbies.com/store-location/), [madflight](https://github.com/qqqlab/madflight).
