# Archived: Rev B (225 mm, 5", SpeedyBee F405, 4S)

> **Not the current design.** The project builds the 450 mm DIY ESP32-S3 quad in `docs/`. Rev B and its parts list ([bom.md](bom.md)) are kept for reference and CAD reuse only. Regenerate with `python archive/rev-b/rev_b.py` (needs `.cadlib/` at the repo root).

## Rev B • first article

[Print layout](Mouseworks-B-print.stl) · [Interactive assembly](Mouseworks-B.html) · [Replacement GPS tray](Mouseworks-B-tray.stl)

Print the combined layout once at 100% in mm on a usable 220 × 220 bed. The two flat faces belong on the bed. The feet point up and the tray sits separately. Keep slicer auto-arrange off. Start with PETG, 0.2 mm layers, 6 walls, 6 top and bottom layers and 40% gyroid. Check the sliced toolpaths and material estimate before running a batch. The separate tray file is for replacements.

1. **Inspect.** Check for lifting, cracks, blocked holes and rocking feet. Check the 225 mm diagonal, 16 mm motor patterns and 30.5 mm stack pattern with actual hardware. The motor and stack bores are Ø3.5 mm. Verify the frame and tray mass against the 200 g frame target.
2. **Orient.** Turn feet down with the triangular arrow forward. Feed two 16 mm battery straps through the long slots, one pair at each end. Keep their buckles below. Feed two 2.5 mm ties per side through the smaller paired slots.
3. **Underside.** With left and right defined from above, put the ESP carrier on the left and receiver on the right on 2 mm insulating pads. Support the boards without loading pins. Check the actual plug exits and antenna routing. The model assumes a 54.4 × 27.9 mm ESP carrier and 47 × 26.2 mm receiver.
4. **Top.** Fit four motors with 16 M3 screws after checking winding clearance. Mount ESC below FC with the stack kit, allowing about 5 mm under the ESC. Keep the straps free. Secure the capacitor on the left and regulator on the right using insulated mounts. Route and restrain leads clear of motor bells and props.
5. **GPS.** Add two 80 mm M3 female threaded posts, outside diameter 6 mm, on the 18 mm rear pattern. Start with two M3 × 12 screws through the deck and two low-profile M3 × 8 screws through the tray counterbores. Verify thread depth and head clearance. Secure the cased GPS facing forward on a 1 mm adhesive pad. Check the harness reaches with strain relief.
6. **Pack.** Center the pack over a 5 mm insulating pad relieved for screw heads. The model assumes a 90 × 42 × 40 mm envelope and 1 mm straps. Check that both straps bear fully on the pack, the pack resists sliding, and the lowest point clears the ground. Measure the actual pack before committing to a run.
7. **Release gate.** Record print settings, part revisions, actual masses, fastener lengths, clearances, balance and inspection results on the first build. Validate arm loads, landing durability and vibration before batch release. Confirm the 3S pack rating, connector, chemistry, thrust margin and 3S failsafe settings before flight. Keep props off for powered bench checks. The original project plan uses 4S thresholds.

The viewer models placement envelopes. Wiring, fasteners, connector access, real blade profiles and compression of pads and straps require a physical fit check.
