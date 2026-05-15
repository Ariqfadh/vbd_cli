# ============================================
# Basys3 Board Constraints
# ============================================

# 100MHz Clock
set_property PACKAGE_PIN W5 IOSTANDARD LVCMOS33 [get_ports sys_clock]
create_clock -period 10.000 -name sys_clock -waveform {0 5} [get_ports sys_clock]

# Reset Button (BTNC)
set_property PACKAGE_PIN U18 IOSTANDARD LVCMOS33 [get_ports reset]

# UART (USB-UART Bridge)
set_property PACKAGE_PIN B18 IOSTANDARD LVCMOS33 [get_ports usb_uart_rxd]
set_property PACKAGE_PIN A18 IOSTANDARD LVCMOS33 [get_ports usb_uart_txd]

# ============================================
# LEDs (optional)
# ============================================
# set_property PACKAGE_PIN U16 IOSTANDARD LVCMOS33 [get_ports {led[0]}]
# set_property PACKAGE_PIN E19 IOSTANDARD LVCMOS33 [get_ports {led[1]}]
# set_property PACKAGE_PIN U19 IOSTANDARD LVCMOS33 [get_ports {led[2]}]
# set_property PACKAGE_PIN V19 IOSTANDARD LVCMOS33 [get_ports {led[3]}]
# set_property PACKAGE_PIN W18 IOSTANDARD LVCMOS33 [get_ports {led[4]}]
# set_property PACKAGE_PIN U15 IOSTANDARD LVCMOS33 [get_ports {led[5]}]
# set_property PACKAGE_PIN U14 IOSTANDARD LVCMOS33 [get_ports {led[6]}]
# set_property PACKAGE_PIN V14 IOSTANDARD LVCMOS33 [get_ports {led[7]}]
# set_property PACKAGE_PIN V13 IOSTANDARD LVCMOS33 [get_ports {led[8]}]
# set_property PACKAGE_PIN V3 IOSTANDARD LVCMOS33 [get_ports {led[9]}]
# set_property PACKAGE_PIN W3 IOSTANDARD LVCMOS33 [get_ports {led[10]}]
# set_property PACKAGE_PIN U3 IOSTANDARD LVCMOS33 [get_ports {led[11]}]
# set_property PACKAGE_PIN P3 IOSTANDARD LVCMOS33 [get_ports {led[12]}]
# set_property PACKAGE_PIN N3 IOSTANDARD LVCMOS33 [get_ports {led[13]}]
# set_property PACKAGE_PIN P1 IOSTANDARD LVCMOS33 [get_ports {led[14]}]
# set_property PACKAGE_PIN L1 IOSTANDARD LVCMOS33 [get_ports {led[15]}]

# ============================================
# Buttons (optional)
# ============================================
# set_property PACKAGE_PIN U18 IOSTANDARD LVCMOS33 [get_ports btnC]
# set_property PACKAGE_PIN T18 IOSTANDARD LVCMOS33 [get_ports btnU]
# set_property PACKAGE_PIN W19 IOSTANDARD LVCMOS33 [get_ports btnL]
# set_property PACKAGE_PIN T17 IOSTANDARD LVCMOS33 [get_ports btnR]
# set_property PACKAGE_PIN U17 IOSTANDARD LVCMOS33 [get_ports btnD]

# ============================================
# Switches (optional)
# ============================================
# set_property PACKAGE_PIN V17 IOSTANDARD LVCMOS33 [get_ports {sw[0]}]
# set_property PACKAGE_PIN V16 IOSTANDARD LVCMOS33 [get_ports {sw[1]}]
# set_property PACKAGE_PIN W16 IOSTANDARD LVCMOS33 [get_ports {sw[2]}]
# set_property PACKAGE_PIN W17 IOSTANDARD LVCMOS33 [get_ports {sw[3]}]
# set_property PACKAGE_PIN W15 IOSTANDARD LVCMOS33 [get_ports {sw[4]}]
# set_property PACKAGE_PIN V15 IOSTANDARD LVCMOS33 [get_ports {sw[5]}]
# set_property PACKAGE_PIN W14 IOSTANDARD LVCMOS33 [get_ports {sw[6]}]
# set_property PACKAGE_PIN W13 IOSTANDARD LVCMOS33 [get_ports {sw[7]}]
# set_property PACKAGE_PIN V2 IOSTANDARD LVCMOS33 [get_ports {sw[8]}]
# set_property PACKAGE_PIN T3 IOSTANDARD LVCMOS33 [get_ports {sw[9]}]
# set_property PACKAGE_PIN T2 IOSTANDARD LVCMOS33 [get_ports {sw[10]}]
# set_property PACKAGE_PIN R3 IOSTANDARD LVCMOS33 [get_ports {sw[11]}]
# set_property PACKAGE_PIN W2 IOSTANDARD LVCMOS33 [get_ports {sw[12]}]
# set_property PACKAGE_PIN U1 IOSTANDARD LVCMOS33 [get_ports {sw[13]}]
# set_property PACKAGE_PIN T1 IOSTANDARD LVCMOS33 [get_ports {sw[14]}]
# set_property PACKAGE_PIN R2 IOSTANDARD LVCMOS33 [get_ports {sw[15]}]

# ============================================
# Configuration Options
# ============================================
set_property CONFIG_VOLTAGE 3.3 [current_design]
set_property CFGBVS VCCO [current_design]
set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]
set_property BITSTREAM.CONFIG.CONFIGRATE 33 [current_design]
set_property CONFIG_MODE SPIx4 [current_design]
