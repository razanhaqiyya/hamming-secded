// ============================================================================
// Module      : debounce
// Description : 2-FF synchronizer + counter-based mechanical switch/button
//               debouncer for FPGA wrapper (fpga/ only, NOT inside core).
// ============================================================================

module debounce #(
    parameter int DEBOUNCE_CYCLES = 500_000 // 10 ms at 50 MHz
) (
    input  logic clk_i,
    input  logic rst_n_i,
    input  logic raw_i,
    output logic clean_o
);

    logic        sync1_r, sync2_r;
    logic        state_r;
    logic [19:0] cnt_r;

    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            sync1_r <= 1'b0;
            sync2_r <= 1'b0;
            state_r <= 1'b0;
            cnt_r   <= 20'd0;
        end else begin
            sync1_r <= raw_i;
            sync2_r <= sync1_r;

            if (sync2_r == state_r) begin
                cnt_r <= 20'd0;
            end else begin
                if (cnt_r >= 20'(DEBOUNCE_CYCLES - 1)) begin
                    state_r <= sync2_r;
                    cnt_r   <= 20'd0;
                end else begin
                    cnt_r <= cnt_r + 20'd1;
                end
            end
        end
    end

    assign clean_o = state_r;

endmodule
