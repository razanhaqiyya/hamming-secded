// ============================================================================
// Module      : uart_rx
// Description : Parameterized 8N1 UART Receiver with 2-FF input synchronizer
//               and enum-encoded FSM.
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module uart_rx #(
    parameter int CLKS_PER_BIT = 434 // 50 MHz / 115200 baud
) (
    input  logic       clk_i,
    input  logic       rst_n_i,
    input  logic       rx_i,
    output logic [7:0] data_o,
    output logic       valid_o
);

    localparam int HALF_BIT = CLKS_PER_BIT / 2;

    typedef enum logic [1:0] {
        RX_IDLE  = 2'd0,
        RX_START = 2'd1,
        RX_DATA  = 2'd2,
        RX_STOP  = 2'd3
    } rx_state_t;

    rx_state_t   state_r, state_next;
    logic        rx_sync1_r, rx_sync2_r;
    logic [15:0] clk_cnt_r, clk_cnt_next;
    logic [2:0]  bit_idx_r, bit_idx_next;
    logic [7:0]  shift_r, shift_next;
    logic        valid_r, valid_next;

    // 2-FF synchronizer for asynchronous rx_i
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            rx_sync1_r <= 1'b1;
            rx_sync2_r <= 1'b1;
        end else begin
            rx_sync1_r <= rx_i;
            rx_sync2_r <= rx_sync1_r;
        end
    end

    // State and datapath registers
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            state_r   <= RX_IDLE;
            clk_cnt_r <= 16'd0;
            bit_idx_r <= 3'd0;
            shift_r   <= 8'd0;
            valid_r   <= 1'b0;
        end else begin
            state_r   <= state_next;
            clk_cnt_r <= clk_cnt_next;
            bit_idx_r <= bit_idx_next;
            shift_r   <= shift_next;
            valid_r   <= valid_next;
        end
    end

    // Next-state logic
    always_comb begin
        state_next   = state_r;
        clk_cnt_next = clk_cnt_r;
        bit_idx_next = bit_idx_r;
        shift_next   = shift_r;
        valid_next   = 1'b0;

        unique case (state_r)
            RX_IDLE: begin
                clk_cnt_next = 16'd0;
                bit_idx_next = 3'd0;
                if (!rx_sync2_r) begin
                    state_next = RX_START;
                end
            end

            RX_START: begin
                if (clk_cnt_r == 16'(HALF_BIT - 1)) begin
                    if (!rx_sync2_r) begin
                        clk_cnt_next = 16'd0;
                        state_next   = RX_DATA;
                    end else begin
                        // False start glitch
                        state_next = RX_IDLE;
                    end
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            RX_DATA: begin
                if (clk_cnt_r == 16'(CLKS_PER_BIT - 1)) begin
                    clk_cnt_next       = 16'd0;
                    shift_next[bit_idx_r] = rx_sync2_r;
                    if (bit_idx_r == 3'd7) begin
                        bit_idx_next = 3'd0;
                        state_next   = RX_STOP;
                    end else begin
                        bit_idx_next = bit_idx_r + 3'd1;
                    end
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            RX_STOP: begin
                if (clk_cnt_r == 16'(CLKS_PER_BIT - 1)) begin
                    clk_cnt_next = 16'd0;
                    valid_next   = rx_sync2_r; // Valid only if stop bit is high
                    state_next   = RX_IDLE;
                end else begin
                    clk_cnt_next = clk_cnt_r + 16'd1;
                end
            end

            default: begin
                state_next = RX_IDLE;
            end
        endcase
    end

    assign data_o  = shift_r;
    assign valid_o = valid_r;

endmodule
