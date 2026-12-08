// ============================================================================
// Module      : seven_seg_dec
// Description : Hexadecimal (0..F) to 7-segment display decoder (active-low
//               segments {g,f,e,d,c,b,a} standard for DE10-Lite & Basys 3).
// ============================================================================

module seven_seg_dec (
    input  logic [3:0] hex_i,
    output logic [6:0] seg_n_o
);

    always_comb begin
        unique case (hex_i)
            4'h0: seg_n_o = 7'b100_0000;
            4'h1: seg_n_o = 7'b111_1001;
            4'h2: seg_n_o = 7'b010_0100;
            4'h3: seg_n_o = 7'b011_0000;
            4'h4: seg_n_o = 7'b001_1001;
            4'h5: seg_n_o = 7'b001_0010;
            4'h6: seg_n_o = 7'b000_0010;
            4'h7: seg_n_o = 7'b111_1000;
            4'h8: seg_n_o = 7'b000_0000;
            4'h9: seg_n_o = 7'b001_0000;
            4'hA: seg_n_o = 7'b000_1000;
            4'hB: seg_n_o = 7'b000_0011;
            4'hC: seg_n_o = 7'b100_0110;
            4'hD: seg_n_o = 7'b010_0001;
            4'hE: seg_n_o = 7'b000_0110;
            4'hF: seg_n_o = 7'b000_1110;
            default: seg_n_o = 7'b111_1111;
        endcase
    end

endmodule
