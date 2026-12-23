# Modular Drone: Electrical Plan

**Goal:** A wired core (4S power, F405/H743 flight controller + 4-in-1 ESC stack, FlySky FS-iA6B on iBUS, GPS) with four standard accessory ports, plus the Pi hub's power board.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md). Port pinout and limits are defined there.

## Global Constraints
- **No battery connects to anything new without a smoke stopper** (or inline 5 A fuse) the first time.
- Battery leads: 12 AWG. Port VBAT: 22 AWG through a 3 A fuse. Signals: 26–28 AWG.
- Signal pins are 3.3 V logic only.
- **Props stay off** for every task in this plan.
- Record every UART/servo pad you use in `docs/wiring-table.md`.

## Review Focus
- Short between VBAT and GND on first power-up → multimeter check before every first connection (E2, E3).
- Wrong motor order/direction → caught by Motor Test in E5 before props ever go on.
- 5 V signal module frying a flight controller pin → module SIG check in E4.

---

### Task E1: Bench-test brains over USB (no battery)
- [ ] Flash latest stable ArduCopter for your exact board with Mission Planner (*Install Firmware*).
- [ ] **FS-i6 to 10 channels:** flash the community 10-channel firmware (qba667 FlySkyI6, see its Install wiki) so you get switches on ch5–8. Then in *Aux channels*: ch5 = SwC (3-pos), ch6 = SwA, ch7 = SwD, ch8 = SwB. (If you'd rather not flash: put Guided on SwC's third position instead of Loiter and skip the RTL switch. That's weaker; the flashed setup is preferred.)
- [ ] Wire the **FS-iA6B's iBUS servo port** (not PPM, not the sensor port) to a flight controller UART RX. Bind it to the FS-i6.
- [ ] **Radio failsafe (FlySky needs this):** on the FS-i6 set the ch3 (throttle) **low end point** so normal minimum is ~1050 µs, then set the receiver failsafe for ch3 to −100% (~1000 µs). In ArduPilot `FS_THR_VALUE` sits between them (1025, in `core.param`). Run *Radio Calibration* after this.
- [ ] Wire GPS (UART + I²C for compass) to the flight controller.
- [ ] **Check:** Mission Planner connects over USB; *Radio Calibration* bars move for ch1–8; turning the FS-i6 **off** shows a radio failsafe message within 2 s (if not, the receiver is holding last values: update its firmware or re-do the failsafe step); GPS gets a 3D fix outdoors within 2 minutes; HUD heading matches a phone compass ±10°.

### Task E2: Power and motors
- [ ] Solder XT60 pigtail to the ESC battery pads with the 470–1000 µF ≥25 V capacitor across them (stripe = negative).
- [ ] Solder the 4 motor leads to the ESC pads (any order; direction is fixed in E5).
- [ ] Connect the ESC → flight controller harness that came with the stack.
- [ ] **Check:** multimeter between XT60 + and − reads no short (not beeping, >1 kΩ).
- [ ] First power through a smoke stopper. **Pass:** no smoke, no hot parts after 60 s; Mission Planner shows battery voltage within 0.2 V of the multimeter reading. Set `BATT_VOLT_MULT` if it's off.

### Task E3: Accessory power rail
- [ ] Wire the 5 V 3 A buck regulator's input to the ESC battery pads.
- [ ] Build the port VBAT feed: battery pad → 3 A fuse → one per port (4 fuses).
- [ ] **Check (before connecting ports):** buck output 4.9–5.2 V; no short on either rail.

### Task E4: The four ports
- [ ] Make 4 harnesses ending in 6-pin JST-XH housings, pinout per spec: 1 VBAT, 2 GND, 3 +5 V, 4 GND, 5 SIG_A, 6 SIG_B.
- [ ] U1, U2 → two free flight controller UARTs (SIG_A = FC TX, SIG_B = FC RX). S1 → servo pads 9/10, S2 → 11/12.
- [ ] Label each housing (U1/U2/S1/S2) with tape or a printed tag; write `docs/wiring-table.md` (port → flight controller pad → ArduPilot `SERIALn` or `SERVOn`).
- [ ] **Check, pins:** with battery on, each port reads VBAT on pin 1 and 5 V on pin 3.
- [ ] **Check, UART:** set that UART's `SERIALn_PROTOCOL=2`, `SERIALn_BAUD=57`; plug a 3.3 V USB-serial adapter into U1; Mission Planner connects through it at 57600. Repeat for U2.
- [ ] **Check, servo:** set `SERVO9_FUNCTION=59` (RC channel 9 passthrough); a servo on S1 follows a transmitter knob mapped to channel 9. Repeat for S2 with `SERVO11_FUNCTION=59`. Set both back to 0 after.
- [ ] **Rule for every new module:** measure its SIG pins with a multimeter before plugging in. More than 3.4 V = don't plug it in.

### Task E5: ESC and motor setup (props off)
- [ ] Set `MOT_PWM_TYPE=6` (DShot600), `FRAME_CLASS=1`, `FRAME_TYPE=1` (or load `firmware/core.param` from programming P1).
- [ ] Mission Planner *Motor Test*: run A, B, C, D. **Pass:** spinning motors go in ArduPilot's quad-X order (A = front-right, then clockwise) and in the directions on ArduPilot's quad-X diagram. Fix direction with `SERVO_BLH_RVMASK` or the ESC configurator.
- [ ] Tidy and zip-tie all wires clear of props; route battery wires away from the GPS mast.

### Task E6: Compute module power and data (Pi hub in Phase 4; same pattern for a Jetson in Phase 5)
Jetson: power it from VBAT through a regulator that matches its board's input spec, and use its 40-pin header UART (3.3 V) for SIG_A/SIG_B. The steps below are for the Pi.
- [ ] On a small perfboard: JST-XH header → pin 1 VBAT → 5 V 5 A buck → Pi 5 V/GND GPIO pins (pins 2, 6); SIG_A → Pi GPIO15 (RX), SIG_B → Pi GPIO14 (TX); pin 2/4 to Pi GND.
- [ ] Pi 5 config: add `usb_max_current_enable=1` to `/boot/firmware/config.txt` (GPIO power otherwise limits USB current).
- [ ] **Check:** with hub on U1 and a camera running for 5 min, `vcgencmd get_throttled` prints `throttled=0x0`.
- [ ] Write the hub's module card (mass, port U1, VBAT draw).
