// ============================================================================
// Module      : hamming_dec
// Description : Combinational Hamming SECDED (22,16) Decoder
//               - Corrects any 1-bit error (status_o = 2'b01)
//               - Detects any 2-bit error  (status_o = 2'b10)
//               - Passes clean word        (status_o = 2'b00)
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module hamming_dec (
    input  logic [21:0] cw_i,
    output logic [15:0] data_o,
    output logic [1:0]  status_o,
    output logic [4:0]  syndrome_o
);

    localparam logic [1:0] STATUS_OK            = 2'b00;
    localparam logic [1:0] STATUS_CORRECTED     = 2'b01;
    localparam logic [1:0] STATUS_UNCORRECTABLE = 2'b10;

    logic [4:0] syn;
    logic       overall;
    logic       correct_data;

    always_comb begin
        // 5-bit Hamming syndrome (XOR of all bit positions where bit is 1)
        syn[0] = cw_i[1]  ^ cw_i[3]  ^ cw_i[5]  ^ cw_i[7]  ^ cw_i[9]  ^ cw_i[11] ^
                 cw_i[13] ^ cw_i[15] ^ cw_i[17] ^ cw_i[19] ^ cw_i[21];

        syn[1] = cw_i[2]  ^ cw_i[3]  ^ cw_i[6]  ^ cw_i[7]  ^ cw_i[10] ^ cw_i[11] ^
                 cw_i[14] ^ cw_i[15] ^ cw_i[18] ^ cw_i[19];

        syn[2] = cw_i[4]  ^ cw_i[5]  ^ cw_i[6]  ^ cw_i[7]  ^ cw_i[12] ^ cw_i[13] ^
                 cw_i[14] ^ cw_i[15] ^ cw_i[20] ^ cw_i[21];

        syn[3] = cw_i[8]  ^ cw_i[9]  ^ cw_i[10] ^ cw_i[11] ^ cw_i[12] ^ cw_i[13] ^
                 cw_i[14] ^ cw_i[15];

        syn[4] = cw_i[16] ^ cw_i[17] ^ cw_i[18] ^ cw_i[19] ^ cw_i[20] ^ cw_i[21];

        // Overall parity across all 22 bits
        overall = ^cw_i;

        // Default assignments (prevent unintended latches)
        correct_data = 1'b0;
        status_o     = STATUS_OK;

        if (syn == 5'd0 && !overall) begin
            // No error
            status_o = STATUS_OK;
        end else if (syn == 5'd0 && overall) begin
            // 1-bit error in overall parity bit (position 0); data bits intact
            status_o = STATUS_CORRECTED;
        end else if (syn <= 5'd21 && overall) begin
            // 1-bit error at position = syn (1..21)
            status_o     = STATUS_CORRECTED;
            correct_data = 1'b1;
        end else begin
            // 2-bit error (syn != 0, overall == 0) or 3+ bit error (syn > 21, overall == 1)
            status_o = STATUS_UNCORRECTABLE;
        end

        // Extract and selectively flip the 16 data bits if 1-bit error hit a data position
        data_o[0]  = cw_i[3]  ^ (correct_data && (syn == 5'd3));
        data_o[1]  = cw_i[5]  ^ (correct_data && (syn == 5'd5));
        data_o[2]  = cw_i[6]  ^ (correct_data && (syn == 5'd6));
        data_o[3]  = cw_i[7]  ^ (correct_data && (syn == 5'd7));
        data_o[4]  = cw_i[9]  ^ (correct_data && (syn == 5'd9));
        data_o[5]  = cw_i[10] ^ (correct_data && (syn == 5'd10));
        data_o[6]  = cw_i[11] ^ (correct_data && (syn == 5'd11));
        data_o[7]  = cw_i[12] ^ (correct_data && (syn == 5'd12));
        data_o[8]  = cw_i[13] ^ (correct_data && (syn == 5'd13));
        data_o[9]  = cw_i[14] ^ (correct_data && (syn == 5'd14));
        data_o[10] = cw_i[15] ^ (correct_data && (syn == 5'd15));
        data_o[11] = cw_i[17] ^ (correct_data && (syn == 5'd17));
        data_o[12] = cw_i[18] ^ (correct_data && (syn == 5'd18));
        data_o[13] = cw_i[19] ^ (correct_data && (syn == 5'd19));
        data_o[14] = cw_i[20] ^ (correct_data && (syn == 5'd20));
        data_o[15] = cw_i[21] ^ (correct_data && (syn == 5'd21));

        syndrome_o = syn;
    end

endmodule
