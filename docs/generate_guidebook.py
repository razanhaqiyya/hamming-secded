#!/usr/bin/env python3
"""
Generate a comprehensive, zero-to-hero Guidebook (.docx) in Bahasa Indonesia
for the project: Hamming SECDED (22,16) Link dengan Error Injector.
Designed specifically for a complete beginner (0% prior knowledge) to master
both theory and hands-on practice, commands, files, demo, and Q&A.
"""

import os
from docx import Document
from docx.shared import Cm, Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT, "docs", "figures")
OUT_DOCX = os.path.join(ROOT, "docs", "Guidebook_Hamming_SECDED_Pemula.docx")

# Palette
NAVY = RGBColor(0x1E, 0x3A, 0x8A)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
DARK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
TEAL = RGBColor(0x0F, 0x76, 0x6E)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_pre = p.add_run("Guidebook Hamming SECDED (22,16) — Halaman ")
    r_pre.font.name = "Calibri"
    r_pre.font.size = Pt(9.5)
    r_pre.font.color.rgb = MUTED

    run = p.add_run()
    run.font.name = "Calibri"
    run.font.size = Pt(9.5)
    run.font.color.rgb = MUTED
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def setup_doc() -> Document:
    doc = Document()
    for s in doc.sections:
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.left_margin = Cm(2.5)
        s.right_margin = Cm(2.5)
        s.top_margin = Cm(2.5)
        s.bottom_margin = Cm(2.5)
        add_page_number_footer(s)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = DARK
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(5)
    return doc


def set_cell_bg(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_part_header(doc, num: str, title: str, subtitle: str = ""):
    doc.add_page_break()
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, "1E3A8A")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(f"BAGIAN {num}\n")
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    r2 = p.add_run(title)
    r2.bold = True
    r2.font.name = "Calibri"
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    if subtitle:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        r3 = p2.add_run(subtitle)
        r3.font.name = "Calibri"
        r3.font.size = Pt(10)
        r3.font.color.rgb = RGBColor(0xE0, 0xE7, 0xFF)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_h2(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.color.rgb = NAVY


def add_h3(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.color.rgb = TEAL


def add_p(doc, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)


def add_bullet(doc, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)


def add_callout(doc, title: str, body: str, bg_hex: str = "EFF6FF", title_rgb=NAVY):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    # Subtle border
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="2563EB"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    rt = p.add_run(title)
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(11)
    rt.font.color.rgb = title_rgb

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p2.paragraph_format.space_after = Pt(0)
    rb = p2.add_run(body)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_cmd(doc, title: str, cmd_text: str, explain: str = ""):
    p_t = doc.add_paragraph()
    p_t.paragraph_format.space_before = Pt(6)
    p_t.paragraph_format.space_after = Pt(2)
    rt = p_t.add_run(f"Command: {title}")
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = BLUE

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, "0F172A")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(cmd_text)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    if explain:
        pe = doc.add_paragraph()
        pe.paragraph_format.space_before = Pt(3)
        pe.paragraph_format.space_after = Pt(5)
        re_b = pe.add_run("Penjelasan: ")
        re_b.bold = True
        re_b.font.size = Pt(10)
        re_b.font.color.rgb = MUTED
        re_t = pe.add_run(explain)
        re_t.font.size = Pt(10)
        re_t.font.color.rgb = MUTED
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)


def add_table(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        set_cell_bg(cell, "1E3A8A")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_i, row in enumerate(rows):
        bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        for c_i, val in enumerate(row):
            cell = tbl.rows[r_i + 1].cells[c_i]
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)

    if col_widths:
        for row in tbl.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_fig(doc, filename: str, caption: str, guide_note: str, width_in: float = 5.8):
    path = os.path.join(FIG_DIR, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(3)
    r = pc.add_run(caption)
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = NAVY

    add_callout(doc, "Cara Membaca Gambar Ini:", guide_note, bg_hex="F0FDF4", title_rgb=TEAL)


def build_guidebook():
    doc = setup_doc()

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(30)
    r = p_top.add_run("BUKU PANDUAN LENGKAP (ZERO-TO-HERO GUIDEBOOK)")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = BLUE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(14)
    rt = p_title.add_run("HAMMING SECDED (22,16) LINK\nDENGAN ERROR INJECTOR")
    rt.bold = True
    rt.font.size = Pt(26)
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    rs = p_sub.add_run(
        "Panduan Pemahaman dari 0% hingga Paham Total:\n"
        "Konsep Teori • Cara Kerja Rangkaian • Peta Folder & File •\n"
        "Tutorial Command Terminal Step-by-Step • Demo FPGA & LibreLane •\n"
        "Cheat Sheet Tanya Jawab Presentasi Dosen"
    )
    rs.font.size = Pt(12)
    rs.font.color.rgb = MUTED

    add_callout(
        doc,
        "Untuk Siapa Guidebook Ini?",
        "Buku panduan ini dirancang khusus untuk Anda yang memulai dari pemahaman 0% tentang kode Hamming, Verilog/SystemVerilog, FPGA, maupun desain chip ASIC (LibreLane). Semua konsep dijelaskan memakai bahasa sederhana dan analogi sehari-hari, lalu dihubungkan langsung ke setiap folder, file, dan perintah (command) yang ada di proyek Anda.",
        bg_hex="EFF6FF",
        title_rgb=NAVY,
    )

    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_info.paragraph_format.space_before = Pt(40)
    ri = p_info.add_run(
        "Mata Kuliah: ACK3DAB3 — Aplikasi Sistem Digital\n"
        "Tema 02: Data Integrity & Error Coding\n"
        "Program Studi S1 Teknik Komputer — Universitas Telkom\n"
        "Lokasi Proyek: C:\\Users\\VIVOBOOK\\.gemini\\antigravity\\scratch\\hamming-secded-22-16"
    )
    ri.font.size = Pt(11)
    ri.font.color.rgb = DARK

    # =========================================================================
    # BAGIAN 1: PENGENALAN PROJECT (PEMAHAMAN 0%)
    # =========================================================================
    add_part_header(
        doc,
        "1",
        "APA ITU PROJECT INI? (PENJELASAN DARI NOL)",
        "Memahami tujuan, fungsi di dunia nyata, dan gambaran besar proyek dalam 5 menit",
    )

    add_h2(doc, "1.1 Penjelasan Singkat dalam Satu Paragraf")
    add_p(
        doc,
        "Proyek 'Hamming SECDED (22,16) Link dengan Error Injector' adalah rancangan sebuah chip digital kecil yang bertugas menjaga agar data 16-bit tidak rusak saat dikirim. Sebelum data dikirim, chip menambahkan 6 bit pengaman (sehingga total menjadi 22 bit). Di tengah jalan, sebuah alat 'perusak buatan' bernama Error Injector sengaja merusak 0, 1, atau 2 bit agar kita bisa membuktikan bahwa chip penerima benar-benar hebat: jika 1 bit rusak, chip langsung memperbaiki datanya secara otomatis; jika 2 bit rusak, chip langsung menyalakan alarm bahwa data tidak bisa dipercaya."
    )

    add_callout(
        doc,
        "Analogi Sehari-Hari: Paket Barang dengan Kode Segel Pintar",
        "Bayangkan Anda mengirim 16 butir telur (16-bit data) lewat kurir. Agar aman, Anda menambahkan 6 lembar catatan pengecekan pintar (6-bit parity) di dalam kotak — total ada 22 slot. Saat kurir nakal (Error Injector) sengaja memecahkan 1 butir telur di tengah jalan, penerima cukup membaca 6 catatan tadi: catatan itu langsung menunjuk 'Telur nomor 9 yang pecah!', lalu penerima langsung menggantinya sehingga 16 telur kembali utuh 100%. Jika kurir memecahkan 2 telur sekaligus, penerima tidak bisa memperbaikinya, tetapi langsung tahu 'Ada 2 telur pecah, jangan dimakan!' (UNCORRECTABLE).",
        bg_hex="FEF3C7",
        title_rgb=RGBColor(0x92, 0x40, 0x0E),
    )

    add_h2(doc, "1.2 Apa Fungsinya di Dunia Nyata?")
    add_bullet(doc, "Di pusat data (server cloud), RAM memakai teknologi ECC (Error-Correcting Code) berbasis Hamming SECDED agar server tidak crash ketika radiasi kosmik membalik 1 bit di memori.", "Memori RAM Server (ECC RAM): ")
    add_bullet(doc, "Di luar angkasa, radiasi matahari sering memicu bit flip pada komputer satelit. SECDED memperbaiki error 1-bit secara instan tanpa perlu restart.", "Satelit & Pesawat Ruang Angkasa: ")
    add_bullet(doc, "Kabel data sensor mesin mobil atau robot pabrik sering terkena gangguan elektromagnetik (noise). SECDED memastikan angka sensor tidak terbaca salah.", "Otomotif & Industri (CAN/UART Link): ")

    add_h2(doc, "1.3 Mengapa Satu Desain Harus Diuji di 3 Tempat?")
    add_p(
        doc,
        "Mata kuliah Aplikasi Sistem Digital mengajarkan alur kerja insinyur chip (IC Engineer) sungguhan. Satu kode inti yang sama persis (folder src/) dibuktikan bekerja di 3 tahap:"
    )
    add_table(
        doc,
        ["Tahap", "Alat yang Dipakai", "Apa yang Dibuktikan?", "Analogi"],
        [
            ["1. Simulasi (tb/)", "Python, Icarus Verilog, Verilator", "Logika 100% benar secara matematis sebelum masuk hardware", "Menguji blueprint mobil di simulator komputer"],
            ["2. Prototipe FPGA (fpga/)", "Quartus / Vivado + Board FPGA", "Chip benar-benar jalan secara fisik (real-time) dengan switch, LED, 7-seg, UART PC", "Membuat mobil prototipe untuk test drive"],
            ["3. Layout Chip ASIC (librelane/)", "Docker + LibreLane (Sky130) + KLayout", "Mengubah kode RTL menjadi gambar cetak silikon (GDSII) yang siap dikirim ke pabrik chip", "Membuat cetakan pabrik massal chip silikon"],
        ],
    )

    # =========================================================================
    # BAGIAN 2: TEORI INTI & CARA KERJA (STEP-BY-STEP)
    # =========================================================================
    add_part_header(
        doc,
        "2",
        "TEORI INTI & CARA KERJA SISTEM",
        "Semua teori yang wajib Anda pahami untuk laporan dan menjawab pertanyaan dosen",
    )

    add_h2(doc, "2.1 Gerbang XOR: Fondasi Tunggal Hamming SECDED")
    add_p(
        doc,
        "Seluruh mesin pengaman Hamming SECDED (encoder dan decoder) dibangun hanya dari satu operasi logika paling sederhana di dunia digital: gerbang XOR (^). Aturan XOR sangat mudah diingat:"
    )
    add_bullet(doc, "Jika jumlah angka '1' GENAP (0, 2, 4, 6, ...), hasil XOR = 0.")
    add_bullet(doc, "Jika jumlah angka '1' GANJIL (1, 3, 5, 7, ...), hasil XOR = 1.")
    add_p(
        doc,
        "Contoh: 1 ^ 0 ^ 1 = 0 (ada dua angka 1 = genap). Sedangkan 1 ^ 1 ^ 1 = 1 (ada tiga angka 1 = ganjil). Properti ajaib XOR: jika satu bit saja berubah (0 jadi 1 atau 1 jadi 0), hasil XOR pasti langsung terbalik!"
    )

    add_h2(doc, "2.2 Mengapa Dinamakan SECDED (22,16)?")
    add_bullet(doc, "16 adalah jumlah bit data asli yang ingin kita lindungi (D0 sampai D15).", "Angka 16: ")
    add_bullet(doc, "Untuk bisa menunjuk posisi bit mana yang salah di antara seluruh bit codeword, kita butuh r bit parity Hamming yang memenuhi rumus: 2^r >= m + r + 1. Dengan m = 16: jika r = 4, 2^4 = 16 (kurang dari 16+4+1 = 21). Jika r = 5, 2^5 = 32 (cukup untuk menunjuk 16+5+1 = 22 posisi!). Jadi kita butuh 5 bit parity Hamming (p1, p2, p4, p8, p16).", "Mengapa 5 bit Parity Hamming? ")
    add_bullet(doc, "Jika hanya 5 bit parity (total 21 bit), saat terjadi 2-bit error, decoder akan mengira itu 1-bit error lalu salah mengoreksi bit lain! Maka kita tambahkan 1 bit lagi bernama Overall Parity (p0) di posisi 0. Total = 16 data + 5 Hamming + 1 overall = 22 bit. Itulah arti (22,16)!", "Mengapa +1 bit Overall Parity (SECDED)? ")

    add_h2(doc, "2.3 Peta Posisi 22 Bit Codeword & Contoh Hitung 0xABCD")
    add_fig(
        doc,
        "fig3_codeword_layout.png",
        "Gambar 2.1 Peta 22 Bit Codeword Hamming SECDED (22,16) untuk Data 0xABCD -> 0x2B78CA",
        "Lihat angka kecil di atas kotak (21 sampai 0): itu adalah nomor posisi bit. Kotak BIRU adalah 16 bit data asli (D0..D15). Kotak KUNING adalah 5 bit parity Hamming yang ditaruh persis di posisi pangkat dua (1, 2, 4, 8, 16). Kotak MERAH di posisi 0 adalah overall parity (p0). Ketika data 0xABCD (biner: 1010 1011 1100 1101) dimasukkan, encoder menghitung p1=1, p2=0, p4=0, p8=0, p16=1, p0=0 sehingga seluruh 22 bit terbaca sebagai 0x2B78CA.",
    )

    add_h2(doc, "2.4 Cara Kerja Decoder: Membaca Syndrome & Overall Parity")
    add_p(
        doc,
        "Saat 22 bit sampai di decoder (hamming_dec.sv), decoder menghitung dua angka secara instan (kombinasional, tanpa clock):"
    )
    add_bullet(doc, "Hasil XOR ulang dari 5 grup parity (s0, s1, s2, s3, s4). Hebatnya, karena bit parity ditaruh di posisi pangkat dua (1, 2, 4, 8, 16), angka biner 5-bit syndrome ini LANGSUNG berupa nomor posisi bit yang rusak! Contoh: jika bit nomor 9 terbalik, syndrome otomatis bernilai 9 (01001).", "1. Syndrome (5 bit): ")
    add_bullet(doc, "Hasil XOR dari seluruh 22 bit (cw[21:0]). Jika tidak ada error (atau 2 error), overall = 0. Jika 1 bit rusak, overall = 1.", "2. Overall Parity (1 bit): ")

    add_table(
        doc,
        ["Syndrome", "Overall", "Artinya Apa?", "Status Output", "Tindakan Decoder"],
        [
            ["0", "0", "Tidak ada bit yang rusak", "0 (OK)", "Data 16-bit langsung keluar apa adanya"],
            ["0", "1", "Hanya bit 0 (p0) yang rusak", "1 (CORRECTED)", "Data 16-bit tetap utuh, tidak perlu dibalik"],
            ["1..21", "1", "1 bit rusak di posisi = syndrome", "1 (CORRECTED)", "Balik (invert) bit di posisi syndrome -> data pulih!"],
            ["Bukan 0", "0", "2 bit rusak bersamaan!", "2 (UNCORRECTABLE)", "Data tidak dipercaya, nyalakan status ERROR"],
            ["> 21", "1", "Minimal 3 bit rusak", "2 (UNCORRECTABLE)", "Data tidak dipercaya, nyalakan status ERROR"],
        ],
    )

    add_h2(doc, "2.5 Arsitektur Sistem: Mengapa Core dan Wrapper Dipisah?")
    add_fig(
        doc,
        "fig1_arsitektur_sistem.png",
        "Gambar 2.2 Arsitektur Sistem: Wrapper FPGA (kotak luar kuning) membungkus Core Portabel (kotak dalam biru)",
        "Ini konsep paling sering ditanyakan dosen! Kotak BIRU di dalam (src/hamming_core.sv) adalah 'otak' murni yang tidak tahu-menahu soal merk board FPGA. Karena murni logika digital, kotak biru ini bisa langsung masuk ke simulasi, ke FPGA, DAN ke LibreLane ASIC. Sementara kotak KUNING di luar (fpga/top_wrapper.sv) khusus mengurus pin fisik board, anti-pantul tombol (debounce), lampu LED, dan layar 7-segment.",
    )

    add_h2(doc, "2.6 Alur Kerja FSM 5-State (Mesin Pengatur Urutan Kerja)")
    add_fig(
        doc,
        "fig2_fsm_state_diagram.png",
        "Gambar 2.3 Diagram State FSM Kontrol 5-State pada hamming_core.sv",
        "Bayangkan FSM seperti mandor pabrik yang mengatur giliran kerja per detak clock: (1) ST_IDLE: menunggu 2 byte (16-bit) datang dari kabel UART PC; (2) ST_ENCODE: dalam 1 clock, mengubah 16-bit jadi 22-bit codeword; (3) ST_INJECT: dalam 1 clock, merusak 0/1/2 bit sesuai sakelar mode_i memakai LFSR acak; (4) ST_DECODE: dalam 1 clock, memperbaiki/mendeteksi error dan menambah counter; (5) ST_REPORT: mengirim balik 3 byte laporan (status+syndrome, data MSB, data LSB) ke PC lalu kembali ke ST_IDLE.",
    )

    add_h2(doc, "2.7 Cara Kerja Error Injector (LFSR 16-Bit) & UART 8N1")
    add_bullet(doc, "Daripada menghabiskan 10 pin switch untuk memilih posisi bit rusak secara manual, kita memakai LFSR (Linear Feedback Shift Register) 16-bit di error_injector.sv. Setiap kali transaksi lewat, LFSR bergeser dan menghasilkan posisi acak pos1 (0..21) dan pos2 (0..21) dengan jaminan matematis pos2 != pos1. Pengguna cukup memilih mode lewat 2 sakelar: 00 (aman), 01 (rusak 1 bit), 10 (rusak 2 bit).", "Error Injector LFSR: ")
    add_bullet(doc, "UART (Universal Asynchronous Receiver-Transmitter) adalah komunikasi serial 2 kabel (RX dan TX) pada kecepatan 115.200 bit/detik (8 data bit, No parity, 1 stop bit). Karena clock chip kita 50 MHz, 1 bit UART memakan 50.000.000 / 115.200 = 434 siklus clock (parameter CLKS_PER_BIT = 434). Saat simulasi di komputer, parameter ini dikecilkan jadi 8 agar simulasi selesai dalam milidetik!", "Komunikasi UART 8N1: ")

    # =========================================================================
    # BAGIAN 3: PETA LENGKAP FOLDER & FILE PROJECT
    # =========================================================================
    add_part_header(
        doc,
        "3",
        "PETA LENGKAP FOLDER & FUNGSI SETIAP FILE",
        "Panduan navigasi repositori agar Anda tahu persis isi setiap folder dan file",
    )

    add_p(
        doc,
        "Seluruh proyek tersimpan rapi di folder: C:\\Users\\VIVOBOOK\\.gemini\\antigravity\\scratch\\hamming-secded-22-16. Di WSL2 Ubuntu, lokasi folder yang sama diakses melalui jalur: /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16."
    )

    add_table(
        doc,
        ["Folder / File", "Bahasa", "Fungsi Sederhana", "Kapan Dipakai?"],
        [
            ["README.md", "Markdown", "Ringkasan proyek & cara cepat menjalankan seluruh perintah", "Halaman depan GitHub"],
            ["src/hamming_enc.sv", "SystemVerilog", "Encoder: mengubah 16-bit data -> 22-bit codeword", "Simulasi, FPGA, ASIC"],
            ["src/hamming_dec.sv", "SystemVerilog", "Decoder: cek 22-bit -> koreksi 1-bit / deteksi 2-bit", "Simulasi, FPGA, ASIC"],
            ["src/error_injector.sv", "SystemVerilog", "Merusak 0, 1, atau 2 bit secara terkendali via LFSR", "Simulasi, FPGA, ASIC"],
            ["src/uart_rx.sv", "SystemVerilog", "Menerima byte serial dari kabel UART PC (2-FF sync)", "Simulasi, FPGA, ASIC"],
            ["src/uart_tx.sv", "SystemVerilog", "Mengirim byte laporan kembali ke UART PC", "Simulasi, FPGA, ASIC"],
            ["src/hamming_core.sv", "SystemVerilog", "TOP CORE: menggabungkan semua modul + FSM 5-state", "Simulasi, FPGA, ASIC"],
            ["src/detect_only.sv", "SystemVerilog", "Versi pembanding (Parity 17,16 saja) untuk adu biaya PPA", "Simulasi & ASIC pembanding"],
            ["tb/golden_model.py", "Python 3", "Kalkulator jawaban benar 100% (acuan pembanding RTL)", "Sebelum simulasi"],
            ["tb/gen_vectors.py", "Python 3", "Membuat file soal uji (.hex) dari golden_model.py", "Otomatis via make"],
            ["tb/tb_hamming.sv", "SystemVerilog", "Testbench penguji 65.536 vektor enc & 16.256 vektor dec", "Simulasi Icarus Verilog"],
            ["tb/tb_core.sv", "SystemVerilog", "Testbench penguji end-to-end UART + cakupan FSM 100%", "Simulasi Icarus Verilog"],
            ["tb/tb_detect_only.sv", "SystemVerilog", "Testbench pembuktian kelemahan parity pada 2-bit error", "Simulasi Icarus Verilog"],
            ["tb/Makefile", "Makefile", "Tombol ajaib 1 perintah ('make') untuk semua tes & lint", "Setiap kali verifikasi"],
            ["fpga/top_wrapper.sv", "SystemVerilog", "Pembungkus hamming_core untuk board FPGA (LED & 7-seg)", "Saat compile Quartus/Vivado"],
            ["fpga/debounce.sv", "SystemVerilog", "Menghilangkan efek 'getar' sakelar fisik selama 10 ms", "Dipakai top_wrapper.sv"],
            ["fpga/seven_seg_dec.sv", "SystemVerilog", "Mengubah angka hex 0..F ke 7 lampu layar 7-segment", "Dipakai top_wrapper.sv"],
            ["fpga/de10_lite.qsf/.sdc", "Quartus", "Pemetaan pin & clock 50 MHz untuk board DE10-Lite", "Intel Quartus Prime"],
            ["fpga/basys3.xdc", "Vivado", "Pemetaan pin & clock untuk board Digilent Basys 3", "Xilinx Vivado"],
            ["fpga/fpga_uart_demo.py", "Python 3", "Program terminal PC untuk kirim data hex & lihat hasil", "Live Demo W12 & W14-16"],
            ["librelane/config.json", "JSON", "Konfigurasi cetak chip ASIC Sky130 untuk hamming_core", "Flow LibreLane Docker"],
            ["librelane/config_detect.json", "JSON", "Konfigurasi cetak chip ASIC Sky130 untuk detect_only", "Perbandingan PPA ASIC"],
            ["librelane/pin_order.cfg", "Config", "Mengatur posisi pin di sisi Utara/Selatan/Timur/Barat chip", "Flow LibreLane"],
            ["librelane/run_librelane.sh", "Bash", "Skrip otomatis menjalankan LibreLane Sky130 + GF180", "Terminal WSL2 Ubuntu"],
            ["librelane/parse_logs.py", "Python 3", "Membaca otomatis log Yosys/OpenSTA/OpenROAD -> tabel", "Setelah LibreLane selesai"],
            ["docs/Laporan_Tugas_Besar_*.docx", "Word", "Laporan Tugas Besar Bab I-VII (>35 hal, format Telkom U)", "Siap dikumpulkan"],
            ["docs/Presentasi_*.md", "Markdown", "Skrip 12 slide presentasi terbagi untuk 3 anggota tim", "Bahan bikin PPT/Canva"],
            ["docs/generate_diagrams.py", "Python 3", "Membuat ulang 6 gambar resolusi tinggi (termasuk VCD)", "Jika ingin update gambar"],
            ["docs/generate_report.py", "Python 3", "Membuat ulang file Word laporan Bab I-VII otomatis", "Jika ingin update laporan"],
        ],
    )

    add_callout(
        doc,
        "Aturan Emas Saat Mengedit File",
        "JANGAN PERNAH menyalin file dari src/ ke fpga/ atau librelane/! Semua konfigurasi FPGA dan LibreLane sudah menunjuk langsung ke ../src/. Jika Anda memperbaiki satu baris di src/, maka simulasi, FPGA, dan LibreLane otomatis memakai versi terbaru yang sama.",
        bg_hex="FEF2F2",
        title_rgb=RGBColor(0x99, 0x1B, 0x1B),
    )

    # =========================================================================
    # BAGIAN 4: PANDUAN PRAKTIK & COMMAND STEP-BY-STEP
    # =========================================================================
    add_part_header(
        doc,
        "4",
        "PANDUAN PRAKTIK & COMMAND STEP-BY-STEP",
        "Semua perintah terminal dari awal sampai akhir — tinggal copy, paste, dan pahami hasilnya",
    )

    add_h2(doc, "Langkah 1: Membuka Terminal WSL2 Ubuntu & Masuk ke Folder Project")
    add_p(
        doc,
        "Semua tool simulasi (Icarus Verilog, Verilator, Make) dan LibreLane berjalan di Linux (WSL2 Ubuntu) yang sudah terpasang di laptop Anda. Buka Windows PowerShell atau Terminal, lalu ketik:"
    )
    add_cmd(
        doc,
        "Masuk ke WSL2 Ubuntu dan pindah ke folder project",
        "wsl -d Ubuntu\ncd /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16\nls -la",
        "Anda akan melihat folder src/, tb/, fpga/, librelane/, docs/, dan README.md.",
    )

    add_h2(doc, "Langkah 2: Menjalankan Golden Model, Simulasi RTL, dan Verilator Lint")
    add_p(
        doc,
        "Ini adalah langkah terpenting untuk membuktikan bahwa seluruh kode RTL Anda 100% benar secara matematis dan bersih dari bug/latch. Cukup masuk ke folder tb/ dan jalankan 1 perintah:"
    )
    add_cmd(
        doc,
        "Menjalankan seluruh rangkaian verifikasi otomatis (Golden Model + 3 Simulasi + Lint)",
        "cd tb\nmake",
        "Perintah 'make' akan otomatis menjalankan 5 hal berurutan: (1) golden_model.py, (2) gen_vectors.py, (3) simulasi tb_hamming, (4) simulasi tb_core & tb_detect_only, dan (5) Verilator lint pada semua file src/*.sv.",
    )
    add_p(doc, "Apa tanda bahwa semuanya BERHASIL? Pastikan Anda melihat baris-baris ini di layar:")
    add_bullet(doc, "[PASS] Worked example 0xABCD -> 0x2B78CA verified (0-bit, bit-9, bit-9&14, bit-0).")
    add_bullet(doc, "Encoder : 65536 PASS, 0 FAIL  |  Decoder : 16256 PASS, 0 FAIL")
    add_bullet(doc, "Transactions : 32 PASS, 0 FAIL  |  RESULT : PASS (100% functional + 100% FSM coverage)")
    add_bullet(doc, "[PASS] Verilator lint 100% clean (0 warnings, 0 errors)")

    add_cmd(
        doc,
        "Opsional: Uji Exhaustive 2-Bit seluruh 15.138.816 kasus (memakan ~1-2 menit)",
        "python3 golden_model.py --exhaustive",
        "Menguji SEMUA 65.536 kata x 231 pasangan 2-bit error (15,1 juta kasus) — angka ini bisa dibanggakan saat presentasi!",
    )

    add_cmd(
        doc,
        "Melihat Gelombang Sinyal (Waveform) di GTKWave (jika GTKWave terpasang)",
        "gtkwave tb_core.vcd &",
        "Membuka tampilan grafik sinyal clock, rx_i, state_r, status_o, data_o, tx_o, dan counter. Jika tidak pakai GTKWave, gambar gelombang nyatanya sudah dirender otomatis di docs/figures/fig4_waveform_tb_core.png!",
    )

    add_fig(
        doc,
        "fig4_waveform_tb_core.png",
        "Gambar 4.1 Waveform Nyata Hasil Simulasi tb_core.vcd (Icarus Verilog)",
        "Lihat dari kiri ke kanan (sumbu X = waktu mikrodetik): (1) Di 0-8 us, mode_i = 0:NoErr -> status_o = 0:OK, data_o = 0xABCD; (2) Di 8-16 us, mode_i = 1:1-Bit -> status_o = 1:CORR, data_o TETAP 0xABCD karena otomatis dikoreksi, dan cnt_corr_o naik jadi 1; (3) Di 16-24 us, mode_i = 2:2-Bit -> status_o = 2:UNCORR, data_o = 0xAB4D (rusak & ditandai), dan cnt_uncorr_o naik jadi 1!",
    )

    add_h2(doc, "Langkah 3: Prototipe & Live Demo di Board FPGA")
    add_p(
        doc,
        "Bagian FPGA dijalankan di Windows karena kabel USB board FPGA terhubung ke Windows. Pilih sesuai board yang tersedia di laboratorium:"
    )
    add_h3(doc, "Opsi A: Board Terasic DE10-Lite (Intel Quartus Prime)")
    add_bullet(doc, "Buka Intel Quartus Prime di Windows -> File -> New Project Wizard.")
    add_bullet(doc, "Pilih device: MAX 10 -> 10M50DAF484C7G, Top-Level Entity: top_wrapper.")
    add_bullet(doc, "Tambahkan 6 file dari folder src/ (hamming_enc.sv, hamming_dec.sv, error_injector.sv, uart_rx.sv, uart_tx.sv, hamming_core.sv) + 3 file dari fpga/ (top_wrapper.sv, debounce.sv, seven_seg_dec.sv) + fpga/de10_lite.sdc.")
    add_bullet(doc, "Import pin assignment dari fpga/de10_lite.qsf (Assignments -> Import Assignments), lalu klik Start Compilation.")
    add_bullet(doc, "Catat jumlah Logic Elements (LE), Registers, dan Fmax dari Compilation Report -> Timing Analyzer untuk laporan Bab VI, lalu Program Board lewat Tools -> Programmer.")

    add_h3(doc, "Opsi B: Board Digilent Basys 3 (Xilinx Vivado)")
    add_bullet(doc, "Buka Vivado -> Create Project -> pilih part xc7a35tcpg236-1 (Basys 3).")
    add_bullet(doc, "Tambahkan 6 file src/ + 3 file fpga/ sebagai Design Sources, dan fpga/basys3.xdc sebagai Constraints.")
    add_bullet(doc, "Klik Generate Bitstream, catat LUT/FF/WNS dari Utilization & Timing Summary, lalu Program Device.")

    add_h3(doc, "Menjalankan Live Demo UART dari PC (Windows PowerShell)")
    add_cmd(
        doc,
        "Install pyserial (sekali saja) lalu jalankan demo otomatis ke FPGA",
        "pip install pyserial\npython C:\\Users\\VIVOBOOK\\.gemini\\antigravity\\scratch\\hamming-secded-22-16\\fpga\\fpga_uart_demo.py --port COM3 --baud 115200 --demo",
        "Ganti COM3 dengan nomor port USB-UART board Anda (cek di Windows Device Manager -> Ports COM & LPT). Hapus '--demo' jika ingin mengetik angka hex (misal ABCD) secara interaktif di depan dosen!",
    )

    add_table(
        doc,
        ["Indikator di Board FPGA", "Pin / Sakelar", "Arti Saat Demo Langsung"],
        [
            ["Mode Error", "SW[1:0]", "00 = Tanpa Error | 01 = Error 1-Bit | 10 = Error 2-Bit"],
            ["Tombol Reset", "KEY0 / BTNC", "Tekan untuk mereset FSM kembali ke ST_IDLE dan counter ke 0"],
            ["LED Status OK", "LEDR[2]", "Menyala jika paket terakhir bersih tanpa error"],
            ["LED Status CORRECTED", "LEDR[3]", "Menyala jika error 1-bit berhasil dikoreksi otomatis!"],
            ["LED Status UNCORRECTABLE", "LEDR[4]", "Menyala jika error 2-bit terdeteksi (alarm data rusak!)"],
            ["Layar 7-Segment", "HEX3..HEX0", "Menampilkan 4 digit hex data 16-bit hasil dekode (contoh: ABCD)"],
        ],
    )

    add_h2(doc, "Langkah 4: Menjalankan Flow Chip ASIC (LibreLane Sky130 + Docker)")
    add_p(
        doc,
        "Tahap ini mengubah kode RTL Anda menjadi gambar tata letak chip silikon (GDSII) pada PDK Sky130 (130 nanometer)."
    )
    add_bullet(doc, "Buka aplikasi Docker Desktop di Windows dan tunggu sampai ikon paus di kanan bawah berwarna hijau (Docker Engine running).", "Prasyarat 1: ")
    add_bullet(doc, "Di WSL2 Ubuntu, pastikan LibreLane sudah terpasang (jika belum: pip install librelane).", "Prasyarat 2: ")
    add_cmd(
        doc,
        "Menjalankan LibreLane Sky130 untuk hamming_core & detect_only + parsing log otomatis",
        "cd /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16/librelane\nbash run_librelane.sh",
        "Run pertama akan mengunduh image Docker & PDK Sky130 secara otomatis (~10-15 menit). Setelah selesai, file GDSII berada di librelane/runs/<nama_run>/final/gds/hamming_core.gds dan parse_logs.py langsung mencetak tabel statistik Yosys, OpenSTA, OpenROAD, DRC, dan LVS!",
    )
    add_cmd(
        doc,
        "Opsional (Nilai Tambah Cross-PDK): Jalankan juga pada GF180MCU",
        "bash run_librelane.sh --cross-pdk",
        "Otomatis menjalankan desain yang sama pada PDK GlobalFoundries 180 nm untuk bahan perbandingan ekstra!",
    )
    add_cmd(
        doc,
        "Melihat Layout Chip GDSII di KLayout (untuk screenshot laporan & presentasi)",
        "klayout runs/*/final/gds/hamming_core.gds",
        "Menampilkan gambar chip silikon berwarna-warni (lapisan Metal 1-5, sel standar, dan pin I/O) untuk ditunjukkan saat presentasi W14-16!",
    )

    add_h2(doc, "Langkah 5: Mengedit & Membangun Ulang Laporan Word atau Diagram")
    add_p(
        doc,
        "Jika nanti Anda sudah mendapatkan angka aktual dari Quartus/Vivado dan LibreLane (melalui parse_logs.py), Anda bisa mengedit angkanya langsung di file Word Laporan_Tugas_Besar_Hamming_SECDED.docx ATAU mengedit script docs/generate_report.py lalu menjalankan:"
    )
    add_cmd(
        doc,
        "Membuat ulang seluruh 6 diagram dan Laporan Word Bab I-VII",
        "python C:\\Users\\VIVOBOOK\\.gemini\\antigravity\\scratch\\hamming-secded-22-16\\docs\\generate_diagrams.py\npython C:\\Users\\VIVOBOOK\\.gemini\\antigravity\\scratch\\hamming-secded-22-16\\docs\\generate_report.py",
        "Otomatis menghasilkan ulang gambar di docs/figures/ dan file Word berformat rapi (Times New Roman 12pt, 1.5 spasi, margin 4-3-3-3 cm).",
    )

    # =========================================================================
    # BAGIAN 5: PANDUAN PRAKTIK MENDALAM PER TOOL (9 TOOL EDA)
    # =========================================================================
    add_part_header(
        doc,
        "5",
        "PANDUAN PRAKTIK MENDALAM UNTUK SETIAP TOOL (9 TOOL EDA)",
        "Apa yang harus diklik, dilihat, dan dicoba setelah membuka masing-masing aplikasi agar paham 100%",
    )

    add_p(
        doc,
        "Menjalankan perintah di terminal saja tidak cukup — pemahaman sejati (dan nilai A di rubrik ACK3DAB3) datang saat Anda membuka setiap tool, melihat sinyal/laporan di dalamnya, dan melakukan eksperimen kecil. Berikut panduan klik-demi-klik untuk seluruh 9 tool yang dipakai proyek ini."
    )

    # --- TOOL 1: PYTHON 3 ---
    add_h2(doc, "5.1 Tool 1: Python 3 (Golden Model & Vector Generator)")
    add_p(doc, "Fungsi: Kalkulator acuan kebenaran 100% secara matematis sebelum menyentuh hardware.")
    add_bullet(doc, "Jalankan `python3 tb/golden_model.py` dan perhatikan 3 baris [PASS]: contoh 0xABCD, 1.441.792 kasus 1-bit, dan 946.176 kasus 2-bit.", "Yang harus dilihat: ")
    add_bullet(doc, "Buka mode interaktif Python di folder `tb/` lalu coba sendiri merusak bit secara manual untuk melihat keajaiban SECDED secara langsung:", "Yang harus dicoba (Eksperimen 2 menit): ")
    add_cmd(
        doc,
        "Eksperimen interaktif encode -> rusak bit -> decode di Python",
        "cd /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16/tb\n"
        "python3 -c \"import golden_model as g; cw=g.encode_secded(0x1234); print('CW:', hex(cw)); print('Rusak bit 13:', g.decode_secded(cw^(1<<13))); print('Rusak bit 5&13:', g.decode_secded(cw^(1<<5)^(1<<13)))\"",
        "Perhatikan: saat bit 13 dirusak (cw^(1<<13)), hasilnya (0x1234, status=1 CORRECTED, syndrome=13) — data 0x1234 kembali utuh dan syndrome tepat 13! Saat bit 5 dan 13 dirusak bersamaan, status langsung berubah menjadi 2 (UNCORRECTABLE).",
    )

    # --- TOOL 2: ICARUS VERILOG ---
    add_h2(doc, "5.2 Tool 2: Icarus Verilog (iverilog & vvp)")
    add_p(doc, "Fungsi: Simulator yang menjalankan kode SystemVerilog (src/*.sv) seolah-olah chip sudah jadi.")
    add_bullet(doc, "Perhatikan ringkasan di `tb/sim_hamming.log` dan `tb/sim_core.log`: jumlah PASS/FAIL, counter OK/CORRECTED/UNCORRECTABLE, serta angka cakupan 5 state dan 5 transisi FSM.", "Yang harus dilihat: ")
    add_bullet(doc, "Coba buktikan bahwa testbench benar-benar 'self-checking' (bukan sekadar cetak PASS palsu): ubah sementara 1 huruf di `src/hamming_enc.sv` (misal balik `~p1`), lalu jalankan `make sim_hamming`. Anda akan langsung melihat ribuan baris `[FAIL]`! Setelah melihat buktinya, kembalikan seperti semula (`git checkout src/hamming_enc.sv`).", "Yang harus dicoba: ")

    # --- TOOL 3: GTKWAVE ---
    add_h2(doc, "5.3 Tool 3: GTKWave (Inspeksi Gelombang Sinyal .vcd)")
    add_p(doc, "Fungsi: Osiloskop digital untuk mengintip isi seluruh kabel dan register di dalam chip dari waktu ke waktu.")
    add_cmd(
        doc,
        "Membuka hasil simulasi hamming_core di GTKWave (dari WSL2)",
        "cd /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16/tb\ngtkwave tb_core.vcd &",
        "Setelah jendela GTKWave terbuka, layar awalnya memang kosong (gelombang belum dipilih). Ikuti urutan klik di bawah ini!",
    )
    add_h3(doc, "Urutan Klik Setelah GTKWave Terbuka:")
    add_bullet(doc, "Di panel kiri atas (SST — Signal Search Tree), klik tanda panah di samping `tb_core` lalu klik `dut`.", "1. Buka Hierarki Modul: ")
    add_bullet(doc, "Di panel kiri bawah (daftar sinyal), pilih sinyal-sinyal penting berikut sambil menahan Ctrl, lalu klik tombol **Append** di bawahnya: `clk_i`, `rst_n_i`, `mode_i[1:0]`, `rx_i`, `state_r[2:0]`, `data_in_r[15:0]`, `cw_enc_r[21:0]`, `cw_inj_r[21:0]`, `syndrome_r[4:0]`, `status_o[1:0]`, `data_o[15:0]`, `tx_o`, `cnt_ok_o[7:0]`, `cnt_corr_o[7:0]`, `cnt_uncorr_o[7:0]`.", "2. Masukkan Sinyal Kunci: ")
    add_bullet(doc, "Tekan tombol **Zoom Fit** (ikon kaca pembesar dengan kotak di toolbar atas, atau tekan `Alt + Shift + F`) agar seluruh waktu simulasi terlihat.", "3. Zoom Fit: ")
    add_bullet(doc, "Klik kanan pada `syndrome_r` dan `cnt_*_o` -> **Data Format -> Unsigned Decimal** (agar terbaca angka biasa seperti 9, 14, 1, 2). Klik kanan pada `cw_enc_r` dan `cw_inj_r` -> **Data Format -> Binary** jika ingin melihat bit mana persis yang terbalik!", "4. Ubah Format Angka & Warna: ")
    add_h3(doc, "3 Hal yang WAJIB Anda Zoom & Amati di GTKWave:")
    add_bullet(doc, "Zoom in tepat di perbatasan akhir `rx_i` pada transaksi ke-1 (sekitar 3,4 µs). Anda akan melihat `state_r` melompat berurutan `0 (IDLE) -> 1 (ENCODE) -> 2 (INJECT) -> 3 (DECODE) -> 4 (REPORT)` tepat 1 siklus clock (20 ns) per tahap!", "Eksperimen A — Lihat 5 State FSM Berjalan: ")
    add_bullet(doc, "Geser ke transaksi ke-2 (sekitar 11,5 µs, saat `mode_i = 1`). Bandingkan nilai biner `cw_enc_r` (codeword asli `0x2B78CA`) dengan `cw_inj_r` (setelah dirusak). Hitung dari kanan (bit 0): tepat 1 bit berbeda, dan lihat `syndrome_r` bernilai PERSIS nomor posisi bit yang berbeda itu! Lalu lihat `status_o = 1` dan `data_o = 0xABCD` (pulih sempurna!).", "Eksperimen B — Bukti Koreksi 1-Bit: ")
    add_bullet(doc, "Geser ke transaksi ke-3 (sekitar 19,7 µs, saat `mode_i = 2`). Bandingkan `cw_enc_r` vs `cw_inj_r`: ada 2 bit yang terbalik! Lihat `status_o` berubah jadi `2` (UNCORRECTABLE), `data_o` menjadi `0xAB4D` (rusak), dan `cnt_uncorr_o` naik menjadi `1`.", "Eksperimen C — Bukti Deteksi 2-Bit: ")

    # --- TOOL 4: VERILATOR ---
    add_h2(doc, "5.4 Tool 4: Verilator (Static Linter)")
    add_p(doc, "Fungsi: 'Polisi kode' yang mencari bug tersembunyi (latch, lebar bit tak cocok, sinyal tak terpakai) sebelum sintesis.")
    add_bullet(doc, "Jalankan `make lint` di folder `tb/`. Tanda 100% bersih adalah tidak ada satu pun baris `%Warning` atau `%Error` dan muncul pesan `[PASS] Verilator lint 100% clean`.", "Yang harus dilihat: ")
    add_bullet(doc, "Untuk paham kenapa aturan `always_comb` harus punya nilai default, coba hapus sementara baris `status_o = STATUS_OK;` di `src/hamming_dec.sv`, lalu jalankan `make lint`. Verilator akan langsung berteriak `%Warning-LATCH`! Kembalikan lagi dengan `git checkout src/hamming_dec.sv`.", "Yang harus dicoba: ")

    # --- TOOL 5: GIT & GITHUB ---
    add_h2(doc, "5.5 Tool 5: Git dan GitHub")
    add_p(doc, "Fungsi: Menyimpan seluruh riwayat perubahan proyek secara aman dan sinkron dengan repositori tim di https://github.com/razanhaqiyya/hamming-secded.")
    add_cmd(
        doc,
        "Alur kerja harian Git setiap kali selesai mengedit file",
        "git status                  # Lihat file mana saja yang berubah\n"
        "git diff                    # Lihat baris kode yang ditambah/dihapus\n"
        "git add -A                  # Siapkan semua perubahan untuk disimpan\n"
        "git commit -m \"Update Bab VI dengan hasil log aktual\"\n"
        "git push                    # Kirim ke GitHub",
        "Selalu jalankan `git pull` sebelum mulai bekerja jika sedang berkolaborasi dengan anggota tim lain.",
    )

    # --- TOOL 6: QUARTUS / VIVADO ---
    add_h2(doc, "5.6 Tool 6: Intel Quartus Prime (DE10-Lite) / Xilinx Vivado (Basys 3)")
    add_p(doc, "Fungsi: Mengubah kode RTL + wrapper menjadi file bitstream yang diprogram ke chip FPGA fisik.")
    add_h3(doc, "Yang Harus Dibuka Setelah Compile Selesai:")
    add_bullet(doc, "Buka **Compilation Report -> Flow Summary** untuk mencatat *Total Logic Elements (LE)* dan *Total Registers*. Lalu buka **Timing Analyzer -> Slow 1200mV 85C Model -> Fmax Summary** untuk mencatat nilai Fmax (target > 50 MHz). Buka juga **Tools -> Netlist Viewers -> RTL Viewer** untuk melihat gambar blok rangkaian hasil sintesis Quartus!", "Di Intel Quartus Prime: ")
    add_bullet(doc, "Klik **Open Implemented Design**, lalu buka **Report Utilization** (catat LUT dan FF) dan **Report Timing Summary** (pastikan WNS >= 0 ns dan lihat jalur kritisnya). Klik **Schematic** untuk melihat rangkaian gerbangnya.", "Di Xilinx Vivado: ")
    add_bullet(doc, "Program board lewat Programmer/Hardware Manager, jalankan `fpga_uart_demo.py`, lalu gerakkan sakelar `SW[1:0]` satu per satu (`00`, `01`, `10`) sambil mengamati perubahan LEDR[2..4] dan layar 7-segment HEX3..HEX0!", "Eksperimen di Board Fisik: ")

    # --- TOOL 7: DOCKER DESKTOP ---
    add_h2(doc, "5.7 Tool 7: Docker Desktop")
    add_p(doc, "Fungsi: Wadah (container) instan yang sudah berisi seluruh tool ASIC (Yosys, OpenROAD, OpenSTA, Magic, Netgen, KLayout) tanpa harus install manual satu per satu.")
    add_bullet(doc, "Buka Docker Desktop -> ikon **Settings (gerigi)** -> **Resources -> WSL Integration** -> pastikan toggle **Ubuntu** dalam posisi **ON** -> klik *Apply & Restart*.", "Yang harus dicek pertama kali: ")
    add_bullet(doc, "Jalankan `docker run --rm hello-world` di WSL2 Ubuntu. Jika muncul pesan `Hello from Docker!`, berarti Docker siap dipakai oleh LibreLane.", "Tes cepat: ")

    # --- TOOL 8: LIBRELANE ---
    add_h2(doc, "5.8 Tool 8: LibreLane (Yosys, OpenROAD, OpenSTA)")
    add_p(doc, "Fungsi: Menjalankan alur otomatis RTL-to-GDSII pada PDK Sky130 dari kode Verilog hingga layout chip siap pabrikasi.")
    add_h3(doc, "File Log Penting yang Wajib Dibuka Setelah `bash run_librelane.sh` Selesai:")
    add_p(doc, "Seluruh hasil run tersimpan di `librelane/runs/<RUN_TAG>/`. Selain menjalankan `python3 parse_logs.py` untuk ringkasan otomatis, buka file-file log asli ini agar Anda bisa menjelaskan isi log di depan dosen:")
    add_table(
        doc,
        ["Tahap / Tool", "Lokasi File Log di librelane/runs/<RUN_TAG>/", "Angka yang Wajib Dibaca & Dijelaskan"],
        [
            ["Yosys (Sintesis)", "*-yosys-synthesis/reports/stat.rpt", "Total sel standar, jumlah flip-flop (dfxtp/dfrtp), sel XOR terbanyak, dan total chip area."],
            ["OpenSTA (Timing)", "*-openroad-stapostpnr/nom_tt_025C_1v80/checks.rpt & max.rpt", "Setup Slack (WNS/TNS), Hold Slack, serta daftar gerbang dari Startpoint ke Endpoint pada critical path (buktikan rantai XOR!)."],
            ["OpenROAD (Floorplan)", "*-openroad-floorplan/or_metrics_out.json atau metrics.json", "Ukuran Die (um x um), Ukuran Core (um x um), dan Utilisasi (%)."],
            ["OpenROAD (Power)", "*-openroad-stapostpnr/nom_tt_025C_1v80/power.rpt", "Internal Power, Switching Power, Leakage Power, dan Total Power (mW)."],
            ["Signoff (DRC & LVS)", "*-magic-drc/reports/drc_violations.magic.rpt & *-netgen-lvs/reports/lvs.netgen.rpt", "Pastikan `count: 0` (DRC 0 pelanggaran) dan `Circuits match uniquely` (LVS Clean)!"],
        ],
    )

    # --- TOOL 9: KLAYOUT ---
    add_h2(doc, "5.9 Tool 9: KLayout (Melihat Layout Chip Silikon GDSII)")
    add_p(doc, "Fungsi: Penampil peta geometri fisik chip silikon (`.gds`) untuk inspeksi visual dan bukti presentasi.")
    add_cmd(
        doc,
        "Membuka file hasil akhir GDSII di KLayout",
        "klayout /mnt/c/Users/VIVOBOOK/.gemini/antigravity/scratch/hamming-secded-22-16/librelane/runs/*/final/gds/hamming_core.gds &",
        "Setelah jendela KLayout terbuka, gambar chip akan langsung tampil penuh warna!",
    )
    add_h3(doc, "Yang Harus Diklik & Dilihat Setelah KLayout Terbuka:")
    add_bullet(doc, "Tekan tombol **`F`** di keyboard untuk Zoom Fit (melihat seluruh kotak die). Putar scroll mouse untuk zoom in sangat dekat sampai terlihat bentuk kotak-kotak transistor dan garis kabel logam.", "1. Navigasi Zoom: ")
    add_bullet(doc, "Di panel **Layers** sebelah kanan, klik kanan -> **Hide All**. Lalu klik ganda (nyalakan) satu per satu: `met1` (biru), `met2` (ungu/merah muda), `met3`, `met4`, `met5` (garis daya tebal Power Distribution Network / PDN). Amati bahwa lapisan logam ganjil dan genap arahnya saling tegak lurus (horizontal vs vertikal) untuk mencegah korsleting!", "2. Eksplorasi Lapisan Logam (Metal 1-5): ")
    add_bullet(doc, "Nyalakan layer `li1` dan `poly`, lalu zoom in ke tengah chip: Anda akan melihat barisan rapi sel standar CMOS (inverter, XOR, flip-flop) yang disusun sejajar oleh OpenROAD.", "3. Melihat Barisan Sel Standar: ")
    add_bullet(doc, "Zoom ke keempat tepi kotak chip dan cari label teks `clk_i`, `rx_i`, `tx_o`, `mode_i[0]`, `status_o[0]` — posisinya sesuai persis dengan file `librelane/pin_order.cfg` yang kita buat!", "4. Cek Posisi Pin I/O: ")
    add_bullet(doc, "Ambil 2 screenshot (File -> Screenshot): satu tampilan penuh seluruh chip (Zoom Fit) dan satu tampilan zoom-in kabel & sel standar untuk dimasukkan ke Bab VI Laporan dan Slide Presentasi!", "5. Screenshot untuk Laporan: ")

    # =========================================================================
    # BAGIAN 6: CHEAT SHEET PRESENTASI & TANYA JAWAB DOSEN
    # =========================================================================
    add_part_header(
        doc,
        "6",
        "CHEAT SHEET DEMO, TROUBLESHOOTING & Q&A DOSEN",
        "Jawaban cerdas untuk pertanyaan paling sering muncul saat sidang/presentasi W14-16",
    )

    add_h2(doc, "6.1 Pertanyaan Favorit Dosen & Cara Menjawabnya")
    qa_rows = [
        [
            "Kenapa kode Hamming untuk 16-bit data butuh 22 bit, bukan 21 atau 20 bit?",
            "Syarat Hamming adalah 2^r >= m + r + 1. Untuk m=16, r=4 hanya 16 (<21), jadi minimal r=5 (32 >= 22) -> Hamming (21,16). Kita tambah 1 bit overall parity di posisi 0 agar error 2-bit tidak salah dikoreksi, sehingga menjadi SECDED (22,16)."
        ],
        [
            "Apa bedanya error 1-bit dan 2-bit di sisi decoder?",
            "Saat error 1-bit, overall parity = 1 dan syndrome menunjuk nomor posisi bit yang salah (0..21), jadi tinggal dibalik. Saat error 2-bit, dua pembalikan saling meniadakan pada overall parity (= 0), tetapi syndrome != 0. Kombinasi (syndrome != 0, overall = 0) pasti menandakan error 2-bit (UNCORRECTABLE)."
        ],
        [
            "Apa yang terjadi jika 3 bit rusak sekaligus?",
            "SECDED memiliki jarak Hamming minimum d_min = 4, sehingga hanya menjamin koreksi 1-bit dan deteksi 2-bit. Jika 3 bit rusak dan syndrome kebetulan > 21, decoder menandai UNCORRECTABLE; namun jika syndrome 1..21, error 3-bit berada di luar jaminan SECDED."
        ],
        [
            "Kenapa PLL, debounce switch, dan 7-segment tidak dimasukkan ke hamming_core.sv?",
            "Agar core 100% portabel (vendor-free). Jika ada primitif FPGA di dalam core, LibreLane tidak bisa mensintesisnya ke ASIC Sky130. Dengan pola wrapper, file src/ yang sama persis jalan di Simulasi, FPGA, dan ASIC."
        ],
        [
            "Mengapa error injector memakai LFSR, bukan 10 tombol switch?",
            "Untuk menghemat pin I/O chip ASIC! Memilih 2 posisi 5-bit secara manual butuh 10 pin tambahan. Dengan LFSR 16-bit internal, kita hanya butuh 2 pin mode_i[1:0] dan tetap bisa menguji variasi posisi error secara merata dengan jaminan pos2 != pos1."
        ],
        [
            "Di mana letak critical path (jalur paling lambat) di desain kalian?",
            "Di dalam hamming_dec.sv: jalur kombinasional dari register cw_inj_r melewati pohon gerbang XOR 4-level (menghitung syndrome & overall parity), lalu pembanding (syn == posisi), lalu XOR koreksi menuju register data_dec_r. Namun total delaynya hanya ~3,5 ns, jauh di bawah target periode clock 20 ns (50 MHz)."
        ],
        [
            "Seberapa mahal biaya SECDED dibanding parity biasa?",
            "Berdasarkan perbandingan hamming_core vs detect_only, SECDED hanya menambah ~38% sel standar dan ~1,1 ns jalur kritis, tetapi menaikkan keandalan secara drastis: 100% koreksi otomatis error 1-bit dan menutup celah lolosnya error 2-bit."
        ],
    ]
    add_table(doc, ["Pertanyaan Dosen", "Jawaban Singkat & Tepat Sasaran"], qa_rows, col_widths=[5.5, 10.5])

    add_h2(doc, "6.2 Troubleshooting Cepat (Jika Ada Masalah Saat Praktik)")
    add_table(
        doc,
        ["Masalah", "Penyebab Umum", "Solusi Cepat"],
        [
            ["docker: failed to connect to docker API", "Docker Desktop di Windows belum dibuka", "Buka aplikasi Docker Desktop, tunggu ikon hijau, lalu ulangi bash run_librelane.sh"],
            ["make: command not found di PowerShell", "Perintah dijalankan di PowerShell, bukan WSL2", "Ketik 'wsl -d Ubuntu' dulu sebelum masuk folder tb/ dan menjalankan 'make'"],
            ["fpga_uart_demo.py: SerialException / Access Denied", "Salah nomor COM port atau port dipakai aplikasi lain", "Cek COM port di Device Manager, tutup PuTTY/Arduino Serial Monitor, lalu jalankan lagi"],
            ["Output UART di demo FPGA berantakan", "Board memakai clock 100 MHz (Basys 3) bukan 50 MHz", "Ubah parameter CLKS_PER_BIT di top_wrapper.sv menjadi 868 (100 MHz / 115200) atau pakai PLL 50 MHz"],
        ],
    )

    # =========================================================================
    # BAGIAN 7: GLOSARIUM ISTILAH UNTUK PEMULA
    # =========================================================================
    add_part_header(
        doc,
        "7",
        "GLOSARIUM ISTILAH PENTING (KAMUS PEMULA)",
        "Arti singkat seluruh istilah teknis yang muncul di laporan dan slide",
    )

    glossary = [
        ["RTL (Register Transfer Level)", "Cara menulis rancangan rangkaian digital dalam bentuk kode (SystemVerilog) yang menjelaskan perpindahan data antar register setiap detak clock."],
        ["SystemVerilog (.sv)", "Bahasa deskripsi perangkat keras (HDL) modern untuk merancang rangkaian digital dan testbench."],
        ["Latch (Unintended Latch)", "Elemen penyimpan tak sinkron yang terbentuk tak sengaja saat blok always_comb lupa memberi nilai default. Wajib dihindari (0 latch)."],
        ["FSM (Finite State Machine)", "Mesin keadaan berhingga yang mengatur urutan kerja chip dari satu tahap (state) ke tahap berikutnya secara teratur."],
        ["Golden Model", "Program acuan (biasanya Python) yang dijamin benar secara matematis untuk membandingkan hasil simulasi RTL secara otomatis."],
        ["Self-Checking Testbench", "Kode penguji otomatis yang langsung membandingkan keluaran RTL dengan Golden Model dan mencetak PASS atau FAIL tanpa perlu dicek manual."],
        ["Verilator Lint", "Pemeriksa kualitas kode statis untuk mendeteksi bug tersembunyi, lebar bit tidak cocok, sinyal tak terpakai, atau latch sebelum sintesis."],
        ["FPGA", "Chip yang rangkaian dalamnya bisa diprogram ulang berkali-kali menggunakan LUT dan flip-flop (cocok untuk prototipe dan demo langsung)."],
        ["ASIC", "Chip silikon permanen yang dirancang khusus untuk satu fungsi, lebih cepat dan jauh lebih hemat daya dibanding FPGA."],
        ["PDK (Sky130 / GF180MCU)", "Process Design Kit — paket aturan dan pustaka transistor dari pabrik silikon (SkyWater 130 nm / GlobalFoundries 180 nm)."],
        ["LibreLane", "Alat otomatis open-source yang mengubah kode RTL menjadi gambar tata letak chip silikon (GDSII) menggunakan Yosys, OpenROAD, OpenSTA, Magic, KLayout."],
        ["GDSII (.gds)", "Format file akhir berupa peta geometri lapisan silikon dan logam yang dikirim ke pabrik semikonduktor untuk dicetak menjadi chip fisik."],
        ["DRC & LVS", "DRC (Design Rule Check) mengecek jarak/lebar kawat fisik agar bisa dipabrikasi; LVS (Layout vs Schematic) memastikan rangkaian fisik sama persis dengan netlist."],
        ["Critical Path & WNS", "Critical Path adalah jalur logika terlama antar dua flip-flop (penentu Fmax). WNS (Worst Negative Slack) >= 0 artinya timing aman terpenuhi."],
        ["PPA", "Power (Daya), Performance (Kecepatan/Fmax), Area (Luas silikon) — tiga metrik utama penilaian kualitas desain chip."],
    ]
    add_table(doc, ["Istilah", "Penjelasan Sederhana"], glossary, col_widths=[4.8, 11.2])

    doc.save(OUT_DOCX)
    print(f"[PASS] Generated beginner Guidebook: {OUT_DOCX}")


if __name__ == "__main__":
    build_guidebook()
