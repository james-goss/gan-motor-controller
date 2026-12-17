# R044 only. Confirm port name and clock resources during Vivado implementation.
set_property -dict { PACKAGE_PIN H1 IOSTANDARD LVCMOS33 } [get_ports clk100]
create_clock -name clk100 -period 10.000 [get_ports clk100]
