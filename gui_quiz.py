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
from gambar_satwa import buat_penggambar

JUMLAH_SOAL = 10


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
        tema.buat_banner(self.frame_soal, "Kuis Edukasi",
                         "10 pertanyaan acak • Kumpulkan poin untuk merawat dan mengembangkan satwamu").pack(fill="x")
        self.progres = tk.Canvas(self.frame_soal, height=44, bg=tema.BG,
                                 highlightthickness=0)
        self.progres.pack(fill="x", padx=40, pady=(8, 0))
        kartu = tk.Frame(self.frame_soal, bg=tema.PUTIH, highlightthickness=2,
                         highlightbackground="#C5D6CB")
        kartu.pack(padx=180, pady=(18, 24), fill="x")
        self.lbl_soal = tk.Label(kartu, text="", font=("Arial", 16, "bold"),
                                 fg=tema.DARK, bg=tema.PUTIH, wraplength=1100,
                                 justify="center", pady=34, padx=30)
        self.lbl_soal.pack()
        self.area = tk.Frame(self.frame_soal, bg=tema.BG)    # tempat pilihan jawaban
        self.area.pack(pady=12)
        self.lbl_umpan = tk.Label(self.frame_soal, text="", font=("Arial", 13, "bold"),
                                  bg=tema.BG, wraplength=640)
        self.lbl_umpan.pack(pady=10)
        self.btn_aksi = tema.buat_tombol(self.frame_soal, "Jawab", self.aksi)
        self.btn_aksi.pack(pady=4)
        self.opsi_widget = {}                                # nilai -> Radiobutton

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
        self.gambar_progres()
        self.lbl_soal.config(text=soal.teks)
        self.lbl_umpan.config(text="")
        for w in self.area.winfo_children():
            w.destroy()
        self.opsi_widget = {}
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
                             font=("Arial", 15), width=26, justify="center",
                             relief="flat", highlightthickness=2,
                             highlightbackground="#C5D6CB", highlightcolor=tema.HIJAU)
            isian.pack(pady=10, ipady=8)
            isian.focus_set()
            isian.bind("<Return>", lambda e: self.aksi())
        self.btn_aksi.config(text="Jawab")

    def gambar_progres(self):
        """Bar progres 5 kotak + teks 'Soal x dari y' dan jumlah benar."""
        k = self.progres
        k.delete("all")
        total = len(self.daftar_soal)
        lebar = k.winfo_width() if k.winfo_width() > 10 else 700
        k.create_text(0, 10, anchor="w", font=("Arial", 12, "bold"), fill=tema.TEKS,
                      text="Soal %d dari %d" % (self.indeks + 1, total))
        k.create_text(lebar, 10, anchor="e", font=("Arial", 12, "bold"), fill=tema.HIJAU,
                      text="Benar: %d" % self.benar)
        sisi = (lebar - 8 * (total - 1)) / total
        for i in range(total):
            x0 = i * (sisi + 8)
            warna = tema.HIJAU if i < self.indeks else (
                tema.ORANYE if i == self.indeks else "#CFE0D5")
            k.create_line(x0 + 5, 32, x0 + sisi - 5, 32, width=10, capstyle="round",
                          fill=warna)

    def _radio(self, teks, nilai):
        """Satu pilihan jawaban berbentuk kartu yang bisa diklik."""
        r = tk.Radiobutton(self.area, text=teks, value=nilai, variable=self.var_pilihan,
                           indicatoron=False, font=tema.FONT_TEKS, bg=tema.PUTIH,
                           fg=tema.TEKS, selectcolor="#CBE8D6",
                           activebackground="#E4F2E9", relief="flat", bd=0,
                           anchor="w", padx=18, pady=9, width=70, cursor="hand2",
                           highlightthickness=2, highlightbackground="#C5D6CB")
        r.pack(pady=4)
        self.opsi_widget[nilai] = r

    def _warnai_jawaban(self, soal, pilihan):
        """Setelah dijawab: opsi benar jadi hijau, pilihan yang salah jadi merah."""
        if isinstance(soal, FillBlank):
            return
        benar = int(soal.get_jawaban())          # indeks opsi / 1 untuk Benar
        for nilai, w in self.opsi_widget.items():
            w.config(state="disabled", disabledforeground=tema.TEKS, cursor="arrow")
            if nilai == benar:
                w.config(bg="#C9EBD3", selectcolor="#C9EBD3", highlightbackground=tema.HIJAU)
            elif nilai == pilihan:
                w.config(bg="#F6D0CC", selectcolor="#F6D0CC", highlightbackground=tema.MERAH)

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

        pilihan_user = None if isinstance(soal, FillBlank) else self.var_pilihan.get()
        # Polymorphism: check_answer() berbeda perilakunya di tiap tipe soal
        if soal.check_answer(jawaban):
            self.benar += 1
            self.app.pet.tambah_poin(soal.poin)
            self.lbl_umpan.config(text="Benar! +%d poin" % soal.poin, fg=tema.HIJAU)
        else:
            self.lbl_umpan.config(text="Salah. Jawaban yang benar: %s" % soal.jawaban_teks(),
                                  fg=tema.MERAH)

        self._warnai_jawaban(soal, pilihan_user)
        for w in self.area.winfo_children():       # kunci isian setelah dijawab
            if isinstance(w, tk.Entry):
                w.config(state="disabled")
        self.gambar_progres()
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
        tema.buat_banner(self.frame_hasil, "Kuis Selesai!",
                         "Hebat! Poin tersimpan. Sekarang lanjut rawat satwamu!").pack(fill="x")

        # hewan senang + bintang penilaian
        kanvas = tk.Canvas(self.frame_hasil, width=420, height=225, bg=tema.BG,
                           highlightthickness=0)
        kanvas.pack(pady=(10, 0))
        rasio = self.benar / total if total else 0
        bintang = 3 if rasio >= 0.99 else 2 if rasio >= 0.6 else 1 if rasio >= 0.2 else 0
        for i in range(3):
            tema.gambar_bintang(kanvas, 130 + i * 80, 30, 26 if i == 1 else 22,
                                "#FFC83D" if i < bintang else "#D5DED8")
        penggambar = buat_penggambar(pet.jenis, kanvas)
        penggambar.gambar(pet.tahap_evolusi(), 210, 218, skala=0.78, level=pet.level)

        tema.buat_label(self.frame_hasil, "Jawaban benar: %d dari %d" % (self.benar, total),
                        tema.FONT_SUB).pack(pady=(6, 0))
        tema.buat_label(self.frame_hasil, "Skor: %d" % skor, ("Arial", 26, "bold"),
                        tema.HIJAU).pack()
        if bonus:
            tema.buat_label(self.frame_hasil, "Semua benar, bonus +%d poin!" % bonus,
                            tema.FONT_TEKS, tema.ORANYE).pack()
        tombol = tk.Frame(self.frame_hasil, bg=tema.BG)
        tombol.pack(pady=14)
        tema.buat_tombol(tombol, "Main Lagi", self.mulai_sesi, lebar=24).grid(
            row=0, column=0, padx=5, pady=4)
        tema.buat_tombol(tombol, "Lihat Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.ORANYE, lebar=24).grid(row=0, column=1, padx=5, pady=4)
        tema.buat_tombol(tombol, "Kembali ke Perawatan", lambda: self.app.show_frame(
            "CareScreen"), tema.DARK, lebar=24).grid(row=1, column=0, padx=5, pady=4)
        tema.buat_tombol(tombol, "Menu Utama", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK, lebar=24).grid(row=1, column=1, padx=5, pady=4)
        self.frame_hasil.pack(fill="both", expand=True)
