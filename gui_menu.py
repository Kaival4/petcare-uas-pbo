"""
gui_menu.py - Layar menu utama: pilih satwa, isi nama, lalu mulai.
PEMILIK: Rivaldi (diambil alih dari Abby)
"""
import tkinter as tk
from tkinter import messagebox

import tema
from pet import Komodo, Orangutan, JalakBali
from gambar_satwa import buat_penggambar

LATAR_KARTU = {"Komodo": "#FBE7BF", "Orangutan": "#CFEBD7", "Jalak Bali": "#CFE8F8"}
INFO_KARTU = {"Komodo": "Reptil dari NTT", "Orangutan": "Primata hutan Kalimantan",
              "Jalak Bali": "Burung endemik Bali"}


class KartuSatwa(tk.Canvas):
    """Kartu pilihan satwa: gambar pratinjau, nama, dan info singkat.
    Diklik untuk memilih; kartu terpilih diberi bingkai hijau."""

    LEBAR, TINGGI = 340, 300

    def __init__(self, parent, jenis, var_satwa):
        super().__init__(parent, width=self.LEBAR, height=self.TINGGI,
                         bg=tema.BG, highlightthickness=0, cursor="hand2")
        self.jenis = jenis
        self.var = var_satwa
        self.bind("<Button-1>", lambda e: self.var.set(self.jenis))
        var_satwa.trace_add("write", lambda *a: self.gambar_ulang())
        self.gambar_ulang()

    def gambar_ulang(self):
        """Gambar kartu; bingkai dan latar berubah jika kartu sedang dipilih."""
        terpilih = self.var.get() == self.jenis
        self.delete("all")
        self.create_rectangle(4, 4, self.LEBAR - 4, self.TINGGI - 4,
                              fill=LATAR_KARTU[self.jenis] if terpilih else tema.PUTIH,
                              outline=tema.HIJAU if terpilih else "#C5D6CB",
                              width=4 if terpilih else 2)
        # Pratinjau memakai kelas penggambar yang sama dengan layar perawatan
        penggambar = buat_penggambar(self.jenis, self)
        penggambar.gambar("Dewasa", self.LEBAR // 2 + 6, 178,
                          skala=(penggambar.SKALA_PRATINJAU * 1.48) / penggambar.SKALA_DEWASA)
        self.create_text(self.LEBAR // 2, 238, text=self.jenis,
                         font=("Arial", 18, "bold"), fill=tema.DARK)
        self.create_text(self.LEBAR // 2, 270, text=INFO_KARTU[self.jenis],
                         font=("Arial", 12), fill=tema.TEKS)


class MenuScreen(tk.Frame):
    # Pilihan satwa: nama tampilan -> kelas (inheritance dari Pet)
    SATWA = {"Komodo": Komodo, "Orangutan": Orangutan, "Jalak Bali": JalakBali}

    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app
        self.var_satwa = tk.StringVar(value="")
        self.var_nama = tk.StringVar()

        tema.buat_banner(self, "PETCARE", "RAWAT • BELAJAR • LESTARIKAN SATWA LANGKA", 104).pack(fill="x")
        tema.buat_label(self, "SELAMAT DATANG, PENJAGA SATWA!",
                        ("Arial", 30, "bold"), tema.DARK).pack(pady=(30, 8))
        tema.buat_label(self, "Bangun sanctuary, rawat satwa langka, dan bantu lestarikan habitat aslinya.",
                        ("Arial", 16), "#668274").pack(pady=(0, 10))
        tema.buat_label(self, "Pilih satwa yang ingin kamu rawat dan bantu tumbuh sehat setiap hari.",
                        ("Arial", 12), "#668274").pack(pady=(0, 22))

        tema.buat_label(self, "PILIH SAHABATMU", ("Arial", 12, "bold"), tema.HIJAU).pack()
        baris = tk.Frame(self, bg=tema.BG)
        baris.pack(pady=18)
        for nama in self.SATWA:
            KartuSatwa(baris, nama, self.var_satwa).pack(side="left", padx=8)

        tema.buat_label(self, "Nama hewanmu (boleh dikosongkan):").pack(pady=(14, 4))
        tk.Entry(self, textvariable=self.var_nama, font=tema.FONT_TEKS,
                 justify="center", width=24).pack(pady=(0, 16))

        tombol = tk.Frame(self, bg=tema.BG)
        tombol.pack()
        tema.buat_tombol(tombol, "Mulai Merawat", self.mulai_merawat).grid(
            row=0, column=0, padx=5, pady=4)
        tema.buat_tombol(tombol, "Langsung Main Kuis", self.mulai_kuis,
                         tema.ORANYE).grid(row=0, column=1, padx=5, pady=4)
        tema.buat_tombol(tombol, "Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.DARK, lebar=22).grid(
            row=1, column=0, padx=5, pady=4)
        self.btn_lanjut = tema.buat_tombol(tombol, "Lanjut Rawat Hewan",
            self.lanjut_rawat, "#247A61", lebar=22)
        self.btn_lanjut.grid(row=1, column=1, padx=5, pady=4)
        tema.buat_label(self, "MISI SANCTUARY",
                        ("Arial", 13, "bold"), tema.HIJAU).pack(pady=(22, 7))
        misi = tk.Frame(self, bg="#D8EBDD", padx=22, pady=14,
                        highlightthickness=1, highlightbackground="#B9D5C2")
        misi.pack(fill="x", padx=90, pady=(0, 20))
        for ikon, judul in (("01", "Rawat kebutuhan satwa"), ("02", "Pelajari fakta konservasi"),
                            ("03", "Kumpulkan poin dan naik level"), ("04", "Jaga habitat tetap lestari")):
            item = tk.Frame(misi, bg="#D8EBDD")
            item.pack(side="left", expand=True, fill="x", padx=12)
            tk.Label(item, text=ikon, bg="#D8EBDD", fg=tema.ORANYE,
                     font=("Arial", 20, "bold")).pack()
            tk.Label(item, text=judul, bg="#D8EBDD", fg=tema.DARK,
                     font=("Arial", 11, "bold"), wraplength=210).pack()

    def _buat_hewan(self):
        """Buat objek hewan dari pilihan pemain dan simpan di app.pet.
        Return True jika berhasil, False jika belum memilih satwa."""
        pilihan = self.var_satwa.get()
        if not pilihan:
            messagebox.showwarning("Pilih satwa", "Pilih satwa dulu ya.")
            return False
        nama = self.var_nama.get().strip() or pilihan
        self.app.pet = self.SATWA[pilihan](nama)    # polymorphism: kelas berbeda, cara pakai sama
        return True

    def mulai_merawat(self):
        if self._buat_hewan():
            self.app.show_frame("CareScreen")

    def mulai_kuis(self):
        if self._buat_hewan():
            self.app.show_frame("QuizScreen")

    def lanjut_rawat(self):
        """Lanjutkan hewan sebelumnya tanpa menghapus progres perawatan."""
        if self.app.pet is not None:
            self.app.show_frame("CareScreen")
        else:
            messagebox.showinfo("Belum ada hewan", "Pilih satwa dan mulai merawat dulu ya.")

    def on_show(self):
        """Perbarui menu tanpa menghapus hewan yang sedang dirawat."""
        self.var_satwa.set("")
        self.var_nama.set("")
        self.btn_lanjut.config(state="normal" if self.app.pet is not None else "disabled")
