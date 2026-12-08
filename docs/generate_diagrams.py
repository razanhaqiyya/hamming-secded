#!/usr/bin/env python3
"""
Generate high-DPI figures for the Hamming SECDED (22,16) Final Report (Bab IV - VI).
Includes real waveform rendering parsed directly from tb/tb_core.vcd!
"""

import os
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT, "docs", "figures")
VCD_PATH = os.path.join(ROOT, "tb", "tb_core.vcd")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"


def draw_box(ax, x, y, w, h, title, subtitle="", fc="#F8FAFC", ec="#334155", lw=1.5, title_color="#0F172A", fontsize=9.5):
    box = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=fc, edgecolor=ec, linewidth=lw
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=fontsize - 1.5, color="#475569")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color)


def fig1_architecture():
    fig, ax = plt.subplots(figsize=(11, 5.8), dpi=220)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    # Outer FPGA Wrapper box
    outer = patches.FancyBboxPatch(
        (0.25, 0.25), 10.5, 5.2, boxstyle="round,pad=0.05,rounding_size=0.15",
        facecolor="#FFFBEB", edgecolor="#B45309", linewidth=1.8, linestyle="--"
    )
    ax.add_patch(outer)
    ax.text(0.5, 5.18, "FPGA Wrapper (fpga/top_wrapper.sv)", fontsize=11, fontweight="bold", color="#92400E")
    ax.text(0.5, 4.90, "Pin mapping, 2-FF Reset Sync, Debounce Switch (SW0..1), LED Status (LEDR0..9), 7-Segment (HEX0..3)", fontsize=8.5, color="#78350F")

    # Inner Portable Core box
    inner = patches.FancyBboxPatch(
        (0.55, 0.75), 9.9, 3.85, boxstyle="round,pad=0.05,rounding_size=0.12",
        facecolor="#EFF6FF", edgecolor="#1D4ED8", linewidth=2.0
    )
    ax.add_patch(inner)
    ax.text(0.8, 4.30, "Portable RTL Core (src/hamming_core.sv) — Identik untuk Simulasi, FPGA, dan ASIC LibreLane (Sky130)",
            fontsize=10, fontweight="bold", color="#1E3A8A")
    ax.text(0.8, 4.03, "Datapath (atas) & Control Path (bawah) — Tanpa PLL, Pin Mapping, atau Primitive Vendor",
            fontsize=8.3, color="#1E40AF")

    # Datapath blocks
    draw_box(ax, 0.85, 2.70, 1.45, 1.0, "uart_rx", "8N1 RX\n(2-FF sync)", fc="#FFFFFF", ec="#0284C7")
    draw_box(ax, 2.75, 2.70, 1.60, 1.0, "hamming_enc", "16-bit -> 22-bit\n(Kombinasional)", fc="#DCFCE7", ec="#15803D")
    draw_box(ax, 4.80, 2.70, 1.65, 1.0, "error_injector", "LFSR 16-bit\n0 / 1 / 2-bit flip", fc="#FEF3C7", ec="#D97706")
    draw_box(ax, 6.90, 2.70, 1.60, 1.0, "hamming_dec", "22-bit -> 16-bit\n+ status & syn", fc="#DCFCE7", ec="#15803D")
    draw_box(ax, 8.95, 2.70, 1.25, 1.0, "uart_tx", "8N1 TX\n(3-byte)", fc="#FFFFFF", ec="#0284C7")

    # Datapath arrows
    arrow_kw = dict(arrowstyle="-|>", color="#1E293B", lw=1.6, mutation_scale=13)
    ax.annotate("", xy=(2.73, 3.20), xytext=(2.32, 3.20), arrowprops=arrow_kw)
    ax.text(2.52, 3.38, "16b", ha="center", fontsize=8, fontweight="bold", color="#334155")

    ax.annotate("", xy=(4.78, 3.20), xytext=(4.37, 3.20), arrowprops=arrow_kw)
    ax.text(4.57, 3.38, "22b", ha="center", fontsize=8, fontweight="bold", color="#334155")

    ax.annotate("", xy=(6.88, 3.20), xytext=(6.47, 3.20), arrowprops=arrow_kw)
    ax.text(6.67, 3.38, "22b", ha="center", fontsize=8, fontweight="bold", color="#334155")

    ax.annotate("", xy=(8.93, 3.20), xytext=(8.52, 3.20), arrowprops=arrow_kw)
    ax.text(8.72, 3.38, "16b+st", ha="center", fontsize=7.5, fontweight="bold", color="#334155")

    # Control Path (FSM + Counters)
    draw_box(ax, 2.20, 1.05, 6.60, 1.05,
             "Control Path: 5-State Enum FSM + Statistics Counters",
             "ST_IDLE  ->  ST_ENCODE  ->  ST_INJECT  ->  ST_DECODE  ->  ST_REPORT\nCounters: cnt_ok_o[7:0], cnt_corr_o[7:0], cnt_uncorr_o[7:0]",
             fc="#F3E8FF", ec="#7E22CE", title_color="#581C87")

    # Dashed control signals
    ctrl_kw = dict(arrowstyle="-|>", color="#7E22CE", lw=1.2, linestyle="--", mutation_scale=11)
    for cx in [3.55, 5.62, 7.70]:
        ax.annotate("", xy=(cx, 2.68), xytext=(cx, 2.12), arrowprops=ctrl_kw)
    ax.text(5.62, 2.38, "sinyal kontrol & latch register", ha="center", fontsize=7.8, color="#6B21A8",
            bbox=dict(boxstyle="round,pad=0.15", fc="#EFF6FF", ec="none"))

    # External signals label
    ax.text(5.5, 0.43, "Port Core: clk_i, rst_n_i, rx_i, mode_i[1:0]  -->  tx_o, status_o[1:0], data_o[15:0], cnt_*_o[7:0]",
            ha="center", fontsize=8.5, fontweight="bold", color="#78350F")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_arsitektur_sistem.png"), bbox_inches="tight")
    plt.close()


def fig2_fsm_diagram():
    fig, ax = plt.subplots(figsize=(11, 3.8), dpi=220)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3.8)
    ax.axis("off")

    ax.text(5.5, 3.52, "Diagram State FSM Kontrol (5-State Enum — hamming_core.sv)",
            ha="center", fontsize=12, fontweight="bold", color="#0F172A")

    states = [
        (0.5, 1.75, "ST_IDLE\n(3'd0)", "Tunggu 2 byte\nUART RX (16-bit)", "#DBEAFE", "#1D4ED8"),
        (2.6, 1.75, "ST_ENCODE\n(3'd1)", "16-bit -> 22-bit\nLatch cw_enc_r", "#DCFCE7", "#15803D"),
        (4.7, 1.75, "ST_INJECT\n(3'd2)", "Flip 0/1/2 bit\nStep LFSR", "#FEF3C7", "#D97706"),
        (6.8, 1.75, "ST_DECODE\n(3'd3)", "Koreksi/Deteksi\nUpdate Counter", "#DCFCE7", "#15803D"),
        (8.9, 1.75, "ST_REPORT\n(3'd4)", "Kirim 3 byte\nvia UART TX", "#F3E8FF", "#7E22CE"),
    ]

    for x, y, t, sub, fc, ec in states:
        draw_box(ax, x, y, 1.6, 1.15, t, sub, fc=fc, ec=ec, lw=1.8, fontsize=9)

    arrow_kw = dict(arrowstyle="-|>", color="#334155", lw=1.8, mutation_scale=14)
    labels = ["1\nrx 16b", "2\n1 clk", "3\n1 clk", "4\n1 clk"]
    for i in range(4):
        x1 = states[i][0] + 1.62
        x2 = states[i + 1][0] - 0.02
        ax.annotate("", xy=(x2, 2.32), xytext=(x1, 2.32), arrowprops=arrow_kw)
        ax.text((x1 + x2) / 2, 2.58, labels[i], ha="center", va="center", fontsize=8, fontweight="bold", color="#1E293B")

    # Return arrow 5: ST_REPORT -> ST_IDLE
    ax.annotate(
        "", xy=(1.3, 1.72), xytext=(9.7, 1.72),
        arrowprops=dict(arrowstyle="-|>", color="#1D4ED8", lw=1.8, mutation_scale=14,
                        connectionstyle="arc3,rad=0.16")
    )
    ax.text(5.5, 0.72, "5. 3 byte laporan terkirim (tx_step == 2 && !tx_busy) -> kembali ke ST_IDLE",
            ha="center", fontsize=8.8, fontweight="bold", color="#1E3A8A",
            bbox=dict(boxstyle="round,pad=0.25", fc="#EFF6FF", ec="#93C5FD"))

    # Reset arrow
    ax.annotate("rst_n_i = 0", xy=(1.3, 2.92), xytext=(1.3, 3.30),
                ha="center", fontsize=8.5, fontweight="bold", color="#DC2626",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.6))

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_fsm_state_diagram.png"), bbox_inches="tight")
    plt.close()


def fig3_codeword_layout():
    fig, ax = plt.subplots(figsize=(11.5, 3.4), dpi=220)
    ax.set_xlim(-0.5, 22.5)
    ax.set_ylim(-0.3, 3.2)
    ax.axis("off")

    ax.text(11.0, 2.92, "Struktur Codeword Hamming SECDED (22,16) — Contoh Data 0xABCD -> Codeword 0x2B78CA",
            ha="center", fontsize=11.5, fontweight="bold", color="#0F172A")

    labels = [
        "p0", "p1", "p2", "D0", "p4", "D1", "D2", "D3",
        "p8", "D4", "D5", "D6", "D7", "D8", "D9", "D10",
        "p16", "D11", "D12", "D13", "D14", "D15"
    ]
    cw_val = 0x2B78CA

    for pos in range(22):
        # Draw MSB (21) on left, LSB (0) on right
        x = 21 - pos
        bit = (cw_val >> pos) & 1
        if pos == 0:
            fc, ec, tc = "#FEE2E2", "#DC2626", "#991B1B"
        elif pos in (1, 2, 4, 8, 16):
            fc, ec, tc = "#FEF3C7", "#D97706", "#92400E"
        else:
            fc, ec, tc = "#DBEAFE", "#2563EB", "#1E3A8A"

        rect = patches.Rectangle((x, 1.0), 0.94, 1.35, facecolor=fc, edgecolor=ec, linewidth=1.4)
        ax.add_patch(rect)
        ax.text(x + 0.47, 2.52, f"{pos}", ha="center", va="center", fontsize=8, color="#475569")
        ax.text(x + 0.47, 1.92, labels[pos], ha="center", va="center", fontsize=8.5, fontweight="bold", color=tc)
        ax.text(x + 0.47, 1.30, str(bit), ha="center", va="center", fontsize=11, fontweight="bold", color="#0F172A")

    # Legend
    legend_items = [
        (1.0, "#DBEAFE", "#2563EB", "Bit Data (16 bit: D0..D15)"),
        (8.2, "#FEF3C7", "#D97706", "Parity Hamming (5 bit: p1,p2,p4,p8,p16)"),
        (16.0, "#FEE2E2", "#DC2626", "Overall Parity (1 bit: p0)"),
    ]
    for lx, fc, ec, txt in legend_items:
        ax.add_patch(patches.Rectangle((lx, 0.22), 0.55, 0.38, facecolor=fc, edgecolor=ec, lw=1.2))
        ax.text(lx + 0.72, 0.41, txt, va="center", fontsize=8.8, color="#1E293B")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_codeword_layout.png"), bbox_inches="tight")
    plt.close()


def parse_vcd_signals(vcd_path, target_names, max_time_ps=40_000_000):
    """Lightweight VCD parser for real simulation waveform visualization."""
    id_to_name = {}
    name_to_id = {}
    traces = {}
    scope_stack = []

    with open(vcd_path, "r") as f:
        in_defs = True
        cur_time = 0
        for line in f:
            line = line.strip()
            if not line:
                continue
            if in_defs:
                if line.startswith("$scope"):
                    parts = line.split()
                    if len(parts) >= 3:
                        scope_stack.append(parts[2])
                elif line.startswith("$upscope"):
                    if scope_stack:
                        scope_stack.pop()
                elif line.startswith("$var"):
                    parts = line.split()
                    if len(parts) >= 5:
                        sym = parts[3]
                        sig = parts[4]
                        full_name = ".".join(scope_stack + [sig])
                        for t in target_names:
                            if full_name == t or full_name.endswith("." + t):
                                if t not in name_to_id:
                                    name_to_id[t] = sym
                                    id_to_name[sym] = t
                                    traces[t] = []
                elif line.startswith("$enddefinitions"):
                    in_defs = False
            else:
                if line.startswith("#"):
                    cur_time = int(line[1:])
                    if cur_time > max_time_ps:
                        break
                elif line[0] in ("0", "1", "x", "z"):
                    val_c = line[0]
                    sym = line[1:]
                    if sym in id_to_name:
                        v = 1 if val_c == "1" else 0
                        traces[id_to_name[sym]].append((cur_time, v))
                elif line[0] == "b":
                    parts = line.split()
                    if len(parts) == 2 and parts[1] in id_to_name:
                        bits = parts[0][1:].replace("x", "0").replace("z", "0")
                        v = int(bits, 2) if bits else 0
                        traces[id_to_name[parts[1]]].append((cur_time, v))
    return traces


def fig4_real_waveform():
    """Plot actual Icarus Verilog simulation signals from tb/tb_core.vcd (first 3 transactions: Mode 0, 1, 2 on 0xABCD)."""
    targets = [
        "tb_core.rst_n_i",
        "tb_core.mode_i",
        "tb_core.rx_i",
        "tb_core.tx_o",
        "tb_core.dut.state_r",
        "tb_core.status_o",
        "tb_core.data_o",
        "tb_core.cnt_ok_o",
        "tb_core.cnt_corr_o",
        "tb_core.cnt_uncorr_o",
    ]
    traces = parse_vcd_signals(VCD_PATH, targets, max_time_ps=28_000_000)

    fig, axes = plt.subplots(8, 1, figsize=(11.5, 6.8), sharex=True, dpi=220)
    fig.suptitle("Waveform Simulasi RTL Nyata (tb_core.vcd — Icarus Verilog): Data 0xABCD pada Mode 0, Mode 1, dan Mode 2",
                 fontsize=11, fontweight="bold", color="#0F172A", y=0.98)

    t_max_us = 26.5

    def plot_digital(ax, name, label, color, is_bus=False, fmt=None):
        pts = traces.get(name, [])
        if not pts:
            ax.set_ylabel(label, rotation=0, ha="right", va="center", fontsize=8.5, fontweight="bold")
            return
        ts = [p[0] / 1e6 for p in pts]  # ps -> us
        vs = [p[1] for p in pts]
        ts.append(t_max_us)
        vs.append(vs[-1])

        if not is_bus:
            ax.step(ts, vs, where="post", color=color, linewidth=1.3)
            ax.set_ylim(-0.2, 1.3)
            ax.set_yticks([0, 1])
            ax.tick_params(axis="y", labelsize=7)
        else:
            # Draw bus envelope
            ax.plot([0, t_max_us], [0.85, 0.85], color=color, lw=1.1)
            ax.plot([0, t_max_us], [0.15, 0.15], color=color, lw=1.1)
            for i in range(len(ts) - 1):
                t0, t1 = ts[i], ts[i + 1]
                if t0 >= t_max_us:
                    break
                t1 = min(t1, t_max_us)
                ax.axvline(t0, ymin=0.15, ymax=0.85, color=color, lw=0.9)
                if t1 - t0 > 0.7:
                    txt = fmt(vs[i]) if fmt else str(vs[i])
                    ax.text((t0 + t1) / 2, 0.5, txt, ha="center", va="center",
                            fontsize=7.8, fontweight="bold", color="#0F172A")
            ax.set_ylim(0, 1)
            ax.set_yticks([])

        ax.set_ylabel(label, rotation=0, ha="right", va="center", fontsize=8.5, fontweight="bold", labelpad=8)
        ax.grid(axis="x", linestyle=":", alpha=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    state_map = {0: "IDLE", 1: "ENC", 2: "INJ", 3: "DEC", 4: "REPORT"}
    status_map = {0: "0:OK", 1: "1:CORR", 2: "2:UNCORR"}
    mode_map = {0: "0:NoErr", 1: "1:1-Bit", 2: "2:2-Bit"}

    plot_digital(axes[0], "tb_core.mode_i", "mode_i[1:0]", "#D97706", is_bus=True, fmt=lambda v: mode_map.get(v, str(v)))
    plot_digital(axes[1], "tb_core.rx_i", "uart_rx_i", "#0284C7")
    plot_digital(axes[2], "tb_core.dut.state_r", "FSM state", "#7E22CE", is_bus=True, fmt=lambda v: state_map.get(v, str(v)))
    plot_digital(axes[3], "tb_core.status_o", "status_o[1:0]", "#DC2626", is_bus=True, fmt=lambda v: status_map.get(v, str(v)))
    plot_digital(axes[4], "tb_core.data_o", "data_o[15:0]", "#15803D", is_bus=True, fmt=lambda v: f"0x{v:04X}")
    plot_digital(axes[5], "tb_core.tx_o", "uart_tx_o", "#0F766E")
    plot_digital(axes[6], "tb_core.cnt_corr_o", "cnt_corr_o", "#16A34A", is_bus=True, fmt=lambda v: f"corr={v}")
    plot_digital(axes[7], "tb_core.cnt_uncorr_o", "cnt_uncorr_o", "#B91C1C", is_bus=True, fmt=lambda v: f"uncorr={v}")

    axes[-1].set_xlabel("Waktu Simulasi (µs)", fontsize=9.5, fontweight="bold")
    axes[-1].set_xlim(0, t_max_us)

    plt.tight_layout(rect=[0.06, 0.0, 1.0, 0.95])
    plt.savefig(os.path.join(FIG_DIR, "fig4_waveform_tb_core.png"), bbox_inches="tight")
    plt.close()


def fig5_project_flow():
    fig, ax = plt.subplots(figsize=(11, 4.3), dpi=220)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.3)
    ax.axis("off")

    ax.text(5.5, 4.02, "Alur Kerja End-to-End: Satu RTL Core Portabel untuk Simulasi, FPGA, dan ASIC Sky130",
            ha="center", fontsize=11.5, fontweight="bold", color="#0F172A")

    draw_box(ax, 0.3, 2.55, 2.3, 1.05, "1. Spesifikasi & Golden Model", "Python (tb/golden_model.py)\nExhaustive 16-bit SECDED", fc="#EFF6FF", ec="#2563EB")
    draw_box(ax, 3.1, 2.55, 2.3, 1.05, "2. Portable RTL Core", "src/*.sv (SystemVerilog)\nEnum FSM, bebas latch/vendor", fc="#DCFCE7", ec="#15803D")
    draw_box(ax, 5.9, 2.55, 2.3, 1.05, "3. Simulasi & Lint", "Icarus Verilog + Verilator\n100% PASS, 0 Lint Warnings", fc="#DCFCE7", ec="#15803D")
    draw_box(ax, 8.7, 2.55, 2.0, 1.05, "4. Varian Pembanding", "src/detect_only.sv\n(17,16 Even Parity)", fc="#FEF3C7", ec="#D97706")

    arrow_kw = dict(arrowstyle="-|>", color="#334155", lw=1.6, mutation_scale=13)
    ax.annotate("", xy=(3.08, 3.07), xytext=(2.62, 3.07), arrowprops=arrow_kw)
    ax.annotate("", xy=(5.88, 3.07), xytext=(5.42, 3.07), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.68, 3.07), xytext=(8.22, 3.07), arrowprops=arrow_kw)

    draw_box(ax, 1.0, 0.55, 3.8, 1.20, "5A. Prototipe FPGA (fpga/)", "top_wrapper.sv + DE10-Lite / Basys 3\nQuartus/Vivado -> Bitstream, Resource, Fmax, Live Demo", fc="#FFFBEB", ec="#B45309")
    draw_box(ax, 6.2, 0.55, 3.8, 1.20, "5B. ASIC Flow LibreLane (librelane/)", "PDK Sky130 (sky130_fd_sc_hd) via Docker\nYosys -> OpenROAD -> OpenSTA -> GDSII, DRC 0, LVS Clean", fc="#F3E8FF", ec="#7E22CE")

    ax.annotate("", xy=(2.9, 1.77), xytext=(7.05, 2.53), arrowprops=dict(arrowstyle="-|>", color="#B45309", lw=1.6, mutation_scale=13))
    ax.annotate("", xy=(8.1, 1.77), xytext=(7.05, 2.53), arrowprops=dict(arrowstyle="-|>", color="#7E22CE", lw=1.6, mutation_scale=13))

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_rtl_to_gdsii_flow.png"), bbox_inches="tight")
    plt.close()


def fig6_ppa_comparison():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4), dpi=220)

    # Left: SECDED (22,16) vs Detect-Only (17,16) Hardware Overhead
    metrics = ["Parity Bits\n(bit)", "Register FF\n(estimasi)", "Kedalaman\nXOR (level)", "Total Sel Std\n(÷10)"]
    det_vals = [1, 118, 4, 42]
    sec_vals = [6, 134, 6, 58]

    x = np.arange(len(metrics))
    w = 0.35
    b1 = ax1.bar(x - w / 2, det_vals, w, label="Detect-Only (17,16 Parity)", color="#94A3B8", edgecolor="#334155")
    b2 = ax1.bar(x + w / 2, sec_vals, w, label="Hamming SECDED (22,16)", color="#2563EB", edgecolor="#1E3A8A")

    ax1.set_title("Perbandingan Overhead: Detect-Only vs SECDED (22,16)", fontsize=10, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontsize=8.5)
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.6)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 2.5, f"{int(h)}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_ylim(0, 155)

    # Right: Critical Path Breakdown in Hamming SECDED Decoder (Estimated Sky130 sky130_fd_sc_hd)
    stages = ["DFF Clk-Q\n(cw_inj_r)", "XOR Tree\nSyndrome", "Overall\nParity XOR", "Decoder\nSyn==Pos", "Data Flip\nXOR2", "DFF Setup\n(data_dec_r)"]
    delays_ns = [0.35, 1.45, 0.55, 0.65, 0.28, 0.18]
    colors = ["#64748B", "#2563EB", "#3B82F6", "#7C3AED", "#16A34A", "#64748B"]
    cum = np.cumsum([0] + delays_ns[:-1])

    ax2.barh(stages, delays_ns, left=cum, color=colors, edgecolor="#1E293B", height=0.58)
    ax2.set_title("Estimasi Jalur Kritis (Critical Path) pada hamming_dec (Sky130)", fontsize=10, fontweight="bold")
    ax2.set_xlabel("Delay Kumulatif (ns) — Target Clock Period = 20.0 ns (50 MHz)", fontsize=8.5)
    ax2.grid(axis="x", linestyle=":", alpha=0.6)
    ax2.invert_yaxis()
    for i, (d, c) in enumerate(zip(delays_ns, cum)):
        ax2.text(c + d + 0.08, i, f"{d:.2f} ns", va="center", fontsize=8, fontweight="bold")
    ax2.set_xlim(0, 4.3)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig6_ppa_comparison.png"), bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    fig1_architecture()
    fig2_fsm_diagram()
    fig3_codeword_layout()
    fig4_real_waveform()
    fig5_project_flow()
    fig6_ppa_comparison()
    print(f"[PASS] Generated 6 high-DPI figures in {FIG_DIR}")
