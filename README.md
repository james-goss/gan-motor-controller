# GaN Motor Controller

Rev G is a 55 mm six-layer BLDC/PMSM controller for a 60 mm rear motor module. It combines a Spartan-7 FPGA, three integrated GaN half-bridges, U/W current sensing and a magnetic encoder. Field-oriented control is planned.

## Rev G engineering review

[KiCad projects and 3D viewer](hardware/rev-g/) · [Review and limits](hardware/rev-g/Review.md) · [Layer plots](hardware/rev-g/Routing.pdf) · [Previous Rev F](hardware/rev-f/)

![Rev G assembly](hardware/rev-g/renders/split.png)

Both layouts are routed. The ADC pin map changed. The 15 A RMS phase target requires prototype testing and input-current derating. Fabrication is on hold.

## What's here

| Folder | What it holds |
|---|---|
| [`hardware/`](hardware/) | KiCad schematic and PCB layout |
| [`fpga/`](fpga/) | HDL for the control logic (FOC, PWM, ADC interface) |
| [`sim/`](sim/) | Python models and HDL testbenches |
| [`docs/`](docs/) | Project plan, design notes, test results |
| [`datasheets/`](datasheets/) | Datasheets and app notes for parts used |

## Tools

- **KiCad 10** for the board (macOS)
- **Vivado** for the FPGA (x86 Windows/Linux PC)
- **openFPGALoader** for flashing over USB-C (macOS)
- **Python 3** for control and motor simulations
- **JLCPCB** for PCB fab and assembly, parts from LCSC

## Checks

KiCad ERC (schematic) and DRC (PCB) checks run from a script. To run them on your Mac:

```bash
./scripts/kicad-checks.sh
```

## Status

Planning. The design moved to a single round board on 14 Dec 2026. See the [project plan](docs/project-plan.md) (v0.5) for targets, part choices and open questions.
