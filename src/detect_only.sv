// ============================================================================
// Module      : detect_only
// Description : Detect-Only Baseline Core (17,16 Even Parity Link)
//               Built with the exact same UART, 5-state FSM, and LFSR error
//               injector architecture as hamming_core so that PPA overhead
//               (cell count, critical path, area, power) of SECDED correction
//               vs. simple error detection can be compared apples-to-apples.
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module detect_only #(
    parameter int CLKS_PER_BIT = 434
) (
    input  logic        clk_i,
    input  logic        rst_n_i,
    input  logic        rx_i,
    input  logic [1:0]  mode_i,
    output logic        tx_o,
    output logic [1:0]  status_o,
    output logic [15:0] data_o,
    output logic [7:0]  cnt_ok_o,
    output logic [7:0]  cnt_err_o
);

    typedef enum logic [2:0] {
        ST_IDLE   = 3'd0,
        ST_ENCODE = 3'd1,
        ST_INJECT = 3'd2,
        ST_DECODE = 3'd3,
        ST_REPORT = 3'd4
    } det_state_t;

    det_state_t  state_r, state_next;
    logic [7:0]  rx_byte;
    logic        rx_valid;
    logic        rx_hi_done_r, rx_hi_done_next;

    logic        tx_start;
    logic [7:0]  tx_byte;
    logic        tx_busy;
    logic [1:0]  tx_step_r, tx_step_next;
    logic        tx_wait_r, tx_wait_next;

    logic [15:0] data_in_r, data_in_next;
    logic [16:0] cw_enc_r, cw_enc_next;
    logic [16:0] cw_inj_r, cw_inj_next;
    logic [15:0] data_dec_r, data_dec_next;
    logic [1:0]  status_r, status_next;
    logic [7:0]  cnt_ok_r, cnt_ok_next;
    logic [7:0]  cnt_err_r, cnt_err_next;

    // 16-bit LFSR for 17-bit error injection
    logic [15:0] lfsr_r;
    logic        inj_step;
    logic [4:0]  pos1, pos2;
    logic [16:0] flip_mask;
    logic        parity_err;

    uart_rx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_uart_rx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .rx_i    (rx_i),
        .data_o  (rx_byte),
        .valid_o (rx_valid)
    );

    uart_tx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_uart_tx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .start_i (tx_start),
        .data_i  (tx_byte),
        .tx_o    (tx_o),
        .busy_o  (tx_busy)
    );

    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            lfsr_r <= 16'hACE1;
        end else if (inj_step) begin
            if (lfsr_r[0]) begin
                lfsr_r <= (lfsr_r >> 1) ^ 16'hB400;
            end else begin
                lfsr_r <= (lfsr_r >> 1);
            end
        end
    end

    always_comb begin
        pos1 = (lfsr_r[4:0] >= 5'd17) ? (lfsr_r[4:0] - 5'd17) : lfsr_r[4:0];
        pos2 = (pos1 == 5'd16) ? 5'd0 : (pos1 + 5'd1);

        unique case (mode_i)
            2'b00:   flip_mask = 17'd0;
            2'b01:   flip_mask = 17'd1 << pos1;
            2'b10:   flip_mask = (17'd1 << pos1) | (17'd1 << pos2);
            2'b11:   flip_mask = (17'd1 << pos1) | (17'd1 << pos2);
            default: flip_mask = 17'd0;
        endcase

        parity_err = ^cw_inj_r;
    end

    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            state_r      <= ST_IDLE;
            rx_hi_done_r <= 1'b0;
            tx_step_r    <= 2'd0;
            tx_wait_r    <= 1'b0;
            data_in_r    <= 16'd0;
            cw_enc_r     <= 17'd0;
            cw_inj_r     <= 17'd0;
            data_dec_r   <= 16'd0;
            status_r     <= 2'd0;
            cnt_ok_r     <= 8'd0;
            cnt_err_r    <= 8'd0;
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
            cnt_ok_r     <= cnt_ok_next;
            cnt_err_r    <= cnt_err_next;
        end
    end

    always_comb begin
        state_next      = state_r;
        rx_hi_done_next = rx_hi_done_r;
        tx_step_next    = tx_step_r;
        tx_wait_next    = tx_wait_r;
        data_in_next    = data_in_r;
        cw_enc_next     = cw_enc_r;
        cw_inj_next     = cw_inj_r;
        data_dec_next   = data_dec_r;
        status_next     = status_r;
        cnt_ok_next     = cnt_ok_r;
        cnt_err_next    = cnt_err_r;
        inj_step        = 1'b0;
        tx_start        = 1'b0;
        tx_byte         = 8'd0;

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
                cw_enc_next = {data_in_r, ^data_in_r};
                state_next  = ST_INJECT;
            end

            ST_INJECT: begin
                cw_inj_next = cw_enc_r ^ flip_mask;
                inj_step    = 1'b1;
                state_next  = ST_DECODE;
            end

            ST_DECODE: begin
                data_dec_next = cw_inj_r[16:1];
                if (parity_err) begin
                    status_next  = 2'b10; // Error detected (cannot correct)
                    cnt_err_next = cnt_err_r + 8'd1;
                end else begin
                    status_next = 2'b00; // OK (note: 2-bit errors escape undetected!)
                    cnt_ok_next = cnt_ok_r + 8'd1;
                end
                tx_step_next = 2'd0;
                tx_wait_next = 1'b0;
                state_next   = ST_REPORT;
            end

            ST_REPORT: begin
                unique case (tx_step_r)
                    2'd0:    tx_byte = {status_r, 6'd0};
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

    assign status_o  = status_r;
    assign data_o    = data_dec_r;
    assign cnt_ok_o  = cnt_ok_r;
    assign cnt_err_o = cnt_err_r;

endmodule
