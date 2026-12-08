// ============================================================================
// Module      : uart_tx
// Description : Parameterized 8N1 UART Transmitter with enum-encoded FSM.
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module uart_tx #(
    parameter int CLKS_PER_BIT = 434 // 50 MHz / 115200 baud
) (
    input  logic       clk_i,
    input  logic       rst_n_i,
    input  logic       start_i,
    input  logic [7:0] data_i,
    output logic       tx_o,
    output logic       busy_o
);

    typedef enum logic [1:0] {
        TX_IDLE  = 2'd0,
        TX_START = 2'd1,
        TX_DATA  = 2'd2,
        TX_STOP  = 2'd3
    } tx_state_t;

    tx_state_t   state_r, state_next;
    logic [15:0] clk_cnt_r, clk_cnt_next;
    logic [2:0]  bit_idx_r, bit_idx_next;
    logic [7:0]  shift_r, shift_next;
    logic        tx_r, tx_next;

    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            state_r   <= TX_IDLE;
            clk_cnt_r <= 16'd0;
            bit_idx_r <= 3'd0;
            shift_r   <= 8'd0;
            tx_r      <= 1'b1;
        end else begin
            state_r   <= state_next;
            clk_cnt_r <= clk_cnt_next;
            bit_idx_r <= bit_idx_next;
            shift_r   <= shift_next;
            tx_r      <= tx_next;
        end
    end

    always_comb begin
        state_next   = state_r;
        clk_cnt_next = clk_cnt_r;
        bit_idx_next = bit_idx_r;
        shift_next   = shift_r;
        tx_next      = tx_r;

        unique case (state_r)
            TX_IDLE: begin
                tx_next      = 1'b1;
                clk_cnt_next = 16'd0;
                bit_idx_next = 3'd0;
                if (start_i) begin
                    shift_next = data_i;
                    tx_next    = 1'b0;
                    state_next = TX_START;
                end
            end

            TX_START: begin
                tx_next = 1'b0;
                if (clk_cnt_r == 16'(CLKS_PER_BIT - 1)) begin
                    clk_cnt_next = 16'd0;
                    tx_next      = shift_r[0];
                    state_next   = TX_DATA;
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            TX_DATA: begin
                tx_next = shift_r[bit_idx_r];
                if (clk_cnt_r == 16'(CLKS_PER_BIT - 1)) begin
                    clk_cnt_next = 16'd0;
                    if (bit_idx_r == 3'd7) begin
                        bit_idx_next = 3'd0;
                        tx_next      = 1'b1;
                        state_next   = TX_STOP;
                    end else begin
                        bit_idx_next = bit_idx_r + 3'd1;
                    end
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            TX_STOP: begin
                tx_next = 1'b1;
                if (clk_cnt_r == 16'(CLKS_PER_BIT - 1)) begin
                    clk_cnt_next = 16'd0;
                    state_next   = TX_IDLE;
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            default: begin
                state_next = TX_IDLE;
                tx_next    = 1'b1;
            end
        endcase
    end

    assign tx_o   = tx_r;
    assign busy_o = (state_r != TX_IDLE);

endmodule
