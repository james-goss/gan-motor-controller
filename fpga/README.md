# FPGA

HDL for the motor control logic, targeting an AMD Spartan-7 XC7S25-1CSGA225I on the round motor board (proposed, see the [plan](../docs/project-plan.md)). Vivado builds it.

## Planned blocks

- **PWM:** centre-aligned three-phase PWM with dead time
- **ADC interface:** ADS7853 dual SAR ADC over SPI, sampled at the PWM centre
- **FOC:** Clarke/Park transforms, PI current loops, inverse Park, SVPWM
- **Encoder:** AS5047P over SPI
- **Protection:** overcurrent trip, fault latch, regen limit
- **Host link:** UART register interface and firmware update over the USB-C bridge

## Layout

- `rtl/` for synthesisable source
- `vivado/` for the Vivado project and constraints (`.xdc`)
- Testbenches live in [`../sim/`](../sim/)

## Notes

Vivado runs on Windows or Linux only. `.gitignore` still lists Quartus outputs; add the Vivado ones (`*.runs/`, `*.cache/`, `*.hw/`, `*.Xil/`) when the project is created. openFPGALoader flashes the board from the Mac.
