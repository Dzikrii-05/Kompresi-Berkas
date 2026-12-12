# Aplikasi Kompresi Berkas

Project Mata Kuliah Sistem Berkas: aplikasi kompresi berkas mini berbasis Python dengan tiga algoritma buatan sendiri (RLE, Huffman, dan LZ77).

| | |
|---|---|
| **Nama** | Muhammad Dzikri Abdul Gani |
| **NIM** | 251011401256 |
| **Kelas** | 03TPLP028 |
| **Repository** | https://github.com/Dzikrii-05/Kompresi-Berkas |

## Daftar Isi

1. [Pendahuluan](#1-pendahuluan)
2. [Fitur Aplikasi](#2-fitur-aplikasi)
3. [Lingkungan dan Teknologi](#3-lingkungan-dan-teknologi)
4. [Cara Kerja Aplikasi](#4-cara-kerja-aplikasi)
5. [Cara Kerja Algoritma](#5-cara-kerja-algoritma)
6. [Cara Instalasi dan Penggunaan](#6-cara-instalasi-dan-penggunaan)
7. [Kesimpulan](#7-kesimpulan)
8. [Lampiran](#lampiran)

---

## 1. Pendahuluan

### 1.1 Latar Belakang

Ukuran berkas yang besar memakan ruang penyimpanan dan memperlambat pengiriman data. Kompresi berkas mengurangi ukuran data tanpa menghilangkan informasinya, sehingga berkas dapat dikembalikan persis seperti aslinya. Aplikasi seperti WinRAR dan 7-Zip memakai prinsip ini. Pada project ini, algoritma kompresinya dibuat sendiri, bukan memakai library kompresi bawaan.

### 1.2 Tujuan

- Membuat aplikasi kompresi berkas yang dapat mengompres dan mendekompres berkas asli di Windows.
- Mengimplementasikan tiga algoritma kompresi lossless: RLE, Huffman, dan LZ77.
- Membandingkan kinerja ketiga algoritma pada beberapa jenis berkas.

## 2. Fitur Aplikasi

- Kompres satu berkas menjadi berkas berekstensi `.rle`, `.huff`, atau `.kres`.
- Dekompres berkas hasil kompresi sehingga kembali menjadi berkas asli 100% identik.
- Pilihan algoritma: RLE, Huffman, dan LZ77.
- Menampilkan perbandingan: ukuran asli, ukuran hasil, rasio kompresi (%), dan waktu kompresi.
- Kompres folder (banyak berkas sekaligus, termasuk subfolder).
- Riwayat perbandingan antar algoritma pada tabel di dalam aplikasi.
- Mode GUI (tkinter) dan mode CLI (baris perintah).

## 3. Lingkungan dan Teknologi

- Bahasa pemrograman: Python 3 (dikembangkan dengan Python 3.13 melalui Anaconda).
- Library: hanya library bawaan Python (`os`, `sys`, `time`, `heapq`, `struct`, `argparse`, `collections`, `threading`, `tkinter`). Tidak ada library tambahan yang perlu dipasang.
- Antarmuka: tkinter (ttk).
- Pembuat aplikasi `.exe`: PyInstaller.
- Berkas sumber: [`kompresi.py`](kompresi.py).

## 4. Cara Kerja Aplikasi

### 4.1 Struktur Berkas Program

Seluruh program berada dalam satu berkas, `kompresi.py`, yang terbagi menjadi beberapa bagian:

- **Bagian algoritma:** fungsi `rle_enc` / `rle_dec`, `huff_enc` / `huff_dec`, dan `lz_enc` / `lz_dec`.
- **Bagian folder:** fungsi `pack_folder` dan `unpack_folder` yang mengubah folder menjadi satu aliran data dan sebaliknya.
- **Fungsi utama:** `kompres()` dan `dekompres()`, dipakai bersama oleh GUI dan CLI.
- **Antarmuka:** `jalankan_gui()` untuk tampilan GUI dan `main()` untuk CLI.

### 4.2 Alur Kompresi

1. Pengguna memilih berkas atau folder dan memilih algoritma.
2. Jika yang dipilih folder, seluruh isinya dikemas menjadi satu aliran byte (nama path, ukuran, dan isi tiap berkas).
3. Data dikompres dengan algoritma pilihan, dan waktunya diukur.
4. Header ditulis di depan data terkompresi, lalu disimpan sebagai berkas baru.
5. Aplikasi menghitung ukuran asli, ukuran hasil, rasio kompresi, dan menampilkannya.

Rasio kompresi dihitung dengan rumus: `(1 - ukuran hasil / ukuran asli) x 100%`. Nilai negatif berarti hasil kompresi lebih besar daripada berkas asli.

### 4.3 Alur Dekompresi

1. Aplikasi membaca header dan memeriksa penanda `KRES`. Jika tidak cocok, berkas ditolak.
2. Algoritma yang dipakai dibaca dari header, lalu data didekompresi.
3. Ukuran hasil dibandingkan dengan ukuran asli yang tersimpan di header untuk memastikan data tidak rusak.
4. Berkas (atau folder) ditulis kembali dengan nama aslinya. Jika nama itu sudah ada, hasilnya diberi akhiran `_dekompres` agar berkas asli tidak tertimpa.

### 4.4 Format Berkas Hasil Kompresi

Setiap berkas hasil kompresi diawali header dengan susunan berikut.

| Bagian | Ukuran | Keterangan |
|---|:---:|---|
| Penanda | 4 byte | Teks `KRES` untuk mengenali berkas hasil aplikasi ini |
| Kode algoritma | 1 byte | 1 = RLE, 2 = Huffman, 3 = LZ77 |
| Penanda folder | 1 byte | 0 = berkas tunggal, 1 = folder |
| Ukuran data asli | 8 byte | Dipakai untuk memeriksa hasil dekompresi |
| Panjang nama asli | 2 byte | Panjang nama berkas atau folder asli |
| Nama asli | variabel | Nama berkas atau folder asli |
| Data terkompresi | variabel | Hasil keluaran algoritma |

Ekstensi hasil: RLE = `.rle`, Huffman = `.huff`, LZ77 = `.kres`.

## 5. Cara Kerja Algoritma

### 5.1 RLE (Run-Length Encoding)

RLE mengganti deretan byte yang sama berurutan dengan pasangan (jumlah, byte). Jumlah maksimal per pasangan adalah 255.

**Contoh:** data `AAAAABBC` (8 byte) disimpan sebagai `(5,A)(2,B)(1,C)`, yaitu 6 byte.

- **Kelebihan:** sederhana dan sangat cepat.
- **Kekurangan:** pada data yang jarang berulang berurutan (misalnya teks biasa), setiap byte menjadi 2 byte sehingga ukuran hasil bisa dua kali lipat.

### 5.2 Huffman

Huffman menghitung frekuensi tiap byte, lalu memberi kode bit yang pendek untuk byte yang sering muncul dan kode yang panjang untuk byte yang jarang muncul. Pohon Huffman dibangun dengan antrean prioritas (`heapq`). Tabel frekuensi disimpan di awal data agar proses dekompresi dapat membangun kode yang sama.

**Contoh:** pada data `AAAABBC`, huruf A muncul 4 kali, B 2 kali, dan C 1 kali. Huruf A mendapat kode `1`, B mendapat kode `01`, dan C mendapat kode `00`. Data 7 huruf (56 bit) menjadi hanya 10 bit.

- **Kelebihan:** efektif bila sebaran byte tidak merata (teks, tabel).
- **Kekurangan:** tidak memanfaatkan pola berulang antar-kalimat, dan tabel frekuensi menambah ukuran pada berkas kecil.

### 5.3 LZ77

LZ77 mencari urutan byte yang sudah pernah muncul dalam jendela 4095 byte terakhir. Jika ditemukan kecocokan sepanjang 3 sampai 18 byte, urutan itu diganti dengan referensi (jarak, panjang) sebesar 2 byte. Jika tidak ada kecocokan, byte ditulis apa adanya. Setiap 8 token didahului satu byte penanda yang menandai mana yang literal dan mana yang referensi. Pencarian dipercepat dengan tabel hash yang menyimpan posisi kemunculan setiap 3 byte.

**Contoh:** pada data `abcabcabc` (9 byte), tiga huruf pertama (`abc`) ditulis apa adanya. Sisanya adalah pengulangan, sehingga cukup diganti satu referensi (jarak 3, panjang 6). Hasilnya 1 byte penanda + 3 byte literal + 2 byte referensi = 6 byte.

- **Kelebihan:** sangat baik untuk data yang punya pengulangan pola, seperti teks dan berkas terstruktur.
- **Kekurangan:** paling lambat di antara ketiganya.

### 5.4 Ringkasan Perbandingan

| Algoritma | Prinsip | Cocok untuk | Kelemahan |
|---|---|---|---|
| RLE | Mengganti deretan byte sama dengan (jumlah, byte) | Data dengan deretan byte sama yang panjang | Memperbesar teks dan data acak |
| Huffman | Kode bit pendek untuk byte yang sering muncul | Teks dan data dengan sebaran byte tidak merata | Tidak memanfaatkan pengulangan urutan byte |
| LZ77 | Mengganti urutan berulang dengan (jarak, panjang) | Teks, tabel, dan berkas dengan pola berulang | Paling lambat dan memakai lebih banyak memori |

## 6. Cara Instalasi dan Penggunaan

### 6.1 Menjalankan dari Kode Python

1. Pasang Python 3 atau Anaconda.
2. Buka Anaconda Prompt dan pindah ke folder berisi `kompresi.py`.
3. Jalankan perintah berikut:

```
python kompresi.py
```

Sebaiknya dijalankan dari Anaconda Prompt atau terminal, bukan dari Jupyter Notebook.

### 6.2 Menjalankan Aplikasi (.exe)

1. Unduh [`Aplikasi-Kompresi.exe`](Aplikasi-Kompresi.exe) dari repository ini.
2. Klik dua kali berkas tersebut. Python tidak perlu dipasang.
3. Jika Windows menampilkan peringatan, pilih **More info** lalu **Run anyway**. Peringatan ini muncul karena aplikasi buatan sendiri belum bertanda tangan digital.

### 6.3 Memakai Mode GUI

**Kompres:**

1. Klik **Pilih File** atau **Pilih Folder**.
2. Pilih algoritma (RLE, Huffman, atau LZ77).
3. Klik **Kompres**.
4. Hasil tampil pada kotak ukuran asli, ukuran hasil, rasio, dan waktu, serta tercatat pada tabel riwayat. Berkas hasil disimpan di folder yang sama dengan berkas asli.

**Dekompres:**

1. Klik **Pilih File** lalu pilih berkas `.rle`, `.huff`, atau `.kres`.
2. Klik **Dekompres**.
3. Berkas asli muncul kembali di folder yang sama.

Jika nama berkas asli sudah ada di folder yang sama, hasil dekompresi diberi akhiran `_dekompres` agar berkas asli tidak tertimpa.

### 6.4 Memakai Mode CLI

Kompres (pilihan algoritma: `rle`, `huffman`, `lz77`):

```
python kompresi.py c namaberkas huffman
```

Dekompres:

```
python kompresi.py d namaberkas.huff
```

### 6.5 Membuat Aplikasi .exe

1. Pasang PyInstaller dengan perintah berikut:

```
pip install pyinstaller
```

2. Jalankan perintah pembuatan aplikasi:

```
pyinstaller --onefile --windowed --name "Aplikasi-Kompresi" kompresi.py
```

Hasil akhirnya berupa berkas `Aplikasi-Kompresi.exe` di dalam folder `dist`.

## 7. Kesimpulan

- Aplikasi kompresi berkas dengan tiga algoritma (RLE, Huffman, LZ77) berhasil dibuat dan mampu mengembalikan berkas asli 100% identik.
- Setiap algoritma punya cara kerja dan kecocokan data yang berbeda: RLE untuk deretan byte sama yang panjang, Huffman untuk data dengan sebaran byte tidak merata, dan LZ77 untuk data dengan urutan byte yang berulang.
- Berkas yang sudah terkompres atau berupa data acak sulit dikompres lebih jauh dengan algoritma-algoritma ini.

### 7.1 Pengembangan Selanjutnya

- Menambahkan algoritma gabungan seperti DEFLATE (LZ77 ditambah Huffman) untuk rasio yang lebih baik.
- Menambahkan progress bar bertahap untuk berkas yang sangat besar.
- Menambahkan pemilihan folder tujuan hasil dekompresi pada GUI.

## Lampiran

- Kode sumber: [`kompresi.py`](kompresi.py)
- Aplikasi: [`Aplikasi-Kompresi.exe`](Aplikasi-Kompresi.exe)
- Repository: https://github.com/Dzikrii-05/Kompresi-Berkas
