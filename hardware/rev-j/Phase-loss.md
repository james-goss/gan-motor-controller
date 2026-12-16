# Phase paths at 15 A RMS

This phase stress case is separate from the [15 A DC input target](Power.md).

[Design review](Review.md) · [Results and mesh convergence](Phase-loss.csv) · [Filled copper plots](Routing.pdf)

Balanced sinusoidal currents, 100 °C copper and 0.025 mm mesh. [Rev I](../rev-i/Phase-loss.csv) dissipated 0.657 and 0.702 W in phase copper. Rev J gives **0.533 and 0.563 W**. Two nominal 1 mΩ shunts add another 0.450 W. V stays direct. The [DC input path](Power.md) is separate and worsens by about 10 mW on each board at 15 A DC.

[Rear copper comparison](renders/shunt-comparison.png). Each output section falls from about 0.328 to 0.078 mΩ. On W the incoming section rises from 0.617 to 0.701 mΩ on R026 and from 0.589 to 0.694 mΩ on R044. The output improvement outweighs this on both boards. The most heavily loaded barrel on R044 W falls from 3.40 to 2.77 A RMS. The first Rev J pass reached 3.77 A RMS. Redistributing three vias and adding one adjacent to U301 reduced current concentration. Confirm locally with the thermal interface installed.

![Current sharing near U301 before and after the second routing pass](renders/w-vias.png)

| Board | Path | mΩ | mV RMS | mW | Highest barrel segment A RMS |
|---|---|---:|---:|---:|---:|
| R026 | U | 0.718 | 10.77 | 161 | 2.66 |
| R026 | V | 0.871 | 13.07 | 196 | 3.15 |
| R026 | W | 0.779 | 11.69 | 175 | 2.39 |
| R044 | U | 0.770 | 11.56 | 173 | 2.67 |
| R044 | V | 0.961 | 14.42 | 216 | 2.79 |
| R044 | W | 0.772 | 11.58 | 174 | 2.77 |

The outer-only case suppresses conduction in both inner films. The 250 mW column is an illustrative per-path budget. Barrel current scales with phase current and is uneven. The most loaded barrel section reaches roughly 4.5 A at the sinusoidal crest on R026 V. No via ampacity is implied.

## Method and limits

1. [Export](export_phase.py) the filled KiCad zones, switch pads, shunt pads, motor lands and same-net through vias. The paths run from bridge pin 5 to the phase land, split at each shunt. U and W each sum two separate solves. The model excludes the narrow amplifier sense branches and the two U and two W crossover vias on R026 from the motor path. The recalculation after routing gives the same tabulated losses. V runs directly to the terminal.
2. [Solve](phase_loss.py) a square resistor mesh on each sheet. Use 35 µm on L1/L6, 17.5 µm on L3/L4, a 1.60 mm board and inner phase layers at 0.55 and 1.05 mm from the front. Use 20 µm barrel plating and nominal 0.30 mm holes for the phase vias. These are modelling assumptions. Replace them with the fabricator's actual stack and plating minima. KiCad's nominal inner thickness remains 35 µm.
3. Use [annealed copper](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e3.pdf#page=55) with resistivity 1.7241 × 10⁻⁸ Ω m at 20 °C and temperature coefficient 0.00393/K. At 100 °C this gives about 0.647 mΩ/square externally, 1.295 mΩ/square internally and 1.92 mΩ per full via using R = ρL/(πdt). The solver connects barrels at each contacted layer and computes current sharing. Loss is I²R and drop is IR.
4. Treat device lands, shunt contacts, via rings and the plated terminal as equipotential contacts. The terminal can accept current from each layer. This optimistic model excludes pad contact resistance, solder, barrel spreading at the lug, etch tolerance, package parasitics and three-dimensional crowding. Halving mesh pitch from 0.05 to 0.025 mm changed the six L4 estimates by less than 2.8%. That checks discretisation only.
5. RMS scaling assumes resistive current sharing. Switching edges, skin and proximity effects, thermal gradients, cooling contact, stall, phase imbalance and the hot stator need separate analysis. Verify drop by four-wire measurement, temperature under load, EMI and switching overshoot on completed hardware. Keep the boards unpowered until the electrical review is complete.

Reproduce after refilling both boards. Use the KiCad 10 Python interpreter for the first command and Python with NumPy, SciPy and Shapely 2 for the second.

```sh
"$KICAD_PYTHON" export_phase.py > phase.json
python3 phase_loss.py < phase.json > Phase-loss.csv
```
