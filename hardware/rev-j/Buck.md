# LM5017 auxiliary rail for R026 and R044

The allocation below is for R026. Recheck the R044 gate load at the selected switching frequency and the FPGA load with the implemented design. R044 uses 1% UVLO resistors. At fixed 1.225 V the resistor-only rising range is 22.84–23.72 V before bias, reference and temperature effects.

U40 is the [TI LM5017SD/NOPB](https://www.ti.com/lit/ds/symlink/lm5017.pdf) synchronous 100 V converter. C42 bypasses VIN on top, C40 supplies local bulk on the reverse, C43 bypasses VCC and C50 bootstraps the high side. R53/R54 set an approximate 23.28 V rising threshold before bias effects. The board still requires external energy management and battery protection.

## L40 and timing

Use [Würth 74438356220](https://www.we-online.com/en/components/products/datasheet/74438356220.pdf), 22 µH ±20%, 80 V, 280 mΩ maximum at 20 °C, WE-MAPI 4020. Height 2.1 mm leaves about 0.85 mm to the nominal rear floor. The [distributor](https://www.digikey.com/en/products/detail/w%C3%BCrth-elektronik/74438356220/8134238) lists 1.85 A saturation. The current manufacturer sheet gives 1.85 A at 40 K rise under its test conditions and typical 1.1 A / 2.45 A at 10% / 30% inductance loss. Use the manufacturer's actual revision and hot curves. This part can lose more than 10% inductance in current limit. With a 1.3 A upper trip and 150 ns typical response, 42 V into 15.84 µH adds about 0.40 A into a short. Delay, hot bias and fault energy require measurement.

[Timing calculations](Buck-screen.csv) use TI equation 3 with R52 = 75 kΩ. At 42 V the nominal pulse is 179 ns and the ideal CCM period gives about 667 kHz. Type III injection (VIN − 5) × on-time / (43 kΩ × 3.3 nF) is about 47 mV p-p before loading. With 30.1 kΩ / 10 kΩ feedback this estimates 5.006 V average. Verify FB ripple above 25 mV and above capacitive output ripple with C44 bias, tolerance, C41 derating and actual layout. Check both frequency and the 100 ns minimum pulse. At 69.4 V the short-pulse model falls below 100 ns. This design cannot rely on a TVS to maintain regulation.

Ripple is (VIN − 5) × on-time / L. At 42 V this is 0.300 A p-p nominally. Scaling TI's 48 V / 100 kΩ timing test to the long pulse, −20% tolerance and another 10% inductance loss gives 0.673 A p-p. TI's 0.7 A minimum peak limit then corresponds to 364 mA average. This extrapolation is a sensitivity case, not a guaranteed limit.

## First article budget

[Rail allocations](Rail-budget.csv) assume 80% downstream conversion efficiency and 4.8 V input to U42/U43. Regenerate both tables with buck_screen.py. Use 300 mA GATE5 average as an initial test stop, pending waveform measurements. The pilot allocation is 295 mA. A heavier 458 mA example fails this screen.

- Allow 45 mA total for three [LMG2100R026](https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf) devices using the 15 mA each figure at 500 kHz, 48 V, 50% duty. Allocate 55 mA for CAN, ADC, reference, indicators and other direct 5 V loads. Measure dominant-bus demand.
- Allocate 160 mA at V33 including the AUX18 LDO input, USB bridge, encoder, FPGA I/O and peripherals. Allocate 220 mA for FPGA CORE. These are targets. A real FPGA implementation and startup inrush could exceed them.
- Test without USB assistance. Measure L40 average and peak current on an instrumented sample, allowing for the intrusive fixture. Scope U40 input and driver supplies, UVLO and GATE5 droop. At 300 mA average the long-pulse case predicts about 636 mA peak at 42 V. Stop on current limiting, unstable ripple, thermal drift or rail excursions. Revisit U40 capacity if the application exceeds the budget.
