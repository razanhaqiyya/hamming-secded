#!/usr/bin/env python3
"""
Generate self-checking test vectors from the Python golden model
for SystemVerilog testbenches (tb_hamming.sv, tb_core.sv, tb_detect_only.sv).
"""

import os
from golden_model import (
    encode_secded,
    decode_secded,
    LFSRInjectorModel,
    encode_parity_only,
    decode_parity_only,
)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def gen_encoder_vectors():
    """All 65,536 possible 16-bit inputs -> 22-bit codewords."""
    path = os.path.join(OUT_DIR, "vec_enc.hex")
    with open(path, "w") as f:
        for data in range(65536):
            cw = encode_secded(data)
            f.write(f"{data:04X} {cw:06X}\n")
    print(f"Generated {path}: 65,536 vectors")


def gen_decoder_vectors():
    """
    Comprehensive decoder vectors:
      - 64 representative words x (1 no-error + 22 1-bit + 231 2-bit) = 16,256 vectors
      - Plus explicit boundary & worked example (0xABCD)
    Format: CW(6 hex)_DATA(4 hex)_STATUS(1 hex)_SYNDROME(2 hex)
    """
    words = [0x0000, 0xFFFF, 0xAAAA, 0x5555, 0xABCD, 0x1234, 0x8001, 0x7FFE]
    # Add 56 pseudo-random words across the 16-bit space -> total 64 words
    x = 0x1357
    while len(words) < 64:
        x = ((x * 1103515245 + 12345) >> 16) & 0xFFFF
        if x not in words:
            words.append(x)

    path = os.path.join(OUT_DIR, "vec_dec.hex")
    count = 0
    with open(path, "w") as f:
        for w in words:
            cw = encode_secded(w)
            # 0-bit error
            d, st, syn = decode_secded(cw)
            f.write(f"{cw:06X} {d:04X} {st:01X} {syn:02X}\n")
            count += 1
            # All 22 1-bit errors
            for i in range(22):
                cw1 = cw ^ (1 << i)
                d, st, syn = decode_secded(cw1)
                f.write(f"{cw1:06X} {d:04X} {st:01X} {syn:02X}\n")
                count += 1
            # All 231 2-bit errors
            for i in range(22):
                for j in range(i + 1, 22):
                    cw2 = cw ^ (1 << i) ^ (1 << j)
                    d, st, syn = decode_secded(cw2)
                    f.write(f"{cw2:06X} {d:04X} {st:01X} {syn:02X}\n")
                    count += 1
    print(f"Generated {path}: {count:,} vectors")


def gen_core_vectors():
    """
    End-to-end hamming_core transaction vectors matching RTL LFSRInjectorModel.
    Covers modes 0 (OK), 1 (1-bit CORRECTED), 2 (2-bit UNCORRECTABLE), 3 (2-bit UNCORRECTABLE).
    Format: MODE(1 hex)_DATA_IN(4 hex)_EXP_DATA(4 hex)_EXP_STATUS(1 hex)_EXP_SYN(2 hex)
    """
    injector = LFSRInjectorModel(seed=0xACE1)
    test_cases = [
        (0, 0xABCD),
        (1, 0xABCD),
        (2, 0xABCD),
        (0, 0x0000),
        (1, 0x0000),
        (2, 0x0000),
        (0, 0xFFFF),
        (1, 0xFFFF),
        (2, 0xFFFF),
        (1, 0x1234),
        (1, 0x5A5A),
        (2, 0xA5A5),
        (0, 0xCAFE),
        (1, 0xBEEF),
        (2, 0xDEAD),
        (3, 0x7777),
    ]
    # Add 16 more transactions cycling through modes
    for idx in range(16):
        mode = idx % 3
        data = ((idx * 0x1F3D) + 0x0421) & 0xFFFF
        test_cases.append((mode, data))

    path = os.path.join(OUT_DIR, "vec_core.hex")
    with open(path, "w") as f:
        for mode, data in test_cases:
            cw = encode_secded(data)
            cw_inj, _, _ = injector.step_and_inject(cw, mode)
            exp_data, exp_status, exp_syn = decode_secded(cw_inj)
            f.write(f"{mode:01X} {data:04X} {exp_data:04X} {exp_status:01X} {exp_syn:02X}\n")
    print(f"Generated {path}: {len(test_cases)} transactions")


if __name__ == "__main__":
    gen_encoder_vectors()
    gen_decoder_vectors()
    gen_core_vectors()
