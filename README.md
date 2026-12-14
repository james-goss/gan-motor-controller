# GaN Motor Controller

A hobby brushless (BLDC/PMSM) motor controller built around GaN FETs, with field-oriented control (FOC) running on an FPGA.

Rev A is one round 6-layer board, 50 mm across, that sits on the back of the motor: an AMD Spartan-7 FPGA, three TI LMG2100 GaN half-bridges, inline current sensing and an AS5047P encoder at the centre. 24 V (6S LiPo, 28 V max), 10 A continuous, 20 A peak. Built for a quasi-direct-drive actuator around a frameless motor.

Personal learning and portfolio project. Not a commercial product.

## Rev E mechanical proposal

[Explore the two GaN layouts and rear motor housing](hardware/rev-e/) · [Power and PWM study](hardware/rev-e/Power.md) · [Feature gaps](hardware/rev-e/Features.md)

![Rev E exploded rear module](hardware/rev-e/renders/split.png)

The latest study keeps the recessed XT30 inside a 50 mm envelope. The two bridge footprints are separate, unrouted experiments. The schematic in hardware/power-board belongs to the earlier split design.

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
