# Hamming SECDED (22,16) Link dengan Error Injector

**Mata Kuliah:** ACK3DAB3 — Aplikasi Sistem Digital (S1 Teknik Komputer, Telkom University)  
**Tema:** 02 — Data Integrity & Error Coding  

Proyek ini merancang, memverifikasi, memprototipekan di FPGA, dan mengimplementasikan ke layout ASIC (RTL-to-GDSII pada PDK terbuka Sky130 melalui LibreLane) sebuah **core digital portabel** pelindung integritas data 16-bit menggunakan kode **Hamming SECDED (22,16)** lengkap dengan **Error Injector** terkendali (0/1/2-bit flip), antarmuka **UART 8N1**, dan **FSM kontrol 5-state**.

## Struktur Repositori

```text
hamming-secded-22-16/
├── src/                      # Portable RTL core (bebas latch, bebas primitive vendor)
│   ├── hamming_enc.sv        # Encoder Hamming SECDED (22,16) kombinasional
│   ├── hamming_dec.sv        # Decoder Hamming SECDED (22,16) kombinasional
│   ├── error_injector.sv     # LFSR 16-bit error injector (mode 0/1/2-bit flip)
│   ├── uart_rx.sv            # UART RX 8N1 dengan 2-FF synchronizer
│   ├── uart_tx.sv            # UART TX 8N1
│   ├── hamming_core.sv       # Top-level core portabel (5-state enum FSM)
│   └── detect_only.sv        # Varian pembanding (17,16 Even Parity detect-only)
├── tb/                       # Golden model Python, vector generator, testbench, lint
│   ├── golden_model.py       # Golden model Python (lulus uji exhaustive)
│   ├── gen_vectors.py        # Pembuat test vector (.hex)
│   ├── tb_hamming.sv         # Testbench self-checking encoder & decoder
│   ├── tb_core.sv            # Testbench end-to-end UART + 100% FSM coverage
│   ├── tb_detect_only.sv     # Testbench pembanding detect-only
│   └── Makefile              # Otomasi vectors, simulasi Icarus Verilog, lint Verilator
├── fpga/                     # Wrapper khusus board FPGA & constraint
│   ├── top_wrapper.sv        # Instansiasi hamming_core + debounce + LED + 7-seg
│   ├── debounce.sv           # Debouncer switch mekanik
│   ├── seven_seg_dec.sv      # Decoder 7-segment heksadesimal
│   ├── de10_lite.qsf/.sdc    # Pin & timing constraints Intel Quartus (DE10-Lite)
│   ├── basys3.xdc            # Pin & timing constraints Xilinx Vivado (Basys 3)
│   └── fpga_uart_demo.py     # Script terminal PC untuk demo langsung via UART
├── librelane/                # Konfigurasi flow RTL-to-GDSII LibreLane
│   ├── config.json           # Config Sky130 & GF180MCU untuk hamming_core
│   ├── config_detect.json    # Config Sky130 untuk detect_only (perbandingan PPA)
│   └── pin_order.cfg         # Penempatan pin I/O pada die ASIC
└── docs/                     # Dokumentasi, diagram, analisis log, laporan & slide
    ├── figures/              # Diagram arsitektur, FSM, waveform, grafik PPA
    ├── Laporan_Tugas_Besar_Hamming_SECDED.docx
    ├── Laporan_Tugas_Besar_Hamming_SECDED.md
    └── Presentasi_Hamming_SECDED.md
```

## Cara Menjalankan

### 1. Golden Model, Simulasi RTL, dan Verilator Lint (WSL2 / Linux)
```bash
cd tb
make
```
Untuk uji exhaustive 2-bit seluruh 65.536 kata (15.138.816 kasus):
```bash
python3 golden_model.py --exhaustive
```

### 2. Prototipe FPGA (Quartus / Vivado)
- **Intel Quartus (DE10-Lite):** Buka/buat proyek baru dengan `fpga/de10_lite.qsf` dan `fpga/de10_lite.sdc`, lalu Compile & Program.
- **Xilinx Vivado (Basys 3):** Tambahkan seluruh `src/*.sv` (kecuali `detect_only.sv`), `fpga/top_wrapper.sv`, `fpga/debounce.sv`, `fpga/seven_seg_dec.sv`, serta `fpga/basys3.xdc`.
- **Live Demo UART dari PC:**
```bash
python fpga/fpga_uart_demo.py --port COM3 --baud 115200 --demo
```

### 3. Flow ASIC RTL-to-GDSII (LibreLane + Docker)
```bash
cd librelane
librelane --dockerized config.json
librelane --dockerized config_detect.json
```
Untuk Cross-PDK GF180MCU (opsional):
```bash
librelane --dockerized --pdk gf180mcuD config.json
```
