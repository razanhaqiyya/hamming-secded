// ============================================================================
// Module      : hamming_core
// Description : Portable Top-Level Core for Hamming SECDED (22,16) Link
//               with Controllable Error Injector and 5-State Enum FSM:
//                 ST_IDLE   -> Receive 16-bit data (2 UART bytes: MSB, LSB)
//                 ST_ENCODE -> Encode 16-bit data into 22-bit SECDED codeword
//                 ST_INJECT -> Inject 0/1/2-bit errors per mode_i
//                 ST_DECODE -> Decode 22-bit codeword, latch status & counters
//                 ST_REPORT -> Transmit 3-byte packet via UART TX:
//                              Byte 0: {status[1:0], 1'b0, syndrome[4:0]}
//                              Byte 1: decoded_data[15:8]
//                              Byte 2: decoded_data[7:0]
// Portability : Identical RTL used for Simulation, FPGA, and LibreLane ASIC.
//               Zero PLLs, pin mappings, or vendor primitives.
// ============================================================================

module hamming_core #(
    parameter int CLKS_PER_BIT = 434 // 50 MHz / 115200 baud
) (
    input  logic        clk_i,
    input  logic        rst_n_i,
    input  logic        rx_i,
    input  logic [1:0]  mode_i,
    output logic        tx_o,
    output logic [1:0]  status_o,
    output logic [15:0] data_o,
    output logic [7:0]  cnt_ok_o,
    output logic [7:0]  cnt_corr_o,
    output logic [7:0]  cnt_uncorr_o
);

    // ------------------------------------------------------------------------
    // 5-State Control FSM (enum-encoded)
    // ------------------------------------------------------------------------
    typedef enum logic [2:0] {
        ST_IDLE   = 3'd0,
        ST_ENCODE = 3'd1,
        ST_INJECT = 3'd2,
        ST_DECODE = 3'd3,
        ST_REPORT = 3'd4
    } core_state_t;

    core_state_t state_r, state_next;

    // UART RX signals
    logic [7:0] rx_byte;
    logic       rx_valid;
    logic       rx_hi_done_r, rx_hi_done_next;

    // UART TX signals
    logic       tx_start;
    logic [7:0] tx_byte;
    logic       tx_busy;
    logic [1:0] tx_step_r, tx_step_next;
    logic       tx_wait_r, tx_wait_next;

    // Datapath pipeline registers
    logic [15:0] data_in_r, data_in_next;
    logic [21:0] cw_enc_w, cw_enc_r, cw_enc_next;
    logic [21:0] cw_inj_w, cw_inj_r, cw_inj_next;
    logic [15:0] data_dec_w, data_dec_r, data_dec_next;
    logic [1:0]  status_w, status_r, status_next;
    logic [4:0]  syndrome_w, syndrome_r, syndrome_next;
    logic        inj_step;

    // Statistics counters
    logic [7:0]  cnt_ok_r, cnt_ok_next;
    logic [7:0]  cnt_corr_r, cnt_corr_next;
    logic [7:0]  cnt_uncorr_r, cnt_uncorr_next;

    // ------------------------------------------------------------------------
    // Datapath Submodule Instantiations
    // ------------------------------------------------------------------------
    uart_rx #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) u_uart_rx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .rx_i    (rx_i),
        .data_o  (rx_byte),
        .valid_o (rx_valid)
    );

    hamming_enc u_hamming_enc (
        .data_i (data_in_r),
        .cw_o   (cw_enc_w)
    );

    error_injector u_error_injector (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .step_i  (inj_step),
        .cw_i    (cw_enc_r),
        .mode_i  (mode_i),
        .cw_o    (cw_inj_w)
    );

    hamming_dec u_hamming_dec (
        .cw_i       (cw_inj_r),
        .data_o     (data_dec_w),
        .status_o   (status_w),
        .syndrome_o (syndrome_w)
    );

    uart_tx #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) u_uart_tx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .start_i (tx_start),
        .data_i  (tx_byte),
        .tx_o    (tx_o),
        .busy_o  (tx_busy)
    );

    // ------------------------------------------------------------------------
    // Sequential State & Datapath Registers
    // ------------------------------------------------------------------------
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            state_r      <= ST_IDLE;
            rx_hi_done_r <= 1'b0;
            tx_step_r    <= 2'd0;
            tx_wait_r    <= 1'b0;
            data_in_r    <= 16'd0;
            cw_enc_r     <= 22'd0;
            cw_inj_r     <= 22'd0;
            data_dec_r   <= 16'd0;
            status_r     <= 2'd0;
            syndrome_r   <= 5'd0;
            cnt_ok_r     <= 8'd0;
            cnt_corr_r   <= 8'd0;
            cnt_uncorr_r <= 8'd0;
        end else begin
            state_r      <= state_next;
            rx_hi_done_r <= rx_hi_done_next;
            tx_step_r    <= tx_step_next;
            tx_wait_r    <= tx_wait_next;
            data_in_r    <= data_in_next;
            cw_enc_r     <= cw_enc_next;
            cw_inj_r     <= cw_inj_next;
            data_dec_r   <= data_dec_next;
            status_r     <= status_next;
            syndrome_r   <= syndrome_next;
            cnt_ok_r     <= cnt_ok_next;
            cnt_corr_r   <= cnt_corr_next;
            cnt_uncorr_r <= cnt_uncorr_next;
        end
    end

    // ------------------------------------------------------------------------
    // Combinational FSM & Control Logic
    // ------------------------------------------------------------------------
    always_comb begin
        // Default hold values (strictly latch-free)
        state_next      = state_r;
        rx_hi_done_next = rx_hi_done_r;
        tx_step_next    = tx_step_r;
        tx_wait_next    = tx_wait_r;
        data_in_next    = data_in_r;
        cw_enc_next     = cw_enc_r;
        cw_inj_next     = cw_inj_r;
        data_dec_next   = data_dec_r;
        status_next     = status_r;
        syndrome_next   = syndrome_r;
        cnt_ok_next     = cnt_ok_r;
        cnt_corr_next   = cnt_corr_r;
        cnt_uncorr_next = cnt_uncorr_r;

        inj_step = 1'b0;
        tx_start = 1'b0;
        tx_byte  = 8'd0;

        unique case (state_r)
            ST_IDLE: begin
                tx_step_next = 2'd0;
                tx_wait_next = 1'b0;
                if (rx_valid) begin
                    if (!rx_hi_done_r) begin
                        data_in_next[15:8] = rx_byte;
                        rx_hi_done_next    = 1'b1;
                    end else begin
                        data_in_next[7:0]  = rx_byte;
                        rx_hi_done_next    = 1'b0;
                        state_next         = ST_ENCODE;
                    end
                end
            end

            ST_ENCODE: begin
                cw_enc_next = cw_enc_w;
                state_next  = ST_INJECT;
            end

            ST_INJECT: begin
                cw_inj_next = cw_inj_w;
                inj_step    = 1'b1;
                state_next  = ST_DECODE;
            end

            ST_DECODE: begin
                data_dec_next = data_dec_w;
                status_next   = status_w;
                syndrome_next = syndrome_w;

                unique case (status_w)
                    2'b00:   cnt_ok_next     = cnt_ok_r + 8'd1;
                    2'b01:   cnt_corr_next   = cnt_corr_r + 8'd1;
                    2'b10:   cnt_uncorr_next = cnt_uncorr_r + 8'd1;
                    default: cnt_uncorr_next = cnt_uncorr_r + 8'd1;
                endcase

                tx_step_next = 2'd0;
                tx_wait_next = 1'b0;
                state_next   = ST_REPORT;
            end

            ST_REPORT: begin
                // Select byte to transmit
                unique case (tx_step_r)
                    2'd0:    tx_byte = {status_r, 1'b0, syndrome_r};
                    2'd1:    tx_byte = data_dec_r[15:8];
                    2'd2:    tx_byte = data_dec_r[7:0];
                    default: tx_byte = 8'd0;
                endcase

                if (!tx_wait_r) begin
                    if (!tx_busy) begin
                        tx_start     = 1'b1;
                        tx_wait_next = 1'b1;
                    end
                end else begin
                    if (!tx_busy) begin
                        tx_wait_next = 1'b0;
                        if (tx_step_r == 2'd2) begin
                            tx_step_next = 2'd0;
                            state_next   = ST_IDLE;
                        end else begin
                            tx_step_next = tx_step_r + 2'd1;
                        end
                    end
                end
            end

            default: begin
                state_next = ST_IDLE;
            end
        endcase
    end

    // ------------------------------------------------------------------------
    // Output Assignments
    // ------------------------------------------------------------------------
    assign status_o     = status_r;
    assign data_o       = data_dec_r;
    assign cnt_ok_o     = cnt_ok_r;
    assign cnt_corr_o   = cnt_corr_r;
    assign cnt_uncorr_o = cnt_uncorr_r;

endmodule
