"""
gui_quiz.py - Layar kuis edukasi (5 soal per sesi).
PEMILIK: Rivaldi

Alur: soal ditampilkan satu per satu -> pemain menjawab -> umpan balik ->
soal berikutnya -> hasil akhir disimpan ke leaderboard.
"""
import tkinter as tk
from tkinter import messagebox

import tema
from quiz import MultipleChoice, TrueFalse, FillBlank

JUMLAH_SOAL = 5


class QuizScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app
        self.daftar_soal = []
        self.indeks = 0
        self.benar = 0
        self.sudah_jawab = False
        self.var_pilihan = tk.IntVar(value=-1)
        self.var_isian = tk.StringVar()

        # ----- Tampilan soal -----
        self.frame_soal = tk.Frame(self, bg=tema.BG)
        tema.buat_label(self.frame_soal, "Kuis Edukasi", ("Arial", 22, "bold"),
                        tema.DARK).pack(pady=(25, 4))
        self.lbl_info = tema.buat_label(self.frame_soal, "", tema.FONT_SUB)
        self.lbl_info.pack(pady=(0, 18))
        self.lbl_soal = tk.Label(self.frame_soal, text="", font=("Arial", 16, "bold"),
                                 fg=tema.DARK, bg=tema.BG, wraplength=640, justify="center")
        self.lbl_soal.pack(pady=(0, 16))
        self.area = tk.Frame(self.frame_soal, bg=tema.BG)    # tempat pilihan jawaban
        self.area.pack(pady=6)
        self.lbl_umpan = tk.Label(self.frame_soal, text="", font=tema.FONT_TEKS,
                                  bg=tema.BG, wraplength=640)
        self.lbl_umpan.pack(pady=12)
        self.btn_aksi = tema.buat_tombol(self.frame_soal, "Jawab", self.aksi)
        self.btn_aksi.pack(pady=4)

        # ----- Tampilan hasil -----
        self.frame_hasil = tk.Frame(self, bg=tema.BG)

    # ------------------------------------------------------------------
    def on_show(self):
        """Dipanggil setiap layar ini ditampilkan: mulai sesi kuis baru."""
        if self.app.pet is None:
            messagebox.showinfo("Belum ada hewan", "Pilih satwa dulu di menu.")
            self.app.show_frame("MenuScreen")
            return
        self.mulai_sesi()

    def mulai_sesi(self):
        self.daftar_soal = self.app.quiz.ambil_soal(JUMLAH_SOAL)
        self.indeks = 0
        self.benar = 0
        self.frame_hasil.pack_forget()
        self.frame_soal.pack(fill="both", expand=True)
        self.tampil_soal()

    def tampil_soal(self):
        """Tampilkan soal ke-`indeks`. Widget jawaban berbeda untuk tiap tipe soal."""
        soal = self.daftar_soal[self.indeks]
        self.sudah_jawab = False
        self.lbl_info.config(
            text="Soal %d dari %d   |   Benar: %d" % (
                self.indeks + 1, len(self.daftar_soal), self.benar))
        self.lbl_soal.config(text=soal.teks)
        self.lbl_umpan.config(text="")
        for w in self.area.winfo_children():
            w.destroy()
        self.var_pilihan.set(-1)
        self.var_isian.set("")

        if isinstance(soal, MultipleChoice):
            for i, teks in enumerate(soal.opsi):
                self._radio(teks, i)
        elif isinstance(soal, TrueFalse):
            self._radio("Benar", 1)
            self._radio("Salah", 0)
        elif isinstance(soal, FillBlank):
            isian = tk.Entry(self.area, textvariable=self.var_isian,
                             font=tema.FONT_TEKS, width=28, justify="center")
            isian.pack(pady=6)
            isian.focus_set()
            isian.bind("<Return>", lambda e: self.aksi())
        self.btn_aksi.config(text="Jawab")

    def _radio(self, teks, nilai):
        tk.Radiobutton(self.area, text=teks, value=nilai, variable=self.var_pilihan,
                       font=tema.FONT_TEKS, bg=tema.BG, activebackground=tema.BG,
                       anchor="w", width=36).pack(anchor="w", pady=3)

    def aksi(self):
        """Tombol utama: 'Jawab' sebelum dijawab, 'Lanjut' sesudahnya."""
        if self.sudah_jawab:
            self.lanjut()
        else:
            self.periksa()

    def periksa(self):
        soal = self.daftar_soal[self.indeks]
        # Ambil jawaban pemain sesuai tipe soal
        if isinstance(soal, FillBlank):
            jawaban = self.var_isian.get()
            if not jawaban.strip():
                messagebox.showwarning("Belum diisi", "Tulis jawabanmu dulu ya.")
                return
        else:
            pilihan = self.var_pilihan.get()
            if pilihan == -1:
                messagebox.showwarning("Belum dipilih", "Pilih salah satu jawaban dulu ya.")
                return
            jawaban = (pilihan == 1) if isinstance(soal, TrueFalse) else pilihan

        # Polymorphism: check_answer() berbeda perilakunya di tiap tipe soal
        if soal.check_answer(jawaban):
            self.benar += 1
            self.app.pet.tambah_poin(soal.poin)
            self.lbl_umpan.config(text="Benar! +%d poin" % soal.poin, fg=tema.HIJAU)
        else:
            self.lbl_umpan.config(text="Salah. Jawaban yang benar: %s" % soal.jawaban_teks(),
                                  fg=tema.MERAH)

        for w in self.area.winfo_children():       # kunci pilihan setelah dijawab
            try:
                w.config(state="disabled")
            except tk.TclError:
                pass
        self.sudah_jawab = True
        terakhir = self.indeks == len(self.daftar_soal) - 1
        self.btn_aksi.config(text="Lihat Hasil" if terakhir else "Lanjut")

    def lanjut(self):
        self.indeks += 1
        if self.indeks >= len(self.daftar_soal):
            self.tampil_hasil()
        else:
            self.tampil_soal()

    def tampil_hasil(self):
        """Hitung skor, simpan ke leaderboard, lalu tampilkan ringkasan."""
        total = len(self.daftar_soal)
        bonus = 10 if self.benar == total else 0
        skor = self.app.quiz.hitung_skor(self.benar, bonus)   # hitung_skor(benar) / (benar, bonus)

        pet = self.app.pet
        self.app.leaderboard.tambah({"nama": pet.nama, "satwa": pet.jenis,
                                     "level": pet.level, "poin": skor})

        self.frame_soal.pack_forget()
        for w in self.frame_hasil.winfo_children():
            w.destroy()
        tema.buat_label(self.frame_hasil, "Kuis Selesai!", tema.FONT_JUDUL,
                        tema.DARK).pack(pady=(50, 10))
        tema.buat_label(self.frame_hasil, "Jawaban benar: %d dari %d" % (self.benar, total),
                        tema.FONT_SUB).pack()
        tema.buat_label(self.frame_hasil, "Skor: %d" % skor, ("Arial", 22, "bold"),
                        tema.HIJAU).pack(pady=8)
        if bonus:
            tema.buat_label(self.frame_hasil, "Semua benar, bonus +%d poin!" % bonus,
                            tema.FONT_TEKS, tema.ORANYE).pack()
        tema.buat_label(self.frame_hasil, "Skormu sudah masuk leaderboard.",
                        tema.FONT_TEKS).pack(pady=(10, 24))
        tema.buat_tombol(self.frame_hasil, "Main Lagi", self.mulai_sesi).pack(pady=4)
        tema.buat_tombol(self.frame_hasil, "Lihat Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.ORANYE).pack(pady=4)
        tema.buat_tombol(self.frame_hasil, "Kembali ke Perawatan", lambda: self.app.show_frame(
            "CareScreen"), tema.DARK).pack(pady=4)
        tema.buat_tombol(self.frame_hasil, "Menu Utama", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK).pack(pady=4)
        self.frame_hasil.pack(fill="both", expand=True)
