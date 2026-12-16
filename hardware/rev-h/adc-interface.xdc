# Rev G only. Proposed RTL port names. Target XC7S25-1CSGA225I.
# User mode after single-bit Master SPI boot. Confirm multifunction pin
# availability, bank voltage, boot behavior and timing in Vivado before use.
# No input or output delay values can be assumed without the RTL clocks.
set_property -dict { PACKAGE_PIN R6  IOSTANDARD LVCMOS33 } [get_ports adc_sdo_b]
set_property -dict { PACKAGE_PIN R7  IOSTANDARD LVCMOS33 } [get_ports adc_sdo_a]
set_property -dict { PACKAGE_PIN R8  IOSTANDARD LVCMOS33 } [get_ports adc_sclk]
set_property -dict { PACKAGE_PIN R9  IOSTANDARD LVCMOS33 } [get_ports adc_cs_n]
set_property -dict { PACKAGE_PIN R10 IOSTANDARD LVCMOS33 } [get_ports adc_sdi]
