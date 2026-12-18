"""
gui_quiz.py - Layar kuis edukasi responsif untuk PetCare.
Tampilan kuis memakai layout dua kolom: soal dan pilihan di kiri,
ilustrasi satwa kontekstual di kanan. Logika penilaian tetap memakai QuizManager.
"""
import tkinter as tk
from tkinter import messagebox

import tema
from quiz import MultipleChoice, TrueFalse, FillBlank
from gambar_satwa import buat_penggambar

JUMLAH_SOAL = 10

# Kata kunci pertanyaan -> satwa yang relevan untuk ilustrasi.
TOPIK_SATWA = {
    "komodo": "Komodo",
    "varanus": "Komodo",
    "kadal": "Komodo",
    "orangutan": "Orangutan",
    "primata": "Orangutan",
    "jalak": "Jalak Bali",
    "burung": "Jalak Bali",
}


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
        self.opsi_widget = {}
        self._gambar_ref = None

        # Header memenuhi lebar jendela.
        self.frame_soal = tk.Frame(self, bg=tema.BG)
        self.banner = tema.buat_banner(
            self.frame_soal, "Kuis Edukasi",
            "10 pertanyaan acak • Kumpulkan poin untuk merawat dan mengembangkan satwamu",
            tinggi=104)
        self.banner.pack(fill="x")

        # Progress penuh dari kiri sampai kanan, bukan hanya area tengah.
        self.progres = tk.Canvas(self.frame_soal, height=62, bg=tema.BG,
                                 highlightthickness=0)
        self.progres.pack(fill="x", padx=42, pady=(12, 8))
        self.progres.bind("<Configure>", lambda e: self.gambar_progres())

        # Dua kolom: area soal fleksibel + panel ilustrasi.
        self.konten = tk.Frame(self.frame_soal, bg=tema.BG)
        self.konten.pack(fill="both", expand=True, padx=42, pady=(8, 22))
        self.konten.grid_columnconfigure(0, weight=7, uniform="quiz")
        self.konten.grid_columnconfigure(1, weight=4, uniform="quiz")
        self.konten.grid_rowconfigure(0, weight=1)

        self.kolom_soal = tk.Frame(self.konten, bg=tema.BG)
        self.kolom_soal.grid(row=0, column=0, sticky="nsew", padx=(0, 18))
        self.kolom_soal.grid_columnconfigure(0, weight=1)

        self.kartu = tk.Frame(self.kolom_soal, bg=tema.PUTIH,
                              highlightthickness=2, highlightbackground="#C5D6CB")
        self.kartu.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.kartu.grid_columnconfigure(0, weight=1)
        self.lbl_kategori = tk.Label(
            self.kartu, text="TANTANGAN KONSERVASI", font=("Arial", 10, "bold"),
            fg=tema.HIJAU, bg=tema.PUTIH)
        self.lbl_kategori.pack(anchor="w", padx=28, pady=(18, 4))
        self.lbl_soal = tk.Label(
            self.kartu, text="", font=("Arial", 20, "bold"),
            fg=tema.DARK, bg=tema.PUTIH, wraplength=1200,
            justify="left", anchor="w", padx=28)
        self.lbl_soal.pack(fill="x", pady=(4, 26))
        # Lebar bungkus mengikuti lebar kartu, bukan angka tetap.
        # Ini mencegah teks soal terpotong saat jendela/resolusi berubah.
        self.kartu.bind("<Configure>", self._sesuaikan_teks_soal)

        self.area = tk.Frame(self.kolom_soal, bg=tema.BG)
        self.area.grid(row=1, column=0, sticky="ew")
        self.area.grid_columnconfigure(0, weight=1)

        self.lbl_umpan = tk.Label(
            self.kolom_soal, text="", font=("Arial", 13, "bold"),
            bg=tema.BG, wraplength=1000, justify="left", anchor="w")
        self.lbl_umpan.grid(row=2, column=0, sticky="ew", pady=(8, 4))

        self.btn_aksi = tema.buat_tombol(
            self.kolom_soal, "Jawab", self.aksi, lebar=22)
        self.btn_aksi.grid(row=3, column=0, sticky="ew", pady=(10, 0))

        # Panel visual agar sisi kanan tidak kosong. Satwa digambar memakai
        # penggambar OOP yang sudah dipakai di layar perawatan.
        self.panel_visual = tk.Frame(
            self.konten, bg="#DCEDE2", highlightthickness=1,
            highlightbackground="#C5D6CB")
        self.panel_visual.grid(row=0, column=1, sticky="nsew")
        self.panel_visual.grid_columnconfigure(0, weight=1)
        self.lbl_visual_tag = tk.Label(
            self.panel_visual, text="KENALI SATWA INDONESIA",
            font=("Arial", 10, "bold"), fg=tema.HIJAU, bg="#DCEDE2")
        self.lbl_visual_tag.pack(anchor="w", padx=20, pady=(18, 4))
        self.kanvas_satwa = tk.Canvas(
            self.panel_visual, height=330, bg="#EAF4EE",
            highlightthickness=0)
        self.kanvas_satwa.pack(fill="x", padx=16, pady=8)
        self.lbl_fakta_judul = tk.Label(
            self.panel_visual, text="Fakta konservasi",
            font=("Arial", 16, "bold"), fg=tema.DARK, bg="#DCEDE2")
        self.lbl_fakta_judul.pack(anchor="w", padx=20, pady=(8, 2))
        self.lbl_fakta = tk.Label(
            self.panel_visual,
            text="Jawab pertanyaan untuk menambah pengetahuanmu tentang satwa langka.",
            font=("Arial", 12), fg="#456457", bg="#DCEDE2",
            justify="left", anchor="nw", wraplength=460, padx=20, pady=8)
        self.lbl_fakta.pack(fill="x", pady=(0, 16))

        self.frame_hasil = tk.Frame(self, bg=tema.BG)

    def _sesuaikan_teks_soal(self, event=None):
        """Atur wrap teks soal sesuai lebar aktual kartu."""
        lebar = event.width if event is not None else self.kartu.winfo_width()
        if lebar > 1:
            self.lbl_soal.config(wraplength=max(260, lebar - 64))

    def on_show(self):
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

    def _topik_soal(self, soal):
        teks = soal.teks.lower()
        for kata, jenis in TOPIK_SATWA.items():
            if kata in teks:
                return jenis
        return None

    def _gambar_panel(self, soal):
        """Gambar satwa kontekstual di panel kanan; tanpa meregangkan sprite."""
        k = self.kanvas_satwa
        k.delete("all")
        lebar = max(k.winfo_width(), 360)
        tinggi = max(k.winfo_height(), 300)
        jenis = self._topik_soal(soal) or self.app.pet.jenis
        warna = {
            "Komodo": ("#F8E4BC", "#D5A75D"),
            "Orangutan": ("#DCEEDB", "#80AD79"),
            "Jalak Bali": ("#DCEBF4", "#83B7D0"),
        }.get(jenis, ("#EAF4EE", "#8FC9A5"))
        atas, bawah = warna
        k.create_rectangle(0, 0, lebar, tinggi, fill=atas, outline="")
        # Lapisan bukit dan dekorasi sederhana.
        k.create_oval(-70, tinggi * .55, lebar * .62, tinggi * 1.12,
                      fill=bawah, outline="")
        k.create_oval(lebar * .38, tinggi * .62, lebar + 90, tinggi * 1.15,
                      fill="#A9C99B", outline="")
        for x, y, r in ((.12, .18, 18), (.82, .16, 12), (.9, .42, 8)):
            cx, cy = int(lebar*x), int(tinggi*y)
            k.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#FFFFFF",
                          outline="", stipple="gray50")
        # Gunakan ilustrasi asli aplikasi, dengan skala tetap agar proporsi terjaga.
        penggambar = buat_penggambar(jenis, k)
        tahap = self.app.pet.tahap_evolusi() if self.app.pet.jenis == jenis else "Dewasa"
        penggambar.gambar(tahap, lebar * .50, tinggi * .88,
                          skala=min(0.72, tinggi / 470), level=4)
        fakta = {
            "Komodo": "Komodo berasal dari Nusa Tenggara Timur. Habitat savana dan hutan keringnya perlu dijaga.",
            "Orangutan": "Orangutan hidup di hutan tropis dan membantu penyebaran biji melalui buah yang dimakannya.",
            "Jalak Bali": "Jalak Bali adalah burung endemik Bali. Perlindungan habitat dan penangkaran membantu pemulihannya.",
        }
        self.lbl_visual_tag.config(text="HABITAT • " + jenis.upper())
        self.lbl_fakta.config(text=fakta.get(
            jenis, "Satwa langka membutuhkan habitat sehat untuk makan, berlindung, dan berkembang biak."))

    def tampil_soal(self):
        soal = self.daftar_soal[self.indeks]
        self.sudah_jawab = False
        self.gambar_progres()
        self.lbl_soal.config(text=soal.teks)
        self.lbl_umpan.config(text="")
        self.lbl_kategori.config(
            text="PERTANYAAN %02d  /  %02d" % (self.indeks + 1, len(self.daftar_soal)))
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
            isian = tk.Entry(
                self.area, textvariable=self.var_isian, font=("Arial", 16),
                relief="flat", highlightthickness=2,
                highlightbackground="#C5D6CB", highlightcolor=tema.HIJAU)
            isian.grid(row=0, column=0, sticky="ew", padx=4, pady=8, ipady=13)
            isian.focus_set()
            isian.bind("<Return>", lambda e: self.aksi())
        self.btn_aksi.config(text="Jawab")
        self._gambar_panel(soal)

    def gambar_progres(self):
        k = self.progres
        k.delete("all")
        total = len(self.daftar_soal) or JUMLAH_SOAL
        lebar = max(k.winfo_width(), self.winfo_toplevel().winfo_width() - 84)
        k.create_text(0, 13, anchor="w", font=("Arial", 13, "bold"),
                      fill=tema.TEKS,
                      text="Soal %d dari %d" % (self.indeks + 1, total))
        k.create_text(lebar, 13, anchor="e", font=("Arial", 13, "bold"),
                      fill=tema.HIJAU, text="Benar: %d" % self.benar)
        kiri, kanan = 0, lebar
        jarak = 9
        sisi = (kanan - kiri - jarak * (total - 1)) / total
        y = 43
        for i in range(total):
            x0 = kiri + i * (sisi + jarak)
            warna = tema.HIJAU if i < self.indeks else (
                tema.ORANYE if i == self.indeks else "#CFE0D5")
            k.create_line(x0 + 5, y, x0 + sisi - 5, y,
                          width=12, capstyle="round", fill=warna)

    def _radio(self, teks, nilai):
        r = tk.Radiobutton(
            self.area, text=teks, value=nilai, variable=self.var_pilihan,
            indicatoron=False, font=("Arial", 15), bg=tema.PUTIH,
            fg=tema.TEKS, selectcolor="#CBE8D6",
            activebackground="#E4F2E9", relief="flat", bd=0,
            anchor="w", padx=22, pady=13, cursor="hand2",
            highlightthickness=1, highlightbackground="#C5D6CB")
        r.grid(row=len(self.opsi_widget), column=0, sticky="ew",
               padx=4, pady=5, ipady=2)
        self.opsi_widget[nilai] = r

    def _warnai_jawaban(self, soal, pilihan):
        if isinstance(soal, FillBlank):
            return
        benar = int(soal.get_jawaban())
        for nilai, w in self.opsi_widget.items():
            w.config(state="disabled", disabledforeground=tema.TEKS, cursor="arrow")
            if nilai == benar:
                w.config(bg="#C9EBD3", selectcolor="#C9EBD3",
                         highlightbackground=tema.HIJAU)
            elif nilai == pilihan:
                w.config(bg="#F6D0CC", selectcolor="#F6D0CC",
                         highlightbackground=tema.MERAH)

    def aksi(self):
        if self.sudah_jawab:
            self.lanjut()
        else:
            self.periksa()

    def periksa(self):
        soal = self.daftar_soal[self.indeks]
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
        if soal.check_answer(jawaban):
            self.benar += 1
            self.app.pet.tambah_poin(soal.poin)
            self.lbl_umpan.config(text="Benar! +%d poin" % soal.poin, fg=tema.HIJAU)
        else:
            self.lbl_umpan.config(
                text="Belum tepat. Jawaban benar: %s" % soal.jawaban_teks(),
                fg=tema.MERAH)

        self._warnai_jawaban(soal, pilihan_user)
        for w in self.area.winfo_children():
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
        total = len(self.daftar_soal)
        bonus = 10 if self.benar == total else 0
        skor = self.app.quiz.hitung_skor(self.benar, bonus)
        pet = self.app.pet
        self.app.leaderboard.tambah({"nama": pet.nama, "satwa": pet.jenis,
                                     "level": pet.level, "poin": skor})

        self.frame_soal.pack_forget()
        for w in self.frame_hasil.winfo_children():
            w.destroy()
        tema.buat_banner(self.frame_hasil, "Kuis Selesai!",
                         "Poin tersimpan. Sekarang lanjut rawat satwamu!",
                         tinggi=104).pack(fill="x")
        konten = tk.Frame(self.frame_hasil, bg=tema.BG)
        konten.pack(expand=True, fill="both")
        kanvas = tk.Canvas(konten, width=440, height=240, bg=tema.BG,
                           highlightthickness=0)
        kanvas.pack(pady=(18, 4))
        rasio = self.benar / total if total else 0
        bintang = 3 if rasio >= .99 else 2 if rasio >= .6 else 1 if rasio >= .2 else 0
        for i in range(3):
            tema.gambar_bintang(kanvas, 140 + i * 80, 32, 26 if i == 1 else 22,
                                "#FFC83D" if i < bintang else "#D5DED8")
        penggambar = buat_penggambar(pet.jenis, kanvas)
        penggambar.gambar(pet.tahap_evolusi(), 220, 230, skala=.78, level=pet.level)
        tema.buat_label(konten, "Jawaban benar: %d dari %d" % (self.benar, total),
                        tema.FONT_SUB).pack(pady=(6, 0))
        tema.buat_label(konten, "Skor: %d" % skor, ("Arial", 28, "bold"),
                        tema.HIJAU).pack()
        if bonus:
            tema.buat_label(konten, "Semua benar, bonus +%d poin!" % bonus,
                            tema.FONT_TEKS, tema.ORANYE).pack()
        tombol = tk.Frame(konten, bg=tema.BG)
        tombol.pack(pady=18)
        tema.buat_tombol(tombol, "Main Lagi", self.mulai_sesi, lebar=24).grid(
            row=0, column=0, padx=6, pady=5)
        tema.buat_tombol(tombol, "Lihat Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.ORANYE, lebar=24).grid(row=0, column=1, padx=6, pady=5)
        tema.buat_tombol(tombol, "Kembali ke Perawatan", lambda: self.app.show_frame(
            "CareScreen"), tema.DARK, lebar=24).grid(row=1, column=0, padx=6, pady=5)
        tema.buat_tombol(tombol, "Menu Utama", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK, lebar=24).grid(row=1, column=1, padx=6, pady=5)
        self.frame_hasil.pack(fill="both", expand=True)
