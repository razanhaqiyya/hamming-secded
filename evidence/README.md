# Verification & Signoff Evidence — Hamming SECDED (22,16)

Dokumentasi bukti eksekusi aktual seluruh tahapan verifikasi RTL, simulasi, lint, dan flow ASIC LibreLane pada PDK terbuka **Sky130**.

---

## 1. Golden Model & Test Vector Generation (`tb/`)

| Tahap | Deskripsi | Bukti Screenshot |
|---|---|---|
| **Python Golden Model** | Uji contoh `0xABCD -> 0x2B78CA`, exhaustive 0-bit (65.536), 1-bit (1.441.792), dan 2-bit (946.176 kasus) — **PASS** | ![Golden Model](01_golden_model_python.png) |
| **Test Vector Generator** | Pembentukan `vec_enc.hex` (65.536), `vec_dec.hex` (16.256), dan `vec_core.hex` (32 transaksi) | ![Generate Vectors](02_generate_test_vectors.png) |

---

## 2. RTL Simulation (`iverilog` & `vvp`)

| Tahap | Deskripsi | Bukti Screenshot |
|---|---|---|
| **Run `tb_hamming.sv`** | Kompilasi & eksekusi unit test encoder/decoder | ![Run tb_hamming](03_sim_tb_hamming_cmd.png) |
| **Hasil `tb_hamming.sv`** | Encoder `65.536 PASS`, Decoder `16.256 PASS`, `0 FAIL` | ![Pass tb_hamming](04_sim_tb_hamming_pass.png) |
| **Run `tb_core.sv`** | Kompilasi & eksekusi end-to-end `hamming_core` + UART + LFSR + FSM | ![Run tb_core](05_sim_tb_core_cmd.png) |
| **Hasil `tb_core.sv`** | `32/32` transaksi **PASS**, `OK=10, CORRECTED=11, UNCORRECTABLE=11`, **100% FSM State & Transition Coverage** | ![Pass tb_core](06_sim_tb_core_pass_fsm.png) |

---

## 3. Waveform Inspection & Static Lint

### GTKWave (`tb_core.vcd`)
Menampilkan transaksi `0xABCD` pada Mode `00` (`OK`), Mode `01` (`CORRECTED` — bit-16 diperbaiki otomatis, data pulih `0xABCD`), dan Mode `10` (`UNCORRECTABLE` — 2-bit error terdeteksi):

![GTKWave Waveform](07_gtkwave_waveform_tb_core.png)

### Verilator Lint (`--lint-only -Wall`)
Pemeriksaan statis seluruh modul `hamming_core` menghasilkan **0 warning, 0 error, dan 0 unintended latch**:

![Verilator Lint Clean](08_verilator_lint_clean.png)

---

## 4. ASIC RTL-to-GDSII Signoff (`librelane/` — Sky130)
Hasil aktual LibreLane (`RUN_2026-12-16_08-10-35`) pada `sky130_fd_sc_hd`:
- `stdcell_count`: **1218** (`ff_count`: **172**)
- `core_area_um2`: **20104.3 µm²** | `die_area_um2`: **25114.1 µm²** | `wirelength_um`: **20554 µm**
- `wns_ns`: **0**, `tns_ns`: **0**, `hold_wns_ns`: **0** (Timing met)
- `magic_drc`: **0**, `klayout_drc`: **0**, `lvs_errors`: **0**, `antenna_violations`: **0** (Signoff clean)

![LibreLane Sky130 Metrics](09_librelane_sky130_metrics.png)
