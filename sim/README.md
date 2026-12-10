# Simulation

Models and testbenches, so control ideas are proven before hardware exists.

## Layout

- `python/` for motor and control models (FOC loop, PI tuning, fixed-point checks)
- `hdl/` for HDL testbenches of the blocks in [`../fpga/`](../fpga/)

## Approach

1. Model the motor and FOC loop in floating point (Python).
2. Repeat in fixed point, matching the FPGA word widths.
3. Use the Python model as the golden reference for the HDL testbenches.
