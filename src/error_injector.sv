// ============================================================================
// Module      : error_injector
// Description : Controllable 0/1/2-bit Error Injector for 22-bit Codewords
//               Uses a 16-bit maximal-length Galois LFSR (x^16+x^14+x^13+x^11+1)
//               to pick distinct bit positions in [0..21] without wasting pins.
//               mode_i:
//                 2'b00 : No error (pass-through)
//                 2'b01 : Flip 1 bit at pos1_o
//                 2'b10 : Flip 2 distinct bits at pos1_o and pos2_o
//                 2'b11 : Flip 2 distinct bits at pos1_o and pos2_o
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module error_injector #(
    parameter logic [15:0] LFSR_SEED = 16'hACE1
) (
    input  logic        clk_i,
    input  logic        rst_n_i,
    input  logic        step_i,
    input  logic [21:0] cw_i,
    input  logic [1:0]  mode_i,
    output logic [21:0] cw_o
);

    logic [15:0] lfsr_r;
    logic [4:0]  raw1, pos1;
    logic [4:0]  raw_off, off_mod, offset;
    logic [5:0]  pos2_sum;
    logic [4:0]  pos2;
    logic [21:0] mask1, mask2, flip_mask;

    // 16-bit Galois LFSR advances on step_i
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            lfsr_r <= LFSR_SEED;
        end else if (step_i) begin
            if (lfsr_r[0]) begin
                lfsr_r <= (lfsr_r >> 1) ^ 16'hB400;
            end else begin
                lfsr_r <= (lfsr_r >> 1);
            end
        end
    end

    // Combinational position mapping (mod 22 without division) & bit flipping
    always_comb begin
        raw1 = lfsr_r[4:0];
        if (raw1 >= 5'd22) begin
            pos1 = raw1 - 5'd22;
        end else begin
            pos1 = raw1;
        end

        raw_off = lfsr_r[9:5];
        if (raw_off >= 5'd21) begin
            off_mod = raw_off - 5'd21;
        end else begin
            off_mod = raw_off;
        end
        offset = off_mod + 5'd1; // Range: 1..21 -> guarantees pos2 != pos1

        pos2_sum = {1'b0, pos1} + {1'b0, offset};
        if (pos2_sum >= 6'd22) begin
            pos2 = pos2_sum[4:0] - 5'd22;
        end else begin
            pos2 = pos2_sum[4:0];
        end

        mask1 = 22'd1 << pos1;
        mask2 = 22'd1 << pos2;

        unique case (mode_i)
            2'b00:   flip_mask = 22'd0;
            2'b01:   flip_mask = mask1;
            2'b10:   flip_mask = mask1 | mask2;
            2'b11:   flip_mask = mask1 | mask2;
            default: flip_mask = 22'd0;
        endcase

        cw_o = cw_i ^ flip_mask;
    end

endmodule
