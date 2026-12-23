# Modular Drone: Programming Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Flight-controller firmware for the home-built ESP32-S3 board (madflight + our safety guard + MAVLink companion link), and a Python hub for compute modules that steers the drone in ASSIST mode.

**Architecture:** madflight does sensor fusion, PID, and motor output. We insert `guard()` between the receiver and the PID setpoint: it decides armed state and whether pilot or controller-module sticks are used. `companion` parses MAVLink on U1/U2, forwards frames between them, accepts `MANUAL_CONTROL` only from component 191 on U1, and sends the FC heartbeat. The hub (Python, on Pi/Jetson) ticks modules at 20 Hz and sends `MANUAL_CONTROL` only while the FC reports armed + ASSIST.

**Tech Stack:** PlatformIO, Arduino-ESP32, madflight, MAVLink C headers (`mavlink/c_library_v2`, common dialect), Unity (PlatformIO `native` env); Python 3.11, pymavlink, opencv-python ≥4.7, numpy, pytest, picamera2.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md) · **Build plan** (phases, E/M/S/T tasks referenced here): [2026-12-22-modular-drone-build.md](2026-12-22-modular-drone-build.md)

## Global Constraints
- Pilot full-stick limits *(call; must match madflight config)*: `MAX_ANGLE_DEG = 35`, `MAX_YAW_DPS = 160`.
- Module limits: `MODULE_MAX_ANGLE_DEG = 15`, `MODULE_MAX_YAW_DPS = 90`, so module scale is roll/pitch 15/35, yaw 90/160.
- Module input timeout: `MODULE_TIMEOUT_MS = 300`. Pilot override threshold: `OVERRIDE = 0.30` on any of roll/pitch/yaw.
- Radio-loss: no PPM frame for `RC_TIMEOUT_MS = 500` → `rc_ok = false` → disarm.
- Arming needs throttle < 0.05 at the moment the ARM switch turns on.
- Stick conventions everywhere: roll/pitch/yaw in −1..1 (positive = right, forward, clockwise); throttle 0..1.
- MAVLink IDs: system 1; FC component 1; U1 = 191; U2 = 192. FC `custom_mode`: 0 = ANGLE, 1 = ASSIST.
- Channels: ch5 ARM (SwA), ch6 ASSIST (SwD); switch "on" = >1700 µs.
- Tests: `pio test -e native` in `fc/`; `pytest -q` at repo root.

## Review Focus
1. **Controller module freezes mid-ASSIST.** Expected: pilot sticks within 300 ms. P2 `test_stale_module_falls_back`.
2. **Garbage from a module (NaN, ±5000).** Expected: clamped or zeroed, never amplified. P2 + P5 tests.
3. **U2 module sends `MANUAL_CONTROL`.** Expected: ignored, but still forwarded to U1. P3 `test_accept_control_only_u1_191`.
4. **Hub mistakes another module's heartbeat for the FC's.** Expected: hub reads armed/mode only from component 1. P7 fake-FC test sends a decoy heartbeat.
5. **ARM switch left on when battery plugged in with throttle up.** Expected: stays disarmed until throttle low + switch cycle. P2 `test_arm_requires_low_throttle`.

---

### Task P1: madflight bring-up on the FC board

**Files:** Create `fc/platformio.ini` (envs `esp32s3` and `native`), `fc/src/main.cpp` (from madflight's quadcopter example), `fc/src/config.h` (our pins/settings).

- [ ] **Step 1:** Start from madflight's quadcopter example for ESP32-S3. Set: IMU type + bus + pins (from `docs/wiring-table.md`), receiver = PPM on the chosen pin, 4 motor outputs, motor PWM 400 Hz (use 50 Hz only if the ESCs don't arm at 400), quad X layout, IMU orientation matching the FC tray arrow, max angle 35°, max yaw rate 160°/s.
- [ ] **Step 2: Verify (props off, USB):** serial console shows attitude ~0/0 at rest; tilting the frame right gives positive roll and nose-down gives positive pitch (forward); RC channels 1–6 read 1000–2000.
- [ ] **Step 3: Verify motors (props off, battery):** madflight's motor test spins M1–M4 in the documented order. Hand over to electrical E4 for direction fixes.
- [ ] **Step 4:** commit `fc/`.

### Task P2: Safety guard (pure logic, test-first)

**Files:** Create `fc/src/guard.h`, `fc/src/guard.cpp`. Test: `fc/test/test_guard/test_main.cpp`.

**Interfaces:**
- Produces:
```cpp
struct Sticks { float roll, pitch, yaw, throttle; };
struct GuardIn {
  Sticks pilot; bool rc_ok; bool arm_sw; bool assist_sw;
  Sticks module; uint32_t module_age_ms; bool prev_armed;
};
struct GuardOut { Sticks sp; bool armed; uint8_t mode; };  // mode 0 ANGLE, 1 ASSIST
GuardOut guard(const GuardIn& in);
```

- [ ] **Step 1: Write failing tests:**
  - `test_rc_lost_disarms`: `rc_ok=false, prev_armed=true, arm_sw=true` → `armed == false`.
  - `test_arm_switch_off_disarms`: `arm_sw=false, prev_armed=true` → `armed == false`.
  - `test_arm_requires_low_throttle`: `prev_armed=false, arm_sw=true`, throttle 0.5 → `false`; throttle 0.02 → `true`.
  - `test_stays_armed_with_throttle_up`: `prev_armed=true, arm_sw=true`, throttle 0.6 → `true`.
  - `test_angle_passes_pilot`: `assist_sw=false` → `sp` equals pilot, `mode == 0`.
  - `test_assist_uses_scaled_module`: armed, `assist_sw=true`, age 100, pilot sticks 0 with throttle 0.4, module `(1, -1, 1)` → `sp.roll ≈ 0.4286`, `sp.pitch ≈ -0.4286`, `sp.yaw ≈ 0.5625`, `sp.throttle == 0.4`, `mode == 1`.
  - `test_stale_module_falls_back`: age 301 → pilot, `mode 0`; age 299 → `mode 1`.
  - `test_pilot_override`: pilot roll 0.31 in ASSIST → `sp` equals pilot, `mode 0`.
  - `test_module_garbage`: module roll NaN → `sp.roll == 0`; module roll 5.0 → `sp.roll ≈ 0.4286`.
  - `test_assist_needs_armed`: disarmed with assist on → `mode 0`.
- [ ] **Step 2:** `pio test -e native -f test_guard`. Expected: FAIL (no `guard`).
- [ ] **Step 3:** Implement `guard` with the Global Constraints values (module axes: NaN → 0, clamp to −1..1, then scale).
- [ ] **Step 4:** run again. Expected: 10 tests pass.
- [ ] **Step 5:** commit `feat(fc): safety guard`.

### Task P3: Companion link (MAVLink on U1/U2)

**Files:** Create `fc/src/companion.h`, `fc/src/companion.cpp`. Test: `fc/test/test_companion/test_main.cpp`. Add `mavlink/c_library_v2` to `lib_deps` (common dialect).

**Interfaces:**
- Consumes: `Sticks` (P2).
- Produces:
  - `bool accept_control(uint8_t port, uint8_t sysid, uint8_t compid);` true only for `port == 1 && sysid == 1 && compid == 191`.
  - `Sticks from_manual_control(int16_t x, int16_t y, int16_t r);` pitch = x/1000, roll = y/1000, yaw = r/1000, throttle 0.
  - `void companion_begin();`, `void companion_poll(uint32_t now_ms);` (parse both UARTs; forward every complete frame to the other port; store accepted `MANUAL_CONTROL`), `Sticks companion_module(); uint32_t companion_module_age_ms(uint32_t now_ms);`, `void companion_heartbeat(bool armed, uint8_t mode);` (sends to both ports).

- [ ] **Step 1: Failing tests:** `test_accept_control_only_u1_191`: `(1,1,191)` true; `(2,1,192)`, `(1,1,192)`, `(1,2,191)`, `(2,1,191)` false. `test_from_manual_control`: `(1000, -500, 250)` → pitch 1.0, roll −0.5, yaw 0.25.
- [ ] **Step 2:** run, expect FAIL. **Step 3:** implement (pure functions in the tested file; UART code in `companion.cpp` using one `mavlink_status_t` per port). **Step 4:** run, expect PASS.
- [ ] **Step 5: Bench verify:** USB-serial adapter on U1 at 921600 with `python -c` + pymavlink prints a `HEARTBEAT` from component 1 every second. A second adapter on U2 (115200) sends `NAMED_VALUE_FLOAT` "test" = 42 from component 192; the U1 script receives it.
- [ ] **Step 6:** commit `feat(fc): companion MAVLink link`.

### Task P4: Wire guard + companion into the flight loop

**Files:** Modify `fc/src/main.cpp`.

- [ ] **Step 1:** Each loop: build `GuardIn` from receiver (`rc_ok` from the PPM timeout), `companion_module()`, `companion_module_age_ms(now)`, last `armed`; call `guard`; feed `sp` to madflight's setpoint; arm/disarm motors from `armed`; call `companion_poll(now)` every loop and `companion_heartbeat(armed, mode)` every 1000 ms.
- [ ] **Step 2: Bench verify (props off):** ARM on with throttle low → armed; ARM off → motors stop instantly; transmitter off → disarmed within 0.5 s. ASSIST on + the U1 script sending `MANUAL_CONTROL x=1000` at 20 Hz → rear motors speed up (nose-down command); stop the script → back to pilot within 0.3 s; move the roll stick past 30% → pilot takes over.
- [ ] **Step 3:** commit `feat(fc): guard in flight loop`.

### Task P5: Hub core (Python)

**Files:** Create `hub/__init__.py`, `hub/link.py`, `hub/safety.py`, `hub/runner.py`, `hub.toml`, `requirements.txt`, `tests/fakes.py`. Tests: `tests/test_safety.py`, `tests/test_runner.py`.

**Interfaces:**
- `hub.link.Sticks` frozen dataclass `(roll: float, pitch: float, yaw: float)`, −1..1.
- `hub.link.Link(device: str, baud: int = 921600, component_id: int = 191)`: `.poll()`, `.armed() -> bool`, `.assist() -> bool` (both from **component 1** heartbeats only), `.send_sticks(s: Sticks)` → `manual_control_send(1, x=round(pitch*1000), y=round(roll*1000), z=0, r=round(yaw*1000), buttons=0)`, `.send_heartbeat()` (`MAV_TYPE_ONBOARD_CONTROLLER`), `.named_values() -> dict[str, float]`.
- `hub.safety.clamp(s: Sticks) -> Sticks`: each axis clipped to −1..1; any NaN/inf → `Sticks(0,0,0)`.
- Module protocol: `name: str`, `moves: bool`, `step(link) -> Sticks | None`; each `modules/<name>.py` has `create(cfg: dict)`.
- `hub.runner.load_modules(path) -> list` (raises `ValueError` if >1 `moves=True`); `hub.runner.tick(link, modules, now: float) -> Sticks | None`; `hub.runner.main()` (`--config`, `--device`, `--baud`), 20 Hz loop.
- `tests/fakes.py`: `FakeLink(armed=True, assist=True)` with `.sent`, `.heartbeats`, settable `.armed_value`, `.assist_value`, `.values`; `FakeModule(name, moves, outputs)` (an `Exception` in `outputs` is raised).

- [ ] **Step 1: Failing tests.** `test_safety.py`: `clamp(Sticks(2,-3,0.5)) == Sticks(1,-1,0.5)`; NaN → `Sticks(0,0,0)`. `test_runner.py`:
  - `test_no_assist_sends_nothing`, `test_disarmed_sends_nothing` → `link.sent == []`.
  - `test_assist_sends_clamped`: mover `Sticks(5,0,0)` → `[Sticks(1,0,0)]`.
  - `test_mover_none_sends_zero`, `test_mover_exception_sends_zero_and_continues` (outputs `[RuntimeError(), Sticks(0.5,0,0)]` → `[Sticks(0,0,0), Sticks(0.5,0,0)]`).
  - `test_assist_off_between_ticks`: 1 sent, set `assist_value=False`, tick → still 1.
  - `test_non_mover_stepped_always`.
  - `test_heartbeat_once_per_second`: ticks at t = 0.0…2.0 step 0.05 → `heartbeats == 3`.
  - `test_two_movers_rejected(tmp_path)`.
- [ ] **Step 2:** `pytest -q` → FAIL. **Step 3:** implement. **Step 4:** `pytest -q` → all pass. **Step 5:** commit `feat(hub): core`.

### Task P6: Modules: camera_record and marker_follow

**Files:** `modules/__init__.py`, `modules/camera_record.py`, `modules/marker_follow.py`, `docs/modules/camera.md`, `docs/modules/marker-follow.md`. Tests: `tests/test_camera_record.py`, `tests/test_marker_follow.py`.

**Interfaces:**
- `CameraRecord(recorder)`: `moves=False`; starts recording when `link.armed()` turns true, stops when false. `create(cfg)` runs `rpicam-vid -t 0 --codec h264 -o <cfg["dir"]>/<UTC timestamp>.h264`.
- `detect(frame, marker_id=0, marker_size_m=0.15, hfov_deg=66.0) -> tuple[float, float] | None` returns `(offset_x −1..1, dist_m)` using `cv2.aruco.ArucoDetector` + `DICT_4X4_50`; `dist = marker_size_m * f / width_px`, `f = (W/2)/tan(hfov/2)`. Comment: `# shortcut: distance from apparent width, no lens calibration; switch to solvePnP + calibration if follow distance is off by >20%`.
- `follow_command(offset_x, dist_m, ddist_dt, target_dist_m=3.0, kp=0.3, kd=0.6, k_yaw=0.8) -> Sticks` = `Sticks(0, kp*(dist_m-target_dist_m) + kd*ddist_dt, k_yaw*offset_x)` (pitch is a tilt command, so `kd` damps the approach).
- `MarkerFollow(camera, **cfg)`: `moves=True`; tracks the previous distance/time for `ddist_dt`; returns `None` when no marker. `create(cfg)` imports picamera2 inside.

- [ ] **Step 1: Failing tests:** `test_records_while_armed` (armed `F,T,T,F` → `["start","stop"]`); synthetic 640×480 frames with `generateImageMarker(dict, 0, 100)`: centered → `|offset| < 0.05`, `dist ≈ 0.739 ± 5%`; center x=500 → `offset > 0.4`; blank → `None`. `follow_command(0,3.0,0) == Sticks(0,0,0)`; `follow_command(0,4.0,0).pitch == approx(0.3)`; `follow_command(0,4.0,-1.0).pitch == approx(-0.3)`; `follow_command(0.5,3.0,0).yaw == approx(0.4)`.
- [ ] **Step 2–4:** fail → implement → pass.
- [ ] **Step 5:** module cards: camera_record and marker_follow share the Pi camera, so only one at a time in v1; marker = ID 0, DICT_4X4_50, printed exactly 150 mm. Commit `feat(modules): camera_record, marker_follow`.

### Task P7: Pi deployment + fake-FC integration test

**Files:** `pi/dronehub.service`, `pi/SETUP.md`, `tests/test_fake_fc.py`.

- [ ] **Step 1: `tests/test_fake_fc.py`** (no hardware): a fake FC with pymavlink (`source_system=1, source_component=1`) on `udpout:127.0.0.1:14560` sends `HEARTBEAT` (armed flag, `custom_mode=1`) at 10 Hz; a **decoy** heartbeat from component 192 says disarmed. The hub `Link("udpin:127.0.0.1:14560")` + `FakeModule` mover `Sticks(0.5,0,0)` ticks 20×. Assert: fake FC received `MANUAL_CONTROL` from component 191 with `y == 500`, `target == 1`. Then fake FC sends `custom_mode=0` → assert no further `MANUAL_CONTROL` within 0.5 s.
- [ ] **Step 2:** run, expect FAIL until `Link` is right; fix; expect PASS.
- [ ] **Step 3: `pi/dronehub.service`**: `ExecStart=<venv>/bin/python -m hub.runner --config /home/pi/drone/hub.toml --device /dev/ttyAMA0 --baud 921600`, `Restart=always`, `RestartSec=2`. **`pi/SETUP.md`**: Pi OS Lite 64-bit, UART enabled (electrical E5), venv + `pip install -r requirements.txt picamera2`, enable service.
- [ ] **Step 4: Bench verify (props off):** Pi on U1, marker held 2 m in front, ARM on, ASSIST on → motor speeds change to pitch forward; marker to the right → yaw response; cover marker → no module input (pilot). `journalctl -u dronehub` shows assist on/off as you flip ch6.
- [ ] **Step 5:** commit `feat(pi): deployment + fake-FC test`.
