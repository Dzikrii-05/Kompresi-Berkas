# Aplikasi Kompresi Berkas

Project Sistem Berkas: aplikasi kompresi berkas mini berbasis Python
dengan tiga algoritma buatan sendiri.

## Fitur
- Algoritma kompresi: RLE, Huffman, dan LZ77
- Kompres satu file atau satu folder sekaligus
- Dekompres kembali menjadi file asli 100% identik
- Menampilkan ukuran asli, ukuran hasil, rasio kompresi (%), dan waktu kompresi
- Riwayat perbandingan antar algoritma
- Mode GUI (tkinter) dan mode CLI

## Cara Menjalankan
Membutuhkan Python 3 (tidak perlu library tambahan).

GUI:

    python kompresi.py

CLI:

    python kompresi.py c namafile huffman
    python kompresi.py d namafile.huff

## Format Hasil Kompresi
| Algoritma | Ekstensi |
|-----------|----------|
| RLE       | .rle     |
| Huffman   | .huff    |
| LZ77      | .kres    |

## Pembuat
Muhammad Dzikri Abdul Gani
