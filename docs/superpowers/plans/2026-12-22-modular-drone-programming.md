# Modular Drone: Programming Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ArduPilot baseline params, a SITL test setup, and a small Python "hub" on the Raspberry Pi that runs plug-in modules (camera recording, ArUco marker follow) and can only command motion while the pilot has selected Guided.

**Architecture:** ArduPilot flies. `mavlink-router` on the Pi fans MAVLink to the hub (UDP 14551) and the laptop ground station (UDP 14550). The hub loads modules from `hub.toml` and ticks them at 20 Hz. At most one module may move the drone. Its velocity is clamped, and it is sent only in GUIDED + armed. ArduPilot's `GUID_TIMEOUT` stops the drone if the hub dies.

**Tech Stack:** ArduCopter (latest stable), ArduPilot SITL (in WSL2 Ubuntu on Windows), Python 3.11, pymavlink, opencv-python ≥4.7, numpy, pytest, mavlink-router, Raspberry Pi OS Lite 64-bit, picamera2.

**Spec:** [../specs/2026-12-22-modular-drone-design.md](../specs/2026-12-22-modular-drone-design.md)

## Global Constraints
- Speed clamps: horizontal 2.0 m/s, vertical 1.0 m/s, yaw rate 1.0 rad/s.
- Hub **never** sets flight mode or arms. It sends velocity only when mode is `GUIDED` and the drone is armed.
- `GUID_TIMEOUT=1` (seconds).
- Geofence: radius 60 m, max altitude 30 m, action RTL.
- Python 3.11 (Pi OS Bookworm default); config uses stdlib `tomllib`, no YAML.
- Run unit tests with `pytest -q` from repo root; SITL tests with `pytest -q -m sitl` (skipped unless `SITL=1`).

## Review Focus
1. **A moving module throws an exception.** Expected: the hub sends zero velocity and keeps running. Test in P4.
2. **Marker lost mid-follow.** Expected: zero velocity on the next tick, not a 1 s coast. Test in P4 (mover returns `None`).
3. **Two moving modules enabled at once.** Expected: hub refuses to start. Test in P4.
4. **No laptop/ground station connected.** Expected: the hub still works. P7 runs with no GCS attached.
5. **Pilot flips out of Guided mid-command.** Expected: the hub stops sending immediately. Test in P4 (mode change between ticks).

---

### Task P1: ArduPilot baseline params

**Files:**
- Create: `firmware/core.param` (board-independent)
- Create: `firmware/board.param` (after electrical E4: serial ports for this board)

- [ ] **Step 1: Write `firmware/core.param`** with exactly these values:

```
FRAME_CLASS 1
FRAME_TYPE 1
MOT_PWM_TYPE 6
BATT_MONITOR 4
BATT_LOW_VOLT 14.0
BATT_CRT_VOLT 13.2
BATT_FS_LOW_ACT 2
BATT_FS_CRT_ACT 1
FS_THR_ENABLE 1
FS_THR_VALUE 1025
FENCE_ENABLE 1
FENCE_TYPE 3
FENCE_RADIUS 60
FENCE_ALT_MAX 30
FENCE_ACTION 1
GUID_TIMEOUT 1
FLTMODE_CH 5
FLTMODE1 0
FLTMODE4 2
FLTMODE6 5
RC6_OPTION 55
RC7_OPTION 31
RC8_OPTION 4
```
(FS-i6 on 10-ch firmware: ch5 SwC 3-pos = Stabilize/AltHold/Loiter; ch6 SwA = Guided (pilot authorizes the controller module); ch7 SwD = motor emergency stop; ch8 SwB = RTL. Battery volts are 4S: 3.5 / 3.3 V per cell. `FS_THR_VALUE 1025` pairs with the receiver failsafe set in electrical E1.)

- [ ] **Step 2: Write `firmware/board.param`** from `docs/wiring-table.md`: receiver (iBUS) UART `SERIALn_PROTOCOL 23`; GPS UART `SERIALn_PROTOCOL 5`; U1 `SERIALn_PROTOCOL 2` + `SERIALn_BAUD 921`; U2 `SERIALn_PROTOCOL 2` + `SERIALn_BAUD 115`.
- [ ] **Step 3: Verify** in P2: SITL boots with `core.param` and `param show GUID_TIMEOUT` prints 1.

### Task P2: SITL setup

**Files:** Create `sim/README.md`, `sim/run_sitl.sh`

- [ ] **Step 1:** In `sim/README.md` document: install WSL2 Ubuntu, clone `ardupilot` (with submodules), run `Tools/environment_install/install-prereqs-ubuntu.sh -y`.
- [ ] **Step 2:** `sim/run_sitl.sh` runs `sim_vehicle.py -v ArduCopter --add-param-file=firmware/core.param --out=udp:127.0.0.1:14551` from the ardupilot checkout (path via `$ARDUPILOT_DIR`).
- [ ] **Step 3: Verify:** in MAVProxy, `mode guided`, `arm throttle`, `takeoff 5`. Expected: altitude reaches ~5 m in the console. Flying out past 60 m triggers fence RTL.
- [ ] **Step 4:** `git init` (if not done), commit `firmware/` and `sim/`.

### Task P3: Velocity type, clamp, MAVLink link

**Files:**
- Create: `hub/__init__.py`, `hub/link.py`, `hub/safety.py`, `requirements.txt` (`pymavlink`, `opencv-python>=4.7`, `numpy`, `pytest`)
- Test: `tests/test_safety.py`

**Interfaces:**
- Produces:
  - `hub.link.Velocity` frozen dataclass `(vx: float, vy: float, vz: float, yaw_rate: float)`, body frame, m/s and rad/s, vz positive = **down** (NED).
  - `hub.link.Link(url: str, component_id: int = 191)`: `.poll() -> None`, `.mode() -> str`, `.armed() -> bool`, `.send_velocity(v: Velocity) -> None`, `.send_heartbeat() -> None`, `.named_values() -> dict[str, float]` (latest `NAMED_VALUE_FLOAT` per name from other modules, protocol rule 5)
  - `hub.safety.clamp(v: Velocity, max_xy=2.0, max_z=1.0, max_yaw=1.0) -> Velocity`

- [ ] **Step 1: Write failing tests** in `tests/test_safety.py`:

```python
from hub.link import Velocity
from hub.safety import clamp

def test_clamp_scales_horizontal_keeping_direction():
    assert clamp(Velocity(3, 4, 0, 0)) == Velocity(1.2, 1.6, 0, 0)

def test_clamp_vertical_both_directions():
    assert clamp(Velocity(0, 0, 2, 0)).vz == 1.0
    assert clamp(Velocity(0, 0, -2, 0)).vz == -1.0

def test_clamp_yaw():
    assert clamp(Velocity(0, 0, 0, -3)).yaw_rate == -1.0

def test_clamp_nan_becomes_stop():
    assert clamp(Velocity(float("nan"), 0, 0, 0)) == Velocity(0, 0, 0, 0)

def test_clamp_passes_small_values():
    assert clamp(Velocity(0.5, -0.5, 0.2, 0.1)) == Velocity(0.5, -0.5, 0.2, 0.1)
```
(Compare floats with `pytest.approx` where needed.)

- [ ] **Step 2:** `pytest tests/test_safety.py -q`. Expected: FAIL (import error).
- [ ] **Step 3: Implement** `clamp` (any NaN/inf in any field → all zeros) and `Link`. `Link` wraps `mavutil.mavlink_connection(url, source_system=1, source_component=component_id)`, `wait_heartbeat()` in `__init__`; `poll` drains `recv_match(blocking=False)` and stores `NAMED_VALUE_FLOAT` values; `send_heartbeat` sends type `MAV_TYPE_ONBOARD_CONTROLLER`, autopilot `MAV_AUTOPILOT_INVALID`; `mode` returns `self.master.flightmode`; `armed` returns `self.master.motors_armed()`; `send_velocity` calls `set_position_target_local_ned_send` with frame `MAV_FRAME_BODY_OFFSET_NED` and `type_mask=0x05C7` (velocity + yaw rate). `Link` is covered by the SITL test in P7, not unit tests.
- [ ] **Step 4:** `pytest tests/test_safety.py -q`. Expected: 5 passed.
- [ ] **Step 5: Commit** `feat(hub): velocity clamp and MAVLink link`.

### Task P4: Module runner + config loading

**Files:**
- Create: `hub/runner.py`, `hub.toml` (example), `tests/fakes.py`
- Test: `tests/test_runner.py`

**Interfaces:**
- Consumes: `Velocity`, `Link` methods, `clamp` (P3).
- Produces:
  - Module protocol (duck-typed): attributes `name: str`, `moves: bool`; method `step(link) -> Velocity | None`. Each module file exposes `create(cfg: dict) -> Module`.
  - `hub.runner.load_modules(path: str) -> list` reads `[[module]]` tables (`name` = file in `modules/`, other keys passed as `cfg`); raises `ValueError` if more than one module has `moves=True`.
  - `hub.runner.tick(link, modules, now: float) -> Velocity | None`: polls link, sends a heartbeat if ≥1 s since the last, steps every module, returns the velocity sent (or `None`).
  - `hub.runner.main()`: CLI `python -m hub.runner --config hub.toml --url udpin:127.0.0.1:14551`, loops `tick` at 20 Hz.
- `tests/fakes.py`: `FakeLink(mode="GUIDED", armed=True)` with `.sent: list[Velocity]`, `.heartbeats: int`, `.named_values()` returning a settable dict, settable `.mode_value`, `.armed_value`; `FakeModule(name, moves, outputs)` returning items from `outputs` in order (an `Exception` instance in `outputs` is raised).

- [ ] **Step 1: Write failing tests** in `tests/test_runner.py`:
  - `test_not_guided_sends_nothing`: `FakeLink(mode="LOITER")` + mover returning `Velocity(1,0,0,0)` → `tick` returns `None`, `link.sent == []`.
  - `test_disarmed_sends_nothing`: `armed=False` → `link.sent == []`.
  - `test_guided_sends_clamped`: mover returns `Velocity(5,0,0,0)` → `link.sent == [Velocity(2.0,0,0,0)]`.
  - `test_mover_none_sends_stop`: mover returns `None` → `link.sent == [Velocity(0,0,0,0)]`.
  - `test_mover_exception_sends_stop_and_continues`: outputs `[RuntimeError(), Velocity(1,0,0,0)]` → two ticks send `[Velocity(0,0,0,0), Velocity(1,0,0,0)]`.
  - `test_mode_change_between_ticks`: tick in GUIDED (1 sent), set `mode_value="LOITER"`, tick → still 1 sent.
  - `test_non_mover_stepped_in_any_mode`: non-mover in LOITER gets `step` called once per tick.
  - `test_heartbeat_once_per_second`: `tick(link, mods, now=t)` for t = 0.0, 0.05, …, 2.0 → `link.heartbeats == 3` (sent at t = 0, 1, 2). (`tick` takes `now: float`; `main` passes `time.monotonic()`.)
  - `test_two_movers_rejected(tmp_path)`: `hub.toml` with two `marker_follow` entries → `load_modules` raises `ValueError`.
- [ ] **Step 2:** `pytest tests/test_runner.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement** `hub/runner.py`. A non-mover's exception is logged and swallowed. Use the `logging` module and log each mode change once.
- [ ] **Step 4:** `pytest -q`. Expected: all passed.
- [ ] **Step 5: Commit** `feat(hub): module runner with guided-only motion`.

### Task P5: camera_record module

**Files:** Create `modules/__init__.py`, `modules/camera_record.py`, `docs/modules/camera.md` (module card). Test: `tests/test_camera_record.py`

**Interfaces:**
- `CameraRecord(recorder)`: `moves=False`; `recorder` has `.start()` / `.stop()`. `create(cfg)` builds a recorder that runs `rpicam-vid -t 0 --codec h264 -o <cfg["dir"]>/<UTC timestamp>.h264` as a subprocess and terminates it on stop.

- [ ] **Step 1: Failing test** `test_records_while_armed`: `FakeLink` armed sequence `False, True, True, False` over 4 `step` calls → fake recorder calls `["start", "stop"]`.
- [ ] **Step 2:** run, expect FAIL. **Step 3:** implement. **Step 4:** run, expect PASS.
- [ ] **Step 5:** module card notes: shares the Pi camera, so it **can't be enabled together with `marker_follow`** in v1. Commit `feat(modules): camera_record`.

### Task P6: marker_follow module

**Files:** Create `modules/marker_follow.py`, `docs/modules/marker-follow.md`. Test: `tests/test_marker_follow.py`

**Interfaces:**
- `detect(frame, marker_id=0, marker_size_m=0.15, hfov_deg=66.0) -> tuple[float, float] | None` returns `(offset_x, dist_m)`. `offset_x` is in −1..1, positive = marker right of center. Uses `cv2.aruco.ArucoDetector` with `DICT_4X4_50`. Distance = `marker_size_m * f / marker_width_px`, `f = (width/2) / tan(hfov/2)`. Add `# shortcut: distance from apparent width, no lens calibration; upgrade to solvePnP + calibration if follow distance is off by >20%`.
- `follow_command(offset_x, dist_m, target_dist_m=3.0, k_dist=0.5, k_yaw=0.8) -> Velocity` = `Velocity(k_dist*(dist_m-target_dist_m), 0, 0, k_yaw*offset_x)`.
- `MarkerFollow(camera, **cfg)`: `moves=True`; `camera()` returns a BGR frame; `step` returns `follow_command(...)` or `None` when no marker is seen. `create(cfg)` uses picamera2 at 640×480 (import inside `create` so tests don't need it).

- [ ] **Step 1: Failing tests.** Helper builds a 640×480 white frame and pastes `cv2.aruco.generateImageMarker(dict, 0, 100)` at a given center:
  - `test_detect_centered`: marker centered → `abs(offset_x) < 0.05`, `dist_m == pytest.approx(0.739, rel=0.05)` (f = 320/tan(33°) ≈ 492.8; 0.15 × 492.8 / 100).
  - `test_detect_right_is_positive`: marker center at x=500 → `offset_x > 0.4`.
  - `test_detect_none_on_blank`: white frame → `None`.
  - `test_follow_at_target_is_still`: `follow_command(0, 3.0) == Velocity(0,0,0,0)`.
  - `test_follow_far_moves_forward`: `follow_command(0, 6.0).vx == 1.5`.
  - `test_follow_right_yaws_right`: `follow_command(0.5, 3.0).yaw_rate == pytest.approx(0.4)`.
- [ ] **Step 2:** run, expect FAIL. **Step 3:** implement. **Step 4:** run, expect PASS.
- [ ] **Step 5:** module card: print marker ID 0 from DICT_4X4_50 at exactly 150 mm wide. Commit `feat(modules): marker_follow`.

### Task P7: Pi deployment + SITL end-to-end test

**Files:** Create `pi/main.conf` (mavlink-router), `pi/dronehub.service`, `pi/SETUP.md`, `tests/sitl/test_guided_sitl.py`

- [ ] **Step 1: `pi/main.conf`**: `[UartEndpoint fc]` Device `/dev/ttyAMA0`, Baud `921600`; `[UdpEndpoint hub]` Mode Normal, Address `127.0.0.1`, Port `14551`; `[UdpEndpoint gcs]` Mode Server, Address `0.0.0.0`, Port `14550`.
- [ ] **Step 2: `pi/dronehub.service`**: systemd unit, `ExecStart=<venv>/bin/python -m hub.runner --config /home/pi/drone/hub.toml --url udpin:127.0.0.1:14551`, `Restart=always`, `RestartSec=2`.
- [ ] **Step 3: `pi/SETUP.md`**: flash Pi OS Lite 64-bit; `raspi-config` → serial: login shell **no**, hardware **yes**; install mavlink-router; copy repo to `/home/pi/drone`, create venv, `pip install -r requirements.txt picamera2`; enable both services.
- [ ] **Step 4: SITL test** (`@pytest.mark.sitl`, skipped unless `SITL=1`). Start SITL with `--no-mavproxy`; the test connects `Link("tcp:127.0.0.1:5760")` with **no ground station attached**. Using raw `link.master` the test plays pilot: set GUIDED, arm, takeoff 5 m. Run `tick` at 20 Hz for 5 s with a `FakeModule` mover outputting `Velocity(1,0,0,0)`.
  - Assert: moved ≥3 m in the vehicle's forward direction (from `LOCAL_POSITION_NED`).
  - Stop ticking; after 3 s assert groundspeed <0.3 m/s (GUID_TIMEOUT stop).
  - Set mode LOITER; one `tick` returns `None`.
- [ ] **Step 5:** `SITL=1 pytest -q -m sitl`. Expected: 1 passed. Commit `feat(pi): deployment and SITL end-to-end test`.
- [ ] **Step 6 (on hardware, props off):** hub on U1; laptop Mission Planner connects via UDP to the Pi on port 14550 while `dronehub` runs; `journalctl -u dronehub` shows mode changes as you flip the ch5/ch6 switches. Mission Planner's MAVLink inspector shows a heartbeat from component 191.
- [ ] **Step 7 (module-to-module, Phase 5):** a USB-serial adapter on U2 running `python -c` with pymavlink (`source_component=192`) sends `NAMED_VALUE_FLOAT` name `test`, value `42`. **Expected:** `link.named_values()["test"] == 42` on the U1 hub (proves the flight controller forwards between ports).
