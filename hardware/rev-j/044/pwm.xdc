# Rev J 044 only. Proposed RTL port names. Validate package and boot behaviour in Vivado.
set_property -dict { PACKAGE_PIN M1 IOSTANDARD LVCMOS33 } [get_ports pwm_u_h]
set_property -dict { PACKAGE_PIN L1 IOSTANDARD LVCMOS33 } [get_ports pwm_u_l]
set_property -dict { PACKAGE_PIN M4 IOSTANDARD LVCMOS33 } [get_ports pwm_v_h]
set_property -dict { PACKAGE_PIN R11 IOSTANDARD LVCMOS33 } [get_ports pwm_v_l]
set_property -dict { PACKAGE_PIN N2 IOSTANDARD LVCMOS33 } [get_ports pwm_w_h]
set_property -dict { PACKAGE_PIN R13 IOSTANDARD LVCMOS33 } [get_ports pwm_w_l]
