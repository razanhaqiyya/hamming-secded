# ============================================================================
# Makefile for Hamming SECDED (22,16) Verification & Lint
# Usage (from tb/ directory in WSL2/Linux):
#   make           -> golden model + vectors + all sims + Verilator lint
#   make vectors   -> run Python golden model & generate .hex vectors
#   make sim       -> run Icarus Verilog simulations (tb_hamming, tb_core, tb_detect_only)
#   make lint      -> run Verilator --lint-only -Wall on all src/*.sv
#   make clean     -> remove build outputs
# ============================================================================

SRC_DIR  = ../src
IVERILOG = iverilog -g2012 -Wall
VVP      = vvp
VERILATOR = verilator --lint-only -Wall

CORE_SRCS = $(SRC_DIR)/hamming_enc.sv \
            $(SRC_DIR)/hamming_dec.sv \
            $(SRC_DIR)/error_injector.sv \
            $(SRC_DIR)/uart_rx.sv \
            $(SRC_DIR)/uart_tx.sv \
            $(SRC_DIR)/hamming_core.sv

DETECT_SRCS = $(SRC_DIR)/uart_rx.sv \
              $(SRC_DIR)/uart_tx.sv \
              $(SRC_DIR)/detect_only.sv

.PHONY: all vectors sim lint clean

all: vectors sim lint

vectors:
	python3 golden_model.py
	python3 gen_vectors.py

sim: sim_hamming sim_core sim_detect

sim_hamming: vectors
	$(IVERILOG) -o sim_hamming.out $(SRC_DIR)/hamming_enc.sv $(SRC_DIR)/hamming_dec.sv tb_hamming.sv
	$(VVP) sim_hamming.out | tee sim_hamming.log

sim_core: vectors
	$(IVERILOG) -o sim_core.out $(CORE_SRCS) tb_core.sv
	$(VVP) sim_core.out | tee sim_core.log

sim_detect:
	$(IVERILOG) -o sim_detect.out $(DETECT_SRCS) tb_detect_only.sv
	$(VVP) sim_detect.out | tee sim_detect.log

lint:
	@echo "--- Verilator Lint: hamming_enc ---"
	$(VERILATOR) --top-module hamming_enc $(SRC_DIR)/hamming_enc.sv
	@echo "--- Verilator Lint: hamming_dec ---"
	$(VERILATOR) --top-module hamming_dec $(SRC_DIR)/hamming_dec.sv
	@echo "--- Verilator Lint: error_injector ---"
	$(VERILATOR) --top-module error_injector $(SRC_DIR)/error_injector.sv
	@echo "--- Verilator Lint: uart_rx ---"
	$(VERILATOR) --top-module uart_rx $(SRC_DIR)/uart_rx.sv
	@echo "--- Verilator Lint: uart_tx ---"
	$(VERILATOR) --top-module uart_tx $(SRC_DIR)/uart_tx.sv
	@echo "--- Verilator Lint: hamming_core ---"
	$(VERILATOR) --top-module hamming_core $(CORE_SRCS)
	@echo "--- Verilator Lint: detect_only ---"
	$(VERILATOR) --top-module detect_only $(DETECT_SRCS)
	@echo "[PASS] Verilator lint 100% clean (0 warnings, 0 errors)"

clean:
	rm -f *.out *.vcd *.hex *.log
