# Preliminary four-arm frame

## Rev B • first article

[Print layout](Mouseworks-B-print.stl) · [Interactive assembly](../../Mouseworks-B.html) · [Replacement GPS tray](Mouseworks-B-tray.stl)

Print the combined layout once at 100% in mm on a usable 220 × 220 bed. The two flat faces belong on the bed. The feet point up and the tray sits separately. Keep slicer auto-arrange off. Start with PETG, 0.2 mm layers, 6 walls, 6 top and bottom layers and 40% gyroid. Check the sliced toolpaths and material estimate before running a batch. The separate tray file is for replacements. The earlier frame files below belong to previous revisions.

1. **Inspect.** Check for lifting, cracks, blocked holes and rocking feet. Check the 225 mm diagonal, 16 mm motor patterns and 30.5 mm stack pattern with actual hardware. The motor and stack bores are Ø3.5 mm. Verify the frame and tray mass against the 200 g frame target.
2. **Orient.** Turn feet down with the triangular arrow forward. Feed two 16 mm battery straps through the long slots, one pair at each end. Keep their buckles below. Feed two 2.5 mm ties per side through the smaller paired slots.
3. **Underside.** With left and right defined from above, put the ESP carrier on the left and receiver on the right on 2 mm insulating pads. Support the boards without loading pins. Check the actual plug exits and antenna routing. The model assumes a 54.4 × 27.9 mm ESP carrier and 47 × 26.2 mm receiver.
4. **Top.** Fit four motors with 16 M3 screws after checking winding clearance. Mount ESC below FC with the stack kit, allowing about 5 mm under the ESC. Keep the straps free. Secure the capacitor on the left and regulator on the right using insulated mounts. Route and restrain leads clear of motor bells and props.
5. **GPS.** Add two 80 mm M3 female threaded posts, outside diameter 6 mm, on the 18 mm rear pattern. Start with two M3 × 12 screws through the deck and two low-profile M3 × 8 screws through the tray counterbores. Verify thread depth and head clearance. Secure the cased GPS facing forward on a 1 mm adhesive pad. Check the harness reaches with strain relief.
6. **Pack.** Center the pack over a 5 mm insulating pad relieved for screw heads. The model assumes a 90 × 42 × 40 mm envelope and 1 mm straps. Check that both straps bear fully on the pack, the pack resists sliding, and the lowest point clears the ground. Measure the actual pack before committing to a run.
7. **Release gate.** Record print settings, part revisions, actual masses, fastener lengths, clearances, balance and inspection results on the first build. Validate arm loads, landing durability and vibration before batch release. Confirm the 3S pack rating, connector, chemistry, thrust margin and 3S failsafe settings before flight. Keep props off for powered bench checks. The original project plan uses 4S thresholds.

The viewer models placement envelopes. Wiring, fasteners, connector access, real blade profiles and compression of pads and straps require a physical fit check.

## Single print for the 3S pack

Import `3s-strap-frame.stl` in millimeters at 100%. The part is 193 × 193 × 58 mm in its print orientation. Leave the large deck face on the bed with the four feet pointing up. Flip it feet-down after printing. It is one solid with integrated feet and is designed to print without support. Check that your slicer's usable bed also has space for any brim.

- Strap the battery lengthwise under the center deck through the four slots. They accept two straps up to 20 mm wide. Use a rigid, insulated pad or spacer with relief for the screw heads so the fasteners cannot press into the battery. The intended pack envelope is up to 90 × 45 × 45 mm before terminals and leads, with a combined 52 mm limit for the pack, padding and ground clearance. If the pack is short, check that both straps cross its body and prevent it from sliding.
- Put the flight stack on the four center holes at 30.5 mm square spacing, using the stack's grommets and appropriate fasteners. Tie a development board and the receiver to the open side areas using the small tie holes and an insulating pad. A bare ESP-WROOM-32 needs a carrier. Mock up the GPS bracket and keep it clear of the propeller sweep.
- Each arm tip has a 16 mm square motor pattern around a center relief. Check motor fit, screw depth, wiring, and clearance through a full manual prop rotation before powered testing. The mesh passed the STL edge check. Hardware fit and printed strength still need verification.

## Separate frame parts

Print one `bottom-plate.stl`, one `top-ring.stl`, and four `arm-print-four.stl`. Units are millimeters. Print flat as oriented. These are preliminary prototypes, not flight-qualified parts. The 0.5 mm modeling grid makes holes approximate; drill or ream to fit after printing.

The motor centers are 225 mm apart diagonally. The bottom plate is 106 mm square, with a 30.5 mm square flight-controller mounting pattern. Four arms bolt below it using two M3 screws each; align each arm along a diagonal with its motor end outward. The arm motor holes are on a 16 mm square pattern. Verify motor screw length does not touch the windings. The top ring uses four corner M3 standoffs; choose their length to clear your actual boards, wiring, and connectors. The center opening is approximately 76 mm square. Keep electronics protected and away from the propeller discs. Fit-check 5-inch props, battery, and all hardware before assembly.

Suggested core parts: an ArduPilot-supported flight controller with built-in IMU and a compatible 4-in-1 ESC stack; four 2207 4S motors with 16 mm mounting patterns; two clockwise and two counterclockwise 5-inch props; a 4S battery and compatible charger; receiver compatible with the existing FlySky transmitter; M3 hardware, standoffs, battery strap, and an appropriately rated power distribution setup. The existing ESP-WROOM-32 can be an accessory or companion controller; it does not replace the flight controller and its sensors in this design. Choose the exact stack and motors before drilling or ordering hardware. No parts have been purchased or selected from verified listings.

Regenerate the meshes with `python cad/generate_frame.py` (requires NumPy). The separate top ring and arms allow replacement and sizing the electronics bay with standoffs.
