set project_name [lindex $argv 0]
set project_dir [lindex $argv 1]

if {$project_name == ""} { set project_name "mriscv_uart" }
if {$project_dir == ""} { set project_dir "./vivado_project" }

set fpga_part "xc7a35tcpg236-1"
set board_part "digilentinc.com:basys3:part0:1.2"

create_project $project_name $project_dir -part $fpga_part -force
set_property board_part $board_part [current_project]

create_bd_design "design_1"

create_bd_cell -type ip -vlnv xilinx.com:ip:microblaze_riscv:1.0 microblaze_riscv_0

create_bd_cell -type ip -vlnv xilinx.com:ip:axi_uartlite:2.0 axi_uartlite_0

apply_bd_automation -rule xilinx.com:bd_rule:microblaze_riscv -config {axi_intc {0} axi_periph {Enabled} cache {None} clk {New Clocking Wizard} debug_module {Debug Enabled} ecc {None} local_mem {16KB} preset {None}} [get_bd_cells microblaze_riscv_0]

set_property -dict [list CONFIG.CLK_IN1_BOARD_INTERFACE {sys_clock} CONFIG.PRIM_SOURCE {Single_ended_clock_capable_pin}] [get_bd_cells clk_wiz_1]

apply_bd_automation -rule xilinx.com:bd_rule:axi4 -config {Clk_master {/clk_wiz_1/clk_out1 (100 MHz)} Clk_slave {Auto} Clk_xbar {Auto} Master {/microblaze_riscv_0 (Periph)} Slave {/axi_uartlite_0/S_AXI} ddr_seg {Auto} intc_ip {New AXI SmartConnect} master_apm {0}} [get_bd_intf_pins axi_uartlite_0/S_AXI]

apply_bd_automation -rule xilinx.com:bd_rule:board -config {Board_Interface {usb_uart (USB UART)} Manual_Source {Auto}} [get_bd_intf_pins axi_uartlite_0/UART]

apply_bd_automation -rule xilinx.com:bd_rule:board -config {Board_Interface {sys_clock (System Clock)} Manual_Source {Auto}} [get_bd_pins clk_wiz_1/clk_in1]

apply_bd_automation -rule xilinx.com:bd_rule:board -config {Board_Interface {reset (Reset Signal (BTNC))} Manual_Source {Auto}} [get_bd_pins clk_wiz_1/reset]

apply_bd_automation -rule xilinx.com:bd_rule:board -config {Board_Interface {reset (Reset Signal (BTNC))} Manual_Source {Auto}} [get_bd_pins rst_clk_wiz_1_100M/ext_reset_in]

regenerate_bd_layout
validate_bd_design
save_bd_design

make_wrapper -files [get_files design_1.bd] -top -force
add_files -norecurse ./$project_dir/$project_name.srcs/sources_1/bd/design_1/hdl/design_1_wrapper.v
set_property top design_1_wrapper [current_fileset]

if {[file exists "constraints.xdc"]} {
    add_files -fileset constrs_1 -norecurse constraints.xdc
}

close_project
puts "Project created successfully!"
