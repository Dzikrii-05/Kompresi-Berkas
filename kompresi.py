"""
Aplikasi Kompresi Berkas mini (RLE, Huffman, LZ77) - Python 3, tanpa library tambahan.

GUI   : python kompresi.py
CLI   : python kompresi.py c <file/folder> <rle|huffman|lz77> [-o keluaran]
        python kompresi.py d <file.kres/.huff/.rle> [-o folder_tujuan]
"""
import os
import sys
import time
import heapq
import struct
import argparse
from collections import Counter

MAGIC = b"KRES"
ALGOS = {"rle": 1, "huffman": 2, "lz77": 3}
ALGO_NAMA = {v: k for k, v in ALGOS.items()}
EKSTENSI = {"rle": ".rle", "huffman": ".huff", "lz77": ".kres"}


# ---------------------------------------------------------------- RLE
def rle_enc(data):
    out = bytearray()
    i, n = 0, len(data)
    while i < n:
        b = data[i]
        j = i + 1
        while j < n and data[j] == b and j - i < 255:
            j += 1
        out += bytes((j - i, b))
        i = j
    return bytes(out)


def rle_dec(data, size):
    out = bytearray()
    for i in range(0, len(data), 2):
        out += bytes((data[i + 1],)) * data[i]
    return bytes(out)


# ------------------------------------------------------------ Huffman
def _kode_huffman(freq):
    items = sorted(freq.items())
    if len(items) == 1:
        return {items[0][0]: "0"}
    heap = [(f, i, s) for i, (s, f) in enumerate(items)]
    heapq.heapify(heap)
    urut = len(heap)
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap)
        f2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, urut, (a, b)))
        urut += 1
    kode = {}

    def jalan(node, awal):
        if isinstance(node, int):
            kode[node] = awal
        else:
            jalan(node[0], awal + "0")
            jalan(node[1], awal + "1")

    jalan(heap[0][2], "")
    return kode


def huff_enc(data):
    freq = Counter(data)
    out = bytearray(struct.pack(">H", len(freq)))
    for s, f in sorted(freq.items()):
        out += struct.pack(">BI", s, f)
    if not data:
        return bytes(out)
    kode = _kode_huffman(freq)
    buf = ""
    for i in range(0, len(data), 65536):
        buf += "".join(kode[b] for b in data[i:i + 65536])
        n = len(buf) // 8 * 8
        if n:
            out += int(buf[:n], 2).to_bytes(n // 8, "big")
            buf = buf[n:]
    if buf:
        buf += "0" * (8 - len(buf))
        out += bytes((int(buf, 2),))
    return bytes(out)


def huff_dec(data, size):
    jumlah = struct.unpack(">H", data[:2])[0]
    freq, pos = {}, 2
    for _ in range(jumlah):
        s, f = struct.unpack(">BI", data[pos:pos + 5])
        freq[s] = f
        pos += 5
    if size == 0:
        return b""
    kode = _kode_huffman(freq)
    balik = {v: k for k, v in kode.items()}
    tabel = [format(i, "08b") for i in range(256)]
    out = bytearray()
    cur = ""
    payload = data[pos:]
    for i in range(0, len(payload), 65536):
        bits = "".join(tabel[b] for b in payload[i:i + 65536])
        for ch in bits:
            cur += ch
            s = balik.get(cur)
            if s is not None:
                out.append(s)
                cur = ""
                if len(out) == size:
                    return bytes(out)
    return bytes(out)


# --------------------------------------------------------------- LZ77
# Jendela 4095 byte, panjang cocok 3..18. Token: flag 8-bit per 8 item,
# literal = 1 byte, match = 2 byte (12 bit offset + 4 bit panjang-3).
W, MAXL, MINL = 4095, 18, 3


def lz_enc(data):
    n = len(data)
    tabel = {}
    out = bytearray()
    chunk = bytearray()
    flags = bit = 0
    i = 0

    def sisip(p):
        if p + 2 < n:
            tabel.setdefault(data[p:p + 3], []).append(p)

    while i < n:
        best_len = best_off = 0
        if i + 2 < n:
            for p in reversed(tabel.get(data[i:i + 3], [])[-32:]):
                if i - p > W:
                    break
                l = 3
                while l < MAXL and i + l < n and data[p + l] == data[i + l]:
                    l += 1
                if l > best_len:
                    best_len, best_off = l, i - p
                    if l == MAXL:
                        break
        if best_len >= MINL:
            flags |= 1 << bit
            chunk += struct.pack(">H", (best_off << 4) | (best_len - MINL))
            for k in range(best_len):
                sisip(i + k)
            i += best_len
        else:
            chunk.append(data[i])
            sisip(i)
            i += 1
        bit += 1
        if bit == 8:
            out.append(flags)
            out += chunk
            chunk = bytearray()
            flags = bit = 0
    if bit:
        out.append(flags)
        out += chunk
    return bytes(out)


def lz_dec(data, size):
    out = bytearray()
    pos, n = 0, len(data)
    while pos < n and len(out) < size:
        flags = data[pos]
        pos += 1
        for bit in range(8):
            if pos >= n or len(out) >= size:
                break
            if flags >> bit & 1:
                v = struct.unpack(">H", data[pos:pos + 2])[0]
                pos += 2
                off, l = v >> 4, (v & 15) + MINL
                for _ in range(l):
                    out.append(out[-off])
            else:
                out.append(data[pos])
                pos += 1
    return bytes(out)


ENC = {1: rle_enc, 2: huff_enc, 3: lz_enc}
DEC = {1: rle_dec, 2: huff_dec, 3: lz_dec}


# ------------------------------------------------------ Folder <-> bytes
def pack_folder(path):
    entri = []
    for root, _, files in os.walk(path):
        for f in sorted(files):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, path).replace(os.sep, "/")
            with open(full, "rb") as fh:
                entri.append((rel, fh.read()))
    out = bytearray(struct.pack(">I", len(entri)))
    for rel, isi in entri:
        nama = rel.encode("utf-8")
        out += struct.pack(">HQ", len(nama), len(isi)) + nama + isi
    return bytes(out)


def unpack_folder(data, tujuan):
    jumlah = struct.unpack(">I", data[:4])[0]
    pos = 4
    for _ in range(jumlah):
        ln, sz = struct.unpack(">HQ", data[pos:pos + 10])
        pos += 10
        rel = data[pos:pos + ln].decode("utf-8")
        pos += ln
        full = os.path.join(tujuan, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(data[pos:pos + sz])
        pos += sz


# ---------------------------------------------------------- API utama
def kompres(sumber, algo, keluaran=None):
    """Kompres file/folder. Return dict statistik."""
    sumber = os.path.abspath(sumber)
    folder = os.path.isdir(sumber)
    nama = os.path.basename(sumber.rstrip("/\\"))
    if folder:
        data = pack_folder(sumber)
    else:
        with open(sumber, "rb") as f:
            data = f.read()
    t0 = time.perf_counter()
    payload = ENC[ALGOS[algo]](data)
    waktu = time.perf_counter() - t0
    nb = nama.encode("utf-8")
    header = struct.pack(">4sBBQH", MAGIC, ALGOS[algo], int(folder), len(data), len(nb)) + nb
    keluaran = keluaran or sumber + EKSTENSI[algo]
    with open(keluaran, "wb") as f:
        f.write(header + payload)
    hasil = os.path.getsize(keluaran)
    asli = len(data)
    return {
        "keluaran": keluaran, "algoritma": algo, "asli": asli, "hasil": hasil,
        "rasio": (1 - hasil / asli) * 100 if asli else 0.0, "waktu": waktu,
    }


def dekompres(sumber, tujuan=None):
    """Dekompres arsip. Return path hasil."""
    with open(sumber, "rb") as f:
        raw = f.read()
    magic, algo, folder, size, ln = struct.unpack(">4sBBQH", raw[:16])
    if magic != MAGIC:
        raise ValueError("Bukan berkas hasil aplikasi ini (magic tidak cocok).")
    nama = raw[16:16 + ln].decode("utf-8")
    data = DEC[algo](raw[16 + ln:], size)
    if len(data) != size:
        raise ValueError("Data rusak: ukuran hasil tidak cocok.")
    tujuan = tujuan or os.path.dirname(os.path.abspath(sumber))
    os.makedirs(tujuan, exist_ok=True)
    out = os.path.join(tujuan, nama)
    if os.path.exists(out):  # jangan timpa file asli
        base, ext = os.path.splitext(out)
        out = base + "_dekompres" + ext
    if folder:
        os.makedirs(out, exist_ok=True)
        unpack_folder(data, out)
    else:
        with open(out, "wb") as f:
            f.write(data)
    return out


def ringkasan(s):
    return (f"Algoritma      : {s['algoritma'].upper()}\n"
            f"Ukuran asli    : {s['asli']:,} byte\n"
            f"Ukuran hasil   : {s['hasil']:,} byte\n"
            f"Rasio kompresi : {s['rasio']:.2f} %\n"
            f"Waktu kompresi : {s['waktu']:.4f} detik\n"
            f"Disimpan di    : {s['keluaran']}")


# ---------------------------------------------------------------- GUI
def jalankan_gui():
    import threading
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    BG, PRIMER, GELAP, TEKS, ABU = "#F4F6FB", "#4F46E5", "#3730A3", "#1F2937", "#6B7280"
    F = "Segoe UI"

    root = tk.Tk()
    root.title("Aplikasi Kompresi Berkas")
    root.geometry("780x720")
    root.minsize(700, 660)
    root.configure(bg=BG)

    st = ttk.Style()
    st.theme_use("clam")
    st.configure("TFrame", background=BG)
    st.configure("Kartu.TFrame", background="white")
    st.configure("TLabel", background=BG, foreground=TEKS, font=(F, 10))
    st.configure("Kartu.TLabel", background="white", foreground=TEKS, font=(F, 10))
    st.configure("Judul.TLabel", background="white", foreground=TEKS, font=(F, 11, "bold"))
    st.configure("Kecil.TLabel", background="white", foreground=ABU, font=(F, 9))
    st.configure("Angka.TLabel", background="white", foreground=PRIMER, font=(F, 16, "bold"))
    st.configure("Status.TLabel", background=BG, foreground=ABU, font=(F, 9))
    st.configure("TRadiobutton", background="white", foreground=TEKS, font=(F, 10))
    st.map("TRadiobutton", background=[("active", "white")])
    st.configure("Primer.TButton", background=PRIMER, foreground="white", borderwidth=0,
                 font=(F, 10, "bold"), padding=(18, 9))
    st.map("Primer.TButton", background=[("active", GELAP), ("disabled", "#A5B4FC")])
    st.configure("Sekunder.TButton", background="#E0E7FF", foreground=GELAP, borderwidth=0,
                 font=(F, 10, "bold"), padding=(18, 9))
    st.map("Sekunder.TButton", background=[("active", "#C7D2FE"), ("disabled", "#EEF2FF")])
    st.configure("Kecil.TButton", background="#E5E7EB", foreground=TEKS, borderwidth=0,
                 font=(F, 9), padding=(10, 6))
    st.map("Kecil.TButton", background=[("active", "#D1D5DB")])
    st.configure("Treeview", rowheight=26, font=(F, 9), background="white",
                 fieldbackground="white", borderwidth=0)
    st.configure("Treeview.Heading", font=(F, 9, "bold"), background="#E0E7FF",
                 foreground=GELAP, borderwidth=0)
    st.configure("Horizontal.TProgressbar", troughcolor="#E5E7EB", background=PRIMER,
                 borderwidth=0, thickness=6)

    def kartu(induk):
        k = ttk.Frame(induk, style="Kartu.TFrame", padding=14)
        k.pack(fill="x", pady=(0, 10))
        return k

    # ---- header
    head = tk.Frame(root, bg=PRIMER)
    head.pack(fill="x")
    tk.Label(head, text="Aplikasi Kompresi Berkas", bg=PRIMER, fg="white",
             font=(F, 18, "bold")).pack(anchor="w", padx=22, pady=(16, 0))
    tk.Label(head, text="RLE  •  Huffman  •  LZ77", bg=PRIMER, fg="#C7D2FE",
             font=(F, 10)).pack(anchor="w", padx=22, pady=(0, 14))

    body = ttk.Frame(root, padding=(18, 14))
    body.pack(fill="both", expand=True)

    path = tk.StringVar()
    algo = tk.StringVar(value="huffman")

    # ---- kartu 1: pilih berkas
    k1 = kartu(body)
    ttk.Label(k1, text="1. Pilih file atau folder", style="Judul.TLabel").pack(anchor="w")
    baris = ttk.Frame(k1, style="Kartu.TFrame")
    baris.pack(fill="x", pady=(8, 0))
    ttk.Entry(baris, textvariable=path, font=(F, 10)).pack(side="left", fill="x", expand=True,
                                                            ipady=4)
    ttk.Button(baris, text="Pilih File", style="Kecil.TButton",
               command=lambda: path.set(filedialog.askopenfilename(
                   filetypes=[("Semua file", "*.*"),
                              ("Arsip kompresi", "*.kres *.huff *.rle")]) or path.get())
               ).pack(side="left", padx=(8, 0))
    ttk.Button(baris, text="Pilih Folder", style="Kecil.TButton",
               command=lambda: path.set(filedialog.askdirectory() or path.get())
               ).pack(side="left", padx=(6, 0))

    # ---- kartu 2: algoritma
    k2 = kartu(body)
    ttk.Label(k2, text="2. Pilih algoritma", style="Judul.TLabel").pack(anchor="w")
    for nilai, nama, ket in [
        ("rle", "RLE", "Cocok untuk data yang berulang berturut-turut (mis. gambar BMP)"),
        ("huffman", "Huffman", "Kode pendek untuk byte yang sering muncul"),
        ("lz77", "LZ77", "Mencari urutan byte yang pernah muncul (terbaik untuk teks)"),
    ]:
        r = ttk.Frame(k2, style="Kartu.TFrame")
        r.pack(fill="x", pady=(6, 0))
        ttk.Radiobutton(r, text=nama, value=nilai, variable=algo, width=9).pack(side="left")
        ttk.Label(r, text=ket, style="Kecil.TLabel").pack(side="left")

    # ---- tombol aksi + progress
    aksi = ttk.Frame(body)
    aksi.pack(fill="x", pady=(0, 6))
    b_kom = ttk.Button(aksi, text="Kompres", style="Primer.TButton")
    b_kom.pack(side="left")
    b_dek = ttk.Button(aksi, text="Dekompres", style="Sekunder.TButton")
    b_dek.pack(side="left", padx=(10, 0))
    bar = ttk.Progressbar(body, mode="indeterminate")
    bar.pack(fill="x", pady=(0, 4))
    status = ttk.Label(body, text="Pilih file lalu klik Kompres.", style="Status.TLabel",
                       wraplength=720)
    status.pack(anchor="w", pady=(0, 8))

    # ---- statistik
    stat = ttk.Frame(body)
    stat.pack(fill="x", pady=(0, 10))
    angka = {}
    for i, (kunci, judul) in enumerate([("asli", "Ukuran Asli"), ("hasil", "Ukuran Hasil"),
                                        ("rasio", "Rasio Kompresi"), ("waktu", "Waktu")]):
        c = ttk.Frame(stat, style="Kartu.TFrame", padding=12)
        c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
        stat.columnconfigure(i, weight=1, uniform="s")
        ttk.Label(c, text=judul, style="Kecil.TLabel").pack(anchor="w")
        angka[kunci] = ttk.Label(c, text="-", style="Angka.TLabel")
        angka[kunci].pack(anchor="w")

    # ---- riwayat
    ttk.Label(body, text="Riwayat perbandingan", font=(F, 10, "bold")).pack(anchor="w")
    kol = ("file", "algo", "asli", "hasil", "rasio", "waktu")
    tabel = ttk.Treeview(body, columns=kol, show="headings", height=6)
    for k, judul, lebar in [("file", "File", 220), ("algo", "Algoritma", 80),
                            ("asli", "Asli (byte)", 100), ("hasil", "Hasil (byte)", 100),
                            ("rasio", "Rasio", 70), ("waktu", "Waktu (s)", 80)]:
        tabel.heading(k, text=judul)
        tabel.column(k, width=lebar, anchor="w" if k == "file" else "e")
    tabel.pack(fill="both", expand=True, pady=(4, 0))

    # ---- logika
    def sibuk(ya):
        for b in (b_kom, b_dek):
            b.state(["disabled"] if ya else ["!disabled"])
        if ya:
            bar.start(12)
        else:
            bar.stop()

    def kerja(fungsi, selesai):
        p = path.get()
        if not p or not os.path.exists(p):
            messagebox.showwarning("Peringatan", "Pilih file/folder yang valid dulu.")
            return
        sibuk(True)
        status.config(text="Memproses...")

        def thread():
            try:
                hasil, galat = fungsi(p), None
            except Exception as e:
                hasil, galat = None, e

            def akhir():
                sibuk(False)
                if galat:
                    status.config(text=f"Gagal: {galat}")
                else:
                    selesai(p, hasil)
            root.after(0, akhir)

        threading.Thread(target=thread, daemon=True).start()

    def selesai_kompres(p, s):
        angka["asli"].config(text=f"{s['asli']:,} B")
        angka["hasil"].config(text=f"{s['hasil']:,} B")
        angka["rasio"].config(text=f"{s['rasio']:.2f} %")
        angka["waktu"].config(text=f"{s['waktu']:.4f} s")
        status.config(text=f"Selesai. Disimpan di: {s['keluaran']}")
        tabel.insert("", 0, values=(os.path.basename(p.rstrip('/\\')), s["algoritma"].upper(),
                                    f"{s['asli']:,}", f"{s['hasil']:,}",
                                    f"{s['rasio']:.2f}%", f"{s['waktu']:.4f}"))

    def selesai_dekompres(p, out):
        status.config(text=f"Berhasil dekompres ke: {out}")

    b_kom.config(command=lambda: kerja(lambda p: kompres(p, algo.get()), selesai_kompres))
    b_dek.config(command=lambda: kerja(dekompres, selesai_dekompres))
    root.mainloop()


# ---------------------------------------------------------------- CLI
def main():
    # Tanpa argumen, atau dijalankan dari Jupyter/Spyder (argv berisi file kernel .json)
    if len(sys.argv) == 1 or sys.argv[1].endswith(".json") or "ipykernel" in sys.argv[0]:
        return jalankan_gui()
    ap = argparse.ArgumentParser(description="Kompresi berkas mini")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("c", help="kompres")
    c.add_argument("sumber")
    c.add_argument("algo", choices=list(ALGOS))
    c.add_argument("-o", "--out")
    d = sub.add_parser("d", help="dekompres")
    d.add_argument("sumber")
    d.add_argument("-o", "--out")
    a = ap.parse_args()
    if a.cmd == "c":
        print(ringkasan(kompres(a.sumber, a.algo, a.out)))
    else:
        print("Hasil:", dekompres(a.sumber, a.out))


if __name__ == "__main__":
    main()
