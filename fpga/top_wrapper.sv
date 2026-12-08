// ============================================================================
// Module      : top_wrapper
// Description : Board-Specific FPGA Wrapper for hamming_core.sv
//               Holds all board I/O conditioning (debouncers, LEDs, 7-segment
//               displays, reset synchronizer, and optional clock divider/PLL).
//               The portable core (../src/hamming_core.sv) is instantiated
//               completely UNCHANGED from simulation and LibreLane ASIC flow.
//
// Board I/O Mapping (DE10-Lite / Basys 3 compatible):
//   clk_50m_i  : 50 MHz board oscillator (or PLL 50 MHz output on Basys 3)
//   btn_rst_n  : Active-low reset push-button
//   sw_mode_i  : 2-bit slide switch (00=No Err, 01=1-bit Err, 10=2-bit Err)
//   uart_rx_i  : UART RX pin from USB-UART / PC
//   uart_tx_o  : UART TX pin to USB-UART / PC
//   led_o[9:0] : [1:0]=status, [2]=OK, [3]=CORRECTED, [4]=UNCORRECTABLE,
//                [6:5]=mode_clean, [9:7]=cnt_corr[2:0]
//   hex0..hex3 : 4-digit 7-segment display showing last decoded 16-bit data
// ============================================================================

module top_wrapper #(
    parameter int CLKS_PER_BIT    = 434,     // 50 MHz / 115200 baud
    parameter int DEBOUNCE_CYCLES = 500_000  // 10 ms at 50 MHz
) (
    input  logic       clk_50m_i,
    input  logic       btn_rst_n,
    input  logic [1:0] sw_mode_i,
    input  logic       uart_rx_i,
    output logic       uart_tx_o,
    output logic [9:0] led_o,
    output logic [6:0] hex0_n_o,
    output logic [6:0] hex1_n_o,
    output logic [6:0] hex2_n_o,
    output logic [6:0] hex3_n_o
);

    // Synchronized active-low reset
    logic rst_sync1_r, rst_sync2_r;
    always_ff @(posedge clk_50m_i or negedge btn_rst_n) begin
        if (!btn_rst_n) begin
            rst_sync1_r <= 1'b0;
            rst_sync2_r <= 1'b0;
        end else begin
            rst_sync1_r <= 1'b1;
            rst_sync2_r <= rst_sync1_r;
        end
    end

    // Debounced mode switches
    logic [1:0] mode_clean;
    debounce #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) u_deb_sw0 (
        .clk_i   (clk_50m_i),
        .rst_n_i (rst_sync2_r),
        .raw_i   (sw_mode_i[0]),
        .clean_o (mode_clean[0])
    );

    debounce #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) u_deb_sw1 (
        .clk_i   (clk_50m_i),
        .rst_n_i (rst_sync2_r),
        .raw_i   (sw_mode_i[1]),
        .clean_o (mode_clean[1])
    );

    // Core outputs
    logic [1:0]  core_status;
    logic [15:0] core_data;
    logic [7:0]  cnt_ok, cnt_corr, cnt_uncorr;

    // Portable Hamming SECDED (22,16) Core (UNCHANGED between FPGA & ASIC)
    hamming_core #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) u_core (
        .clk_i        (clk_50m_i),
        .rst_n_i      (rst_sync2_r),
        .rx_i         (uart_rx_i),
        .mode_i       (mode_clean),
        .tx_o         (uart_tx_o),
        .status_o     (core_status),
        .data_o       (core_data),
        .cnt_ok_o     (cnt_ok),
        .cnt_corr_o   (cnt_corr),
        .cnt_uncorr_o (cnt_uncorr)
    );

    // LED status indicators
    assign led_o[1:0] = core_status;
    assign led_o[2]   = (core_status == 2'b00); // OK
    assign led_o[3]   = (core_status == 2'b01); // CORRECTED
    assign led_o[4]   = (core_status == 2'b10); // UNCORRECTABLE
    assign led_o[6:5] = mode_clean;
    assign led_o[7]   = |cnt_ok;                // Non-zero OK counter indicator
    assign led_o[8]   = |cnt_corr;              // Non-zero CORRECTED counter indicator
    assign led_o[9]   = |cnt_uncorr;            // Non-zero UNCORRECTABLE counter indicator

    // 7-Segment hex displays for 16-bit decoded data
    seven_seg_dec u_hex0 (.hex_i(core_data[3:0]),   .seg_n_o(hex0_n_o));
    seven_seg_dec u_hex1 (.hex_i(core_data[7:4]),   .seg_n_o(hex1_n_o));
    seven_seg_dec u_hex2 (.hex_i(core_data[11:8]),  .seg_n_o(hex2_n_o));
    seven_seg_dec u_hex3 (.hex_i(core_data[15:12]), .seg_n_o(hex3_n_o));

endmodule
