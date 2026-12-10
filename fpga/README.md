# FPGA

HDL for the motor control logic, targeting the DE10-Lite (Intel MAX 10, 10M50DAF484C7G).

## Planned blocks

- **PWM:** centre-aligned three-phase PWM with dead time
- **ADC interface:** phase current and bus voltage sampling
- **FOC:** Clarke/Park transforms, PI current loops, inverse Park, SVPWM
- **Encoder / sensor input:** rotor angle
- **Protection:** overcurrent trip, fault latch

## Layout

- `rtl/` for synthesisable source
- `quartus/` for the Quartus project (`.qpf`, `.qsf`, pin assignments)
- Testbenches live in [`../sim/`](../sim/)

## Notes

Quartus runs on Windows or Linux only. Its build outputs (`db/`, `output_files/` etc.) are ignored by git.
