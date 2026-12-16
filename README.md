# GaN Motor Controller

Rev H is a 55 mm six-layer BLDC/PMSM controller for a 60 mm rear motor module. It combines a Spartan-7 FPGA, three integrated GaN half-bridges, U/W current sensing and a magnetic encoder. Field-oriented control is planned.

## Rev H engineering review

[KiCad projects and 3D viewer](hardware/rev-h/) · [Review and limits](hardware/rev-h/Review.md) · [Layer plots](hardware/rev-h/Routing.pdf) · [Previous Rev G](hardware/rev-g/)

![Rev H assembly](hardware/rev-h/renders/split.png)

Both layouts are routed. The [10S design](hardware/rev-h/Power.md) targets 36 V nominal, 42 V full and 15 A continuous DC input. External surge and braking protection and thermal qualification are required. Fabrication is on hold.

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
