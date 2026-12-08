#!/usr/bin/env python3
"""
Golden Model for Hamming SECDED (22,16) Link with Error Injector
Course: ACK3DAB3 - Aplikasi Sistem Digital (Telkom University)
Theme 02: Data Integrity & Error Coding

Codeword layout cw[21:0]:
  Pos 0      : Overall even parity (XOR of bits 1..21)
  Pos 1,2,4,8,16 : Hamming parity bits p1, p2, p4, p8, p16
  Pos 3      : D0
  Pos 5..7   : D1..D3
  Pos 9..15  : D4..D10
  Pos 17..21 : D11..D15
"""

import sys
import time
from typing import Tuple

# Status codes matching RTL
STATUS_OK = 0
STATUS_CORRECTED = 1
STATUS_UNCORRECTABLE = 2

# Data bit index (0..15) -> codeword bit position (0..21)
DATA_POSITIONS = [3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21]
PARITY_POSITIONS = [1, 2, 4, 8, 16]


def popcount_parity(val: int) -> int:
    """Return XOR of all bits in val (1 if odd number of 1s, 0 if even)."""
    return val.bit_count() & 1


def encode_secded(data: int) -> int:
    """Encode 16-bit data into 22-bit Hamming SECDED (22,16) codeword."""
    if not (0 <= data <= 0xFFFF):
        raise ValueError(f"Data out of 16-bit range: {data:#x}")

    cw = 0
    # Place data bits
    for d_idx, pos in enumerate(DATA_POSITIONS):
        if (data >> d_idx) & 1:
            cw |= (1 << pos)

    # Compute Hamming parity bits p1, p2, p4, p8, p16
    for p_pos in PARITY_POSITIONS:
        p_val = 0
        for pos in range(1, 22):
            if (pos & p_pos) and ((cw >> pos) & 1):
                p_val ^= 1
        if p_val:
            cw |= (1 << p_pos)

    # Compute overall even parity at position 0 (XOR of bits 1..21)
    overall = popcount_parity(cw >> 1)
    cw |= overall

    return cw


def decode_secded(cw: int) -> Tuple[int, int, int]:
    """
    Decode 22-bit Hamming SECDED (22,16) codeword.
    Returns (data_16bit, status, syndrome).
      status: 0 = OK, 1 = CORRECTED, 2 = UNCORRECTABLE
    """
    if not (0 <= cw <= 0x3FFFFF):
        raise ValueError(f"Codeword out of 22-bit range: {cw:#x}")

    # Compute 5-bit syndrome
    syndrome = 0
    for bit_idx, p_pos in enumerate(PARITY_POSITIONS):
        s_bit = 0
        for pos in range(1, 22):
            if (pos & p_pos) and ((cw >> pos) & 1):
                s_bit ^= 1
        if s_bit:
            syndrome |= (1 << bit_idx)

    # Overall parity across all 22 bits
    overall = popcount_parity(cw)

    cw_corr = cw
    if syndrome == 0 and overall == 0:
        status = STATUS_OK
    elif syndrome == 0 and overall == 1:
        # Error in overall parity bit (pos 0) only
        status = STATUS_CORRECTED
        cw_corr = cw ^ 1
    elif 1 <= syndrome <= 21 and overall == 1:
        # Single-bit error at position = syndrome
        status = STATUS_CORRECTED
        cw_corr = cw ^ (1 << syndrome)
    else:
        # Double-bit error (syndrome != 0, overall == 0)
        # or 3+ bit error (syndrome > 21, overall == 1)
        status = STATUS_UNCORRECTABLE

    # Extract 16-bit data from corrected codeword
    data = 0
    for d_idx, pos in enumerate(DATA_POSITIONS):
        if (cw_corr >> pos) & 1:
            data |= (1 << d_idx)

    return data, status, syndrome


def inject_error(cw: int, mode: int, pos1: int = 0, pos2: int = 1) -> int:
    """Inject 0, 1, or 2 bit errors into a 22-bit codeword."""
    if mode == 0:
        return cw
    elif mode == 1:
        return cw ^ (1 << (pos1 % 22))
    else:
        p1 = pos1 % 22
        p2 = pos2 % 22
        if p2 == p1:
            p2 = (p1 + 1) % 22
        return cw ^ (1 << p1) ^ (1 << p2)


class LFSRInjectorModel:
    """Bit-accurate Python model of RTL error_injector.sv (16-bit Galois LFSR)."""

    def __init__(self, seed: int = 0xACE1):
        self.lfsr = seed & 0xFFFF

    def peek_positions(self) -> Tuple[int, int]:
        raw1 = self.lfsr & 0x1F
        pos1 = raw1 - 22 if raw1 >= 22 else raw1

        raw_off = (self.lfsr >> 5) & 0x1F
        off_mod = raw_off - 21 if raw_off >= 21 else raw_off
        offset = off_mod + 1  # guaranteed 1..21

        pos2_sum = pos1 + offset
        pos2 = pos2_sum - 22 if pos2_sum >= 22 else pos2_sum
        return pos1, pos2

    def step_and_inject(self, cw: int, mode: int) -> Tuple[int, int, int]:
        pos1, pos2 = self.peek_positions()
        out_cw = inject_error(cw, mode, pos1, pos2)
        # Advance 16-bit maximal-length Galois LFSR: x^16 + x^14 + x^13 + x^11 + 1 (0xB400)
        lsb = self.lfsr & 1
        self.lfsr >>= 1
        if lsb:
            self.lfsr ^= 0xB400
        return out_cw, pos1, pos2


def encode_parity_only(data: int) -> int:
    """Detect-only baseline: 16-bit data + 1-bit overall even parity -> 17-bit codeword."""
    p = popcount_parity(data)
    return ((data & 0xFFFF) << 1) | p


def decode_parity_only(cw17: int) -> Tuple[int, int]:
    """Decode 17-bit parity codeword. Returns (data_16bit, status: 0=OK, 2=ERROR)."""
    err = popcount_parity(cw17 & 0x1FFFF)
    data = (cw17 >> 1) & 0xFFFF
    status = STATUS_UNCORRECTABLE if err else STATUS_OK
    return data, status


def run_self_test(exhaustive_2bit: bool = False) -> None:
    """Verify worked example from specification plus exhaustive tests."""
    # 1. Specification worked example: 0xABCD -> 0x2B78CA
    data_ex = 0xABCD
    cw_ex = encode_secded(data_ex)
    assert cw_ex == 0x2B78CA, f"Example mismatch: got {cw_ex:#x}, expected 0x2B78CA"

    d0, s0, syn0 = decode_secded(cw_ex)
    assert (d0, s0, syn0) == (0xABCD, STATUS_OK, 0)

    d1, s1, syn1 = decode_secded(cw_ex ^ (1 << 9))
    assert (d1, s1, syn1) == (0xABCD, STATUS_CORRECTED, 9)

    d2, s2, syn2 = decode_secded(cw_ex ^ (1 << 9) ^ (1 << 14))
    assert (s2, syn2) == (STATUS_UNCORRECTABLE, 9 ^ 14)

    d3, s3, syn3 = decode_secded(cw_ex ^ (1 << 0))
    assert (d3, s3, syn3) == (0xABCD, STATUS_CORRECTED, 0)

    print("[PASS] Worked example 0xABCD -> 0x2B78CA verified (0-bit, bit-9, bit-9&14, bit-0).")

    # 2. Exhaustive 0-bit and 1-bit error check across all 65,536 words
    t0 = time.time()
    total_1bit = 0
    for word in range(65536):
        cw = encode_secded(word)
        d, st, syn = decode_secded(cw)
        assert d == word and st == STATUS_OK and syn == 0
        for pos in range(22):
            d1, st1, syn1 = decode_secded(cw ^ (1 << pos))
            assert d1 == word and st1 == STATUS_CORRECTED and syn1 == pos
            total_1bit += 1
    t1 = time.time()
    print(f"[PASS] Exhaustive 0-bit (65,536) & 1-bit ({total_1bit:,}) verified in {t1 - t0:.2f}s.")

    # 3. Exhaustive 2-bit error check (all 231 pairs per word for sample or all 65,536 words)
    words_2bit = range(65536) if exhaustive_2bit else range(0, 65536, 16)
    total_2bit = 0
    t2 = time.time()
    for word in words_2bit:
        cw = encode_secded(word)
        for i in range(22):
            cw_i = cw ^ (1 << i)
            for j in range(i + 1, 22):
                _, st2, _ = decode_secded(cw_i ^ (1 << j))
                assert st2 == STATUS_UNCORRECTABLE, f"Missed 2-bit error word={word:#x} ({i},{j})"
                total_2bit += 1
    t3 = time.time()
    scope = "EXHAUSTIVE all 65,536 words" if exhaustive_2bit else "4,096 words (stride 16)"
    print(f"[PASS] 2-bit error detection ({total_2bit:,} cases, {scope}) verified in {t3 - t2:.2f}s.")


if __name__ == "__main__":
    full = "--exhaustive" in sys.argv
    run_self_test(exhaustive_2bit=full)
