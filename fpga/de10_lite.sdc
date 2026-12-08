# ============================================================================
# Synopsys Design Constraints (SDC) for Intel Quartus Prime (DE10-Lite 50 MHz)
# ============================================================================

create_clock -name clk_50m -period 20.000 [get_ports {clk_50m_i}]
derive_clock_uncertainty

# Asynchronous external inputs & human-speed outputs
set_false_path -from [get_ports {btn_rst_n sw_mode_i[*] uart_rx_i}]
set_false_path -to   [get_ports {uart_tx_o led_o[*] hex*_n_o[*]}]
