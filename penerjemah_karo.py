"""
PENERJEMAH BAHASA KARO -> BAHASA INDONESIA
Jalankan: python penerjemah_karo.py
(file kamus.json harus berada di folder yang sama)

Materi: 1 Variabel/Tipe Data/Array | 2 Pengkondisian | 3 Perulangan
        4 Function & Method | 5 OOP | 6 Stack (History) & Queue | 7 GUI
"""
import json
import os
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ---------- 1. VARIABEL, TIPE DATA, ARRAY ----------
NAMA_APLIKASI = "Penerjemah Karo → Indonesia"          # str
TANDA_BACA = (".", ",", "!", "?", ";", ":")            # tuple
FILE_KAMUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kamus.json")


# ---------- 4. FUNCTION ----------
def rapikan_kalimat(daftar_kata):
    """Gabungkan kata jadi kalimat; tanda baca menempel, huruf awal kapital."""
    kalimat = ""
    for kata in daftar_kata:                           # 3. perulangan
        if kalimat == "" or kata in TANDA_BACA:        # 2. pengkondisian
            kalimat += kata
        else:
            kalimat += " " + kata
    return kalimat[:1].upper() + kalimat[1:]


# ---------- 6. STACK (HISTORY) & QUEUE (5. OOP) ----------
class Stack:
    """LIFO - dipakai untuk menyimpan HISTORY (riwayat) terjemahan.
    Terjemahan terbaru ada di puncak stack, jadi tampil paling atas."""
    def __init__(self):
        self.data = []

    def push(self, item):
        self.data.append(item)

    def pop(self):
        return self.data.pop() if self.data else None

    def peek(self):
        return self.data[-1] if self.data else None

    def kosong(self):
        return len(self.data) == 0

    def bersihkan(self):
        self.data.clear()


class Queue:
    """FIFO - dipakai untuk antrian kalimat."""
    def __init__(self):
        self.data = []

    def enqueue(self, item):
        self.data.append(item)

    def dequeue(self):
        return self.data.pop(0) if self.data else None

    def kosong(self):
        return len(self.data) == 0

    def bersihkan(self):
        self.data.clear()


# ---------- 5. OOP: KAMUS & PENERJEMAH ----------
class Kamus:
    """Membaca & menyimpan database kamus.json."""
    def __init__(self, file_data=FILE_KAMUS):
        self.file_data = file_data
        with open(file_data, "r", encoding="utf-8") as f:
            self.data = json.load(f)["kamus"]          # dictionary

    def simpan(self):
        with open(self.file_data, "w", encoding="utf-8") as f:
            json.dump({"kamus": self.data}, f, ensure_ascii=False, indent=2)

    def tambah(self, karo, indonesia):
        karo, indonesia = karo.strip().lower(), indonesia.strip().lower()
        if karo == "" or indonesia == "":
            return False
        self.data[karo] = indonesia
        self.simpan()
        return True

    def frasa_terpanjang(self):
        return max(len(k.split()) for k in self.data)


class Penerjemah:
    def __init__(self, kamus):
        self.kamus = kamus

    def terjemahkan_baris(self, teks):
        """Return (hasil, daftar_kata_tak_dikenal)."""
        token = re.findall(r"[\w'-]+|[^\w\s]", teks.lower())
        maks = self.kamus.frasa_terpanjang()
        hasil, tak_dikenal = [], []
        i = 0
        while i < len(token):                                  # 3. while
            for panjang in range(maks, 0, -1):                 # frasa panjang dulu
                kunci = " ".join(token[i:i + panjang])
                if kunci in self.kamus.data:
                    hasil.append(self.kamus.data[kunci])
                    i += panjang
                    break
            else:                                              # tidak ada yang cocok
                kata = token[i]
                if kata in TANDA_BACA or kata.isdigit():
                    hasil.append(kata)
                else:
                    hasil.append(f"[{kata}]")
                    tak_dikenal.append(kata)
                i += 1
        return rapikan_kalimat(hasil), tak_dikenal

    def terjemahkan(self, teks):
        hasil_baris, tak_dikenal = [], []
        for baris in teks.splitlines():
            hasil, tak = self.terjemahkan_baris(baris) if baris.strip() else ("", [])
            hasil_baris.append(hasil)
            tak_dikenal += tak
        return "\n".join(hasil_baris), tak_dikenal


# ---------- 7. GUI ----------
class Aplikasi(tk.Tk):
    def __init__(self, penerjemah):
        super().__init__()
        self.title(NAMA_APLIKASI)
        self.geometry("900x560")
        self.penerjemah = penerjemah
        self.riwayat = Stack()
        self.antrian = Queue()
        self.buat_tampilan()

    def buat_tampilan(self):
        ttk.Label(self, text=NAMA_APLIKASI, font=("Segoe UI", 16, "bold")).pack(pady=8)

        ttk.Label(self, text="Bahasa Karo:").pack(anchor="w", padx=10)
        self.input = tk.Text(self, height=7, font=("Segoe UI", 11))
        self.input.pack(fill="x", padx=10, pady=4)

        tombol = ttk.Frame(self)
        tombol.pack(pady=6)
        for teks, aksi in [("Terjemahkan", self.terjemahkan),
                           ("Tambah ke Antrian", self.tambah_antrian),
                           ("Proses Antrian", self.proses_antrian),
                           ("Lihat Antrian", self.lihat_antrian),
                           ("Riwayat", self.lihat_riwayat),
                           ("Tambah Kata", self.tambah_kata)]:
            ttk.Button(tombol, text=teks, command=aksi).pack(side="left", padx=3)

        ttk.Label(self, text="Bahasa Indonesia:").pack(anchor="w", padx=10)
        self.output = tk.Text(self, height=7, font=("Segoe UI", 11), bg="#f1f1f1")
        self.output.pack(fill="x", padx=10, pady=4)

        self.status = ttk.Label(self, text="Siap.", relief="sunken", anchor="w")
        self.status.pack(fill="x", side="bottom")

    # --- helper ---
    def tulis(self, widget, teks):
        widget.delete("1.0", "end")
        widget.insert("1.0", teks)

    # --- aksi tombol ---
    def terjemahkan(self):
        teks = self.input.get("1.0", "end").strip()
        if teks == "":
            messagebox.showwarning("Peringatan", "Teks masih kosong.")
            return
        hasil, tak = self.penerjemah.terjemahkan(teks)
        self.tulis(self.output, hasil)
        self.riwayat.push((teks, hasil))                       # simpan ke history (stack push)
        if tak:
            self.status.config(text="Kata belum ada di kamus: " + ", ".join(sorted(set(tak))))
        else:
            self.status.config(text="Terjemahan selesai.")

    def tambah_antrian(self):
        for baris in self.input.get("1.0", "end").splitlines():
            if baris.strip():
                self.antrian.enqueue(baris.strip())            # queue enqueue
        self.tulis(self.input, "")
        self.status.config(text=f"Antrian: {len(self.antrian.data)} kalimat.")

    def proses_antrian(self):
        if self.antrian.kosong():
            messagebox.showinfo("Info", "Antrian kosong.")
            return
        hasil_semua = []
        while not self.antrian.kosong():                       # queue dequeue (FIFO)
            asal = self.antrian.dequeue()
            hasil, _ = self.penerjemah.terjemahkan_baris(asal)
            hasil_semua.append(f"{asal}  →  {hasil}")
            self.riwayat.push((asal, hasil))
        self.tulis(self.output, "\n".join(hasil_semua))
        self.status.config(text="Antrian selesai diproses.")

    def lihat_antrian(self):
        if self.antrian.kosong():
            messagebox.showinfo("Antrian", "Antrian masih kosong.")
            return

        win = tk.Toplevel(self)
        win.title("Isi Antrian")
        win.geometry("520x320")
        ttk.Label(win, text="Urutan proses: nomor 1 diproses lebih dulu (FIFO)").pack(pady=6)

        daftar = tk.Listbox(win, font=("Segoe UI", 10))
        daftar.pack(fill="both", expand=True, padx=8, pady=4)
        nomor = 1
        for kalimat in self.antrian.data:              # 3. perulangan
            daftar.insert("end", f"{nomor}. {kalimat}")
            nomor += 1

        def kosongkan():
            if messagebox.askyesno("Kosongkan Antrian", "Hapus semua isi antrian?", parent=win):
                self.antrian.bersihkan()
                self.status.config(text="Antrian dikosongkan.")
                win.destroy()

        tombol = ttk.Frame(win)
        tombol.pack(pady=8)
        ttk.Button(tombol, text="Kosongkan Antrian", command=kosongkan).pack(side="left", padx=3)
        ttk.Button(tombol, text="Tutup", command=win.destroy).pack(side="left", padx=3)

    def lihat_riwayat(self):
        if self.riwayat.kosong():
            messagebox.showinfo("Riwayat", "Riwayat masih kosong.")
            return

        win = tk.Toplevel(self)
        win.title("Riwayat Terjemahan")
        win.geometry("600x340")

        data = list(reversed(self.riwayat.data))       # terbaru di atas
        daftar = tk.Listbox(win, font=("Segoe UI", 10))
        daftar.pack(fill="both", expand=True, padx=8, pady=8)
        for asal, hasil in data:                       # 3. perulangan
            karo = asal.replace("\n", " / ")
            indo = hasil.replace("\n", " / ")
            daftar.insert("end", f"{karo}  →  {indo}")

        def tampilkan():
            pilihan = daftar.curselection()
            if not pilihan:
                messagebox.showinfo("Riwayat", "Pilih salah satu riwayat dulu.", parent=win)
                return
            asal, hasil = data[pilihan[0]]
            self.tulis(self.input, asal)
            self.tulis(self.output, hasil)
            self.status.config(text="Terjemahan dari riwayat ditampilkan.")
            win.destroy()

        def hapus_semua():
            if messagebox.askyesno("Hapus Riwayat", "Hapus semua riwayat?", parent=win):
                self.riwayat.bersihkan()
                self.status.config(text="Riwayat dihapus.")
                win.destroy()

        daftar.bind("<Double-Button-1>", lambda e: tampilkan())
        tombol = ttk.Frame(win)
        tombol.pack(pady=(0, 8))
        ttk.Button(tombol, text="Tampilkan", command=tampilkan).pack(side="left", padx=3)
        ttk.Button(tombol, text="Hapus Semua", command=hapus_semua).pack(side="left", padx=3)
        ttk.Button(tombol, text="Tutup", command=win.destroy).pack(side="left", padx=3)

    def tambah_kata(self):
        win = tk.Toplevel(self)
        win.title("Tambah Kata")
        ttk.Label(win, text="Kata Karo:").grid(row=0, column=0, padx=8, pady=6)
        e_karo = ttk.Entry(win, width=28)
        e_karo.grid(row=0, column=1, padx=8)
        ttk.Label(win, text="Arti Indonesia:").grid(row=1, column=0, padx=8, pady=6)
        e_indo = ttk.Entry(win, width=28)
        e_indo.grid(row=1, column=1, padx=8)

        def simpan():
            if self.penerjemah.kamus.tambah(e_karo.get(), e_indo.get()):
                self.status.config(text="Kata disimpan ke kamus.json.")
                win.destroy()
            else:
                messagebox.showwarning("Peringatan", "Kedua kolom harus diisi.", parent=win)

        ttk.Button(win, text="Simpan", command=simpan).grid(row=2, column=0, columnspan=2, pady=8)


# ---------- PROGRAM UTAMA ----------
if __name__ == "__main__":
    try:
        kamus = Kamus()
    except (OSError, ValueError, KeyError) as galat:
        messagebox.showerror(NAMA_APLIKASI, f"Gagal memuat kamus.json:\n{galat}")
    else:
        Aplikasi(Penerjemah(kamus)).mainloop()