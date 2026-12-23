# Modular Drone: Preliminary Parts List

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

**Rules:** Micro Center (Paramus), Walmart (store + walmart.com), any Bergen County shop, or printed. **Budget: core $100–200**, not counting filament or tools.

**What a Dec 2026 search found:**
- No FPV motors, flight controllers, or ESCs listed at Micro Center.
- No FPV hobby shop found in Bergen County. The nearest NJ hobby store that came up, Jersey Hobby RC, is in Ringoes (Hunterdon County).
- **walmart.com marketplace sellers do list FPV ESCs, stacks, and motors**, so it's the realistic source for propulsion.
- Marketplace prices run higher than FPV shops (one T-Motor 2207 listing was $40.99 for a single motor). Prices below are **typical FPV-shop prices used as a target**. Only buy on walmart.com at or near them.

## Core: the $100–200 part
| # | Item | Spec (must match) | Where | Target $ |
|---|---|---|---|---|
| 1 | Flight controller + 4-in-1 ESC stack | 30.5 mm, ArduPilot-listed board (e.g. SpeedyBee F405 V4 55A stack), 4S+ | walmart.com | 55–75 |
| 2 | Motors ×4 | 2207, 1900–2450 KV, 4S-rated, 16×16 M3 mount | walmart.com | 40–65 (set of 4) |
| 3 | Props | 5" 3-blade, 2 sets (8 props) | walmart.com | 6–10 |
| 4 | Receiver | **FlySky FS-iA6B** (iBUS). Skip if you already have one | walmart.com / Bergen hobby shop | 0–20 |
| 5 | GPS + compass | M10 chip, built-in compass (QMC5883/IST8310) | walmart.com | 15–25 |
| 6 | Battery ×1 | 4S 1500 mAh, ≥75C, XT60 | walmart.com | 20–30 |
| 7 | Power bits | XT60 pigtail 12 AWG, 470–1000 µF ≥25 V low-ESR cap | Micro Center | 5 |
| 8 | Accessory regulator | DC-DC buck, 5 V 3 A, input ≥20 V | Micro Center | 5–8 |
| 9 | Port parts | JST-XH 6-pin kit; 4 × 3 A fuses (PTC or mini blade) | Micro Center | 10–15 |
| 10 | Hardware | M3 screw/nut kit, M3 nylon standoffs, battery strap, zip ties | Micro Center / Walmart | 10–15 |
| 11 | Wire | silicone 14 AWG + 22–26 AWG | Micro Center | 5–10 |
| | **Core total** | | | **≈ $170–245** |

**Getting under $200 (pick what you need):**
- You already own an FS-iA6B: **−$15–20**.
- Budget motors (no-name 2207 ~$10–12 each): **−$15–20**.
- **Defer the GPS** to the second order: **−$15–25**. The drone still flies in Stabilize/AltHold; Loiter, RTL, and GPS autonomy wait until it's added.
- Realistic floor: **~$150** with an owned receiver and budget motors; **~$185** with everything.

## Tools & one-time (not in the budget)
| Item | Where | ~$ |
|---|---|---|
| LiPo balance charger (4S) + LiPo safe bag | walmart.com / Micro Center | 30–50 |
| Soldering iron (temp-controlled), solder, flux | Micro Center | 25–40 |
| Multimeter | Micro Center / Walmart | 15–25 |
| Hex drivers 1.5/2/2.5 mm, wire strippers, JST crimper | Micro Center | 20–35 |
| PETG filament ~1 kg | Micro Center | 20 |
| Kitchen scale (weighing modules) | Walmart | 10 |

## Required by law, outside the store list
| Item | Note | ~$ |
|---|---|---|
| Remote ID broadcast module | FAA-listed. Neither store sells one; **or** fly only at a FRIA and skip it | 40–60 |

## Modules (later, separate budget)
| Module | Parts | Where | ~$ |
|---|---|---|---|
| LED bar (tests the S port) | WS2812 strip, 8–10 LEDs | Micro Center | 5–10 |
| Servo dropper | SG90/MG90S servo | Micro Center | 5 |
| Camera | Pi Camera Module 3 (needs the Pi hub) | Micro Center | 25–35 |
| Pi hub (controller) | Raspberry Pi 5 4 GB, 32 GB microSD, 5 V 5 A buck | Micro Center | 70–80 |
| Jetson (controller or vision helper) | Jetson Orin Nano dev kit + regulator for its input voltage. Weigh it first: must be ≤300 g with mount, so use a 2200 mAh battery | Micro Center | ~250 |
| Rangefinder | serial LiDAR (e.g. TF-Luna class) on a U port | Micro Center / walmart.com | 20–30 |
| USB-serial adapter, 3.3 V | for testing U ports | Micro Center | 8 |

## Tasks
- [ ] **S1: Confirm the open questions** in the spec (marketplace OK? receiver owned? Remote ID path?).
- [ ] **S2: Fill in real listings.** Copy this table to `docs/bom.md`; for each core row paste the exact product, link, and price. Check the flight controller is on ArduPilot's supported-boards list before buying. **Done when:** every row has a link and the total is ≤$200 (or the group accepts the overage).
- [ ] **S3: Order and check in.** Weigh motors, stack, GPS, battery; record in `docs/bom.md`. **Done when:** core ≤650 g with battery (printed frame target ≤200 g).

Sources from the search: [walmart.com drone ESC listings](https://www.walmart.com/c/kp/drone-esc), [SpeedyBee F405 V4 55A stack at $69.99, Progressive RC](https://progressiverc.com/products/speedybee-f405-v4-50a-stack), [FS-iA6B at $14.99, GetFPV](https://www.getfpv.com/flysky-fs-ia6b-receiver-6ch-2-4g-afhds-2a-telemetry-receiver.html), [4S 1500 mAh at $22.99, Rotor Riot](https://rotorriot.com/products/rotor-riot-fuel-cell-4s-1500mah-100c-lipo-battery-1), [T-Motor 2207 on walmart.com](https://www.walmart.com/ip/17996801383), [Jersey Hobby RC](https://www.facebook.com/JerseyHobbyRC/).
