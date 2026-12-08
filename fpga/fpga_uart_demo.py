#!/usr/bin/env python3
"""
Live FPGA Demo Host Script over UART (115200 8N1)
Sends 16-bit hexadecimal words to hamming_core on the FPGA board,
receives the 3-byte status/syndrome/data reply, and displays results.

Usage:
  python fpga_uart_demo.py --port COM3 --baud 115200
  python fpga_uart_demo.py --port /dev/ttyUSB0 --demo
"""

import argparse
import sys

try:
    import serial
except ImportError:
    serial = None

STATUS_NAMES = {
    0: "OK (0-bit error)",
    1: "CORRECTED (1-bit error auto-corrected)",
    2: "UNCORRECTABLE (2-bit error detected!)",
    3: "RESERVED",
}


def send_word(ser, word: int):
    tx_bytes = bytes([(word >> 8) & 0xFF, word & 0xFF])
    ser.write(tx_bytes)
    resp = ser.read(3)
    if len(resp) != 3:
        print(f"[TIMEOUT] Sent 0x{word:04X}, received {len(resp)} bytes.")
        return
    status = (resp[0] >> 6) & 0x03
    syndrome = resp[0] & 0x1F
    rx_word = (resp[1] << 8) | resp[2]
    match_str = "MATCH" if rx_word == word else "MISMATCH (2-bit corrupt)"
    print(
        f"TX=0x{word:04X} -> RX=0x{rx_word:04X} [{match_str}] | "
        f"Status={status} ({STATUS_NAMES[status]}) | Syndrome={syndrome:2d}"
    )


def main():
    parser = argparse.ArgumentParser(description="Hamming SECDED (22,16) FPGA UART Demo")
    parser.add_argument("--port", required=True, help="Serial port (e.g., COM3 or /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default: 115200)")
    parser.add_argument("--demo", action="store_true", help="Run automated demo sequence")
    args = parser.parse_args()

    if serial is None:
        print("Error: pyserial not installed. Run: pip install pyserial")
        sys.exit(1)

    with serial.Serial(args.port, args.baud, timeout=1.0) as ser:
        print(f"Connected to {args.port} at {args.baud} baud 8N1.")
        if args.demo:
            for word in [0xABCD, 0x1234, 0xCAFE, 0xBEEF, 0x0000, 0xFFFF]:
                send_word(ser, word)
        else:
            print("Enter 16-bit hex word (e.g. ABCD) or 'q' to quit:")
            while True:
                raw = input("> ").strip()
                if raw.lower() in ("q", "quit", "exit"):
                    break
                try:
                    word = int(raw, 16) & 0xFFFF
                    send_word(ser, word)
                except ValueError:
                    print("Invalid hex input. Example: ABCD")


if __name__ == "__main__":
    main()
