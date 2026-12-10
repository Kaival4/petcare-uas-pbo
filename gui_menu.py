"""
gui_menu.py - Layar menu utama: pilih satwa, isi nama, lalu mulai.
PEMILIK: Rivaldi (diambil alih dari Abby)
"""
import tkinter as tk
from tkinter import messagebox

import tema
from pet import Komodo, Orangutan, JalakBali


class MenuScreen(tk.Frame):
    # Pilihan satwa: nama tampilan -> kelas (inheritance dari Pet)
    SATWA = {"Komodo": Komodo, "Orangutan": Orangutan, "Jalak Bali": JalakBali}

    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app
        self.var_satwa = tk.StringVar(value="")
        self.var_nama = tk.StringVar()

        tema.buat_label(self, "PetCare", tema.FONT_JUDUL, tema.DARK).pack(pady=(40, 4))
        tema.buat_label(self, "Rawat Satwa Langka Sambil Belajar",
                        tema.FONT_SUB).pack(pady=(0, 28))

        tema.buat_label(self, "Pilih satwa:").pack()
        baris = tk.Frame(self, bg=tema.BG)
        baris.pack(pady=10)
        for nama in self.SATWA:
            tk.Radiobutton(baris, text=nama, value=nama, variable=self.var_satwa,
                           indicatoron=False, width=13, pady=10,
                           font=tema.FONT_TOMBOL, bg=tema.PUTIH, fg=tema.TEKS,
                           selectcolor=tema.HIJAU_MUDA, activebackground=tema.HIJAU_MUDA,
                           relief="flat", cursor="hand2").pack(side="left", padx=6)

        tema.buat_label(self, "Nama hewanmu (boleh dikosongkan):").pack(pady=(18, 4))
        tk.Entry(self, textvariable=self.var_nama, font=tema.FONT_TEKS,
                 justify="center", width=24).pack(pady=(0, 22))

        tema.buat_tombol(self, "Mulai Merawat", self.mulai_merawat).pack(pady=5)
        tema.buat_tombol(self, "Langsung Main Kuis", self.mulai_kuis,
                         tema.ORANYE).pack(pady=5)
        tema.buat_tombol(self, "Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.DARK).pack(pady=5)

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

    def on_show(self):
        """Dipanggil setiap layar ini ditampilkan: kosongkan isian."""
        self.var_satwa.set("")
        self.var_nama.set("")
