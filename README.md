# GaN Motor Controller

A hobby brushless (BLDC/PMSM) motor controller built around GaN FETs, with field-oriented control (FOC) running on an FPGA.

Rev A is one round 6-layer board, 50 mm across, that sits on the back of the motor: an AMD Spartan-7 FPGA, three TI LMG2100 GaN half-bridges, inline current sensing and an AS5047P encoder at the centre. 24 V (6S LiPo, 28 V max), 10 A continuous, 20 A peak. Built for a quasi-direct-drive actuator around a frameless motor.

Personal learning and portfolio project. Not a commercial product.

## Rev F integrated design

[KiCad projects, schematic PDFs and interactive viewer](hardware/rev-f/) · [Connector views and enclosure](hardware/rev-f/Mechanics.md) · [Electrical review](hardware/rev-f/Features.md) · [Loss study](hardware/rev-f/Power.md)

![Rev F rear module](hardware/rev-f/renders/split.png)

Rev F links 197 schematic references to a 55 mm PCB inside a 60 mm rear module for each bridge option. See the [phase copper study](hardware/rev-f/Phase-loss.md). Both have [six-layer routing](hardware/rev-f/Routing.md) with zero open connections after refill. Signal integrity, supply margins and physical fit still need review. Use these for design review only. [Rev E](hardware/rev-e/) preserves the earlier placement study.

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
