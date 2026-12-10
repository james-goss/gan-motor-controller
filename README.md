# GaN Motor Controller

A hobby brushless (BLDC/PMSM) motor controller built around GaN FETs, with field-oriented control (FOC) running on an FPGA.

Personal learning and portfolio project. Not a commercial product.

## What's here

| Folder | What it holds |
|---|---|
| [`hardware/`](hardware/) | KiCad schematics and PCB layout |
| [`fpga/`](fpga/) | HDL for the control logic (FOC, PWM, ADC interface) |
| [`sim/`](sim/) | Python models and HDL testbenches |
| [`docs/`](docs/) | Project plan, design notes, test results |
| [`datasheets/`](datasheets/) | Datasheets and app notes for parts used |

## Tools

- **KiCad 10** for the board (macOS)
- **Quartus Prime Lite** for the FPGA (Windows/Linux PC)
- **DE10-Lite** (Intel MAX 10) for prototyping
- **Python 3** for control and motor simulations

## Checks

Every push runs KiCad ERC (schematic) and DRC (PCB) checks on GitHub. See [`.github/workflows/kicad-checks.yml`](.github/workflows/kicad-checks.yml). To run the same checks on your Mac:

```bash
./scripts/kicad-checks.sh
```

## Status

Early planning. See [`docs/`](docs/) for the plan and milestones.
