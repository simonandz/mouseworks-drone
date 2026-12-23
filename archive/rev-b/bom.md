# Mouseworks Drone core bill of materials (archived, Rev B)

> **Not the current design.** See [README.md](README.md). The current parts list is in the build plan.

This is the reference parts set for the 225 mm diagonal, 5-inch, 4S quad. Dimensions are in mm. Product dimensions exclude cable bends and plugs unless specified. Allowances below are CAD targets. The parts list uses specialist shops as reference sources. Availability within the original Bergen County, Walmart and Micro Center sourcing rules is unconfirmed.

## Bergen County sourcing

- [Nitro Hobbies pickup, 50 Spring St, Suite 22, Ramsey](https://nitrohobbies.com/store-location/). The shop offers walk-in pickup and says its Add to Cart status indicates stock. Check the live listing before traveling. The [NHX 4S 1550 mAh XT60 pack](https://nitrohobbies.com/4s1550-100xt60/) was listed at $24.95. It measures 72 × 35 × 36 mm and weighs 175 g, which makes it a close alternative to the reference pack. Allow the extra 1 mm of height and room for its 100 mm leads. The [NHX EZ6 2–4S balance charger](https://nitrohobbies.com/nhx1178/) was listed at $29.95. The [NHX6064 strap pair](https://nitrohobbies.com/nhx6064/) measures 16 × 203 mm and was listed at $6.49. Check the [charge bag catalog](https://nitrohobbies.com/lipo-safety-bags/) and the [connector and wire catalog](https://nitrohobbies.com/categories/new-category/) on the same trip.
- [Home Depot, 520 Route 17 North, Paramus](https://www.homedepot.com/l/Paramus/NJ/Paramus/07652/904). Set the store to Paramus #904 to check M3 × 0.5 hardware, washers, heat shrink, zip ties, strippers and multimeter pickup. Individual store stock was not verified.
- [Cruizin' With R/C's, 10 Franklin Turnpike, Waldwick](https://cruizinrc.com/policies/contact-information), 201-445-8080. A second local lead for RC accessories and special-order inquiries. Stock of the reference FPV electronics was not verified.
- [Micro Center North Jersey](https://www.microcenter.com/site/stores/north-jersey.aspx?storeid=101) is at 263 McLean Blvd in Paterson, just outside Bergen County. Check pickup there for [Inland PETG](https://www.microcenter.com/product/626528/), soldering supplies and USB cables if the county line is flexible. [Walmart.com lists an alternative Tattu R-Line 4S XT60 pack](https://business.walmart.com/ip/499188275) via a marketplace seller. Bergen County pickup was not verified.
- No Bergen County pickup listing was verified for the exact flight stack, motors, props, GPS, FlySky receiver, ESP regulator or Remote ID module. Use the model links below when asking for a special order or buying online.

## Aircraft

| Qty | Part | Dimensions and interfaces |
| ---: | --- | --- |
| 1 | One-piece PETG frame (deleted; in git history) | 106 × 106 mm center deck, 6 mm thick. 225 mm motor diagonal, 30.5 × 30.5 mm stack pattern and four 16 × 16 mm motor patterns. Nominal 3.4 mm printed holes. |
| 1 kit | [SpeedyBee F405 V4 BLS 55A stack](https://www.speedybee.com/speedybee-f405-v4-bls-55a-30x30-fc-esc-stack/) | FC 41.6 × 39.4 × 7.8; 4-in-1 ESC 45.6 × 44 × 8; assembled stack 45.6 × 44 × 18.3 before deck clearance and cable space. Both have 30.5 × 30.5 mm mounting centers and 4 mm PCB holes for the stack hardware. ESC rated 3–6S and 55 A per channel. The FC has an ICM42688 gyro and accelerometer and an onboard barometer. [ArduPilot board documentation](https://ardupilot.org/copter/docs/common-speedybeef4-v3.html). |
| 4 + 1 spare | [EMAX ECO II 2207 1900 KV](https://shop.emaxmodel.com/products/emax-eco-ii-series-2207-3-6s-1700kv-1900kv-2400kv-brushless-motor-for-rc-drone-fpv-racing) | Ø27.5 × 33.2 overall, 16 × 16 mm M3 mount, 5 mm prop shaft, about 120 mm motor leads. The 1900 KV winding supports 4S. Get one variant for all positions. |
| 2 packs | [HQProp 5×4.3×3 V1S](https://www.hqprop.com/hq-durable-prop-5x43x3v1s-2cw2ccw-poly-carbonate-p0048.html) | Ø127, 5 mm shaft bore, Ø13.2 × 7 mm hub. Each pack has two clockwise and two counterclockwise props. One pack is the spare. |
| 1 | [Rotor Riot Fuel Cell 4S 1500 mAh 100C](https://rotorriot.com/products/rotor-riot-fuel-cell-4s-1500mah-100c-lipo-battery-1) | 77 × 40 × 35, 189 g, 14.8 V nominal and 16.8 V fully charged, XT60 main connector and five-position JST-XH balance lead. |
| 1 if missing | [FlySky FS-iA6B receiver](https://www.flyskytech.com/parts_detail/42.html) | 47 × 26.2 × 15 plus plug and dual antennas. AFHDS 2A with the FS-i6 transmitter. Use a 3-wire iBUS servo lead and the binder supplied with the receiver. Verify actual channel and switch mapping on the bench. |
| 1 | [Holybro Micro M10 GPS, with case and IST8310 compass](https://holybro.com/products/micro-m10-gps) | 34 × 28 × 11, 16 g, regulated 4.7–5.2 V, UART for GPS and I²C for compass. Includes a 150 mm JST-GH 6-pin lead. Use the pigtail and check the pinout against the FC pads before soldering. |
| 1 owned | ESP32-WROOM-32 accessory | Bare module 25.5 × 18 × 3.1. A DevKitC V4 carrier is roughly 54.4 × 27.9 before pins and the USB plug. Measure your complete board. A bare module needs a carrier with regulated 3.3 V, boot/reset circuitry and a USB-to-3.3 V serial programmer. A development board already provides these functions. The SpeedyBee handles flight control. [Espressif module data](https://documentation.espressif.com/esp32_wroom-32_datasheet_en.pdf) and [DevKitC drawings](https://documentation.espressif.com/api/resource/path/docs/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html). |
| 1, with ESP | [Pololu D24V10F5 regulator](https://www.pololu.com/product/2831) | About 18 × 13 × 3.5, 5 V at up to 1 A subject to cooling. For a verified 5 V development-board input or a carrier with its own 3.3 V regulator. Add an insulated fused branch, a common ground and a three-wire 3.3 V UART lead. |
| 1 where required | [Dronetag Beacon Gen 2](https://www.dronetag.com/products/beacon) | 37 × 26 × 16, about 17 g, independent battery and GPS. Include its mount and charging accessory. [FAA declaration](https://uasdoc.faa.gov/listDocs/RID000001121). |

## Small parts and supplies

| Qty | Item | Size or selection |
| ---: | --- | --- |
| 1 each | ESC-to-FC harness, XT60 aircraft pigtail and low-ESR capacitor | Use the matching SpeedyBee harness. Check kit contents before duplicating parts. If missing, get an XT60 pigtail with 12 AWG silicone leads and a 1000 µF 35 V low-ESR capacitor. Measure the capacitor body and reserve room for its leads and insulation. |
| 16 + spares | Motor screws | M3. Choose length from the actual 6 mm frame, any washers and the motor drawing or measured safe thread depth. Confirm screw tips clear the windings and the motor base sits flat. |
| 4 each | Prop nuts and stack fasteners | Motor-matched M5 prop nuts, plus M3 stack screws, matching rubber grommets, spacers and nuts. Check the supplied parts first. Stack screw length must accommodate the 6 mm deck and the full hardware stack. |
| 2 straps + 1 pad | Battery retention | Start with 20 × 200 mm reusable straps and a cut-to-fit rubber pad about 77 × 40 mm. Provide a rigid saddle and actual strap slots or anchors. |
| 1 set | Mounts and fasteners | GPS mast and tray, receiver and antenna holders, ESP tray, battery saddle and landing feet that protect the battery. Stock M3 screws, washers and locknuts, and M3 standoffs in 10–30 mm lengths. Pick final lengths after mock-up. |
| 1 set | Wire and protection | 20 AWG silicone for any motor extensions, 22–24 AWG for low-current power, 26–28 AWG for signals, assorted 2–8 mm heat shrink, 2.5 mm zip ties, foam tape, and insulating sheet or tape under exposed board pads. Measure routing before cutting. |
| 1 set, with ESP | Branch harness parts | Inline fuse holder and fuse sized for the branch wire and measured load, polarized locking connector pair for regulated 5 V/GND and UART, and a USB data cable for the exact carrier. Keep the branch separate from the flight controller power supply. |
| 1 spool | PETG | 1 kg spool suitable for the printer's filament diameter. Include spare material for fit checks. |

## Ground equipment

- Existing FlySky FS-i6 transmitter, four AA cells, and its binding plug if needed.
- [ISDT 608AC balance charger](https://www.isdt.co/down/pdf/608AC_EN.pdf), 110.5 × 110.5 × 31 mm, AC cord and compatible XT60 output lead or adapter as needed. Supports 4S LiPo. Include a LiPo charging bag or container, a nonflammable work surface, and optionally a separate JST-XH cell checker.
- XT60 smoke stopper rated for 4S bench power, multimeter, digital calipers, gram scale, temperature-controlled soldering iron, electronics solder and flux, flush cutters, strippers, tweezers, heat gun, hex drivers to match the M3 screw heads, and metric nut drivers. Add a 3.4 mm drill or reamer for fit checks.
- Computer with Mission Planner, the ArduCopter target listed for the exact F405 V4 revision, and a USB-C **data** cable for the FC. An 8–32 GB microSD card is useful for flight logs. Add a 3.3 V USB-to-UART adapter if testing accessory links.
- For US recreational flight, obtain TRUST proof and register and mark this aircraft. Use an FAA-listed broadcast module where required or operate within a FRIA. [FAA TRUST and registration](https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates) · [FAA Remote ID](https://www.faa.gov/uas/getting_started/remote_id) · [FAA FRIA rules](https://www.faa.gov/uas/getting_started/remote_id/fria).

## Fit and integration

- The current STL matches the nominal FC and motor hole patterns. Reserve approximately 60 × 60 × 30 mm at the center for the stack, insulation, harness and connector access. Reserve 60 × 35 × 20 mm each for the receiver and an ESP development board as initial targets, then check them against the actual plugs and antenna routing.
- Plan a centered battery saddle with about 90 × 50 mm of footprint, open lead exit and two strap positions. An underside saddle keeps the battery out of the center electronics space. Add feet with ground clearance for the 35 mm battery, pad, straps and fasteners, and keep screw ends away from the pack.
- Adjacent motor centers are about 159.1 mm apart, giving 32.1 mm between nominal 127 mm prop discs. The discs overlap the outer deck corners in plan view. Verify vertical clearance, including arm flex, for the mast, receiver antennas, wires and any new mounts. Check prop clearance on the assembled frame before using powered props.
- Assign one UART each to iBUS, GPS and ESP, plus I²C for the compass. Record the pad assignments and verify connector polarity. The four generic accessory ports from the earlier spec, extra servo modules and camera hardware are expansion items. They have no mounting provisions in this STL and are outside this core parts set.
- The mount patterns establish a dimensional match only. The printed frame still needs a physical dry fit, motor-screw depth check, balance and strength checks, and the project bench and flight gates. No hardware was bought or assembled.
