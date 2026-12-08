`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_core
// Description : End-to-end self-checking testbench for hamming_core.sv
//               - Drives real 8N1 UART frames into rx_i
//               - Captures 3-byte UART response frames from tx_o
//               - Verifies every transaction against Python golden model
//                 (vec_core.hex) across modes 0, 1, 2, 3
//               - Measures 100% FSM state and transition coverage
//               - Dumps tb_core.vcd for GTKWave waveform inspection
// ============================================================================

module tb_core;

    localparam int CLK_PERIOD_NS = 20; // 50 MHz
    localparam int CLKS_PER_BIT  = 8;  // Fast baud divider for simulation

    logic        clk_i;
    logic        rst_n_i;
    logic        rx_i;
    logic [1:0]  mode_i;
    logic        tx_o;
    logic [1:0]  status_o;
    logic [15:0] data_o;
    logic [7:0]  cnt_ok_o;
    logic [7:0]  cnt_corr_o;
    logic [7:0]  cnt_uncorr_o;

    hamming_core #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) dut (
        .clk_i        (clk_i),
        .rst_n_i      (rst_n_i),
        .rx_i         (rx_i),
        .mode_i       (mode_i),
        .tx_o         (tx_o),
        .status_o     (status_o),
        .data_o       (data_o),
        .cnt_ok_o     (cnt_ok_o),
        .cnt_corr_o   (cnt_corr_o),
        .cnt_uncorr_o (cnt_uncorr_o)
    );

    // 50 MHz Clock generator
    initial clk_i = 1'b0;
    always #(CLK_PERIOD_NS / 2) clk_i = ~clk_i;

    // FSM state coverage counters
    integer cov_idle, cov_encode, cov_inject, cov_decode, cov_report;
    integer tr_idle_enc, tr_enc_inj, tr_inj_dec, tr_dec_rep, tr_rep_idle;
    logic [2:0] prev_state;

    always @(posedge clk_i) begin
        if (!rst_n_i) begin
            prev_state  <= 3'd0;
            cov_idle    <= 0;
            cov_encode  <= 0;
            cov_inject  <= 0;
            cov_decode  <= 0;
            cov_report  <= 0;
            tr_idle_enc <= 0;
            tr_enc_inj  <= 0;
            tr_inj_dec  <= 0;
            tr_dec_rep  <= 0;
            tr_rep_idle <= 0;
        end else begin
            case (dut.state_r)
                3'd0: cov_idle   <= cov_idle + 1;
                3'd1: cov_encode <= cov_encode + 1;
                3'd2: cov_inject <= cov_inject + 1;
                3'd3: cov_decode <= cov_decode + 1;
                3'd4: cov_report <= cov_report + 1;
                default: ;
            endcase
            if (prev_state == 3'd0 && dut.state_r == 3'd1) tr_idle_enc <= tr_idle_enc + 1;
            if (prev_state == 3'd1 && dut.state_r == 3'd2) tr_enc_inj  <= tr_enc_inj + 1;
            if (prev_state == 3'd2 && dut.state_r == 3'd3) tr_inj_dec  <= tr_inj_dec + 1;
            if (prev_state == 3'd3 && dut.state_r == 3'd4) tr_dec_rep  <= tr_dec_rep + 1;
            if (prev_state == 3'd4 && dut.state_r == 3'd0) tr_rep_idle <= tr_rep_idle + 1;
            prev_state <= dut.state_r;
        end
    end

    // Task: Transmit one 8N1 UART byte on rx_i
    task automatic uart_send_byte(input logic [7:0] b);
        integer i;
        begin
            // Start bit
            rx_i = 1'b0;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
            // 8 data bits LSB first
            for (i = 0; i < 8; i = i + 1) begin
                rx_i = b[i];
                repeat (CLKS_PER_BIT) @(posedge clk_i);
            end
            // Stop bit
            rx_i = 1'b1;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    // Task: Receive one 8N1 UART byte from tx_o
    task automatic uart_recv_byte(output logic [7:0] b);
        integer i;
        begin
            // Wait for falling edge (start bit)
            @(negedge tx_o);
            // Sample in the middle of start bit
            repeat (CLKS_PER_BIT / 2) @(posedge clk_i);
            // Sample 8 data bits
            for (i = 0; i < 8; i = i + 1) begin
                repeat (CLKS_PER_BIT) @(posedge clk_i);
                b[i] = tx_o;
            end
            // Wait stop bit
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    integer fd, rc;
    integer tx_pass, tx_fail, tx_num;
    integer exp_ok_cnt, exp_corr_cnt, exp_uncorr_cnt;
    logic [3:0]  v_mode;
    logic [15:0] v_data_in, v_exp_data;
    logic [3:0]  v_exp_status;
    logic [7:0]  v_exp_syn;

    logic [7:0]  resp0, resp1, resp2;
    logic [15:0] got_data;
    logic [1:0]  got_status;
    logic [4:0]  got_syn;

    initial begin
        $dumpfile("tb_core.vcd");
        $dumpvars(0, tb_core);

        rst_n_i        = 1'b0;
        rx_i           = 1'b1;
        mode_i         = 2'b00;
        tx_pass        = 0;
        tx_fail        = 0;
        tx_num         = 0;
        exp_ok_cnt     = 0;
        exp_corr_cnt   = 0;
        exp_uncorr_cnt = 0;

        repeat (5) @(posedge clk_i);
        rst_n_i = 1'b1;
        repeat (5) @(posedge clk_i);

        fd = $fopen("vec_core.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_core.hex");
            $finish;
        end

        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h %h %h %h\n", v_mode, v_data_in, v_exp_data, v_exp_status, v_exp_syn);
            if (rc == 5) begin
                tx_num = tx_num + 1;
                mode_i = v_mode[1:0];
                repeat (2) @(posedge clk_i);

                // Send 16-bit data (MSB then LSB) and concurrently capture 3-byte reply
                fork
                    begin
                        uart_send_byte(v_data_in[15:8]);
                        uart_send_byte(v_data_in[7:0]);
                    end
                    begin
                        uart_recv_byte(resp0);
                        uart_recv_byte(resp1);
                        uart_recv_byte(resp2);
                    end
                join

                repeat (4) @(posedge clk_i);

                got_status = resp0[7:6];
                got_syn    = resp0[4:0];
                got_data   = {resp1, resp2};

                if (v_exp_status[1:0] == 2'b00) exp_ok_cnt = exp_ok_cnt + 1;
                else if (v_exp_status[1:0] == 2'b01) exp_corr_cnt = exp_corr_cnt + 1;
                else exp_uncorr_cnt = exp_uncorr_cnt + 1;

                if (got_status === v_exp_status[1:0] &&
                    got_syn    === v_exp_syn[4:0] &&
                    got_data   === v_exp_data &&
                    status_o   === v_exp_status[1:0] &&
                    data_o     === v_exp_data &&
                    cnt_ok_o     === exp_ok_cnt[7:0] &&
                    cnt_corr_o   === exp_corr_cnt[7:0] &&
                    cnt_uncorr_o === exp_uncorr_cnt[7:0]) begin
                    tx_pass = tx_pass + 1;
                end else begin
                    $display("[FAIL] Tx #%0d mode=%0d in=0x%04X | got(d=%04X st=%0d syn=%0d) exp(d=%04X st=%0d syn=%0d) | cnt(%0d,%0d,%0d)",
                             tx_num, v_mode, v_data_in, got_data, got_status, got_syn,
                             v_exp_data, v_exp_status[1:0], v_exp_syn[4:0],
                             cnt_ok_o, cnt_corr_o, cnt_uncorr_o);
                    tx_fail = tx_fail + 1;
                end
            end
        end
        $fclose(fd);

        // Allow final ST_REPORT -> ST_IDLE transition to complete after last stop bit
        repeat (CLKS_PER_BIT + 4) @(posedge clk_i);

        $display("============================================================");
        $display("tb_core End-to-End Summary:");
        $display("  Transactions : %0d PASS, %0d FAIL (total %0d)", tx_pass, tx_fail, tx_num);
        $display("  Counters     : OK=%0d, CORRECTED=%0d, UNCORRECTABLE=%0d",
                 cnt_ok_o, cnt_corr_o, cnt_uncorr_o);
        $display("  FSM State Coverage:");
        $display("    ST_IDLE=%0d, ST_ENCODE=%0d, ST_INJECT=%0d, ST_DECODE=%0d, ST_REPORT=%0d",
                 cov_idle, cov_encode, cov_inject, cov_decode, cov_report);
        $display("  FSM Transition Coverage:");
        $display("    IDLE->ENC=%0d, ENC->INJ=%0d, INJ->DEC=%0d, DEC->REP=%0d, REP->IDLE=%0d",
                 tr_idle_enc, tr_enc_inj, tr_inj_dec, tr_dec_rep, tr_rep_idle);
        if (tx_fail == 0 && tx_pass == 32 &&
            tr_idle_enc == 32 && tr_enc_inj == 32 && tr_inj_dec == 32 &&
            tr_dec_rep == 32 && tr_rep_idle == 32) begin
            $display("  RESULT       : PASS (100%% functional + 100%% FSM coverage)");
        end else begin
            $display("  RESULT       : FAIL");
        end
        $display("============================================================");
        $finish;
    end

endmodule
