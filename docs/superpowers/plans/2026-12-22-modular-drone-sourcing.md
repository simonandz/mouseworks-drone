# Modular Drone: Preliminary Parts List (in person, Bergen County)

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

**Rules:** bought in person at Bergen County stores. No online orders. Budget: core $100–200, not counting filament or tools. Most retail is **closed Sundays** (Bergen blue laws).

## Stores
| Store | For | Notes |
|---|---|---|
| **Micro Center, Paramus** | Flight-controller parts, sensors, wire, connectors, regulators, tools, filament, Pi/Jetson | Confirmed in Bergen County |
| **Nitro Hobbies, Ramsey** | Motors, ESCs, props, LiPos, charger | Warehouse-style RC shop with a big parts selection (per reviews). **Call first.** |
| **Ridgefield Hobby, Ridgefield** (508 Broad Ave) | Same | Only a 2017 listing found. **Call to confirm it's open.** |
| Other Bergen hobby shops on Yelp | Same | Search "hobby shop" near Paramus/Hackensack/Ramsey |
| Walmart stores, Home Depot/Lowe's | Straps, zip ties, M3 screws (hardware drawers), scale | |

## Task S0: Call the hobby shops first (decides the whole plan)
Ask each shop if they have these **in store** right now:
1. **4 matching brushless outrunner motors**, 2212–2216 size, 900–1100 KV (airplane motors are fine). Ask about "quadcopter/F450 power combos" too; motor + ESC + prop bundles are often cheaper.
2. **4 brushless ESCs, 30 A**, 2–4S.
3. **10 × 4.5 props in both normal and pusher/reverse** ("1045 CW/CCW"). Without pushers, a quad can't fly.
4. **3S LiPo, 2200–3300 mAh**, and which plug (XT60 best).
5. **Any multirotor flight controller** (Pixhawk/ArduPilot, Betaflight F4 stack)? If yes, switch to approach 2 in the spec.
6. **FlySky FS-iA6B receiver** (only if yours isn't one).

**Gate:** items 1–4 available somewhere in Bergen → proceed. If not, stop and rethink. Without motors, ESCs, and pusher props there's no drone.

## Core parts
| # | Item | Spec | Where | In-store est. $ |
|---|---|---|---|---|
| 1 | Motors ×4 | outrunner 2212–2216, 900–1100 KV, 3S | hobby shop | 60–120 |
| 2 | ESCs ×4 | 30 A, 2–4S, servo-PWM input | hobby shop | 60–120 |
| 3 | Props | 1045 normal + pusher, 2 sets | hobby shop | 10–20 |
| 4 | Battery | 3S 2200–3300 mAh LiPo | hobby shop | 25–45 |
| 5 | Flight controller MCU | ESP32-S3 dev board (USB-C, ≥8 MB flash) | Micro Center | 10–20 |
| 6 | IMU | breakout: MPU-6500/9250 or ICM-42688 (SPI) preferred; MPU-6050 OK | Micro Center | 8–20 |
| 7 | Receiver | FS-iA6B. **$0 if yours is one** | owned / hobby shop | 0–30 |
| 8 | 5 V regulator | DC-DC buck, 5 V 3 A, input ≥15 V | Micro Center | 5–10 |
| 9 | Power wiring | XT60 pair (or matching plug), 14 AWG silicone wire, heat shrink | hobby shop / Micro Center | 10–15 |
| 10 | Ports + FC board | perfboard, pin headers, JST-XH kit, 4 × 3 A fuses (PTC) | Micro Center | 15–20 |
| 11 | Hardware | M3 screws + nuts, rubber grommets or foam tape, battery strap, zip ties | Home Depot / Walmart / Micro Center | 10–15 |
| | **Core total** | | | **≈ $215–425** |

**Budget reality:** hobby-shop shelf prices are higher than online. The low end (~$215–230) needs a combo pack or cheap motors/ESCs and an owned FS-iA6B. Ways to cut: buy the motor+ESC+prop **combo** if offered; skip the barometer and GPS (v1 doesn't use them); reuse ESC packaging-included connectors.

## Tools & one-time (not in budget)
LiPo balance charger 3S + LiPo bag (hobby shop) · soldering iron, solder, flux, multimeter, hex drivers, wire strippers, JST crimper (Micro Center) · PETG filament (Micro Center) · kitchen scale (Walmart) · stakes + string for tethered tests.

## Modules (later)
| Module | Parts | Where | ~$ |
|---|---|---|---|
| LED bar (tests S port) | WS2812 strip | Micro Center | 5–10 |
| Servo dropper | SG90 / MG90S | Micro Center | 5 |
| Pi hub (controller) | Raspberry Pi 5 4 GB, microSD, 5 V 5 A buck, Pi Camera Module 3 | Micro Center | 100–115 |
| Jetson | Jetson Orin Nano dev kit + regulator for its input | Micro Center (check stock) | ~250 |
| Barometer (v2 altitude hold) | BMP390 / BMP280 breakout | Micro Center | 10 |
| GPS (v2) | GPS breakout with UART | Micro Center | 25–30 |
| USB-serial adapter 3.3 V | port testing | Micro Center | 8 |

## Tasks
- [ ] **S0: Call-around** (above). Write results (store, item, price, in stock Y/N) into `docs/bom.md`.
- [ ] **S1: Micro Center trip:** items 5, 6, 8, 10 (+ tools). Check the IMU is on madflight's supported list before buying (MPU-6050/6500/9250, ICM-42688, BMI270 are).
- [ ] **S2: Hobby shop trip:** items 1–4 (+7, charger). Motors must be 4 of the same model.
- [ ] **S3: Check in:** weigh everything; record in `docs/bom.md`. **Done when:** core ≤1.0 kg with battery (frame target ≤250 g).

Sources: [Yelp Bergen County hobby shops](https://www.yelp.com/search?cflt=hobbyshops&find_loc=Bergen+County%2C+NJ), [Ridgefield Hobby 2017 listing](https://www.pressreader.com/usa/new-york-daily-news/20171116/282093457030929), [madflight](https://github.com/qqqlab/madflight).
