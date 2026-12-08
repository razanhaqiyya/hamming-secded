// ============================================================================
// Module      : hamming_enc
// Description : Combinational Hamming SECDED (22,16) Encoder
//               Codeword cw_o[21:0] bit placement:
//                 Bit 0            : Overall even parity (XOR of bits 1..21)
//                 Bits 1,2,4,8,16  : Hamming parity p1, p2, p4, p8, p16
//                 Bit 3            : D0
//                 Bits 5..7        : D1..D3
//                 Bits 9..15       : D4..D10
//                 Bits 17..21      : D11..D15
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module hamming_enc (
    input  logic [15:0] data_i,
    output logic [21:0] cw_o
);

    logic p1, p2, p4, p8, p16, p0;
    logic [21:1] cw_no_p0;

    always_comb begin
        // Hamming parity bits (even parity over respective bit-index groups)
        // p1 (pos 1): 3, 5, 7, 9, 11, 13, 15, 17, 19, 21
        p1  = data_i[0]  ^ data_i[1]  ^ data_i[3]  ^ data_i[4]  ^ data_i[6]  ^
              data_i[8]  ^ data_i[10] ^ data_i[11] ^ data_i[13] ^ data_i[15];

        // p2 (pos 2): 3, 6, 7, 10, 11, 14, 15, 18, 19
        p2  = data_i[0]  ^ data_i[2]  ^ data_i[3]  ^ data_i[5]  ^ data_i[6]  ^
              data_i[9]  ^ data_i[10] ^ data_i[12] ^ data_i[13];

        // p4 (pos 4): 5, 6, 7, 12, 13, 14, 15, 20, 21
        p4  = data_i[1]  ^ data_i[2]  ^ data_i[3]  ^ data_i[7]  ^ data_i[8]  ^
              data_i[9]  ^ data_i[10] ^ data_i[14] ^ data_i[15];

        // p8 (pos 8): 9, 10, 11, 12, 13, 14, 15
        p8  = data_i[4]  ^ data_i[5]  ^ data_i[6]  ^ data_i[7]  ^ data_i[8]  ^
              data_i[9]  ^ data_i[10];

        // p16 (pos 16): 17, 18, 19, 20, 21
        p16 = data_i[11] ^ data_i[12] ^ data_i[13] ^ data_i[14] ^ data_i[15];

        // Assemble bits 21..1
        cw_no_p0[1]     = p1;
        cw_no_p0[2]     = p2;
        cw_no_p0[3]     = data_i[0];
        cw_no_p0[4]     = p4;
        cw_no_p0[7:5]   = data_i[3:1];
        cw_no_p0[8]     = p8;
        cw_no_p0[15:9]  = data_i[10:4];
        cw_no_p0[16]    = p16;
        cw_no_p0[21:17] = data_i[15:11];

        // Overall even parity at bit 0 (XOR of bits 1..21)
        p0 = ^cw_no_p0;

        // Final 22-bit codeword
        cw_o = {cw_no_p0, p0};
    end

endmodule
