## ============================================================================
## Xilinx Vivado XDC Constraints — Digilent Basys 3 (Artix-7 xc7a35tcpg236-1)
## Note: If using the 100 MHz onboard oscillator directly, set CLKS_PER_BIT=868
##       or insert an MMCM/PLL dividing 100 MHz -> 50 MHz in top_wrapper.
## ============================================================================

## Clock signal (100 MHz W5; target constraint 20 ns = 50 MHz core clock)
set_property -dict { PACKAGE_PIN W5   IOSTANDARD LVCMOS33 } [get_ports clk_50m_i]
create_clock -add -name sys_clk_pin -period 20.00 -waveform {0 10} [get_ports clk_50m_i]

## Reset button (BTNC, active-low with external/wrapper inversion if needed)
set_property -dict { PACKAGE_PIN U18  IOSTANDARD LVCMOS33 } [get_ports btn_rst_n]

## Mode Switches (SW0, SW1)
set_property -dict { PACKAGE_PIN V17  IOSTANDARD LVCMOS33 } [get_ports {sw_mode_i[0]}]
set_property -dict { PACKAGE_PIN V16  IOSTANDARD LVCMOS33 } [get_ports {sw_mode_i[1]}]

## USB-RS232 Interface (FTDI FT2232HQ)
set_property -dict { PACKAGE_PIN B18  IOSTANDARD LVCMOS33 } [get_ports uart_rx_i]
set_property -dict { PACKAGE_PIN A18  IOSTANDARD LVCMOS33 } [get_ports uart_tx_o]

## LEDs (LD0..LD9)
set_property -dict { PACKAGE_PIN U16  IOSTANDARD LVCMOS33 } [get_ports {led_o[0]}]
set_property -dict { PACKAGE_PIN E19  IOSTANDARD LVCMOS33 } [get_ports {led_o[1]}]
set_property -dict { PACKAGE_PIN U19  IOSTANDARD LVCMOS33 } [get_ports {led_o[2]}]
set_property -dict { PACKAGE_PIN V19  IOSTANDARD LVCMOS33 } [get_ports {led_o[3]}]
set_property -dict { PACKAGE_PIN W18  IOSTANDARD LVCMOS33 } [get_ports {led_o[4]}]
set_property -dict { PACKAGE_PIN U15  IOSTANDARD LVCMOS33 } [get_ports {led_o[5]}]
set_property -dict { PACKAGE_PIN U14  IOSTANDARD LVCMOS33 } [get_ports {led_o[6]}]
set_property -dict { PACKAGE_PIN V14  IOSTANDARD LVCMOS33 } [get_ports {led_o[7]}]
set_property -dict { PACKAGE_PIN V13  IOSTANDARD LVCMOS33 } [get_ports {led_o[8]}]
set_property -dict { PACKAGE_PIN V3   IOSTANDARD LVCMOS33 } [get_ports {led_o[9]}]

## False paths for asynchronous I/O
set_false_path -from [get_ports {btn_rst_n sw_mode_i[*] uart_rx_i}]
set_false_path -to   [get_ports {uart_tx_o led_o[*]}]
