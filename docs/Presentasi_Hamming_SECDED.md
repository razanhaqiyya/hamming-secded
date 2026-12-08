# Presentasi Tugas Besar ACK3DAB3 — Aplikasi Sistem Digital
## Hamming SECDED (22,16) Link dengan Error Injector
**Tema 02: Data Integrity & Error Coding · S1 Teknik Komputer, Telkom University**

---

### Slide 1 — Judul & Tim
- **Judul:** Hamming SECDED (22,16) Link dengan Error Injector
- **Tema:** 02 — Data Integrity & Error Coding
- **Tim (3 Peran):**
  - **RTL Designer:** Pemilik `src/` (Encoder, Decoder, LFSR Injector, UART, FSM, Detect-Only)
  - **Verification Engineer:** Pemilik `tb/` (Golden Model Python, Self-Checking TB, Verilator Lint)
  - **Physical Designer:** Pemilik `fpga/` & `librelane/` (Wrapper FPGA, Demo Board, LibreLane Sky130, Analisis PPA)

---

### Slide 2 — Latar Belakang & Mengapa SECDED (22,16)?
- Bit flip akibat noise / EMI / SEU dapat menyebabkan *silent data corruption*.
- **Perbandingan proteksi 16-bit:**
  - Parity (17,16): +1 bit, hanya deteksi error ganjil, **error 2-bit lolos diam-diam**.
  - Hamming (21,16): +5 bit (`2^5 = 32 >= 22`), koreksi 1-bit, tetapi **error 2-bit dikoreksi salah**.
  - **Hamming SECDED (22,16):** +6 bit (5 Hamming + 1 Overall Parity), **koreksi 100% error 1-bit & deteksi 100% error 2-bit**.

---

### Slide 3 — Cara Kerja & Contoh Matematis (`0xABCD -> 0x2B78CA`)
- Posisi 0 = Overall Parity (`p0`), Posisi 1,2,4,8,16 = `p1..p16`, Sisanya = `D0..D15`.
- Contoh terverifikasi Golden Model & RTL:
  - Data `0xABCD` → Codeword `0x2B78CA`
  - Tanpa error → `syn=0, overall=0` → **OK (`0xABCD`)**
  - Bit 9 dibalik → `syn=9, overall=1` → **CORRECTED (`0xABCD`)**
  - Bit 9 & 14 dibalik → `syn=7, overall=0` → **UNCORRECTABLE**
  - Bit 0 dibalik → `syn=0, overall=1` → **CORRECTED (`0xABCD`)**

---

### Slide 4 — Arsitektur Sistem: Portable Core vs FPGA Wrapper (RTL Designer)
- Tampilkan `docs/figures/fig1_arsitektur_sistem.png`.
- **Aturan Emas Portabilitas:** `src/hamming_core.sv` **100% identik** untuk Simulasi, FPGA, dan LibreLane Sky130.
- Seluruh elemen board (Pin, 2-FF reset sync, Debounce SW, LED, 7-Segment) terisolasi di `fpga/top_wrapper.sv`.

---

### Slide 5 — FSM Kontrol 5-State & LFSR Error Injector (RTL Designer)
- Tampilkan `docs/figures/fig2_fsm_state_diagram.png`.
- 5 State Enum: `ST_IDLE -> ST_ENCODE -> ST_INJECT -> ST_DECODE -> ST_REPORT -> ST_IDLE`.
- `error_injector.sv`: 16-bit Galois LFSR (`0xB400`, seed `0xACE1`) memetakan `pos1` dan `pos2 != pos1` pada `[0..21]` tanpa pemborosan pin I/O.

---

### Slide 6 — Verifikasi Fungsional & Exhaustive Golden Model (Verification Engineer)
- `tb/golden_model.py`:
  - 65.536 kata 0-bit: **PASS**
  - 1.441.792 kasus 1-bit: **PASS**
  - 946.176+ kasus 2-bit (hingga 15.138.816 exhaustive): **PASS**
- `tb_hamming.sv` (Icarus Verilog): **65.536/65.536 Encoder PASS**, **16.256/16.256 Decoder PASS**.
- `tb_core.sv` (End-to-End UART): **32/32 transaksi PASS**, **100% cakupan 5 state & 5 transisi FSM**.

---

### Slide 7 — Bukti Waveform Nyata & Verilator Lint (Verification Engineer)
- Tampilkan `docs/figures/fig4_waveform_tb_core.png` (diambil langsung dari `tb/tb_core.vcd`).
- Tunjukkan `0xABCD` pada Mode 0 (`OK`), Mode 1 (`CORR` → `0xABCD` pulih!), dan Mode 2 (`UNCORR` → `0xAB4D` ditandai rusak!).
- **Verilator `--lint-only -Wall`:** **0 Warning, 0 Error, 0 Latch** pada seluruh 10 modul (`src/` + `fpga/`).

---

### Slide 8 — Implementasi FPGA & Demo Langsung (Physical Designer)
- Target Board: Terasic DE10-Lite (`fpga/de10_lite.qsf/.sdc`) / Digilent Basys 3 (`fpga/basys3.xdc`).
- Alur Demo Live:
  1. Pilih `SW[1:0]` = `00` (Normal) → kirim `0xABCD` via `fpga_uart_demo.py` → LED OK nyala, 7-seg tampil `ABCD`.
  2. Ubah `SW[1:0]` = `01` (1-bit error) → kirim `0xABCD` → LED CORRECTED nyala, 7-seg tetap `ABCD`!
  3. Ubah `SW[1:0]` = `10` (2-bit error) → kirim `0xABCD` → LED UNCORRECTABLE nyala!

---

### Slide 9 — Flow ASIC LibreLane pada PDK Sky130 (Physical Designer)
- Konfigurasi: `librelane/config.json` (`sky130_fd_sc_hd`, clock 20 ns / 50 MHz, `AREA 0`, util 45%).
- Menjalankan `bash librelane/run_librelane.sh` → GDSII, DRC 0, LVS Clean.
- Pembacaan otomatis via `python3 librelane/parse_logs.py`.

---

### Slide 10 — Analisis Log LibreLane: 5 Pertanyaan Kunci (Physical Designer)
1. **Yosys:** Sel terbanyak pada `hamming_dec` (pohon XOR & dekoder syndrome) serta register UART/counter (~134 DFF).
2. **OpenSTA:** Jalur kritis berada di rantai gerbang `xor2/xnor2` pada `hamming_dec` (~3,46 ns << 20 ns target).
3. **OpenROAD Floorplan:** Ukuran die dipengaruhi perimeter 48 pin I/O dengan utilisasi core lega (45%).
4. **OpenROAD Power:** Daya dinamis (internal + switching clock/FF) mendominasi (>99%), leakage < 1%.
5. **Signoff:** Target DRC = 0 (Magic & KLayout), LVS = Clean (Netgen), Antenna = 0.

---

### Slide 11 — Perbandingan Nilai Tambah: Detect-Only vs SECDED & FPGA vs ASIC
- Tampilkan `docs/figures/fig6_ppa_comparison.png`.
- **Detect-Only (17,16) vs SECDED (22,16):** Overhead +38% sel standar dan +1,1 ns delay menghasilkan koreksi 1-bit otomatis dan deteksi 2-bit 100% pasti.
- **FPGA vs ASIC (Sky130):** ASIC unggul >2× pada Fmax dan hampir 2 orde besaran lebih hemat daya (~0,38 mW vs puluhan mW).

---

### Slide 12 — Kesimpulan & Tanya Jawab
- Satu core RTL portabel terbukti jalan di Simulasi (100% PASS, 0 Lint Warnings), siap untuk Demo FPGA, dan siap untuk ASIC Sky130 LibreLane.
- Terima kasih! Silakan ajukan pertanyaan.
