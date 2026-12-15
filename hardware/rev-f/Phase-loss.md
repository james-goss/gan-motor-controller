# Phase current and copper loss

[Layer plots, before and after renders, and comparison chart](Routing.pdf) · [Full results](Phase-loss.csv) · [Bridge and PWM study](Power.md)

At 12 A RMS per phase and an assumed 100 °C copper temperature, the three phase paths together dissipate **0.574 W on R026** or **0.594 W on R044**. The previous 55 mm U/V layout at 2a0e99f used 0.511 W and 0.543 W respectively. Mirroring the shunts and rerouting increases total copper loss by about 63 and 51 mW, but reduces the spread between phases. The highest modelled via current across both boards falls from 3.29 A to 2.70 A.

Disabling the L4 phase pours on the new geometry raises estimated losses to 0.726 W and 0.752 W respectively. Keep L4 for review and verify switching behaviour. With both nominal shunt elements included, the new three-layer paths dissipate about 0.862 W and 0.882 W respectively.

## Results from the filled copper

| Variant | Phase | Outer only mΩ | With L4 mΩ | Drop at 12 A mV | Loss at 10 A W | 12 A W | 15 A W | 20 A W | Highest via A at 12 A |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R026 | U | 1.565 | 1.339 | 16.1 | 0.134 | 0.193 | 0.301 | 0.536 | 2.14 |
| R026 | V | 1.833 | 1.286 | 15.4 | 0.129 | 0.185 | 0.289 | 0.514 | 2.24 |
| R026 | W | 1.643 | 1.361 | 16.3 | 0.136 | 0.196 | 0.306 | 0.545 | 2.42 |
| R044 | U | 1.659 | 1.430 | 17.2 | 0.143 | 0.206 | 0.322 | 0.572 | 2.21 |
| R044 | V | 1.964 | 1.397 | 16.8 | 0.140 | 0.201 | 0.314 | 0.559 | 2.47 |
| R044 | W | 1.599 | 1.299 | 15.6 | 0.130 | 0.187 | 0.292 | 0.519 | 2.70 |

All currents are RMS. The 20 A column is a sensitivity case. A 20 A peak sinusoid has about 14.14 A RMS before ripple. The table excludes the two nominal 1 mΩ shunt elements. Add 12 mV and 144 mW per sensed phase at 12 A or **288 mW combined**. Also budget bridge, bus, connector, winding and other board losses separately.

**Current for a given heat budget.** With an illustrative 250 mW per phase of PCB copper alone, I = sqrt(0.25/R) gives 13.7, 13.9 and 13.6 A for R026 U/V/W and 13.2, 13.4 and 13.9 A for R044. This illustrative budget establishes no continuous current rating. The most heavily loaded modelled via is on R044 W at 2.70 A for 12 A RMS or 4.50 A for 20 A RMS. Check local temperature and current sharing at the transition.

## Method and limits

1. [Export](export_phase.py) the filled KiCad zones, switch pads, shunt pads, motor lands and same-net through vias. The paths run from bridge pin 5 to the phase land, split at each shunt. U and W each sum two separate solves. The model excludes the narrow amplifier sense branches and their two U crossover vias from the motor path. The recalculation after routing gives the same tabulated losses. V runs directly to the terminal.
2. [Solve](phase_loss.py) a square resistor mesh on each sheet. Use 35 µm on L1/L6, 17.5 µm on L4, a 1.60 mm board and L4 at 1.05 mm from the front. Use 20 µm barrel plating and nominal 0.30 mm holes for the phase vias. These are modelling assumptions. Replace them with the fabricator's actual stack and plating minima. KiCad's nominal inner thickness remains 35 µm.
3. Use [annealed copper](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e3.pdf#page=55) with resistivity 1.7241 × 10⁻⁸ Ω m at 20 °C and temperature coefficient 0.00393/K. At 100 °C this gives about 0.647 mΩ/square externally, 1.295 mΩ/square internally and 1.92 mΩ per full via using R = ρL/(πdt). The solver connects barrels at each contacted layer and computes current sharing. Loss is I²R and drop is IR.
4. Treat device lands, shunt contacts, via rings and the plated terminal as equipotential contacts. The terminal can accept current from each layer. This optimistic model excludes pad contact resistance, solder, barrel spreading at the lug, etch tolerance, package parasitics and three-dimensional crowding. Halving mesh pitch from 0.05 to 0.025 mm changed the six L4 estimates by less than 1.8%. That checks discretisation only.
5. RMS scaling assumes resistive current sharing. Switching edges, skin and proximity effects, thermal gradients, cooling contact, stall, phase imbalance and the hot stator need separate analysis. Verify drop by four-wire measurement, temperature under load, EMI and switching overshoot on completed hardware. Keep the boards unpowered until the electrical review is complete.

Reproduce after refilling both boards. Use the KiCad 10 Python interpreter for the first command and Python with NumPy, SciPy and Shapely 2 for the second.

```sh
"$KICAD_PYTHON" export_phase.py > phase.json
python3 phase_loss.py < phase.json > Phase-loss.csv
```
