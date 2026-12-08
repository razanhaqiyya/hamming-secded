`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_detect_only
// Description : Verifies detect_only (17,16 even parity) baseline to contrast
//               with SECDED: 1-bit error is detected (cannot correct) and
//               2-bit error escapes undetected (false OK).
// ============================================================================

module tb_detect_only;

    localparam int CLK_PERIOD_NS = 20;
    localparam int CLKS_PER_BIT  = 8;

    logic        clk_i, rst_n_i, rx_i, tx_o;
    logic [1:0]  mode_i, status_o;
    logic [15:0] data_o;
    logic [7:0]  cnt_ok_o, cnt_err_o;

    detect_only #(.CLKS_PER_BIT(CLKS_PER_BIT)) dut (
        .clk_i     (clk_i),
        .rst_n_i   (rst_n_i),
        .rx_i      (rx_i),
        .mode_i    (mode_i),
        .tx_o      (tx_o),
        .status_o  (status_o),
        .data_o    (data_o),
        .cnt_ok_o  (cnt_ok_o),
        .cnt_err_o (cnt_err_o)
    );

    initial clk_i = 1'b0;
    always #(CLK_PERIOD_NS / 2) clk_i = ~clk_i;

    task automatic uart_send_byte(input logic [7:0] b);
        integer i;
        begin
            rx_i = 1'b0;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
            for (i = 0; i < 8; i = i + 1) begin
                rx_i = b[i];
                repeat (CLKS_PER_BIT) @(posedge clk_i);
            end
            rx_i = 1'b1;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    task automatic uart_recv_byte(output logic [7:0] b);
        integer i;
        begin
            @(negedge tx_o);
            repeat (CLKS_PER_BIT / 2) @(posedge clk_i);
            for (i = 0; i < 8; i = i + 1) begin
                repeat (CLKS_PER_BIT) @(posedge clk_i);
                b[i] = tx_o;
            end
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    logic [7:0] r0, r1, r2;
    integer fail_cnt;

    initial begin
        $dumpfile("tb_detect_only.vcd");
        $dumpvars(0, tb_detect_only);

        rst_n_i  = 1'b0;
        rx_i     = 1'b1;
        mode_i   = 2'b00;
        fail_cnt = 0;

        repeat (5) @(posedge clk_i);
        rst_n_i = 1'b1;
        repeat (5) @(posedge clk_i);

        // Mode 0: No error -> OK (0xABCD)
        mode_i = 2'b00;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b00 || data_o !== 16'hABCD) fail_cnt = fail_cnt + 1;

        // Mode 1: 1-bit error -> Detected as ERROR (2'b10), NOT corrected
        mode_i = 2'b01;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b10) fail_cnt = fail_cnt + 1;

        // Mode 2: 2-bit error -> Escapes parity (false OK = 2'b00, corrupted data!)
        mode_i = 2'b10;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b00 || data_o === 16'hABCD) fail_cnt = fail_cnt + 1;

        $display("============================================================");
        $display("tb_detect_only Summary: fail_cnt=%0d (Mode 1 detected uncorrectable, Mode 2 silent corruption confirmed)", fail_cnt);
        if (fail_cnt == 0)
            $display("  RESULT : PASS");
        else
            $display("  RESULT : FAIL");
        $display("============================================================");
        $finish;
    end

endmodule
