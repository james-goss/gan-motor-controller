# R026 first article handoff

**Request a DFM and sourcing review now. Hold purchasing until the marked assembly preview and stack are approved.** Quote 5 and 10. Request one inspected first article before committing the remainder if the assembler supports it. No powered test by the assembler. The FPGA and flash ship blank unless a separate programming package is supplied. A populated board will not run a motor by itself.

## Before committing the order

1. Review Supply-review.csv and confirm every quoted code, quantity and package. Resolve the GaN and U5 stock holds first. Confirm the exact GaN and FPGA packages, USON flash, WSON buck, VSSOP amplifiers, shunts and WE-MAPI. Confirm voltage, bias, height and polarity. Do not silently substitute. Review total cost including two-sided assembly, X-ray, tooling and hand insertion.
2. Confirm six layers, 1.6 mm, ENIG, actual copper and plating, controlled 90 Ω USB geometry and continuous L2/L5 ground. Resolve job metadata against quoted stack. Review 0.125 mm BGA clearances and six 0.15 mm package gaps, plated drills, via treatment, mask, stencil and panel rails.
3. Review both faces against KiCad. Confirm connector anchors, accessible holes, J1 polarity, J4 order, U10 A1, U40 pin 1, all three half bridges and D1 cathode. Keep JP1 open. Check J4/C42, shunts and motor lead solder access. Require BGA and exposed-pad X-rays. Stop if any pad or orientation is uncertain.

## Inspection and low-energy bench sequence for the designer

Use an instrumented, fused, current-limited and precharged fixture operated by a qualified engineer. No motor, pack, USB or CAN initially. Keep ARM and RUN low. Disconnect and verify discharge before changing wiring. Use isolated or differential probes rated for the circuit. Stop on unexpected heating, excessive current, unstable rails or asserted ENABLE.

1. Inspect solder and X-rays. Check BUS polarity, resistances to ground, continuity of protective earth where applicable and isolation between adjacent rails. Compare units before treating a low resistance on CORE as a short.
2. With the power stage disabled, use a 30 V current-limited bench source above buck startup. Verify TP1, then TP2 GATE5 near 5 V, TP3 SYS5 near 5 V, TP4 3.3 V, TP5 1.8 V and TP6 1.0 V against actual IC limits. Ground references are TP11–14. Capture startup and shutdown sequencing. Check TP8 stays low during startup, configuration and reset. Verify all six PWM outputs are inactive at the drivers.
3. Verify TP9 near BUS/25 and TP10 near V33/2 at zero current. Confirm the trip state at TP7. Check the three supply LEDs. A heartbeat requires firmware. Verify JTAG IDCODE and flash readback with the correct 16 Mbit device. Use an independently reviewed inactive-output FPGA image before testing USB, CAN with external termination, encoder, ADC offsets or fault injection.
4. Repeat rail and temperature checks at 36 and 42 V with motor outputs disabled. Keep local BUS below 48 V including ringing for this pilot. R10 and R69 use 50 V class resistors. This tighter limit supersedes the earlier 54 V screen. Verify the 300 mA auxiliary allocation in Buck.md. Do not hot-plug a pack or depend on USB for gate power.
5. Before any motor testing, independently validate shutdown, dead time, current scaling, brake energy absorption, BMS opening and cooling. The nominal 44.32 V trip can precede brake clamp activation. Characterize this on a protected fixture before permitting regeneration. The 15 A DC and 42 V targets are unqualified. Start motor tests only with separately validated firmware and hardware current limits.
