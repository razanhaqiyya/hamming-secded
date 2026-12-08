#!/usr/bin/env python3
"""
LibreLane Log & Metrics Parser for ACK3DAB3 Bab VI Analysis
Reads final/metrics.json (or Yosys/OpenSTA/OpenROAD reports) from librelane/runs/
and prints a formatted Markdown comparison table for Bab VI.
"""

import glob
import json
import os
import sys


def find_latest_metrics(run_root: str):
    pattern = os.path.join(run_root, "runs", "*", "final", "metrics.json")
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


def load_summary(metrics_path: str):
    with open(metrics_path, "r") as f:
        m = json.load(f)
    return {
        "stdcell_count": m.get("design__instance__count__stdcell", "N/A"),
        "ff_count": m.get("design__instance__count__class:sequential_cell", "N/A"),
        "comb_area_um2": m.get("design__instance__area__stdcell", "N/A"),
        "core_area_um2": m.get("design__core__area", "N/A"),
        "die_area_um2": m.get("design__die__area", "N/A"),
        "utilization_pct": m.get("design__instance__utilization", "N/A"),
        "wns_ns": m.get("timing__setup__wns__corner:nom_tt_025C_1v80", m.get("timing__setup__wns", "N/A")),
        "tns_ns": m.get("timing__setup__tns__corner:nom_tt_025C_1v80", m.get("timing__setup__tns", "N/A")),
        "hold_wns_ns": m.get("timing__hold__wns__corner:nom_tt_025C_1v80", m.get("timing__hold__wns", "N/A")),
        "power_total_w": m.get("power__total", "N/A"),
        "wirelength_um": m.get("route__wirelength", "N/A"),
        "magic_drc": m.get("magic__drc_error__count", "N/A"),
        "klayout_drc": m.get("klayout__drc_error__count", "N/A"),
        "lvs_errors": m.get("design__lvs_error__count", "N/A"),
        "antenna_violations": m.get("route__antenna_violation__count", "N/A"),
    }


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    m_path = find_latest_metrics(base)
    if not m_path:
        print("[INFO] Belum ditemukan librelane/runs/*/final/metrics.json.")
        print("       Jalankan: librelane --dockerized config.json terlebih dahulu.")
        sys.exit(0)

    s = load_summary(m_path)
    print(f"=== LibreLane Metrics Summary ({m_path}) ===")
    print("| Metrik | Nilai |")
    print("|---|---|")
    for k, v in s.items():
        print(f"| `{k}` | {v} |")


if __name__ == "__main__":
    main()
