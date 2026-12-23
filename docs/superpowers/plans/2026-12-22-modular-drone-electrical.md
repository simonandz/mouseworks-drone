# Modular Drone: Electrical Plan

**Goal:** A home-built flight controller board (ESP32-S3 + IMU), a 3S power system with 4 separate ESCs, and four standard accessory ports, plus compute-module power.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md). Port pinout, limits, and switch map are defined there.

## Global Constraints
- **Props stay off** for every task in this plan.
- First power-up of anything new goes through a smoke stopper or an inline 5 A fuse.
- Battery/ESC power wiring 14 AWG; port VBAT 22 AWG through a 3 A fuse; signals 26–28 AWG.
- Signal pins are 3.3 V logic only (the ESP32-S3 is 3.3 V; never feed it 5 V signals).
- Record every ESP32 pin used in `docs/wiring-table.md`.

## Review Focus
- ESC BEC red wires fighting the 5 V regulator → remove them (E2).
- Short on first battery connection → multimeter check (E2).
- IMU wired but mounted rotated → orientation set in firmware P1, verified in safety T1.

---

### Task E1: Flight controller board (USB power only)
- [ ] On perfboard: ESP32-S3 dev board in headers (so it can be swapped), IMU breakout next to it (SPI if the IMU supports it, else I²C), and labeled headers for: PPM in, 4 motor outputs (M1–M4), U1 (UART1), U2 (UART2), S1/S2 (2 PWM each), 5 V in.
- [ ] Choose pins from madflight's default pin map for ESP32-S3 where possible (fewer config changes); write the final map in `docs/wiring-table.md`.
- [ ] FS-iA6B: set it to **PPM output** (bind with the FS-i6, then in the transmitter's *RX setup → Output mode*: PPM). Wire PPM signal + 5 V + GND to the board.
- [ ] Transmitter failsafe (*System → RX setup → Failsafe*): set ch5 (ARM, SwA) to the **off** position and ch3 (throttle) to minimum, so signal loss disarms even if the receiver keeps sending frames.
- [ ] **Check** (with programming P1 firmware): IMU data on the USB serial console is steady at rest; tilting the board changes the right axis with the right sign; all 6 channels read ~1000–2000 µs; turning the transmitter off shows ch5 at "off" or no frames.

### Task E2: Power system
- [ ] Build the power distribution: XT60 (or the battery's plug) → 14 AWG pigtail → a soldered distribution point (printed holder + copper bus or a hobby-shop PDB if they have one) → 4 ESC power leads + 5 V buck input + port fuses.
- [ ] Solder ESC bullet connectors to the motors (or solder directly).
- [ ] **Pull the red (+5 V BEC) wire out of all four ESC signal plugs** and insulate it; the FC is powered from the buck regulator.
- [ ] ESC signal wires → FC board M1–M4 (motor order: see programming P1 / madflight quad X layout).
- [ ] **Check:** multimeter shows no short between battery + and − (no beep, >1 kΩ). First power through a smoke stopper. **Pass:** no smoke, nothing hot after 60 s, buck output 4.9–5.2 V.

### Task E3: The four ports
- [ ] 4 harnesses ending in 6-pin JST-XH housings: 1 VBAT (via 3 A fuse), 2 GND, 3 +5 V, 4 GND, 5 SIG_A, 6 SIG_B.
- [ ] U1 → UART1, U2 → UART2 (SIG_A = ESP32 TX, SIG_B = ESP32 RX). S1 → two PWM pins, S2 → two PWM pins. Label each housing.
- [ ] **Check, pins:** battery on: pin 1 = battery voltage, pin 3 = 5 V on every port.
- [ ] **Check, UART:** with programming P3 firmware, a 3.3 V USB-serial adapter on U1 receives the FC's heartbeat (P3 step 5). Repeat for U2.
- [ ] **Rule for every new module:** multimeter its SIG pins first. More than 3.4 V = don't plug it in.

### Task E4: ESC calibration and motor direction (props off)
- [ ] Calibrate all 4 ESCs to the same throttle range: use the firmware's ESC-calibration mode (programming P1) or, per ESC, the classic "throttle high → plug battery → beeps → throttle low" through the receiver. **Check:** at the same low throttle, all four motors start together.
- [ ] Spin each motor (programming P1 motor test). **Pass:** order and direction match madflight's quad X diagram. Reverse a motor by swapping any two of its three wires.
- [ ] Zip-tie all wires clear of the prop discs.

### Task E5: Compute module power and data (Pi hub in Phase 4; Jetson in Phase 5)
- [ ] Perfboard: JST-XH header → pin 1 VBAT → 5 V 5 A buck → Pi GPIO 5 V/GND (pins 2, 6). SIG_A → Pi GPIO15 (RX), SIG_B → Pi GPIO14 (TX), pins 2/4 → Pi GND.
- [ ] Pi 5: add `usb_max_current_enable=1` to `/boot/firmware/config.txt`; enable the hardware UART (raspi-config: serial login **no**, hardware **yes**).
- [ ] **Check:** camera running 5 min with the hub on U1 → `vcgencmd get_throttled` prints `throttled=0x0`.
- [ ] Jetson: VBAT through a regulator matching its board's input spec; 40-pin header UART (3.3 V) to SIG_A/SIG_B; plug into **U2** unless it's the controller.
