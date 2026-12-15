---
lang: id-ID
papersize: a4
fontsize: 12pt
mainfont: Times New Roman
monofont: Courier New
geometry:
  - left=4cm
  - top=3cm
  - right=3cm
  - bottom=3cm
linestretch: 1.5
colorlinks: false
header-includes:
  - |
    \pagestyle{plain}
    \usepackage{fvextra}
    \AtBeginDocument{\DefineVerbatimEnvironment{Highlighting}{Verbatim}{commandchars=\\\{\},fontsize=\fontsize{10}{15}\selectfont,breaklines,breakanywhere}}
---

<style>
@page {
  size: A4;
  margin: 3cm 3cm 3cm 4cm;
  @bottom-center { content: counter(page); font: 12pt "Times New Roman"; }
}
body { margin: 0; font: 12pt/1.5 "Times New Roman", serif; }
h1, h2, h3 { font: bold 12pt/1.5 "Times New Roman", serif; break-after: avoid; break-inside: avoid; }
h1 { text-align: center; }
p { orphans: 2; widows: 2; }
table { width: 100%; border-collapse: collapse; margin: .45em 0 1em; }
th, td { border: 1px solid #777; padding: .22em .35em; vertical-align: top; overflow-wrap: anywhere; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
pre, code { font-family: "Courier New", monospace; font-size: 10pt; }
pre { line-height: 1.5; white-space: pre-wrap; overflow-wrap: anywhere; }
@media print { .page-break { break-before: page; } }
img {display:block;max-width:100%;height:auto;margin:auto}
p:has(> img), p:has(> strong:only-child) {break-after:avoid}
table {table-layout: auto}
a {color:inherit;overflow-wrap:anywhere}
pre {margin: 0.5em 0}
p {margin: .6em 0; text-align:justify}
h2,h3 {margin:.8em 0 .4em}
@media print { .page-break {break-before:page} }
</style>

<div style="text-align:center; margin: 4cm 0 3cm;">
<strong>LAPORAN TUGAS BESAR</strong><br>
<strong>APLIKASI SISTEM DIGITAL (ACK3DAB3)</strong><br><br>
<strong>TEMA 02 — DATA INTEGRITY &amp; ERROR CODING</strong><br>
<strong>HAMMING SECDED (22,16) LINK DENGAN ERROR INJECTOR</strong>
</div>

<div style="text-align:center;line-height:2">
Disusun oleh<br>
Muhammad Razes Algina (101032400218)<br>
Razan Arsya Haqiyya (101032430022)<br>
Ilham Kholid (101032430033)
</div>

<div style="text-align:center; margin-top: 3cm;">
PROGRAM STUDI S1 TEKNIK KOMPUTER<br>
UNIVERSITAS TELKOM<br>
2026
</div>

<div class="page-break"></div>

# ABSTRAK

Perubahan dua bit dapat lolos dari pemeriksaan paritas genap tunggal. Proyek ini merancang tautan Hamming SECDED (22,16) untuk mengoreksi satu kesalahan dan mendeteksi dua kesalahan pada setiap kata kode. Pengirim membentuk kata kode 22 bit dari data 16 bit. Modul injeksi membalik nol, satu, atau dua bit sebelum penerima menghitung sindrom serta paritas keseluruhan. Pengendali lima keadaan mengatur transaksi UART, pemrosesan data, dan pengiriman status.

Pengujian model referensi Python meluluskan 65.536 kasus tanpa kesalahan, 1.441.792 kasus kesalahan tunggal, dan 946.176 kasus kesalahan ganda. Pengujian ganda mencakup seluruh 231 pasangan posisi pada masing-masing dari 4.096 kata sampel. Arsip simulasi RTL mencatat 32 transaksi UART lulus dan seluruh lima transisi utama dilalui. Dalam salah satu transaksi, perubahan pada posisi 2 dan 12 mengubah data 0xABCD menjadi 0xAB4D. Penerima menandai data tersebut sebagai tidak dapat dikoreksi.

Desain menggunakan antarmuka UART 115.200 bit/s dan menargetkan frekuensi 50 MHz pada Sky130. Bukti yang tersedia mendukung analisis fungsional. Penilaian frekuensi maksimum FPGA, daya, luas sel, dan kelulusan verifikasi fisik masih memerlukan laporan implementasi.

**Kata kunci** Hamming SECDED, injeksi kesalahan, UART, FPGA, LibreLane.

<div class="page-break"></div>

# DAFTAR ISI

1. [Bab I — Pendahuluan](#bab-i--pendahuluan)
2. [Bab II — Landasan Teori](#bab-ii--landasan-teori)
3. [Bab III — Spesifikasi](#bab-iii--spesifikasi)
4. [Bab IV — Perancangan Sistem](#bab-iv--perancangan-sistem)
5. [Bab V — Implementasi](#bab-v--implementasi)
6. [Bab VI — Pengujian dan Analisis](#bab-vi--pengujian-dan-analisis)
7. [Bab VII — Kesimpulan dan Saran](#bab-vii--kesimpulan-dan-saran)
8. [Daftar Pustaka](#daftar-pustaka)
9. [Pernyataan Penggunaan AI](#lampiran-a--pernyataan-penggunaan-ai)

10. [Lampiran B — Kode sumber](#lampiran-b--kode-sumber)

<div class="page-break"></div>

# BAB I — PENDAHULUAN

## 1.1 Latar belakang

Satu perubahan bit pada data digital dapat mengubah nilai yang diterima. Sebuah tautan sensor, misalnya, mengirimkan kata pengukuran ke pengendali. Jika satu bit signifikan berubah dan pengendali langsung memakai nilai tersebut, kesalahan transmisi dapat ikut memengaruhi tindakan berikutnya. Rancangan pada tugas besar ini menambahkan informasi redundan agar penerima dapat memulihkan satu bit yang berubah dan memberi status ketika dua bit berubah.

Paritas genap tunggal mendeteksi jumlah perubahan bit yang ganjil. Dua perubahan bit menjaga paritas total sehingga pemeriksaan tersebut dapat melewatkan data yang berubah. Hamming SECDED menambahkan lima pemeriksaan berdasarkan posisi bit dan satu pemeriksaan paritas keseluruhan. Kombinasi keduanya menyediakan lokasi untuk koreksi tunggal dan status kesalahan ganda. Rancangan diuji dengan injeksi yang disengaja agar masukan, jumlah bit yang berubah, dan keluaran *decoder* dapat dibandingkan.

Sebagai contoh, dua bit tertentu pada data 0xABCD dapat berubah tanpa mengubah paritas tunggal. Penerima yang hanya memeriksa paritas akan menerima kata yang salah. Pada aplikasi pencatatan pengukuran, data tersebut dapat terlihat masuk akal sehingga kesalahan sulit dikenali setelah tersimpan. Tautan yang dirancang menyediakan status untuk setiap kata. Status ini memungkinkan aplikasi memutuskan apakah hasil dapat digunakan atau perlu dibaca ulang.

Pemilihan panjang 22 bit mengikuti kebutuhan akan 16 bit data dan enam bit pemeriksaan. Lima bit memeriksa kelompok posisi yang saling beririsan. Satu bit tambahan memeriksa seluruh kata. Pengujian sengaja mencakup perubahan pada posisi data maupun paritas karena status koreksi dapat aktif walaupun nilai data yang tampil tetap sama.

Perancangan mencakup tiga tingkat pembuktian. Simulasi menguji kesesuaian keluaran RTL terhadap model referensi. Prototipe FPGA menguji hubungan rangkaian dengan sumber waktu, sakelar, tampilan, dan komputer. Implementasi ASIC kemudian memberikan informasi tentang pemetaan gerbang, keterlambatan antarregister, dan luas yang dibutuhkan setelah perutean. Ketiga tingkat tersebut menggunakan sumber RTL inti yang sama agar perbedaan hasil dapat ditelusuri [1, 3].

<div class="page-break"></div>

## 1.2 Rumusan masalah

1. Bagaimana menyusun *encoder*, error *injector*, *decoder*, dan pengendali transaksi UART dalam RTL portabel?
2. Bagaimana menguji seluruh posisi kesalahan tunggal dan pasangan kesalahan ganda terhadap model referensi?
3. Bagaimana mendemonstrasikan hasil koreksi dan deteksi pada FPGA serta menggunakan *core* yang sama untuk alur ASIC?
4. Metrik apa yang perlu dicatat untuk membandingkan FPGA dan ASIC serta biaya implementasi paritas tunggal dan SECDED?

## 1.3 Tujuan dan kriteria keberhasilan

Tujuan proyek mengikuti komponen penilaian pada pedoman tugas besar [1]. Tabel 1.1 menghubungkan tiap tujuan dengan ukuran keberhasilan yang dapat diperiksa.

**Tabel 1.1 Tujuan dan bukti pencapaian**

| Komponen | Tujuan | Bukti keberhasilan |
| --- | --- | --- |
| RTL (20%) | Merancang inti portabel dan pengendali transaksi. | Antarmuka terdokumentasi, diagram, FSM lima keadaan, dan RTL yang dapat disintesis. |
| Verifikasi (15%) | Menguji koreksi dan deteksi otomatis. | Kesesuaian vektor, rekaman sinyal, cakupan FSM, dan laporan pemeriksaan statis. |
| FPGA (15%) | Menguji tiga mode melalui UART. | Video, pemakaian sumber daya, dan frekuensi maksimum. |
| LibreLane (25%) | Melaksanakan alur fisik dan menjelaskan hasilnya. | GDSII, DRC nol, LVS sesuai, analisis waktu, daya, dan area. |
| Perbandingan (10%) | Menilai konsekuensi pemetaan pada kedua teknologi. | Data implementasi, jalur kritis, dan dasar perbandingan. |
| Presentasi (15%) | Menjelaskan keputusan tiap anggota. | Demonstrasi langsung dan penelusuran hasil pengujian. |

<div class="page-break"></div>

## 1.4 Batasan

Unit perlindungan adalah satu kata 16 bit dalam *codeword* 22 bit. Jaminan koreksi dan deteksi yang dibahas mencakup nol, satu, atau dua bit yang berubah per *codeword*. Injeksi dilakukan di dalam *core*, sesudah encoding dan sebelum decoding. UART membawa data sebelum encoding dan laporan setelah decoding. Dengan demikian, pengujian injeksi mengukur jalur SECDED internal. *Core* tidak menambahkan mekanisme transmisi ulang.

Format komunikasi adalah UART 8N1. Aplikasi komputer mengirim dua bita dan menunggu tiga bita jawaban. Pengujian mengasumsikan bahwa setiap permintaan lengkap dan sakelar mode stabil selama transaksi. Mekanisme ini memisahkan kesalahan yang disengaja pada kata kode dari masalah pembingkaian pada kabel serial. Gangguan yang terjadi sebelum data memasuki pembentuk kode atau setelah hasil meninggalkan pemeriksa berada di luar cakupan perlindungan.

Inti tidak memakai primitif khusus vendor. Pemetaan pin, penanganan tombol, dan rangkaian tampilan berada di lapisan pembungkus FPGA. Implementasi fisik berfokus pada Sky130. Konfigurasi GF180MCU disediakan sebagai pilihan lanjutan. Pengujian fisik berakhir pada pemeriksaan berkas GDSII dan laporan verifikasi tata letak.

Pembanding menggunakan satu bit paritas genap untuk 16 bit masukan. Perbedaan kedua arsitektur mencakup lebar register, rangkaian injeksi, dan logika keputusan. Selisih luas total dengan demikian menggambarkan biaya seluruh pilihan rancangan. Pengukuran khusus blok koreksi membutuhkan eksperimen yang mempertahankan bagian lain tetap identik.

## 1.5 Sistematika penulisan

Bab II membahas prinsip coding dan implementasi perangkat keras. Bab III menetapkan spesifikasi. Bab IV menguraikan *datapath*, kontrol, dan antarmuka. Bab V menjelaskan implementasi dan reproduksi pengujian. Bab VI mencatat hasil serta bukti yang dibutuhkan. Bab VII merangkum capaian dan tindak lanjut.

<div class="page-break"></div>

# BAB II — LANDASAN TEORI

## 2.1 Paritas dan kode Hamming

Paritas genap dapat diperiksa dengan operasi XOR seluruh bit pada satu kata. *Codeword* valid mempunyai XOR bernilai nol. Perubahan satu bit membalik hasil XOR. Perubahan dua bit mengembalikannya ke nilai semula. Paritas tunggal memberi informasi bahwa pemeriksaan gagal, sedangkan posisi bit yang berubah tidak dapat ditentukan dari satu hasil pemeriksaan.

Kode Hamming menggunakan beberapa kelompok pemeriksaan. Untuk melindungi 16 bit data diperlukan lima bit paritas posisi karena 2⁵ ≥ 16 + 5 + 1. Kelima hasil pemeriksaan membentuk *syndrome*. Penambahan paritas keseluruhan memperluas *codeword* menjadi 22 bit. Dalam asumsi maksimal dua perubahan, *syndrome* tak nol dan paritas keseluruhan ganjil menunjukkan kesalahan satu bit pada posisi *syndrome*. *Syndrome* tak nol dan paritas keseluruhan genap menunjukkan kesalahan dua bit. Jika kesalahan tunggal berada pada bit paritas keseluruhan, *syndrome* bernilai nol dan hasil XOR keseluruhan bernilai satu.

### Matriks pemeriksaan paritas

Matriks H mempunyai enam baris dan 22 kolom. Lima entri pertama kolom j menyatakan indeks j dalam biner, dari bit terendah hingga tertinggi. Entri keenam selalu satu untuk paritas keseluruhan. Dengan urutan kolom 0 sampai 21, bentuk matriksnya diberikan dalam Tabel 2.1. Spasi membagi kolom menjadi kelompok agar mudah dibaca [2, 3].

**Tabel 2.1 Matriks pemeriksaan H**

| Baris | 0–5 | 6–11 | 12–17 | 18–21 |
| --- | --- | --- | --- | --- |
| s₀ | 010101 | 010101 | 010101 | 0101 |
| s₁ | 001100 | 110011 | 001100 | 1100 |
| s₂ | 000011 | 110000 | 111100 | 0011 |
| s₃ | 000000 | 001111 | 111100 | 0000 |
| s₄ | 000000 | 000000 | 000011 | 1111 |
| Paritas | 111111 | 111111 | 111111 | 1111 |

H dikalikan dengan kata terima secara modulo dua. Hasilnya enam nol untuk kata yang sah. Perubahan bit 0 hanya memengaruhi baris terakhir.

<div class="page-break"></div>

## 2.2 Sindrom dan batas koreksi

Jika satu bit pada posisi j berubah, vektor hasil pemeriksaan sama dengan kolom j matriks H. Lima baris pertama menghasilkan indeks j dan baris terakhir bernilai satu. Untuk j = 9, representasi biner 01001 berarti pemeriksaan berbobot 1 dan 8 gagal. Dengan asumsi satu perubahan bit, penerima mengetahui bahwa posisi 9 harus dibalik. Dalam pemetaan proyek, posisi itu membawa bit data D4.

Untuk dua bit berbeda pada posisi i dan j, sindrom adalah i XOR j. Karena kedua indeks berbeda, nilainya selalu tak nol. Kedua perubahan menghasilkan paritas keseluruhan genap. Contohnya, perubahan posisi 9 dan 14 memberikan sindrom 7. Mengoreksi posisi 7 pada kasus ini justru akan menambahkan kesalahan. Pemeriksaan paritas keseluruhan membuat penerima menahan koreksi dan melaporkan kegagalan.

### Jarak minimum

Tidak ada satu kolom H yang seluruhnya nol. Dua kolom yang berbeda juga tidak dapat saling menghapus. Penjumlahan tiga kolom selalu meninggalkan satu pada baris paritas keseluruhan. Sebaliknya, kolom 0, 1, 2, dan 3 memiliki XOR nol. Dengan demikian, jarak minimum kode adalah empat. Jika tiga bit pada posisi 1, 2, dan 3 berubah, sindromnya nol dan paritasnya ganjil. Pola ini menyerupai perubahan tunggal di posisi 0. Contoh tersebut menjelaskan batas jaminan SECDED.

### Redundansi dan efisiensi

Laju kode adalah 16/22 atau sekitar 72,73%. Enam bit pemeriksaan menambah 37,5% terhadap panjang data asli. Persentase tersebut memakai penyebut 16, sedangkan proporsi pemeriksaan di dalam kata kode adalah 6/22 atau 27,27%. Dalam rancangan ini kata 22 bit berada di dalam inti. Waktu yang dibutuhkan antarmuka serial ditentukan oleh panjang paket permintaan dan jawaban.

<div class="page-break"></div>

## 2.3 CMOS dan pustaka sel standar

Pada inverter CMOS, transistor pMOS menghubungkan keluaran ke catu positif ketika masukan rendah. Pada masukan tinggi, transistor nMOS menyediakan jalur ke referensi rendah. Susunan jaringan transistor yang lebih kompleks menghasilkan fungsi logika lain. Transisi keluaran mengisi atau mengosongkan kapasitansi beban. Akibatnya, konsumsi daya dipengaruhi oleh frekuensi, tegangan, beban, dan aktivitas perpindahan sinyal.

Pustaka sel standar menyediakan fungsi logika yang sudah dikarakterisasi. Deskripsi fungsi dipakai saat sintesis. Model waktu menggambarkan hubungan antara perubahan masukan, beban keluaran, dan keterlambatan propagasi. Informasi fisik memberi ukuran sel, lokasi pin, dan batas geometri untuk penempatan. Pemilihan ukuran penggerak yang lebih besar dapat mempercepat perpindahan pada beban tertentu, tetapi juga mengubah luas serta beban yang dilihat tahap sebelumnya.

### XOR dan penyimpan keadaan

Pembentuk paritas menggabungkan banyak bit melalui operasi XOR. Sebagai contoh, p16 memeriksa lima posisi data. Jika seluruh gerbang hanya mempunyai dua masukan, penggabungan lima masukan memerlukan empat operasi XOR. Susunan berantai dapat memiliki empat tingkat, sedangkan susunan seimbang dapat mengurangi kedalaman hingga tiga tingkat. Bentuk aktual bergantung pada pemetaan hasil sintesis.

Elemen penyimpan satu bit atau *flip-flop* menangkap nilai pada tepi aktif sinyal pewaktu. Register 22 bit setelah pembentukan kode dan setelah injeksi memisahkan dua tahap proses. Pencacah, penyimpan data UART, dan keadaan pengendali juga menggunakan elemen sekuensial. Untuk mengetahui kontribusi masing-masing bagian, laporan sintesis perlu dibaca menurut tipe sel dan hierarki. Jumlah variabel dalam kode sumber saja belum menentukan jumlah sel setelah optimasi.

<div class="page-break"></div>

## 2.4 PDK terbuka dan kondisi operasi

Kit desain proses (*process design kit* atau PDK) menyediakan parameter teknologi dan aturan fisik untuk satu proses fabrikasi. PDK dan pustaka sel saling melengkapi. Desainer memilih pustaka yang kompatibel, kemudian alat sintesis, penempatan, dan analisis waktu menggunakan representasi yang sesuai untuk tugas masing-masing.

Sky130 merupakan teknologi 130 nm yang menjadi acuan proyek. Konfigurasi memilih pustaka `sky130_fd_sc_hd`. Nama pustaka dan versi PDK perlu dicatat bersama hasil agar pengukuran dapat direproduksi. Pada GF180MCU, konfigurasi alternatif memakai pustaka `gf180mcu_fd_sc_mcu7t5v0`. Perubahan proses ini juga mengubah karakteristik sel dan aturan perutean.

### Representasi teknologi

Berkas Liberty memuat fungsi, tabel waktu, dan karakterisasi daya. Data LEF menyediakan abstraksi batas sel serta lokasi pin untuk keperluan tata letak. GDSII memuat geometri berlapis untuk pemeriksaan akhir. Alat pemeriksa memakai aturan khusus proses untuk menilai lebar jalur, jarak antarbentuk, dan hubungan antarlapisan.

### Pengaruh kondisi operasi

Kondisi proses, tegangan, dan suhu membentuk sebuah *corner*. Penundaan data yang lebih besar dapat mengurangi margin sebelum tepi penangkapan berikutnya. Sebaliknya, data yang tiba terlalu cepat dapat mengganggu kestabilan sesudah tepi aktif. Karena itu, pengujian perlu mencakup pemeriksaan waktu maksimum dan minimum.

Konfigurasi proyek menetapkan 20 ns pada Sky130 dan 25 ns pada GF180MCU. Perbedaan batas waktu dapat memengaruhi upaya optimasi serta daya dinamis. Jika kedua hasil dibandingkan, laporan harus menyebutkan perbedaan konfigurasi tersebut atau menggunakan sasaran waktu bersama dalam eksperimen tambahan.

<div class="page-break"></div>

## 2.5 SystemVerilog dan pengendali keadaan

RTL menjelaskan penyimpanan dan perubahan data. Blok `always_ff` menyimpan keadaan, data antartahap, dan pencacah. Blok `always_comb` menghitung nilai berikutnya. Tipe `enum` memperjelas hubungan antara diagram dan sinyal pengendali.

Penugasan nonblok dalam rangkaian sekuensial memungkinkan register membaca nilai sebelum tepi aktif secara konsisten. Pada rangkaian kombinasi, penugasan blok memungkinkan suatu hasil sementara digunakan oleh pernyataan berikutnya. Setiap keluaran kombinasi perlu memperoleh nilai untuk semua jalur eksekusi agar sintesis tidak membentuk penyimpan level yang tidak disengaja.

Pada pengendali utama, nilai awal keadaan berikutnya sama dengan keadaan saat ini. Selama penerima belum menyelesaikan bita kedua, pengendali tetap menunggu. Keputusan untuk bertahan ini diwujudkan oleh register keadaan yang diperbarui pada tepi pewaktu. Sinyal pemicu pengiriman justru diberi nilai awal nol sehingga hanya aktif ketika satu bita siap dikirim.

## 2.6 Arsitektur FPGA

Alur FPGA memetakan logika ke LUT atau logic element, register, dan sumber daya perangkat yang dipilih. Constraint memberi tahu alat tentang pin, standar I/O, dan periode *clock*. *Wrapper* menampung fungsi yang bergantung pada papan, seperti *reset* tombol, debouncing sakelar, dan indikator seven-segment. Laporan *timing* hasil implementasi digunakan untuk memeriksa apakah rangkaian memenuhi periode yang ditargetkan.

LUT menyimpan fungsi logika yang dipilih oleh kombinasi masukan. Sumber daya perutean menghubungkan LUT, register, dan blok masukan/keluaran (IOB). IOB menghubungkan logika internal dengan pin fisik sesuai standar listrik papan. Sebagai contoh, perubahan sakelar melewati rangkaian sinkronisasi dan penapisan sebelum menjadi mode injeksi.

Pada ASIC, sel standar dan jalur logam menjalankan fungsi yang sama. Satu LUT dapat mewakili beberapa gerbang. Perbandingan memerlukan data utilisasi serta waktu propagasi.

<div class="page-break"></div>

## 2.7 Alur RTL menuju GDSII dengan LibreLane

LibreLane mengatur urutan alat dan pertukaran berkas antartahap [5]. Tabel 2.2 menunjukkan keluaran yang diperlukan untuk menelusuri pengaruh RTL terhadap implementasi fisik.

**Tabel 2.2 Tahapan perancangan fisik**

| Tahap | Proses dan keluaran |
| --- | --- |
| Sintesis | Yosys menguraikan RTL, mengoptimalkan logika, lalu memetakan fungsi ke sel pustaka. Hasilnya berupa netlist serta statistik sel. |
| Perencanaan lantai | OpenROAD menentukan batas die, area inti, posisi pin, dan jaringan distribusi daya. |
| Penempatan | OpenROAD menempatkan sel pada baris yang legal. Jarak antarsel memengaruhi panjang sambungan. |
| Sintesis pohon pewaktu (CTS) | Penyangga mendistribusikan sinyal pewaktu ke register. Perbedaan waktu kedatangan memengaruhi margin waktu. |
| Perutean | Jalur logam dan via menghubungkan pin. Ekstraksi parasitik memperbarui perkiraan beban dan tundaan. |
| Verifikasi akhir | OpenSTA memeriksa waktu. Magic dan KLayout memeriksa geometri sesuai alur yang dipilih. Netgen membandingkan konektivitas hasil ekstraksi dengan netlist acuan. |

Analisis sebelum perutean menggunakan perkiraan sambungan. Setelah perutean, jalur aktual dapat memperlihatkan beban lebih besar atau lebih kecil. Untuk mencari penyebab pelanggaran, telusuri titik awal, deretan sel, jaringan penghubung, dan titik akhir pada laporan jalur. Pelanggaran geometri ditelusuri dengan nomor aturan dan koordinatnya di tata letak. Hasil pemeriksaan waktu, DRC, dan LVS diperlukan bersama untuk menilai kelayakan hasil akhir.

<div class="page-break"></div>

# BAB III — SPESIFIKASI

## 3.1 Kebutuhan fungsional

*Core* menerima dua *byte* UART dari *host*, membentuk *payload* 16 bit dan menghasilkan *codeword* SECDED. Mode injeksi dipilih melalui dua pin logika sebelum transaksi dimulai dan ditahan hingga laporan diterima. *Decoder* menerbitkan data dan status. Balasan berisi tiga *byte* serta menyediakan informasi *syndrome*. Pencacah per status membantu observasi beberapa transaksi. Lihat Tabel 3.1 untuk hubungan antara mode, kelas keluaran, dan arti status.

**Tabel 3.1 Mode injeksi dan status yang diharapkan**

| Mode | Bit berubah | Status | Interpretasi bagi *host* |
| --- | ---: | --- | --- |
| `00` | 0 | `OK` (`00`) | *Payload* keluaran sama dengan masukan. |
| `01` | 1 | `CORRECTED` (`01`) | *Payload* dipulihkan atau tetap utuh jika bit paritas berubah. |
| `10` atau `11` | 2 | `UNCORRECTABLE` (`10`) | Keluaran *payload* tidak boleh digunakan. |

### Batas transaksi

Permintaan dimulai ketika penerima UART memperoleh bita tinggi yang valid. Bita rendah melengkapi satu kata masukan. Selama pengendali memproses data dan mengirim jawaban, aplikasi pengirim menunggu. Permintaan berikutnya dikirim setelah tiga bita balasan diterima. Prosedur tersebut mencegah tumpang tindih karena inti tidak memiliki antrean untuk menyimpan beberapa transaksi.

### Penanganan kesalahan

Penerima mengutamakan status hasil dekode. Ketika dua posisi paritas berubah, enam belas bit data dapat tetap sama dengan masukan. Perbandingan nilai saja akan melewatkan kasus itu. Status kesalahan ganda tetap menyebabkan aplikasi mengabaikan data. Sebaliknya, kesalahan tunggal pada posisi paritas menghasilkan data utuh dengan tanda koreksi aktif.

Setiap transaksi menambah satu dari tiga pencacah. Ketiga pencacah memiliki lebar delapan bit dan kembali ke nol setelah 255 ketika terjadi penambahan berikutnya. Selisih pencacah perlu dihitung modulo 256 apabila sesi pengujian panjang.

<div class="page-break"></div>

## 3.2 Kebutuhan teknis dan PPA

Tabel 3.2 merangkum konfigurasi rancangan. Strategi sintesis `AREA 0` mengutamakan luas. Nilai Fmax dan margin waktu diperoleh setelah implementasi.

**Tabel 3.2 Parameter desain**

| Parameter | Nilai atau ketentuan |
| --- | --- |
| *Payload* dan *codeword* | 16 bit dan 22 bit |
| *Clock* target *core* | 50 MHz atau 20 ns pada Sky130 |
| UART | 115.200 bit/s, 8N1, `CLKS_PER_BIT=434` pada 50 MHz |
| Pin sinyal *core* | 48 bit port, terdiri dari 5 input dan 43 output |
| Pin sinyal *wrapper* | 44 bit port, terdiri dari 5 input dan 39 output, sebelum adaptasi papan |
| FPGA | Constraint DE10-Lite tersedia. XDC Basys 3 masih perlu diselaraskan dengan *wrapper*. |
| PDK utama | Sky130, pustaka `sky130_fd_sc_hd` |
| *Signoff* | DRC 0, LVS sesuai, *setup* dan *hold* memenuhi constraint |

### Alasan pemilihan target

Pada 50 MHz, pembagian 434 siklus per bit menghasilkan sekitar 115.207 bit/s. Selisih terhadap 115.200 bit/s sekitar 0,0064%. Posisi penyampelan dan toleransi aktual antarmuka tetap perlu diperiksa pada papan. Bila frekuensi berubah, konstanta pembagi harus mengikuti sumber pewaktu efektif.

Penerimaan dan pengiriman serial mendominasi waktu transaksi. Karena itu, desain mengutamakan penggunaan area dan daya yang efisien setelah target waktu terpenuhi. Strategi sintesis mengutamakan luas. Evaluasi daya membutuhkan aktivitas sinyal yang mewakili frekuensi transaksi dan proporsi mode kesalahan. Sky130 menjadi acuan karena konfigurasi utama dan konfigurasi pembanding sama-sama menentukan pustaka serta periode yang sesuai untuk proses ini.

<div class="page-break"></div>

## 3.3 Protokol UART

Tabel 3.3 menetapkan susunan *byte*. *Host* menunggu tiga *byte* jawaban sebelum mengirim permintaan berikutnya. Setiap *byte* UART 8N1 memakai satu bit start, delapan bit data, dan satu bit stop. Lima *byte* dalam satu pertukaran memerlukan sedikitnya 50 periode bit, sekitar 434 µs pada 115.200 bit/s, sebelum memperhitungkan jeda dan overhead. Tahap encode, inject, dan decode masing-masing memakai satu siklus. Latensi tahap ini terpisah dari waktu pengiriman serial.

**Tabel 3.3 Susunan permintaan dan balasan**

| Arah | *Byte* | Isi |
| --- | ---: | --- |
| *Host* ke *core* | 0 | *Payload* bit 15–8 |
| *Host* ke *core* | 1 | *Payload* bit 7–0 |
| *Core* ke *host* | 0 | Bit 7–6 status, bit 5 nol, bit 4–0 *syndrome* |
| *Core* ke *host* | 1 | Data keluaran bit 15–8 |
| *Core* ke *host* | 2 | Data keluaran bit 7–0 |

### Contoh pembacaan paket

Masukan 0xABCD dikirim sebagai bita 0xAB disusul 0xCD. Pada kondisi normal, jawaban heksadesimal adalah 00 AB CD. Untuk perubahan tunggal pada posisi 9, dua bit teratas menyatakan status 01 dan lima bit terbawah menyimpan nilai 9. Hasil penggabungan itu adalah 0x49. Paket lengkap menjadi 49 AB CD.

Jika posisi 9 dan 14 berubah bersamaan, sindrom bernilai 7. Status kesalahan ganda menghasilkan bita pertama 0x87. Penerima masih membaca dua bita sesudahnya agar batas paket berikutnya tetap jelas. Kedua bita tersebut tidak dipakai sebagai pengukuran yang sah.

### Kriteria penerimaan

Satu transaksi lengkap harus memberikan tepat satu laporan status dan memperbarui tepat satu pencacah. Pada kasus normal dan kesalahan tunggal, nilai keluaran harus sama dengan nilai kiriman. Pada dua kesalahan, penguji memeriksa status, sindrom, dan nilai mentah sesuai model. Apabila tiga bita jawaban tidak diterima dalam batas waktu, hasil dicatat sebagai kegagalan komunikasi sehingga penyebabnya dapat dipisahkan dari kesalahan dekode.

<div class="page-break"></div>

# BAB IV — PERANCANGAN SISTEM

## 4.1 Datapath dan control path

Gambar 4.1 menunjukkan batas *core* dan *wrapper*. Register antara *encoder*, *injector*, dan *decoder* menyimpan hasil setiap tahap. FSM menentukan saat register diperbarui, LFSR maju, pencacah bertambah, dan data mulai ditransmisikan. Sinyal status serta *payload* turut diteruskan ke indikator *wrapper*.

![Gambar 4.1 Arsitektur inti dan pembagian jalur data serta kendali [4].](gambar-laporan/fig1_arsitektur_sistem.png)

*Gambar 4.1 Arsitektur inti dan pembagian jalur data serta kendali [4].*

### Hierarki modul

Modul teratas pada papan adalah `top_wrapper`. Di dalamnya terdapat dua instans `debounce`, satu `hamming_core`, dan empat pengubah digit `seven_seg_dec`. Untuk alur ASIC, `hamming_core` menjadi modul teratas sehingga penapisan sakelar dan pengendali tampilan tidak ikut dipetakan.

Penerima UART mengeluarkan satu bita per pulsa valid. Pengendali menggabungkan kedua bita menjadi masukan pembentuk kode. Dua register perantara menahan kata kode asli dan kata setelah injeksi. *Decoder* menghasilkan data, status, serta sindrom. Pengirim UART mengambil ketiganya secara berurutan dari register hasil. Jalur ke indikator papan mengambil hasil yang sama sehingga status terminal dan LED dapat dibandingkan pada transaksi yang sama.

Modul pembanding `detect_only` merupakan rancangan teratas tersendiri. Kedua alternatif menggunakan penerima dan pengirim UART yang sama. Pemisahan ini memungkinkan masing-masing alur sintesis membuang logika yang tidak dipakai.

<div class="page-break"></div>

## 4.2 Pemetaan codeword dan keputusan decoder

RTL dan model acuan mengikuti pemetaan pada Tabel 4.1. Masukan `0xABCD` menghasilkan kata kode `0x2B78CA`.

**Tabel 4.1 Peta bit codeword**

| Fungsi | Posisi |
| --- | --- |
| Paritas keseluruhan | 0 |
| Paritas Hamming | 1, 2, 4, 8, 16 |
| Data D0 hingga D15 | 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21 |

Tabel 4.2 merangkum keputusan berdasarkan sindrom dan paritas. Koreksi hanya membalik bit data yang ditunjuk sindrom.

**Tabel 4.2 Keputusan decoder**

| *Syndrome* | XOR keseluruhan | Status dan tindakan |
| --- | ---: | --- |
| 0 | 0 | `OK`, keluarkan data. |
| 0 | 1 | `CORRECTED`, keluarkan data utuh untuk kesalahan bit 0. |
| 1–21 | 1 | `CORRECTED`, balik posisi *syndrome* jika berisi data. |
| Tak nol | 0 | `UNCORRECTABLE`, jangan gunakan data. |
| 22–31 | 1 | `UNCORRECTABLE`, posisi di luar *codeword*. |

Gambar 4.2 memperlihatkan posisi 21 hingga 0 dari kiri ke kanan.

![Gambar 4.2 Peta kata kode 0x2B78CA untuk masukan 0xABCD [4].](gambar-laporan/fig3_codeword_layout.png)

*Gambar 4.2 Peta kata kode 0x2B78CA untuk masukan 0xABCD [4].*

<div class="page-break"></div>

## 4.3 Error injector

LFSR Galois 16 bit menggunakan *seed* `0xACE1` dan *mask* umpan balik `0xB400`. *Injector* memetakan posisi pertama ke rentang 0–21. Posisi kedua didapat dengan menambahkan offset 1–21 secara modulo 22. Offset itu menjamin kedua posisi berbeda. Mode masukan menentukan *mask* nol, satu bit, atau dua bit. *Codeword* hasil injeksi adalah hasil XOR antara *codeword* awal dan *mask*. Golden model mereplikasi urutan ini untuk pengujian UART yang dapat diulang.

### Pembentukan mask

Sebagai contoh, jika posisi pertama 2 dan posisi kedua 12, *mask* memiliki nilai 0x001004. Operasi XOR dengan 0x2B78CA menghasilkan 0x2B68CE. Posisi 2 berfungsi sebagai paritas Hamming dan posisi 12 membawa D7. Akibatnya, hanya satu bit pada data keluaran yang tampak berbeda meskipun dua bit pada kata kode telah berubah.

### Urutan setelah reset

Keadaan awal LFSR dipulihkan oleh *reset*. Pulsa langkah diberikan sekali di tahap injeksi, termasuk pada transaksi tanpa kesalahan. Pengulangan eksperimen perlu mempertahankan urutan transaksi agar posisi yang terpilih sama. Tabel 4.3 menunjukkan urutan untuk tiga kiriman pertama dengan masukan identik berdasarkan perhitungan model.

**Tabel 4.3 Urutan injeksi dari keadaan awal 0xACE1**

| Urutan | Mode | Posisi terbalik | Kata setelah injeksi |
| --- | --- | --- | --- |
| 1 | 00 | Tidak ada | 0x2B78CA |
| 2 | 01 | 16 | 0x2A78CA |
| 3 | 10 | 2 dan 12 | 0x2B68CE |

Pemetaan lima bit ke 22 posisi menghasilkan beberapa indeks yang mempunyai lebih dari satu representasi masukan. Dengan demikian, urutan semuacak tidak dijadikan dasar klaim cakupan semua pasangan. Pengujian unit membangkitkan setiap pasangan secara eksplisit, sedangkan pengujian inti memeriksa keselarasan urutan LFSR dan paket UART.

<div class="page-break"></div>

## 4.4 FSM kontrol

Gambar 4.3 menunjukkan urutan lima *state*. Tabel 4.4 mencatat kondisi perpindahan dan aksi. *State* `ST_IDLE` dapat bertahan selama menunggu dua *byte*. *State* `ST_REPORT` bertahan hingga UART selesai mengirimkan balasan.

![Gambar 4.3 Diagram keadaan pengendali transaksi [4].](gambar-laporan/fig2_fsm_state_diagram.png)

*Gambar 4.3 Diagram keadaan pengendali transaksi [4].*

**Tabel 4.4 Transisi FSM utama**

| Dari | Ke | Kondisi dan aksi |
| --- | --- | --- |
| `ST_IDLE` | `ST_ENCODE` | *Byte* kedua valid. Simpan *byte* rendah *payload*. |
| `ST_ENCODE` | `ST_INJECT` | Simpan *codeword* *encoder*. |
| `ST_INJECT` | `ST_DECODE` | Simpan *codeword* hasil injeksi dan maju satu langkah LFSR. |
| `ST_DECODE` | `ST_REPORT` | Simpan *payload*, *syndrome*, dan status. Tambah pencacah sesuai status. |
| `ST_REPORT` | `ST_IDLE` | UART selesai mengirim *byte* ketiga. |

*Reset* aktif rendah mengembalikan pengendali ke `ST_IDLE`. Di keadaan ini, penanda penerimaan bita tinggi membedakan bita pertama dan kedua. Pada `ST_REPORT`, pencacah langkah memilih bita yang akan dikirim. Sinyal tunggu mencegah pengiriman ganda selama pemancar masih sibuk.

Lima perpindahan pada tabel merupakan transisi antarstate yang dicatat oleh penguji. Siklus menunggu di keadaan yang sama serta *reset* perlu dibedakan dari lima transisi tersebut ketika menafsirkan persentase cakupan.

<div class="page-break"></div>

## 4.5 Antarmuka

Tabel 4.5 menunjukkan port `hamming_core`. Tabel 4.6 menunjukkan port *wrapper*. Penghitungan pin pada Bab III memakai lebar masing-masing port. Port *clock* dan *reset* ditetapkan sebagai sinyal RTL. Pin daya dan ground berada di luar penghitungan tersebut.

**Tabel 4.5 Port core portabel**

| Port | Arah | Bit | Fungsi |
| --- | --- | ---: | --- |
| `clk_i` | Masuk | 1 | *Clock* *core* |
| `rst_n_i` | Masuk | 1 | *Reset* aktif rendah |
| `rx_i` | Masuk | 1 | UART RX |
| `mode_i` | Masuk | 2 | Mode injeksi |
| `tx_o` | Keluar | 1 | UART TX |
| `status_o` | Keluar | 2 | Status *decoder* |
| `data_o` | Keluar | 16 | Data hasil decode |
| `cnt_ok_o` | Keluar | 8 | Pencacah OK |
| `cnt_corr_o` | Keluar | 8 | Pencacah koreksi |
| `cnt_uncorr_o` | Keluar | 8 | Pencacah kesalahan tanpa koreksi |

**Tabel 4.6 Port wrapper FPGA**

| Port | Arah | Bit | Fungsi |
| --- | --- | ---: | --- |
| `clk_50m_i` | Masuk | 1 | *Clock* *wrapper* |
| `btn_rst_n` | Masuk | 1 | Tombol *reset* aktif rendah |
| `sw_mode_i` | Masuk | 2 | Sakelar mode |
| `uart_rx_i` | Masuk | 1 | Terima *byte* dari *host* |
| `uart_tx_o` | Keluar | 1 | Kirim balasan ke *host* |
| `led_o` | Keluar | 10 | Status, mode, dan indikator pencacah |
| `hex0_n_o` hingga `hex3_n_o` | Keluar | 4 × 7 | Tampilan heksadesimal aktif rendah |

<div class="page-break"></div>

## 4.6 Golden model dan rancangan pembanding

Python menentukan kata yang diharapkan, status, serta *syndrome*. *Testbench* *encoder*/*decoder* memakai file vektor sedangkan *testbench* *core* mengirim *byte* UART. Varian pembanding `detect_only` memakai paritas genap tunggal dan mempertahankan mekanisme transaksi UART yang sebanding. Perbandingan nantinya mengukur biaya total kedua arsitektur, termasuk perbedaan lebar *codeword* dan logika injeksi.

### Pembangkitan vektor

Fungsi `encode_secded` menghitung bit pemeriksaan dan menyusun kata kode. Fungsi `decode_secded` mengembalikan tiga nilai berupa data 16 bit, status, dan sindrom. Generator `gen_vectors.py` memanggil keduanya untuk membentuk berkas pada Tabel 4.7. Pemisahan perhitungan dari simulasi membuat satu berkas dapat dipakai kembali saat memeriksa perubahan RTL.

**Tabel 4.7 Struktur berkas acuan**

| Berkas | Isi satu baris | Jumlah |
| --- | --- | ---: |
| `vec_enc.hex` | Masukan, kata kode | 65.536 |
| `vec_dec.hex` | Kata terima, data, status, sindrom | 16.256 |
| `vec_core.hex` | Mode, masukan, data hasil, status, sindrom | 32 |

Vektor dekode berawal dari delapan pola terpilih, termasuk semua nol, semua satu, pola selang-seling, dan 0xABCD. Generator menambahkan 56 kata semuacak berbeda. Setiap kata menghasilkan satu kasus normal, 22 kasus tunggal, dan 231 kasus ganda. Hasilnya adalah 64 × 254 = 16.256 baris.

Untuk transaksi lengkap, kelas `LFSRInjectorModel` dimulai dengan *seed* yang sama seperti RTL. Setiap langkah memakai posisi saat ini sebelum memperbarui LFSR. Pengujian membaca paket keluaran dan memeriksa tiga pencacah. Karena urutan memengaruhi posisi, pengujian satu transaksi secara terpisah harus memulihkan keadaan sebelumnya atau menghitung ulang ekspektasinya.

<div class="page-break"></div>

# BAB V — IMPLEMENTASI

## 5.1 Implementasi inti portabel

Revisi acuan adalah `a36d107` [3]. Modul di direktori `src/` memakai operasi logika standar SystemVerilog. Primitif khusus papan, penentuan pin, serta rangkaian tampilan berada di luar inti. Cuplikan pada bab ini memperlihatkan bagian yang menentukan hasil. Lampiran B memuat kode lengkap modul utama dan penguji.

### Pembentukan kode

Pada Listing 5.1, paritas p16 meliputi posisi 17 sampai 21. Setelah semua posisi 1 sampai 21 terisi, operator reduksi XOR menghasilkan p0. Penambahan p0 di sisi kanan menempatkannya pada indeks 0.

```systemverilog
// Kelompok p16 memeriksa D11 sampai D15.
p16 = data_i[11] ^ data_i[12] ^ data_i[13] ^
      data_i[14] ^ data_i[15];
// Setelah posisi 1 sampai 21 terisi:
p0 = ^cw_no_p0;
cw_o = {cw_no_p0, p0};
```

*Listing 5.1 Perhitungan paritas dan penyusunan kata kode.*

### Koreksi selektif

Listing 5.2 menunjukkan cara membalik D0 hanya ketika sindrom memilih posisi 3 dan keputusan dekode mengizinkan koreksi. Pada posisi paritas tidak ada bit data yang memenuhi pembanding. Pada kesalahan ganda, sinyal koreksi tetap rendah.

```systemverilog
// Pemeriksaan total dan koreksi pada posisi data D0.
overall = ^cw_i;
// Keputusan correct_data mengikuti Tabel 4.2.
data_o[0] = cw_i[3] ^ (correct_data && (syn == 5'd3));
```

*Listing 5.2 Cuplikan pemeriksaan dan pemulihan D0.*

<div class="page-break"></div>

## 5.2 Injeksi, UART, dan kendali

Listing 5.3 memperlihatkan pemilihan *mask*. Pemetaan mode 11 sama dengan mode 10. Hasil operasi masuk ke register injeksi saat pengendali meninggalkan `ST_INJECT`.

```systemverilog
// Pilih posisi yang akan dibalik pada kata kode.
unique case (mode_i)
    2'b00:   flip_mask = 22'd0;
    2'b01:   flip_mask = mask1;
    2'b10:   flip_mask = mask1 | mask2;
    2'b11:   flip_mask = mask1 | mask2;
    default: flip_mask = 22'd0;
endcase
cw_o = cw_i ^ flip_mask;
```

*Listing 5.3 Pemilihan kesalahan oleh error injector.*

Penerima menyinkronkan masukan serial melalui dua register sebelum mendeteksi bit awal. Setelah bita kedua diterima, FSM menyimpan kata masuk, menjalankan ketiga tahap pemrosesan, kemudian memicu pemancar. Listing 5.4 memperlihatkan pemilihan bita ketika FSM berada di `ST_REPORT`.

```systemverilog
// Pemilihan bita pada keadaan ST_REPORT.
unique case (tx_step_r)
    2'd0: tx_byte = {status_r, 1'b0, syndrome_r};
    2'd1: tx_byte = data_dec_r[15:8];
    2'd2: tx_byte = data_dec_r[7:0];
    default: tx_byte = 8'd0;
endcase
```

*Listing 5.4 Penyusunan balasan UART pada pengendali.*

Pencacah diperbarui di `ST_DECODE`. Dengan demikian, lamanya pemancar menahan tanda sibuk tidak menyebabkan sebuah transaksi dihitung berkali-kali.

<div class="page-break"></div>

## 5.3 Implementasi verifikasi otomatis

Penguji `tb_hamming.sv` membaca pasangan masukan dan hasil acuan. Setelah memberi waktu bagi logika kombinasi untuk stabil, penguji membandingkan setiap keluaran dengan vektor acuan. Penguji `tb_core.sv` membangkitkan sinyal serial, menerima tiga bita balasan, dan memeriksa status, sindrom, data, port paralel, serta pencacah. Pembagi waktu simulasi diperkecil menjadi delapan siklus per bit agar pengujian berjalan lebih singkat.

Listing 5.5 memuat urutan perintah dari direktori `tb/`. Opsi pemilihan modul teratas membatasi simulasi pada penguji yang dituju. Verilator digunakan untuk memeriksa sumber RTL secara statis.

```sh
# Hitung nilai acuan sebelum simulasi.
python3 golden_model.py
python3 gen_vectors.py

iverilog -g2012 -s tb_hamming -o sim_hamming.out \
  ../src/hamming_enc.sv ../src/hamming_dec.sv tb_hamming.sv
vvp sim_hamming.out > sim_hamming.log

iverilog -g2012 -s tb_core -o sim_core.out \
  ../src/hamming_enc.sv ../src/hamming_dec.sv ../src/error_injector.sv \
  ../src/uart_rx.sv ../src/uart_tx.sv ../src/hamming_core.sv tb_core.sv
vvp sim_core.out > sim_core.log

iverilog -g2012 -s tb_detect_only -o sim_detect.out \
  ../src/uart_rx.sv ../src/uart_tx.sv ../src/detect_only.sv tb_detect_only.sv
vvp sim_detect.out > sim_detect.log

# Periksa RTL inti tanpa menghasilkan simulator.
verilator --lint-only -Wall --top-module hamming_core \
  ../src/hamming_core.sv ../src/uart_rx.sv ../src/uart_tx.sv \
  ../src/hamming_enc.sv ../src/hamming_dec.sv ../src/error_injector.sv
```

*Listing 5.5 Perintah reproduksi verifikasi dari direktori tb.*

<div class="page-break"></div>

## 5.4 Pembungkus FPGA dan batasan papan

Modul `top_wrapper.sv` menyinkronkan pelepasan *reset* melalui dua register. Dua instans `debounce.sv` menunggu masukan sakelar stabil. Nilai bawaan 500.000 siklus setara dengan sekitar 10 ms pada 50 MHz. Empat instans `seven_seg_dec.sv` mengubah kelompok empat bit menjadi pola tujuh segmen aktif rendah. Digit paling rendah menampilkan bit data 3 sampai 0.

Tabel 5.1 menjelaskan cara membaca LED. Indikator pencacah memperlihatkan apakah nilainya saat ini bukan nol. Setelah pencacah melimpah, indikator terkait dapat kembali padam.

**Tabel 5.1 Pemetaan keluaran LED**

| Indeks | Informasi |
| --- | --- |
| 1–0 | Kode status biner |
| 2, 3, 4 | Normal, terkoreksi, tidak dapat dikoreksi |
| 6–5 | Mode setelah penapisan sakelar |
| 7, 8, 9 | Pencacah normal, koreksi, dan kesalahan ganda bernilai tak nol |

Pada DE10-Lite, constraint QSF mendefinisikan perangkat dan pin. Constraint SDC menentukan periode. Berkas QSF memilih MAX 10 10M50DAF484C7G. Masukan dan keluaran UART mengikuti pin yang ditetapkan pada konektor papan.

Jika memakai Basys 3, XDC mendokumentasikan osilator 100 MHz, sementara constraint yang tersedia memakai periode 20 ns. Selaraskan constraint dengan *clock* fisik dan konfigurasi UART sebelum build. Periksa polaritas *reset* dan pemetaan tampilan. *Wrapper* yang memakai keluaran terpisah per digit perlu disesuaikan dengan antarmuka display papan yang dipilih.

Pada komputer, skrip `fpga_uart_demo.py` menggunakan pustaka pySerial. Skrip mengurai status dari dua bit teratas dan sindrom dari lima bit terbawah. Mode injeksi dipilih melalui sakelar fisik sehingga pengiriman data yang sama dapat diulang setelah perubahan mode.

<div class="page-break"></div>

## 5.5 Konfigurasi dan eksekusi LibreLane

Konfigurasi `config.json` menetapkan `hamming_core` sebagai modul teratas. Daftar sumbernya mencakup pembentuk kode, pemeriksa, injektor, penerima UART, pemancar UART, dan pengendali. Berkas `config_detect.json` memilih `detect_only` beserta kedua modul UART. Tabel 5.2 memperlihatkan parameter acuan untuk perbandingan.

**Tabel 5.2 Pengaturan kedua rancangan pada Sky130**

| Parameter | Nilai dan tujuan |
| --- | --- |
| CLOCK_PORT | `clk_i` sebagai acuan waktu |
| CLOCK_PERIOD | 20 ns atau 50 MHz |
| FP_CORE_UTIL | 45%, sasaran awal pemanfaatan inti |
| PL_TARGET_DENSITY_PCT | 55%, sasaran kepadatan penempatan |
| SYNTH_STRATEGY | AREA 0, prioritas luas |
| Pustaka | `sky130_fd_sc_hd` |

Listing 5.6 memperlihatkan pemanggilan dari direktori `librelane/` setelah lingkungan Docker dan LibreLane siap. Masing-masing hasil diidentifikasi dari nama desain dan direktori eksekusi.

```sh
# Jalankan kedua konfigurasi secara berurutan.
librelane --dockerized config.json
librelane --dockerized config_detect.json
# Baca ringkasan terakhir dan periksa jalur sumbernya.
python3 parse_logs.py
```

*Listing 5.6 Eksekusi dua desain dan pembacaan metrik.*

Skrip pemrosesan memilih satu berkas metrik terakhir berdasarkan urutan nama direktori. Jika rancangan pembanding berjalan terakhir, angka itu dapat berasal dari rancangan paritas. Analisis kedua desain membutuhkan penelusuran masing-masing berkas `final/metrics.json`. Nilai yang hilang diperiksa pada laporan rinci tiap alat.

<div class="page-break"></div>

## 5.6 Pembagian peran dan penulisan laporan

Tabel 5.3 merangkum tanggung jawab penulisan berdasarkan pembagian dalam brief [6]. Setiap penanggung jawab menggunakan revisi RTL dan istilah sinyal yang sama agar diagram, konfigurasi, serta hasil uji dapat ditelusuri.

**Tabel 5.3 Matriks tanggung jawab anggota tim**

| Nama dan NIM | Peran | Lingkup penulisan |
| --- | --- | --- |
| Muhammad Razes Algina (101032400218) | *RTL Designer* | Bab I dan III. Bab IV mencakup diagram blok, jalur data, kendali, dan FSM. Bab V mencakup implementasi RTL inti. |
| Razan Arsya Haqiyya (101032430022) | *Verification & FPGA Engineer* | Bab II mencakup FPGA, Verilog, dan FSM. Bab IV mencakup model acuan dan pembungkus. Bab V membahas penguji dan FPGA. Bab VI mencakup hasil simulasi serta demo papan. |
| Ilham Kholid (101032430033) | *Physical Designer* | Bab II mencakup CMOS, PDK, RTL-to-GDSII, dan LibreLane. Bab V mencakup konfigurasi fisik. Bab VI membahas GDSII, analisis log, dan perbandingan FPGA dengan ASIC. Bab VII memuat kesimpulan dan saran. |

### Keterkaitan antarbab

Pemetaan posisi bit pada Bab IV menentukan nilai yang perlu diperiksa pada Bab VI. Sebagai contoh, posisi 16 merupakan paritas. Karenanya, perubahan tunggal pada posisi ini menghasilkan status koreksi walaupun tampilan data tetap sama. Pemetaan status ini juga dipakai saat memeriksa terminal dan LED papan.

Untuk analisis fisik, periode 20 ns pada Bab III menjadi acuan pemeriksaan waktu. Pemakaian sumber daya FPGA perlu menyebutkan apakah laporan mencakup pembungkus, karena keluaran tampilan dan penapis sakelar tidak disintesis pada konfigurasi ASIC.

<div class="page-break"></div>

# BAB VI — PENGUJIAN DAN ANALISIS

## 6.1 Golden model Python

Tabel 6.1 memuat hasil pengujian ulang model Python yang tersedia pada revisi acuan. Untuk kesalahan tunggal, tiap kata diuji pada semua 22 posisi. Untuk kesalahan ganda, 4.096 kata dipilih dengan langkah 16 dan tiap kata diuji pada 231 kombinasi posisi. Jumlah yang dilaporkan berlaku pada model Python yang dieksekusi. Simulasi HDL menggunakan himpunan vektor tersendiri.

**Tabel 6.1 Hasil aktual pengujian model referensi**

| Skenario | Cakupan | Hasil |
| --- | ---: | --- |
| Tanpa kesalahan | 65.536 kata | PASS |
| Kesalahan satu bit | 1.441.792 kasus | PASS |
| Kesalahan dua bit | 946.176 kasus | PASS |
| Contoh `0xABCD` → `0x2B78CA` | Tanpa injeksi, bit 9, bit 9 dan 14, serta bit 0 | PASS |

### Cakupan pengujian

Jumlah kombinasi posisi untuk dua perubahan dihitung dengan 22 × 21 / 2 = 231. Untuk 4.096 kata sampel, hasilnya 946.176 pasangan. Seluruh 65.536 kata diuji untuk kasus normal dan kesalahan tunggal. Dengan demikian, ketiga kelompok mencakup 2.453.504 kasus. Uji contoh yang mendahului pengulangan tidak dimasukkan lagi ke jumlah ini.

Pengambilan sampel dengan langkah 16 membuat empat bit terendah setiap kata sampel bernilai nol. Keterbatasan ini penting untuk pemeriksaan implementasi. Dalam model matematis, sindrom kesalahan ganda bergantung pada posisi kedua perubahan karena kontribusi kata kode yang sah bernilai nol. Namun pengujian implementasi tetap perlu mencakup pola data yang berbeda agar kesalahan sambungan atau urutan bit dapat teramati.

Vektor dekode untuk RTL melengkapi sampel tersebut dengan pola semua satu, pola bergantian, dan kata semuacak. Hasil model referensi serta hasil simulator dibedakan karena keduanya menjalankan implementasi yang berbeda.

<div class="page-break"></div>

## 6.2 Hasil simulasi RTL dan cakupan FSM

Rekap pada Tabel 6.2 berasal dari Tabel 6.1 pada arsip laporan revisi `92a778f` [4]. Revisi acuan mempertahankan logika yang diuji. Berkas log mentah, VCD, dan hasil pemeriksaan statis belum tersedia untuk pemeriksaan ulang.

**Tabel 6.2 Hasil simulasi dan pemeriksaan statis dalam arsip**

| Pemeriksaan | Hasil yang dilaporkan |
| --- | --- |
| *Encoder* | 65.536 PASS, 0 FAIL |
| *Decoder* | 16.256 PASS, 0 FAIL |
| Transaksi UART | 32 PASS, 0 FAIL |
| Pencacah akhir | 10 normal, 11 terkoreksi, 11 tidak dapat dikoreksi |
| Transisi utama | Masing-masing 32 kali, 5 dari 5 tercakup |
| Varian paritas | Nol kegagalan terhadap perilaku yang diharapkan |
| Verilator | 0 kesalahan dan 0 peringatan pada 10 modul |

Jumlah pencacah 10 + 11 + 11 sama dengan jumlah transaksi. Arsip mencatat 5.137 siklus pada `ST_IDLE`, masing-masing 32 siklus pada tahap pembentukan kode, injeksi, dan dekode, serta 7.872 siklus pada `ST_REPORT`. Ketiga tahap pengolahan masing-masing dijalankan sekali per transaksi. Pengiriman balasan menghabiskan rata-rata 246 siklus simulasi per transaksi pada pembagi delapan.

Cakupan 100% di sini berarti seluruh lima keadaan dan lima transisi utama yang dipantau telah dilalui. Penghitung ini tidak mengukur setiap cabang logika atau semua kemungkinan urutan *reset*. Untuk mengaudit hasil tersebut diperlukan log eksekusi tiga penguji, ringkasan Verilator, dan rekaman sinyal asli yang sesuai.

<div class="page-break"></div>

## 6.3 Analisis tiga skenario injeksi

Gambar 6.1 merupakan visualisasi arsip yang dibuat dari `tb_core.vcd` [4]. Tiga transaksi pertama mengirim 0xABCD. Tabel 6.3 memuat perhitungan ulang model Python dari *seed* awal untuk menjelaskan perubahan nilai pada gambar.

![Gambar 6.1 Rekaman sinyal tiga transaksi UART dari arsip simulasi [4].](gambar-laporan/fig4_waveform_tb_core.png)

*Gambar 6.1 Rekaman sinyal tiga transaksi UART dari arsip simulasi [4].*

**Tabel 6.3 Hasil perhitungan ulang model untuk tiga transaksi**

| Mode | Sindrom | Balasan heksadesimal | Keputusan |
| --- | ---: | --- | --- |
| 00 | 0 | 00 AB CD | Normal |
| 01 | 16 | 50 AB CD | Terkoreksi |
| 10 | 14 | 8E AB 4D | Ditolak |

Pada transaksi kedua, posisi 16 merupakan bit paritas sehingga data tetap 0xABCD. Pada transaksi ketiga, indeks 2 XOR 12 menghasilkan 14. Perubahan D7 menurunkan nilai sebesar 128 menjadi 0xAB4D. Status 10 pada dua bit teratas 0x8E memberi tahu aplikasi bahwa hasil harus ditolak. Nilai pada tabel mengikuti urutan LFSR setelah *reset*. Percobaan dengan urutan lain dapat memberikan posisi berbeda.

<div class="page-break"></div>

## 6.4 Pengujian prototipe FPGA

Tabel 6.4 menetapkan pembacaan yang diharapkan untuk tiga posisi sakelar. Bukti aktual berupa foto atau video papan, tangkapan terminal, identitas perangkat, serta laporan kompilasi belum tersedia. Hasil berikut menjadi acuan penerimaan demonstrasi.

**Tabel 6.4 Kriteria demonstrasi untuk payload 0xABCD**

| Sakelar | LED aktif | Terminal UART | Hasil fisik |
| --- | --- | --- | --- |
| 00 | LED 2 | OK, 0xABCD | Belum diukur |
| 01 | LED 3 | CORRECTED, 0xABCD | Belum diukur |
| 10 | LED 4 | UNCORRECTABLE | Belum diukur |

### Prosedur dan bukti pengamatan

Setelah pemrograman papan, penguji mengatur mode 00 dan mengaktifkan *reset*. Komputer membuka port serial yang terhubung. Listing 6.1 menggunakan COM3 sebagai contoh. Penguji mengetik ABCD untuk tiap mode, menunggu balasan lengkap, lalu mengganti sakelar setelah status terbaca.

```sh
# Sesuaikan port dengan koneksi papan.
python fpga/fpga_uart_demo.py --port COM3 --baud 115200
```

*Listing 6.1 Pembukaan terminal interaktif dari direktori proyek.*

Satu foto atau cuplikan video perlu memperlihatkan posisi sakelar dan LED bersama hasil terminal. Tampilan data saja tidak cukup untuk membedakan transaksi normal dari perubahan bit paritas tunggal. Jika terminal menampilkan batas waktu terlampaui, pemeriksaan dimulai dari *clock* efektif, pembagi baud, *reset*, dan hubungan TX/RX.

Laporan pemakaian perangkat perlu mencantumkan LUT atau LE, register, pin I/O yang dipakai, dan kapasitas yang tersedia. Frekuensi kerja pada saat demo dan Fmax hasil analisis waktu merupakan dua nilai terpisah. Keberhasilan satu pertukaran UART pada 50 MHz belum menentukan Fmax.

<div class="page-break"></div>

## 6.5 Tata letak dan statistik implementasi ASIC

Konfigurasi menetapkan sasaran utilisasi awal 45% dan kepadatan penempatan 55%. Kedua angka ini merupakan masukan perancangan. Tabel 6.5 merangkum data yang dibutuhkan untuk menilai luas dan daya setelah perutean. GDSII serta tangkapan KLayout belum tersedia sehingga dimensi dan bentuk aktual tata letak belum dapat dinilai.

**Tabel 6.5 Metrik luas, sumber daya, dan daya LibreLane**

| Sumber | Besaran | Hasil aktual |
| --- | --- | --- |
| Yosys | Jumlah sel per tipe, total sel dan register | Belum tersedia |
| Yosys | Luas sel standar (µm²) | Belum tersedia |
| OpenROAD | Lebar × tinggi die dan inti (µm), luas (µm²) | Belum tersedia |
| OpenROAD | Utilisasi, kepadatan, panjang jalur | Belum tersedia |
| OpenROAD | Daya internal, perpindahan, kebocoran, dan total (mW) | Belum tersedia |

### Interpretasi luas dan daya

Pemeriksaan pertama membandingkan kontribusi logika kombinasi dan register. Pembentukan sindrom melibatkan banyak XOR, sementara register antar tahap dan pencacah membutuhkan sel sekuensial. Sel dengan jumlah terbanyak belum tentu memakai area terbesar. Luas per tipe diperoleh dengan mempertimbangkan jumlah instans dan luas tiap sel.

Pada tata letak, dimensi inti dibandingkan dengan luas sel untuk mengukur ruang yang masih tersedia bagi perutean. Penempatan sejumlah besar pin keluaran pada satu sisi berpotensi memengaruhi distribusi sambungan. Konfigurasi `pin_order.cfg` mengelompokkan data serta pencacah di sisi selatan. Penilaian kepadatan lokal membutuhkan gambar KLayout dan laporan perutean.

Daya internal terkait aktivitas dalam sel. Daya perpindahan dipengaruhi kapasitansi jaringan dan frekuensi perubahan. Daya kebocoran tetap muncul ketika sinyal stabil. Perbandingan memerlukan informasi tegangan, frekuensi, dan asumsi aktivitas pada kedua rancangan.

<div class="page-break"></div>

## 6.6 Analisis waktu dan verifikasi fisik

Tabel 6.6 memisahkan kriteria penerimaan dari hasil pengukuran. Untuk periode 20 ns, kelulusan memerlukan pemeriksaan jalur maksimum dan minimum di seluruh kondisi operasi yang disyaratkan. Bukti akhir meliputi laporan sebelum dan sesudah perutean serta daftar jalur yang dianalisis.

**Tabel 6.6 Kriteria waktu dan verifikasi tata letak**

| Pemeriksaan | Kriteria atau informasi yang diperlukan | Hasil |
| --- | --- | --- |
| OpenSTA, *setup* | WNS ≥ 0 ns, TNS = 0 ns | Belum tersedia |
| OpenSTA, *hold* | WNS ≥ 0 ns, TNS = 0 ns | Belum tersedia |
| Jalur kritis | Register awal dan akhir, sel, jaringan, waktu tiba dan batas waktu | Belum tersedia |
| DRC Magic dan KLayout | Nol pelanggaran pada pemeriksaan yang ditetapkan | Belum tersedia |
| LVS Netgen | Konektivitas sesuai dengan netlist acuan | Belum tersedia |
| Antena | Jumlah dan lokasi pelanggaran | Belum tersedia |

Margin *setup* adalah waktu yang diizinkan dikurangi waktu tiba data. Pada pemeriksaan *hold*, data harus tetap stabil sampai melewati batas minimum. WNS merangkum margin terburuk, sedangkan TNS mengakumulasi pelanggaran negatif. Pelaporan menyertakan kondisi operasi dan satuan. Titik akhir yang tidak mendapat batasan waktu juga perlu diidentifikasi sebelum menyimpulkan kelulusan.

Salah satu jalur yang layak diperiksa menghubungkan register hasil injeksi, pohon XOR sindrom, pembanding indeks, dan register data hasil. Jalur tersebut merupakan hipotesis dari arsitektur. Penetapan jalur kritis bergantung pada laporan OpenSTA. Bila komponen keterlambatan jaringan dominan, posisi sel dan panjang rute dapat menjelaskan perubahan sesudah perutean. Bila keterlambatan sel dominan, kedalaman logika dan beban keluaran perlu ditelusuri.

<div class="page-break"></div>

## 6.7 Perbandingan FPGA dan ASIC

Tabel 6.7 memperlihatkan ruang lingkup kedua implementasi dan status pengukurannya. FPGA menggunakan pembungkus papan, sedangkan ASIC menggunakan inti portabel. Kontribusi penapis sakelar dan tampilan perlu dipisahkan ketika membandingkan pemakaian logika.

**Tabel 6.7 Perbandingan implementasi FPGA dan ASIC**

| Besaran | FPGA | ASIC Sky130 |
| --- | --- | --- |
| Modul teratas | `top_wrapper` | `hamming_core` |
| Target | 50 MHz dengan konfigurasi bawaan | 50 MHz, periode 20 ns |
| Logika | LUT/LE dan FF belum diukur | Sel standar dan FF belum diukur |
| I/O logis | 44 bit sebelum adaptasi | 48 bit sebelum penambahan pad |
| Kinerja | Fmax belum tersedia | Margin STA dan jalur kritis belum tersedia |
| Area | Utilisasi perangkat belum tersedia | Luas sel, inti, dan die belum tersedia |
| Daya | Laporan daya FPGA belum tersedia | Komponen dan daya total belum tersedia |

FPGA memungkinkan pengujian ulang dengan memprogram perangkat yang sama. ASIC memberikan kebebasan memetakan logika ke pilihan sel dan penempatan spesifik proses. Angka frekuensi baru dapat dibandingkan setelah batas waktu dan jalur yang dianalisis diketahui. Pengukuran daya papan juga mencakup komponen yang berada di luar inti, sehingga cakupan pengukuran perlu dinyatakan.

## 6.8 Biaya deteksi dan koreksi

Varian paritas menambah 1/16 atau 6,25% terhadap data asli. SECDED menambah 6/16 atau 37,5%. Selisihnya lima bit per kata. Sebagai imbalannya, kesalahan satu bit dapat dipulihkan dan dua perubahan dapat dikenali. Untuk menghitung persentase kenaikan luas, selisih luas sel SECDED dan paritas dibagi luas sel paritas lalu dikalikan 100%. Nilai luas dan daya kedua hasil sintesis masih diperlukan.

<div class="page-break"></div>

# BAB VII — KESIMPULAN DAN SARAN

## 7.1 Kesimpulan

1. Rancangan memenuhi kebutuhan arsitektur berupa inti SystemVerilog dengan jalur data 16 bit, kata kode 22 bit, tiga kelas injeksi, dan pengendali lima keadaan. Antarmuka khusus papan berada di luar inti.
2. Model Python meluluskan 2.453.504 kasus pada cakupan Tabel 6.1. Arsip pengujian RTL mencatat 65.536 vektor pembentukan kode, 16.256 vektor dekode, dan 32 transaksi UART lulus. Lima dari lima transisi utama tercakup. Gambar 6.1 menunjukkan bahwa status diperlukan untuk membedakan data utuh setelah koreksi dan keluaran yang harus ditolak.
3. Pembungkus FPGA dan program terminal telah tersedia. Demonstrasi, pemakaian LUT, FF dan pin fisik serta Fmax aktual masih memerlukan hasil implementasi papan.
4. Konfigurasi Sky130 menetapkan periode 20 ns. Kelulusan DRC dan LVS serta pemenuhan waktu belum dapat ditetapkan tanpa GDSII dan laporan verifikasi akhir.
5. SECDED menambah lima bit dibandingkan paritas tunggal. Dampak biaya pada area, frekuensi, dan daya masih harus diukur pada kedua implementasi.

## 7.2 Saran

Pengujian berikutnya perlu mengarsipkan rekaman sinyal, log, identitas perangkat, dan nomor revisi bersama hasil demo. Setelah jalur kritis diketahui, tim dapat mengevaluasi penambahan register di antara pembentukan sindrom dan koreksi. Perbandingan sebelum dan sesudah perubahan perlu mencakup latensi, jumlah register, dan frekuensi maksimum.

Eksperimen lanjutan dapat membandingkan Sky130 dengan GF180MCU pada batas waktu yang disamakan. Analisis harus menyebutkan pustaka dan kondisi operasi tiap proses. Dengan demikian, perbedaan keputusan optimasi dapat ditelusuri bersama perbedaan teknologi.

<div class="page-break"></div>

# DAFTAR PUSTAKA

1. Tim pengampu Aplikasi Sistem Digital, *Tugas Besar Aplikasi Sistem Digital*, slide 4–8 dan 20–25.
2. AMD/Xilinx, [XAPP383, Single Error Correction and Double Error Detection](https://docs.amd.com/api/khub/documents/zAw4Jht5U2KgU14jtl39~A/content#page=1).
3. Tim proyek, [Repositori Hamming SECDED, revisi a36d107](https://github.com/razanhaqiyya/hamming-secded/commit/a36d107dd2d40991e49bea12d0fa6bc1c3b41ce9).
4. Tim proyek, [Draf laporan historis, revisi 92a778f](https://github.com/razanhaqiyya/hamming-secded/blob/92a778f/docs/Laporan_Tugas_Besar_Hamming_SECDED.md).
5. LibreLane Contributors, [Dokumentasi LibreLane](https://librelane.readthedocs.io/en/stable/).
6. *Brief Pembuatan Laporan Tugas Besar*, Tema 02, ACK3DAB3, S1 Teknik Komputer, Universitas Telkom, hlm. 1–3.

<div class="page-break"></div>

# LAMPIRAN A — PERNYATAAN PENGGUNAAN AI

Asisten AI digunakan untuk menyusun dan menyunting naskah berdasarkan pedoman tugas besar, brief penulisan, dan kode sumber proyek. Bantuan mencakup penyusunan uraian teknis, pengecekan pemetaan port dan contoh transaksi, pelaksanaan pengujian model Python, serta penataan tabel dan format cetak. Gambar arsitektur, diagram keadaan, peta bit, dan rekaman simulasi berasal dari arsip proyek [4].

Hasil simulasi historis diberi keterangan sumber. Data pengukuran FPGA dan ASIC hanya dapat diisi dari bukti implementasi yang bersangkutan. Tim penyusun bertanggung jawab atas verifikasi hasil, ketepatan referensi, serta persetujuan naskah akhir.

<div class="page-break"></div>

# LAMPIRAN B — KODE SUMBER

Listing B.1 sampai B.7 memuat modul utama dan penguji dari revisi acuan [3]. Berkas pendukung UART, pembungkus, serta model Python tersedia di repositori yang sama.

**Listing B.1 Pembentukan kata SECDED (src/hamming_enc.sv)**

```systemverilog
module hamming_enc (
    input  logic [15:0] data_i,
    output logic [21:0] cw_o
);

    logic p1, p2, p4, p8, p16, p0;
    logic [21:1] cw_no_p0;

    always_comb begin
        // Hamming parity bits (even parity over respective bit-index groups)
        // p1 (pos 1): 3, 5, 7, 9, 11, 13, 15, 17, 19, 21
        p1  = data_i[0]  ^ data_i[1]  ^ data_i[3]  ^ data_i[4]  ^ data_i[6]  ^
              data_i[8]  ^ data_i[10] ^ data_i[11] ^ data_i[13] ^ data_i[15];

        // p2 (pos 2): 3, 6, 7, 10, 11, 14, 15, 18, 19
        p2  = data_i[0]  ^ data_i[2]  ^ data_i[3]  ^ data_i[5]  ^ data_i[6]  ^
              data_i[9]  ^ data_i[10] ^ data_i[12] ^ data_i[13];

        // p4 (pos 4): 5, 6, 7, 12, 13, 14, 15, 20, 21
        p4  = data_i[1]  ^ data_i[2]  ^ data_i[3]  ^ data_i[7]  ^ data_i[8]  ^
              data_i[9]  ^ data_i[10] ^ data_i[14] ^ data_i[15];

        // p8 (pos 8): 9, 10, 11, 12, 13, 14, 15
        p8  = data_i[4]  ^ data_i[5]  ^ data_i[6]  ^ data_i[7]  ^ data_i[8]  ^
              data_i[9]  ^ data_i[10];

        // p16 (pos 16): 17, 18, 19, 20, 21
        p16 = data_i[11] ^ data_i[12] ^ data_i[13] ^ data_i[14] ^ data_i[15];

        // Assemble bits 21..1
        cw_no_p0[1]     = p1;
        cw_no_p0[2]     = p2;
        cw_no_p0[3]     = data_i[0];
        cw_no_p0[4]     = p4;
        cw_no_p0[7:5]   = data_i[3:1];
        cw_no_p0[8]     = p8;
        cw_no_p0[15:9]  = data_i[10:4];
        cw_no_p0[16]    = p16;
        cw_no_p0[21:17] = data_i[15:11];

        // Overall even parity at bit 0 (XOR of bits 1..21)
        p0 = ^cw_no_p0;

        // Final 22-bit codeword
        cw_o = {cw_no_p0, p0};
    end

endmodule
```

**Listing B.2 Dekode dan koreksi selektif (src/hamming_dec.sv)**

```systemverilog
module hamming_dec (
    input  logic [21:0] cw_i,
    output logic [15:0] data_o,
    output logic [1:0]  status_o,
    output logic [4:0]  syndrome_o
);

    localparam logic [1:0] STATUS_OK            = 2'b00;
    localparam logic [1:0] STATUS_CORRECTED     = 2'b01;
    localparam logic [1:0] STATUS_UNCORRECTABLE = 2'b10;

    logic [4:0] syn;
    logic       overall;
    logic       correct_data;

    always_comb begin
        // 5-bit Hamming syndrome (XOR of all bit positions where bit is 1)
        syn[0] = cw_i[1]  ^ cw_i[3]  ^ cw_i[5]  ^ cw_i[7]  ^ cw_i[9]  ^ cw_i[11] ^
                 cw_i[13] ^ cw_i[15] ^ cw_i[17] ^ cw_i[19] ^ cw_i[21];

        syn[1] = cw_i[2]  ^ cw_i[3]  ^ cw_i[6]  ^ cw_i[7]  ^ cw_i[10] ^ cw_i[11] ^
                 cw_i[14] ^ cw_i[15] ^ cw_i[18] ^ cw_i[19];

        syn[2] = cw_i[4]  ^ cw_i[5]  ^ cw_i[6]  ^ cw_i[7]  ^ cw_i[12] ^ cw_i[13] ^
                 cw_i[14] ^ cw_i[15] ^ cw_i[20] ^ cw_i[21];

        syn[3] = cw_i[8]  ^ cw_i[9]  ^ cw_i[10] ^ cw_i[11] ^ cw_i[12] ^ cw_i[13] ^
                 cw_i[14] ^ cw_i[15];

        syn[4] = cw_i[16] ^ cw_i[17] ^ cw_i[18] ^ cw_i[19] ^ cw_i[20] ^ cw_i[21];

        // Overall parity across all 22 bits
        overall = ^cw_i;

        // Default assignments (prevent unintended latches)
        correct_data = 1'b0;
        status_o     = STATUS_OK;

        if (syn == 5'd0 && !overall) begin
            // No error
            status_o = STATUS_OK;
        end else if (syn == 5'd0 && overall) begin
            // 1-bit error in overall parity bit (position 0); data bits intact
            status_o = STATUS_CORRECTED;
        end else if (syn <= 5'd21 && overall) begin
            // 1-bit error at position = syn (1..21)
            status_o     = STATUS_CORRECTED;
            correct_data = 1'b1;
        end else begin
            // 2-bit error (syn != 0, overall == 0) or 3+ bit error (syn > 21, overall == 1)
            status_o = STATUS_UNCORRECTABLE;
        end

        // Extract and selectively flip the 16 data bits if 1-bit error hit a data position
        data_o[0]  = cw_i[3]  ^ (correct_data && (syn == 5'd3));
        data_o[1]  = cw_i[5]  ^ (correct_data && (syn == 5'd5));
        data_o[2]  = cw_i[6]  ^ (correct_data && (syn == 5'd6));
        data_o[3]  = cw_i[7]  ^ (correct_data && (syn == 5'd7));
        data_o[4]  = cw_i[9]  ^ (correct_data && (syn == 5'd9));
        data_o[5]  = cw_i[10] ^ (correct_data && (syn == 5'd10));
        data_o[6]  = cw_i[11] ^ (correct_data && (syn == 5'd11));
        data_o[7]  = cw_i[12] ^ (correct_data && (syn == 5'd12));
        data_o[8]  = cw_i[13] ^ (correct_data && (syn == 5'd13));
        data_o[9]  = cw_i[14] ^ (correct_data && (syn == 5'd14));
        data_o[10] = cw_i[15] ^ (correct_data && (syn == 5'd15));
        data_o[11] = cw_i[17] ^ (correct_data && (syn == 5'd17));
        data_o[12] = cw_i[18] ^ (correct_data && (syn == 5'd18));
        data_o[13] = cw_i[19] ^ (correct_data && (syn == 5'd19));
        data_o[14] = cw_i[20] ^ (correct_data && (syn == 5'd20));
        data_o[15] = cw_i[21] ^ (correct_data && (syn == 5'd21));

        syndrome_o = syn;
    end

endmodule
```

**Listing B.3 Injeksi berbasis LFSR (src/error_injector.sv)**

```systemverilog
// ============================================================================
// Module      : error_injector
// Description : Controllable 0/1/2-bit Error Injector for 22-bit Codewords
//               Uses a 16-bit maximal-length Galois LFSR (x^16+x^14+x^13+x^11+1)
//               to pick distinct bit positions in [0..21] without wasting pins.
//               mode_i:
//                 2'b00 : No error (pass-through)
//                 2'b01 : Flip 1 bit at pos1_o
//                 2'b10 : Flip 2 distinct bits at pos1_o and pos2_o
//                 2'b11 : Flip 2 distinct bits at pos1_o and pos2_o
// Portability : Pure synthesizable SystemVerilog, zero vendor primitives.
// ============================================================================

module error_injector #(
    parameter logic [15:0] LFSR_SEED = 16'hACE1
) (
    input  logic        clk_i,
    input  logic        rst_n_i,
    input  logic        step_i,
    input  logic [21:0] cw_i,
    input  logic [1:0]  mode_i,
    output logic [21:0] cw_o
);

    logic [15:0] lfsr_r;
    logic [4:0]  raw1, pos1;
    logic [4:0]  raw_off, off_mod, offset;
    logic [5:0]  pos2_sum;
    logic [4:0]  pos2;
    logic [21:0] mask1, mask2, flip_mask;

    // 16-bit Galois LFSR advances on step_i
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            lfsr_r <= LFSR_SEED;
        end else if (step_i) begin
            if (lfsr_r[0]) begin
                lfsr_r <= (lfsr_r >> 1) ^ 16'hB400;
            end else begin
                lfsr_r <= (lfsr_r >> 1);
            end
        end
    end

    // Combinational position mapping (mod 22 without division) & bit flipping
    always_comb begin
        raw1 = lfsr_r[4:0];
        if (raw1 >= 5'd22) begin
            pos1 = raw1 - 5'd22;
        end else begin
            pos1 = raw1;
        end

        raw_off = lfsr_r[9:5];
        if (raw_off >= 5'd21) begin
            off_mod = raw_off - 5'd21;
        end else begin
            off_mod = raw_off;
        end
        offset = off_mod + 5'd1; // Range: 1..21 -> guarantees pos2 != pos1

        pos2_sum = {1'b0, pos1} + {1'b0, offset};
        if (pos2_sum >= 6'd22) begin
            pos2 = pos2_sum[4:0] - 5'd22;
        end else begin
            pos2 = pos2_sum[4:0];
        end

        mask1 = 22'd1 << pos1;
        mask2 = 22'd1 << pos2;

        unique case (mode_i)
            2'b00:   flip_mask = 22'd0;
            2'b01:   flip_mask = mask1;
            2'b10:   flip_mask = mask1 | mask2;
            2'b11:   flip_mask = mask1 | mask2;
            default: flip_mask = 22'd0;
        endcase

        cw_o = cw_i ^ flip_mask;
    end

endmodule
```

**Listing B.4 Pengendali utama dan UART (src/hamming_core.sv)**

```systemverilog
// ============================================================================
// Module      : hamming_core
// Description : Portable Top-Level Core for Hamming SECDED (22,16) Link
//               with Controllable Error Injector and 5-State Enum FSM:
//                 ST_IDLE   -> Receive 16-bit data (2 UART bytes: MSB, LSB)
//                 ST_ENCODE -> Encode 16-bit data into 22-bit SECDED codeword
//                 ST_INJECT -> Inject 0/1/2-bit errors per mode_i
//                 ST_DECODE -> Decode 22-bit codeword, latch status & counters
//                 ST_REPORT -> Transmit 3-byte packet via UART TX:
//                              Byte 0: {status[1:0], 1'b0, syndrome[4:0]}
//                              Byte 1: decoded_data[15:8]
//                              Byte 2: decoded_data[7:0]
// Portability : Identical RTL used for Simulation, FPGA, and LibreLane ASIC.
//               Zero PLLs, pin mappings, or vendor primitives.
// ============================================================================

module hamming_core #(
    parameter int CLKS_PER_BIT = 434 // 50 MHz / 115200 baud
) (
    input  logic        clk_i,
    input  logic        rst_n_i,
    input  logic        rx_i,
    input  logic [1:0]  mode_i,
    output logic        tx_o,
    output logic [1:0]  status_o,
    output logic [15:0] data_o,
    output logic [7:0]  cnt_ok_o,
    output logic [7:0]  cnt_corr_o,
    output logic [7:0]  cnt_uncorr_o
);

    // ------------------------------------------------------------------------
    // 5-State Control FSM (enum-encoded)
    // ------------------------------------------------------------------------
    typedef enum logic [2:0] {
        ST_IDLE   = 3'd0,
        ST_ENCODE = 3'd1,
        ST_INJECT = 3'd2,
        ST_DECODE = 3'd3,
        ST_REPORT = 3'd4
    } core_state_t;

    core_state_t state_r, state_next;

    // UART RX signals
    logic [7:0] rx_byte;
    logic       rx_valid;
    logic       rx_hi_done_r, rx_hi_done_next;

    // UART TX signals
    logic       tx_start;
    logic [7:0] tx_byte;
    logic       tx_busy;
    logic [1:0] tx_step_r, tx_step_next;
    logic       tx_wait_r, tx_wait_next;

    // Datapath pipeline registers
    logic [15:0] data_in_r, data_in_next;
    logic [21:0] cw_enc_w, cw_enc_r, cw_enc_next;
    logic [21:0] cw_inj_w, cw_inj_r, cw_inj_next;
    logic [15:0] data_dec_w, data_dec_r, data_dec_next;
    logic [1:0]  status_w, status_r, status_next;
    logic [4:0]  syndrome_w, syndrome_r, syndrome_next;
    logic        inj_step;

    // Statistics counters
    logic [7:0]  cnt_ok_r, cnt_ok_next;
    logic [7:0]  cnt_corr_r, cnt_corr_next;
    logic [7:0]  cnt_uncorr_r, cnt_uncorr_next;

    // ------------------------------------------------------------------------
    // Datapath Submodule Instantiations
    // ------------------------------------------------------------------------
    uart_rx #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) u_uart_rx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .rx_i    (rx_i),
        .data_o  (rx_byte),
        .valid_o (rx_valid)
    );

    hamming_enc u_hamming_enc (
        .data_i (data_in_r),
        .cw_o   (cw_enc_w)
    );

    error_injector u_error_injector (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .step_i  (inj_step),
        .cw_i    (cw_enc_r),
        .mode_i  (mode_i),
        .cw_o    (cw_inj_w)
    );

    hamming_dec u_hamming_dec (
        .cw_i       (cw_inj_r),
        .data_o     (data_dec_w),
        .status_o   (status_w),
        .syndrome_o (syndrome_w)
    );

    uart_tx #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) u_uart_tx (
        .clk_i   (clk_i),
        .rst_n_i (rst_n_i),
        .start_i (tx_start),
        .data_i  (tx_byte),
        .tx_o    (tx_o),
        .busy_o  (tx_busy)
    );

    // ------------------------------------------------------------------------
    // Sequential State & Datapath Registers
    // ------------------------------------------------------------------------
    always_ff @(posedge clk_i or negedge rst_n_i) begin
        if (!rst_n_i) begin
            state_r      <= ST_IDLE;
            rx_hi_done_r <= 1'b0;
            tx_step_r    <= 2'd0;
            tx_wait_r    <= 1'b0;
            data_in_r    <= 16'd0;
            cw_enc_r     <= 22'd0;
            cw_inj_r     <= 22'd0;
            data_dec_r   <= 16'd0;
            status_r     <= 2'd0;
            syndrome_r   <= 5'd0;
            cnt_ok_r     <= 8'd0;
            cnt_corr_r   <= 8'd0;
            cnt_uncorr_r <= 8'd0;
        end else begin
            state_r      <= state_next;
            rx_hi_done_r <= rx_hi_done_next;
            tx_step_r    <= tx_step_next;
            tx_wait_r    <= tx_wait_next;
            data_in_r    <= data_in_next;
            cw_enc_r     <= cw_enc_next;
            cw_inj_r     <= cw_inj_next;
            data_dec_r   <= data_dec_next;
            status_r     <= status_next;
            syndrome_r   <= syndrome_next;
            cnt_ok_r     <= cnt_ok_next;
            cnt_corr_r   <= cnt_corr_next;
            cnt_uncorr_r <= cnt_uncorr_next;
        end
    end

    // ------------------------------------------------------------------------
    // Combinational FSM & Control Logic
    // ------------------------------------------------------------------------
    always_comb begin
        // Default hold values (strictly latch-free)
        state_next      = state_r;
        rx_hi_done_next = rx_hi_done_r;
        tx_step_next    = tx_step_r;
        tx_wait_next    = tx_wait_r;
        data_in_next    = data_in_r;
        cw_enc_next     = cw_enc_r;
        cw_inj_next     = cw_inj_r;
        data_dec_next   = data_dec_r;
        status_next     = status_r;
        syndrome_next   = syndrome_r;
        cnt_ok_next     = cnt_ok_r;
        cnt_corr_next   = cnt_corr_r;
        cnt_uncorr_next = cnt_uncorr_r;

        inj_step = 1'b0;
        tx_start = 1'b0;
        tx_byte  = 8'd0;

        unique case (state_r)
            ST_IDLE: begin
                tx_step_next = 2'd0;
                tx_wait_next = 1'b0;
                if (rx_valid) begin
                    if (!rx_hi_done_r) begin
                        data_in_next[15:8] = rx_byte;
                        rx_hi_done_next    = 1'b1;
                    end else begin
                        data_in_next[7:0]  = rx_byte;
                        rx_hi_done_next    = 1'b0;
                        state_next         = ST_ENCODE;
                    end
                end
            end

            ST_ENCODE: begin
                cw_enc_next = cw_enc_w;
                state_next  = ST_INJECT;
            end

            ST_INJECT: begin
                cw_inj_next = cw_inj_w;
                inj_step    = 1'b1;
                state_next  = ST_DECODE;
            end

            ST_DECODE: begin
                data_dec_next = data_dec_w;
                status_next   = status_w;
                syndrome_next = syndrome_w;

                unique case (status_w)
                    2'b00:   cnt_ok_next     = cnt_ok_r + 8'd1;
                    2'b01:   cnt_corr_next   = cnt_corr_r + 8'd1;
                    2'b10:   cnt_uncorr_next = cnt_uncorr_r + 8'd1;
                    default: cnt_uncorr_next = cnt_uncorr_r + 8'd1;
                endcase

                tx_step_next = 2'd0;
                tx_wait_next = 1'b0;
                state_next   = ST_REPORT;
            end

            ST_REPORT: begin
                // Select byte to transmit
                unique case (tx_step_r)
                    2'd0:    tx_byte = {status_r, 1'b0, syndrome_r};
                    2'd1:    tx_byte = data_dec_r[15:8];
                    2'd2:    tx_byte = data_dec_r[7:0];
                    default: tx_byte = 8'd0;
                endcase

                if (!tx_wait_r) begin
                    if (!tx_busy) begin
                        tx_start     = 1'b1;
                        tx_wait_next = 1'b1;
                    end
                end else begin
                    if (!tx_busy) begin
                        tx_wait_next = 1'b0;
                        if (tx_step_r == 2'd2) begin
                            tx_step_next = 2'd0;
                            state_next   = ST_IDLE;
                        end else begin
                            tx_step_next = tx_step_r + 2'd1;
                        end
                    end
                end
            end

            default: begin
                state_next = ST_IDLE;
            end
        endcase
    end

    // ------------------------------------------------------------------------
    // Output Assignments
    // ------------------------------------------------------------------------
    assign status_o     = status_r;
    assign data_o       = data_dec_r;
    assign cnt_ok_o     = cnt_ok_r;
    assign cnt_corr_o   = cnt_corr_r;
    assign cnt_uncorr_o = cnt_uncorr_r;

endmodule
```

**Listing B.5 Pengujian unit (tb/tb_hamming.sv)**

```systemverilog
`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_hamming
// Description : Self-checking testbench for hamming_enc (65,536 vectors) and
//               hamming_dec (16,256 vectors: 0-bit, 1-bit, and 2-bit errors)
//               verified against Python golden model vectors.
// ============================================================================

module tb_hamming;

    logic [15:0] enc_data_i;
    logic [21:0] enc_cw_o;

    logic [21:0] dec_cw_i;
    logic [15:0] dec_data_o;
    logic [1:0]  dec_status_o;
    logic [4:0]  dec_syndrome_o;

    hamming_enc u_enc (
        .data_i (enc_data_i),
        .cw_o   (enc_cw_o)
    );

    hamming_dec u_dec (
        .cw_i       (dec_cw_i),
        .data_o     (dec_data_o),
        .status_o   (dec_status_o),
        .syndrome_o (dec_syndrome_o)
    );

    integer fd, rc;
    integer enc_pass, enc_fail;
    integer dec_pass, dec_fail;

    logic [15:0] exp_data;
    logic [21:0] exp_cw;
    logic [3:0]  exp_status_hex;
    logic [7:0]  exp_syn_hex;
    logic [23:0] cw_hex;

    initial begin
        $dumpfile("tb_hamming.vcd");
        $dumpvars(0, tb_hamming);

        enc_data_i = 16'd0;
        dec_cw_i   = 22'd0;
        enc_pass   = 0;
        enc_fail   = 0;
        dec_pass   = 0;
        dec_fail   = 0;

        // --------------------------------------------------------------------
        // 1. Worked Example Verification (0xABCD -> 0x2B78CA)
        // --------------------------------------------------------------------
        enc_data_i = 16'hABCD;
        #5;
        if (enc_cw_o !== 22'h2B78CA) begin
            $display("[FAIL] Example 0xABCD: got 0x%06X, expected 0x2B78CA", enc_cw_o);
            enc_fail = enc_fail + 1;
        end else begin
            $display("[INFO] Worked example 0xABCD -> 0x%06X matched!", enc_cw_o);
        end

        // 0-bit error
        dec_cw_i = 22'h2B78CA;
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b00 || dec_syndrome_o !== 5'd0) begin
            $display("[FAIL] Example 0-bit: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 1-bit error at pos 9
        dec_cw_i = 22'h2B78CA ^ (22'd1 << 9);
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b01 || dec_syndrome_o !== 5'd9) begin
            $display("[FAIL] Example 1-bit pos9: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 2-bit error at pos 9 and 14
        dec_cw_i = 22'h2B78CA ^ (22'd1 << 9) ^ (22'd1 << 14);
        #5;
        if (dec_status_o !== 2'b10 || dec_syndrome_o !== 5'd7) begin
            $display("[FAIL] Example 2-bit pos9&14: st=%0d syn=%0d", dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // 1-bit error at pos 0 (overall parity)
        dec_cw_i = 22'h2B78CA ^ 22'd1;
        #5;
        if (dec_data_o !== 16'hABCD || dec_status_o !== 2'b01 || dec_syndrome_o !== 5'd0) begin
            $display("[FAIL] Example 1-bit pos0: data=%04X st=%0d syn=%0d", dec_data_o, dec_status_o, dec_syndrome_o);
            dec_fail = dec_fail + 1;
        end

        // --------------------------------------------------------------------
        // 2. Exhaustive Encoder Verification (65,536 vectors)
        // --------------------------------------------------------------------
        fd = $fopen("vec_enc.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_enc.hex");
            $finish;
        end
        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h\n", exp_data, cw_hex);
            if (rc == 2) begin
                enc_data_i = exp_data;
                exp_cw     = cw_hex[21:0];
                #1;
                if (enc_cw_o === exp_cw) begin
                    enc_pass = enc_pass + 1;
                end else begin
                    if (enc_fail < 10)
                        $display("[FAIL] ENC data=0x%04X got=0x%06X exp=0x%06X", exp_data, enc_cw_o, exp_cw);
                    enc_fail = enc_fail + 1;
                end
            end
        end
        $fclose(fd);

        // --------------------------------------------------------------------
        // 3. Comprehensive Decoder Verification (16,256 vectors)
        // --------------------------------------------------------------------
        fd = $fopen("vec_dec.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_dec.hex");
            $finish;
        end
        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h %h %h\n", cw_hex, exp_data, exp_status_hex, exp_syn_hex);
            if (rc == 4) begin
                dec_cw_i = cw_hex[21:0];
                #1;
                if (dec_status_o === exp_status_hex[1:0] &&
                    dec_syndrome_o === exp_syn_hex[4:0] &&
                    (dec_status_o == 2'b10 || dec_data_o === exp_data)) begin
                    dec_pass = dec_pass + 1;
                end else begin
                    if (dec_fail < 10)
                        $display("[FAIL] DEC cw=0x%06X got(d=%04X st=%0d syn=%0d) exp(d=%04X st=%0d syn=%0d)",
                                 dec_cw_i, dec_data_o, dec_status_o, dec_syndrome_o,
                                 exp_data, exp_status_hex[1:0], exp_syn_hex[4:0]);
                    dec_fail = dec_fail + 1;
                end
            end
        end
        $fclose(fd);

        $display("============================================================");
        $display("tb_hamming Summary:");
        $display("  Encoder : %0d PASS, %0d FAIL", enc_pass, enc_fail);
        $display("  Decoder : %0d PASS, %0d FAIL", dec_pass, dec_fail);
        if (enc_fail == 0 && dec_fail == 0 && enc_pass == 65536 && dec_pass == 16256) begin
            $display("  RESULT  : PASS (100%% match with Python golden model)");
        end else begin
            $display("  RESULT  : FAIL");
        end
        $display("============================================================");
        $finish;
    end

endmodule
```

**Listing B.6 Pengujian transaksi (tb/tb_core.sv)**

```systemverilog
`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_core
// Description : End-to-end self-checking testbench for hamming_core.sv
//               - Drives real 8N1 UART frames into rx_i
//               - Captures 3-byte UART response frames from tx_o
//               - Verifies every transaction against Python golden model
//                 (vec_core.hex) across modes 0, 1, 2, 3
//               - Measures 100% FSM state and transition coverage
//               - Dumps tb_core.vcd for GTKWave waveform inspection
// ============================================================================

module tb_core;

    localparam int CLK_PERIOD_NS = 20; // 50 MHz
    localparam int CLKS_PER_BIT  = 8;  // Fast baud divider for simulation

    logic        clk_i;
    logic        rst_n_i;
    logic        rx_i;
    logic [1:0]  mode_i;
    logic        tx_o;
    logic [1:0]  status_o;
    logic [15:0] data_o;
    logic [7:0]  cnt_ok_o;
    logic [7:0]  cnt_corr_o;
    logic [7:0]  cnt_uncorr_o;

    hamming_core #(
        .CLKS_PER_BIT(CLKS_PER_BIT)
    ) dut (
        .clk_i        (clk_i),
        .rst_n_i      (rst_n_i),
        .rx_i         (rx_i),
        .mode_i       (mode_i),
        .tx_o         (tx_o),
        .status_o     (status_o),
        .data_o       (data_o),
        .cnt_ok_o     (cnt_ok_o),
        .cnt_corr_o   (cnt_corr_o),
        .cnt_uncorr_o (cnt_uncorr_o)
    );

    // 50 MHz Clock generator
    initial clk_i = 1'b0;
    always #(CLK_PERIOD_NS / 2) clk_i = ~clk_i;

    // FSM state coverage counters
    integer cov_idle, cov_encode, cov_inject, cov_decode, cov_report;
    integer tr_idle_enc, tr_enc_inj, tr_inj_dec, tr_dec_rep, tr_rep_idle;
    logic [2:0] prev_state;

    always @(posedge clk_i) begin
        if (!rst_n_i) begin
            prev_state  <= 3'd0;
            cov_idle    <= 0;
            cov_encode  <= 0;
            cov_inject  <= 0;
            cov_decode  <= 0;
            cov_report  <= 0;
            tr_idle_enc <= 0;
            tr_enc_inj  <= 0;
            tr_inj_dec  <= 0;
            tr_dec_rep  <= 0;
            tr_rep_idle <= 0;
        end else begin
            case (dut.state_r)
                3'd0: cov_idle   <= cov_idle + 1;
                3'd1: cov_encode <= cov_encode + 1;
                3'd2: cov_inject <= cov_inject + 1;
                3'd3: cov_decode <= cov_decode + 1;
                3'd4: cov_report <= cov_report + 1;
                default: ;
            endcase
            if (prev_state == 3'd0 && dut.state_r == 3'd1) tr_idle_enc <= tr_idle_enc + 1;
            if (prev_state == 3'd1 && dut.state_r == 3'd2) tr_enc_inj  <= tr_enc_inj + 1;
            if (prev_state == 3'd2 && dut.state_r == 3'd3) tr_inj_dec  <= tr_inj_dec + 1;
            if (prev_state == 3'd3 && dut.state_r == 3'd4) tr_dec_rep  <= tr_dec_rep + 1;
            if (prev_state == 3'd4 && dut.state_r == 3'd0) tr_rep_idle <= tr_rep_idle + 1;
            prev_state <= dut.state_r;
        end
    end

    // Task: Transmit one 8N1 UART byte on rx_i
    task automatic uart_send_byte(input logic [7:0] b);
        integer i;
        begin
            // Start bit
            rx_i = 1'b0;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
            // 8 data bits LSB first
            for (i = 0; i < 8; i = i + 1) begin
                rx_i = b[i];
                repeat (CLKS_PER_BIT) @(posedge clk_i);
            end
            // Stop bit
            rx_i = 1'b1;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    // Task: Receive one 8N1 UART byte from tx_o
    task automatic uart_recv_byte(output logic [7:0] b);
        integer i;
        begin
            // Wait for falling edge (start bit)
            @(negedge tx_o);
            // Sample in the middle of start bit
            repeat (CLKS_PER_BIT / 2) @(posedge clk_i);
            // Sample 8 data bits
            for (i = 0; i < 8; i = i + 1) begin
                repeat (CLKS_PER_BIT) @(posedge clk_i);
                b[i] = tx_o;
            end
            // Wait stop bit
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    integer fd, rc;
    integer tx_pass, tx_fail, tx_num;
    integer exp_ok_cnt, exp_corr_cnt, exp_uncorr_cnt;
    logic [3:0]  v_mode;
    logic [15:0] v_data_in, v_exp_data;
    logic [3:0]  v_exp_status;
    logic [7:0]  v_exp_syn;

    logic [7:0]  resp0, resp1, resp2;
    logic [15:0] got_data;
    logic [1:0]  got_status;
    logic [4:0]  got_syn;

    initial begin
        $dumpfile("tb_core.vcd");
        $dumpvars(0, tb_core);

        rst_n_i        = 1'b0;
        rx_i           = 1'b1;
        mode_i         = 2'b00;
        tx_pass        = 0;
        tx_fail        = 0;
        tx_num         = 0;
        exp_ok_cnt     = 0;
        exp_corr_cnt   = 0;
        exp_uncorr_cnt = 0;

        repeat (5) @(posedge clk_i);
        rst_n_i = 1'b1;
        repeat (5) @(posedge clk_i);

        fd = $fopen("vec_core.hex", "r");
        if (fd == 0) begin
            $display("[ERROR] Cannot open vec_core.hex");
            $finish;
        end

        while (!$feof(fd)) begin
            rc = $fscanf(fd, "%h %h %h %h %h\n", v_mode, v_data_in, v_exp_data, v_exp_status, v_exp_syn);
            if (rc == 5) begin
                tx_num = tx_num + 1;
                mode_i = v_mode[1:0];
                repeat (2) @(posedge clk_i);

                // Send 16-bit data (MSB then LSB) and concurrently capture 3-byte reply
                fork
                    begin
                        uart_send_byte(v_data_in[15:8]);
                        uart_send_byte(v_data_in[7:0]);
                    end
                    begin
                        uart_recv_byte(resp0);
                        uart_recv_byte(resp1);
                        uart_recv_byte(resp2);
                    end
                join

                repeat (4) @(posedge clk_i);

                got_status = resp0[7:6];
                got_syn    = resp0[4:0];
                got_data   = {resp1, resp2};

                if (v_exp_status[1:0] == 2'b00) exp_ok_cnt = exp_ok_cnt + 1;
                else if (v_exp_status[1:0] == 2'b01) exp_corr_cnt = exp_corr_cnt + 1;
                else exp_uncorr_cnt = exp_uncorr_cnt + 1;

                if (got_status === v_exp_status[1:0] &&
                    got_syn    === v_exp_syn[4:0] &&
                    got_data   === v_exp_data &&
                    status_o   === v_exp_status[1:0] &&
                    data_o     === v_exp_data &&
                    cnt_ok_o     === exp_ok_cnt[7:0] &&
                    cnt_corr_o   === exp_corr_cnt[7:0] &&
                    cnt_uncorr_o === exp_uncorr_cnt[7:0]) begin
                    tx_pass = tx_pass + 1;
                end else begin
                    $display("[FAIL] Tx #%0d mode=%0d in=0x%04X | got(d=%04X st=%0d syn=%0d) exp(d=%04X st=%0d syn=%0d) | cnt(%0d,%0d,%0d)",
                             tx_num, v_mode, v_data_in, got_data, got_status, got_syn,
                             v_exp_data, v_exp_status[1:0], v_exp_syn[4:0],
                             cnt_ok_o, cnt_corr_o, cnt_uncorr_o);
                    tx_fail = tx_fail + 1;
                end
            end
        end
        $fclose(fd);

        // Allow final ST_REPORT -> ST_IDLE transition to complete after last stop bit
        repeat (CLKS_PER_BIT + 4) @(posedge clk_i);

        $display("============================================================");
        $display("tb_core End-to-End Summary:");
        $display("  Transactions : %0d PASS, %0d FAIL (total %0d)", tx_pass, tx_fail, tx_num);
        $display("  Counters     : OK=%0d, CORRECTED=%0d, UNCORRECTABLE=%0d",
                 cnt_ok_o, cnt_corr_o, cnt_uncorr_o);
        $display("  FSM State Coverage:");
        $display("    ST_IDLE=%0d, ST_ENCODE=%0d, ST_INJECT=%0d, ST_DECODE=%0d, ST_REPORT=%0d",
                 cov_idle, cov_encode, cov_inject, cov_decode, cov_report);
        $display("  FSM Transition Coverage:");
        $display("    IDLE->ENC=%0d, ENC->INJ=%0d, INJ->DEC=%0d, DEC->REP=%0d, REP->IDLE=%0d",
                 tr_idle_enc, tr_enc_inj, tr_inj_dec, tr_dec_rep, tr_rep_idle);
        if (tx_fail == 0 && tx_pass == 32 &&
            tr_idle_enc == 32 && tr_enc_inj == 32 && tr_inj_dec == 32 &&
            tr_dec_rep == 32 && tr_rep_idle == 32) begin
            $display("  RESULT       : PASS (100%% functional + 100%% FSM coverage)");
        end else begin
            $display("  RESULT       : FAIL");
        end
        $display("============================================================");
        $finish;
    end

endmodule
```

**Listing B.7 Pengujian paritas tunggal (tb/tb_detect_only.sv)**

```systemverilog
`timescale 1ns/1ps
// ============================================================================
// Testbench   : tb_detect_only
// Description : Verifies detect_only (17,16 even parity) baseline to contrast
//               with SECDED: 1-bit error is detected (cannot correct) and
//               2-bit error escapes undetected (false OK).
// ============================================================================

module tb_detect_only;

    localparam int CLK_PERIOD_NS = 20;
    localparam int CLKS_PER_BIT  = 8;

    logic        clk_i, rst_n_i, rx_i, tx_o;
    logic [1:0]  mode_i, status_o;
    logic [15:0] data_o;
    logic [7:0]  cnt_ok_o, cnt_err_o;

    detect_only #(.CLKS_PER_BIT(CLKS_PER_BIT)) dut (
        .clk_i     (clk_i),
        .rst_n_i   (rst_n_i),
        .rx_i      (rx_i),
        .mode_i    (mode_i),
        .tx_o      (tx_o),
        .status_o  (status_o),
        .data_o    (data_o),
        .cnt_ok_o  (cnt_ok_o),
        .cnt_err_o (cnt_err_o)
    );

    initial clk_i = 1'b0;
    always #(CLK_PERIOD_NS / 2) clk_i = ~clk_i;

    task automatic uart_send_byte(input logic [7:0] b);
        integer i;
        begin
            rx_i = 1'b0;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
            for (i = 0; i < 8; i = i + 1) begin
                rx_i = b[i];
                repeat (CLKS_PER_BIT) @(posedge clk_i);
            end
            rx_i = 1'b1;
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    task automatic uart_recv_byte(output logic [7:0] b);
        integer i;
        begin
            @(negedge tx_o);
            repeat (CLKS_PER_BIT / 2) @(posedge clk_i);
            for (i = 0; i < 8; i = i + 1) begin
                repeat (CLKS_PER_BIT) @(posedge clk_i);
                b[i] = tx_o;
            end
            repeat (CLKS_PER_BIT) @(posedge clk_i);
        end
    endtask

    logic [7:0] r0, r1, r2;
    integer fail_cnt;

    initial begin
        $dumpfile("tb_detect_only.vcd");
        $dumpvars(0, tb_detect_only);

        rst_n_i  = 1'b0;
        rx_i     = 1'b1;
        mode_i   = 2'b00;
        fail_cnt = 0;

        repeat (5) @(posedge clk_i);
        rst_n_i = 1'b1;
        repeat (5) @(posedge clk_i);

        // Mode 0: No error -> OK (0xABCD)
        mode_i = 2'b00;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b00 || data_o !== 16'hABCD) fail_cnt = fail_cnt + 1;

        // Mode 1: 1-bit error -> Detected as ERROR (2'b10), NOT corrected
        mode_i = 2'b01;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b10) fail_cnt = fail_cnt + 1;

        // Mode 2: 2-bit error -> Escapes parity (false OK = 2'b00, corrupted data!)
        mode_i = 2'b10;
        fork
            begin uart_send_byte(8'hAB); uart_send_byte(8'hCD); end
            begin uart_recv_byte(r0); uart_recv_byte(r1); uart_recv_byte(r2); end
        join
        repeat (3) @(posedge clk_i);
        if (status_o !== 2'b00 || data_o === 16'hABCD) fail_cnt = fail_cnt + 1;

        $display("============================================================");
        $display("tb_detect_only Summary: fail_cnt=%0d (Mode 1 detected uncorrectable, Mode 2 silent corruption confirmed)", fail_cnt);
        if (fail_cnt == 0)
            $display("  RESULT : PASS");
        else
            $display("  RESULT : FAIL");
        $display("============================================================");
        $finish;
    end

endmodule
```
