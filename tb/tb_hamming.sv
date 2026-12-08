`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_hamming
// Description : Self-checking testbench for hamming_enc (65,536 vectors) and
//               hamming_dec (16,256 vectors: 0-bit, 1-bit, and 2-bit errors)
//               verified against Python golden model vectors.
// ============================================================================

module tb_hamming;

    logic [15:0] enc_data_i;
    logic [21:0] enc_cw_o;

    logic [21:0] dec_cw_i;
    logic [15:0] dec_data_o;
    logic [1:0]  dec_status_o;
    logic [4:0]  dec_syndrome_o;

    hamming_enc u_enc (
        .data_i (enc_data_i),
        .cw_o   (enc_cw_o)
    );

    hamming_dec u_dec (
        .cw_i       (dec_cw_i),
        .data_o     (dec_data_o),
        .status_o   (dec_status_o),
        .syndrome_o (dec_syndrome_o)
    );

    integer fd, rc;
    integer enc_pass, enc_fail;
    integer dec_pass, dec_fail;

    logic [15:0] exp_data;
    logic [21:0] exp_cw;
    logic [3:0]  exp_status_hex;
    logic [7:0]  exp_syn_hex;
    logic [23:0] cw_hex;

    initial begin
        $dumpfile("tb_hamming.vcd");
        $dumpvars(0, tb_hamming);

        enc_data_i = 16'd0;
        dec_cw_i   = 22'd0;
        enc_pass   = 0;
        enc_fail   = 0;
        dec_pass   = 0;
        dec_fail   = 0;

        // --------------------------------------------------------------------
        // 1. Worked Example Verification (0xABCD -> 0x2B78CA)
        // --------------------------------------------------------------------
        enc_data_i = 16'hABCD;
        #5;
        if (enc_cw_o !== 22'h2B78CA) begin
            $display("[FAIL] Example 0xABCD: got 0x%06X, expected 0x2B78CA", enc_cw_o);
            enc_fail = enc_fail + 1;
        end else begin
            $display("[INFO] Worked example 0xABCD -> 0x%06X matched!", enc_cw_o);
        end

        // 0-bit error
        dec_cw_i = 22'h2B78CA;
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b00 || dec_syndrome_o !== 5'd0) begin
            $display("[FAIL] Example 0-bit: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 1-bit error at pos 9
        dec_cw_i = 22'h2B78CA ^ (22'd1 << 9);
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b01 || dec_syndrome_o !== 5'd9) begin
            $display("[FAIL] Example 1-bit pos9: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 2-bit error at pos 9 and 14
        dec_cw_i = 22'h2B78CA ^ (22'd1 << 9) ^ (22'd1 << 14);
        #5;
        if (dec_status_o !== 2'b10 || dec_syndrome_o !== 5'd7) begin
            $display("[FAIL] Example 2-bit pos9&14: st=%0d syn=%0d", dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 1-bit error at pos 0 (overall parity)
        dec_cw_i = 22'h2B78CA ^ 22'd1;
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b01 || dec_syndrome_o !== 5'd0) begin
            $display("[FAIL] Example 1-bit pos0: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // --------------------------------------------------------------------
        // 2. Exhaustive Encoder Verification (65,536 vectors)
        // --------------------------------------------------------------------
        fd = $fopen("vec_enc.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_enc.hex");
            $finish;
        end
        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h\n", exp_data, cw_hex);
            if (rc == 2) begin
                enc_data_i = exp_data;
                exp_cw     = cw_hex[21:0];
                #1;
                if (enc_cw_o === exp_cw) begin
                    enc_pass = enc_pass + 1;
                end else begin
                    if (enc_fail < 10)
                        $display("[FAIL] ENC data=0x%04X got=0x%06X exp=0x%06X", exp_data, enc_cw_o, exp_cw);
                    enc_fail = enc_fail + 1;
                end
            end
        end
        $fclose(fd);

        // --------------------------------------------------------------------
        // 3. Comprehensive Decoder Verification (16,256 vectors)
        // --------------------------------------------------------------------
        fd = $fopen("vec_dec.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_dec.hex");
            $finish;
        end
        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h %h %h\n", cw_hex, exp_data, exp_status_hex, exp_syn_hex);
            if (rc == 4) begin
                dec_cw_i = cw_hex[21:0];
                #1;
                if (dec_status_o === exp_status_hex[1:0] &&
                    dec_syndrome_o === exp_syn_hex[4:0] &&
                    (dec_status_o == 2'b10 || dec_data_o === exp_data)) begin
                    dec_pass = dec_pass + 1;
                end else begin
                    if (dec_fail < 10)
                        $display("[FAIL] DEC cw=0x%06X got(d=%04X st=%0d syn=%0d) exp(d=%04X st=%0d syn=%0d)",
                                 dec_cw_i, dec_data_o, dec_status_o, dec_syndrome_o,
                                 exp_data, exp_status_hex[1:0], exp_syn_hex[4:0]);
                    dec_fail = dec_fail + 1;
                end
            end
        end
        $fclose(fd);

        $display("============================================================");
        $display("tb_hamming Summary:");
        $display("  Encoder : %0d PASS, %0d FAIL", enc_pass, enc_fail);
        $display("  Decoder : %0d PASS, %0d FAIL", dec_pass, dec_fail);
        if (enc_fail == 0 && dec_fail == 0 && enc_pass == 65536 && dec_pass == 16256) begin
            $display("  RESULT  : PASS (100%% match with Python golden model)");
        end else begin
            $display("  RESULT  : FAIL");
        end
        $display("============================================================");
        $finish;
    end

endmodule
