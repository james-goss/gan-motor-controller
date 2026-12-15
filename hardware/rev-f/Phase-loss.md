# Phase current and copper loss

[Layer plots, before and after renders, and comparison chart](Routing.pdf) · [Full results](Phase-loss.csv) · [Bridge and PWM study](Power.md)

The additional layer is worth keeping for review. For 12 A RMS in each phase, the three paths together dissipate an estimated **0.511 W on R026** or **0.543 W on R044** at an assumed 100 °C copper temperature. Disabling only the L4 phase polygons raises these estimates to 0.652 W and 0.695 W. This is a matched comparison on the new 55 mm geometry. The old 50 mm layout had different routes and via positions.

## Results from the filled copper

| Variant | Phase | Outer only mΩ | With L4 mΩ | Drop at 12 A mV | Loss at 10 A W | 12 A W | 15 A W | 20 A W | Highest via A at 12 A |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R026 | U | 1.834 | 1.417 | 17.0 | 0.142 | 0.204 | 0.319 | 0.567 | 3.29 |
| R026 | V | 1.721 | 1.299 | 15.6 | 0.130 | 0.187 | 0.292 | 0.520 | 1.92 |
| R026 | W | 0.970 | 0.831 | 10.0 | 0.083 | 0.120 | 0.187 | 0.332 | 1.64 |
| R044 | U | 1.898 | 1.466 | 17.6 | 0.147 | 0.211 | 0.330 | 0.587 | 3.24 |
| R044 | V | 1.944 | 1.473 | 17.7 | 0.147 | 0.212 | 0.331 | 0.589 | 2.49 |
| R044 | W | 0.984 | 0.829 | 9.9 | 0.083 | 0.119 | 0.187 | 0.332 | 2.09 |

All currents are RMS. The 20 A column is a sensitivity case. A 20 A peak sinusoid has about 14.14 A RMS before ripple. The table excludes the two nominal 1 mΩ shunt elements. Add 12 mV and 144 mW per sensed phase at 12 A or **288 mW combined**. Also budget bridge, bus, connector, winding and other board losses separately.

**Current for a given heat budget.** With an illustrative 250 mW per phase of PCB copper alone, I = sqrt(0.25/R) gives 13.3, 13.9 and 17.3 A for R026 U/V/W and 13.1, 13.0 and 17.4 A for R044. The budget is arbitrary. No allowable temperature rise or continuous current rating has been established. Four vias still transfer U off the front bridge. The hottest modelled barrel by current carries about 3.29 A at 12 A RMS and 5.48 A at 20 A RMS. Extra parallel copper farther downstream barely changes this bottleneck. Review additional U transfer vias before increasing current.

## Method and limits

1. [Export](export_phase.py) the filled KiCad zones, switch pads, shunt pads, motor lands and same-net through vias. The paths run from bridge pin 5 to the phase land, split at each shunt. U and V are the sums of two separate solves. W runs directly to the terminal.
2. [Solve](phase_loss.py) a square resistor mesh on each sheet. Use 35 µm on L1/L6, 17.5 µm on L4, a 1.60 mm board and L4 at 1.05 mm from the front. Use 20 µm barrel plating and nominal 0.30 mm holes for the phase vias. These are modelling assumptions. Replace them with the fabricator's actual stack and plating minima. KiCad's nominal inner thickness remains 35 µm.
3. Use [annealed copper](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e3.pdf#page=55) with resistivity 1.7241 × 10⁻⁸ Ω m at 20 °C and temperature coefficient 0.00393/K. At 100 °C this gives about 0.647 mΩ/square externally, 1.295 mΩ/square internally and 1.92 mΩ per full via using R = ρL/(πdt). The solver connects barrels at each contacted layer and computes current sharing. Loss is I²R and drop is IR.
4. Treat device lands, shunt contacts, via rings and the plated terminal as equipotential contacts. The terminal can accept current from each layer. This optimistic model excludes pad contact resistance, solder, barrel spreading at the lug, etch tolerance, package parasitics and three-dimensional crowding. Halving mesh pitch from 0.05 to 0.025 mm changed the six L4 estimates by less than 2.3%. That checks discretisation only.
5. RMS scaling assumes resistive current sharing. Switching edges, skin and proximity effects, thermal gradients, cooling contact, stall, phase imbalance and the hot stator need separate analysis. Verify drop by four-wire measurement, temperature under load, EMI and switching overshoot on completed hardware. The present boards are incomplete and must remain unpowered.

Reproduce after refilling both boards. Use the KiCad 10 Python interpreter for the first command and Python with NumPy, SciPy and Shapely 2 for the second.

```sh
"$KICAD_PYTHON" export_phase.py > phase.json
python3 phase_loss.py < phase.json > Phase-loss.csv
```
