"""
gui_care.py - Layar perawatan hewan (status, makan, main, tidur).

Hewan, telur, dan latar digambar lewat kode (lihat gambar_satwa.py), jadi
tidak butuh file gambar. Hewan bergerak naik-turun, ada gelembung ucapan,
warna bar berubah sesuai kondisi, dan bentuk berubah saat berevolusi
(telur -> anak -> dewasa). Jika ada file PNG di folder assets/, PNG dipakai.
"""
import math
import tkinter as tk
from tkinter import messagebox

import tema
from sprite import PengelolaGambar
from gambar_satwa import buat_penggambar

LEBAR, TINGGI = 1040, 700
PUSAT_X, PUSAT_Y = LEBAR // 2, 430
TANAH = 590             # garis tanah tempat hewan berdiri
JEDA_TICK = 3000        # ms: status hewan berubah tiap 3 detik
JEDA_ANIMASI = 80       # ms: kecepatan gerak naik-turun


class BarStatus(tk.Canvas):
    """Bar status membulat: hijau (baik), oranye (waspada), merah (buruk)."""

    def __init__(self, parent, judul, tinggi_buruk=False, lebar=260):
        super().__init__(parent, width=lebar, height=40, bg=tema.BG,
                         highlightthickness=0)
        self.judul = judul
        self.lebar = lebar
        self.tinggi_buruk = tinggi_buruk    # True untuk 'Lapar' (makin tinggi makin buruk)
        self.atur(0)

    def _warna(self, nilai):
        baik = 100 - nilai if self.tinggi_buruk else nilai
        if baik > 60:
            return tema.HIJAU
        if baik > 30:
            return tema.ORANYE
        return tema.MERAH

    def atur(self, nilai):
        """Gambar ulang bar sesuai nilai 0-100."""
        self.delete("all")
        self.create_text(0, 9, text=self.judul, anchor="w",
                         font=("Arial", 11, "bold"), fill=tema.TEKS)
        self.create_text(self.lebar, 9, text="%d" % nilai, anchor="e",
                         font=("Arial", 11, "bold"), fill=self._warna(nilai))
        # jalur dan isi bar dengan ujung membulat
        self.create_line(7, 28, self.lebar - 7, 28, width=14, capstyle="round",
                         fill="#CFE0D5")
        if nilai > 0:
            ujung = max(7, 7 + (self.lebar - 14) * nilai / 100)
            self.create_line(7, 28, ujung, 28, width=14, capstyle="round",
                             fill=self._warna(nilai))


class CareScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app
        self.gambar = PengelolaGambar(ukuran=390)
        self.tahap_tampil = None        # (tahap, level) yang sedang digambar
        self.penggambar = {}            # cache: jenis satwa -> objek penggambar
        self.pet_terakhir = None        # untuk mendeteksi evolusi antar kunjungan
        self.tahap_terakhir = None
        self.fase = 0.0                 # untuk gerak naik-turun
        self.dy_terakhir = 0.0
        self.id_bubble = None
        self.id_tick = None
        self.id_anim = None
        self.id_aksi = None
        self.fase_aksi = 0

        header = tk.Frame(self, bg=tema.BG)
        header.pack(fill="x", pady=(24, 18))
        self.lbl_nama = tema.buat_label(header, "", ("Arial", 26, "bold"), tema.DARK)
        self.lbl_nama.pack()
        self.lbl_info = tema.buat_label(header, "", ("Arial", 13, "bold"), tema.HIJAU)
        self.lbl_info.pack(pady=(3, 0))
        tema.buat_label(header, "Pusat Perawatan Satwa • Jaga kesehatan, energi, dan kebahagiaanmu!",
                        ("Arial", 11), "#668274").pack(pady=(5, 0))

        isi = tk.Frame(self, bg=tema.BG)
        isi.pack(expand=True, fill="both", padx=70, pady=(0, 28))
        isi.grid_columnconfigure(0, weight=1)
        isi.grid_rowconfigure(0, weight=1)
        self.kanvas = tk.Canvas(isi, width=LEBAR, height=TINGGI, bg="#DCEBDD", highlightthickness=0)
        self.kanvas.grid(row=0, column=0, padx=(0, 22), sticky="nsew")
        self.kanvas.create_rectangle(0, 0, LEBAR, TINGGI, fill=tema.BG,
                                     outline="", tags="latar")

        panel = tk.Frame(isi, bg=tema.PUTIH, highlightthickness=1,
                         highlightbackground="#C8DED0", padx=22, pady=18)
        panel.grid(row=0, column=1, sticky="n", padx=(0, 0), pady=24)
        self.bar_lapar = BarStatus(panel, "Lapar", tinggi_buruk=True)
        self.bar_energi = BarStatus(panel, "Energi")
        self.bar_mood = BarStatus(panel, "Mood")
        for bar in (self.bar_lapar, self.bar_energi, self.bar_mood):
            bar.pack(pady=3)
        self.lbl_poin = tk.Label(panel, text="", font=("Arial", 15, "bold"),
                                 fg=tema.ORANYE, bg=tema.PUTIH)
        self.lbl_poin.pack(pady=(8, 12))

        self.tombol = {}
        for kunci, teks, warna in (("makan", "Beri Makan", tema.HIJAU),
                                   ("bermain", "Ajak Bermain", tema.HIJAU),
                                   ("tidur", "Tidurkan", tema.HIJAU)):
            self.tombol[kunci] = tema.buat_tombol(
                panel, teks, lambda k=kunci: self.aksi(k), warna, lebar=20)
            self.tombol[kunci].pack(pady=3)
        tema.buat_tombol(panel, "Jawab Kuis", lambda: self.app.show_frame(
            "QuizScreen"), tema.ORANYE, lebar=20).pack(pady=(10, 3))
        tema.buat_tombol(panel, "Leaderboard", lambda: self.app.show_frame(
            "LeaderboardScreen"), tema.DARK, lebar=20).pack(pady=3)
        tema.buat_tombol(panel, "Menu Utama", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK, lebar=20).pack(pady=3)
        self.lbl_petunjuk = tk.Label(panel, text="", font=("Arial", 10, "bold"),
                                     fg=tema.MERAH, bg=tema.PUTIH, wraplength=250,
                                     justify="left")
        self.lbl_petunjuk.pack(pady=(8, 0))


    # ------------------------------------------------------------------
    # Dipanggil App setiap layar ini ditampilkan
    # ------------------------------------------------------------------
    def on_show(self):
        if self.id_aksi is not None:
            self.after_cancel(self.id_aksi)
            self.id_aksi = None
        self.kanvas.delete("aksi")
        pet = self.app.pet
        if pet is None:
            messagebox.showinfo("Belum ada hewan", "Pilih satwa dulu di menu.")
            self.app.show_frame("MenuScreen")
            return
        self.tahap_tampil = None        # paksa gambar ulang
        self.perbarui()

        baru = pet.tahap_evolusi()
        if pet is not self.pet_terakhir:
            self.tampil_bubble("Halo! Aku %s." % pet.nama)
        elif baru != self.tahap_terakhir:
            if self.tahap_terakhir == "Telur":
                self.tampil_bubble("Telurnya menetas! Halo, aku %s!" % pet.nama, 3500)
            else:
                self.tampil_bubble("Selamat! %s berevolusi jadi %s!" % (pet.nama, baru), 3500)
        else:
            self.tampil_bubble(pet.kondisi() or pet.suara())
        self.pet_terakhir = pet
        self.tahap_terakhir = baru
        self.mulai_loop()

    # ------------------------------------------------------------------
    # Menggambar
    # ------------------------------------------------------------------
    def muat_tampilan(self):
        """Gambar latar dan hewan sesuai jenis, tahap, dan level."""
        pet = self.app.pet
        tahap = pet.tahap_evolusi()
        gambar = self.penggambar.get(pet.jenis)
        if gambar is None:                      # polymorphism: 1 cara pakai, 3 bentuk
            gambar = self.penggambar[pet.jenis] = buat_penggambar(pet.jenis, self.kanvas)
        self.kanvas.delete("hewan")
        self.kanvas.delete("bayangan")
        if self.tahap_tampil is None or self.tahap_tampil[2] != pet.jenis:
            gambar.gambar_latar(LEBAR, TINGGI, TANAH)    # latar hanya digambar ulang
        self.dy_terakhir = 0.0                            # jika satwanya berganti
        foto = None if tahap == "Telur" else self.gambar.ambil(pet.jenis, tahap)
        if foto is not None:                    # opsional: pakai PNG jika ada di assets/
            self.kanvas.create_image(PUSAT_X, TANAH - 100, image=foto, tags="hewan")
        else:
            gambar.gambar(tahap, PUSAT_X, TANAH, level=pet.level)
        self.kanvas.tag_raise("bubble")
        self.tahap_tampil = (tahap, pet.level, pet.jenis)

    def tampil_bubble(self, teks, durasi=2500):
        """Gelembung ucapan di atas hewan; hilang sendiri setelah `durasi` ms."""
        self.kanvas.delete("bubble")
        if self.id_bubble is not None:
            self.after_cancel(self.id_bubble)
        t = self.kanvas.create_text(PUSAT_X, 45, text=teks, width=520,
                                    font=("Arial", 14, "bold"), fill=tema.TEKS,
                                    justify="center", tags="bubble")
        x1, y1, x2, y2 = self.kanvas.bbox(t)
        kotak = self.kanvas.create_rectangle(x1 - 12, y1 - 8, x2 + 12, y2 + 8,
                                             fill=tema.PUTIH, outline=tema.DARK,
                                             width=2, tags="bubble")
        self.kanvas.tag_lower(kotak, t)
        self.id_bubble = self.after(durasi, lambda: self.kanvas.delete("bubble"))

    def perbarui(self):
        """Segarkan header, bar status, tombol, dan gambar hewan."""
        pet = self.app.pet
        tahap = pet.tahap_evolusi()
        self.lbl_nama.config(text=pet.nama)
        self.lbl_info.config(text="%s  |  Level %d  |  %s" % (pet.jenis, pet.level, tahap))
        self.bar_lapar.atur(pet.lapar)
        self.bar_energi.atur(pet.energi)
        self.bar_mood.atur(pet.mood)
        self.lbl_poin.config(text="Poin: %d" % pet.poin)
        if (tahap, pet.level, pet.jenis) != self.tahap_tampil:
            self.muat_tampilan()
        telur = tahap == "Telur"
        for kunci in ("makan", "bermain", "tidur"):
            self.tombol[kunci].config(state="disabled" if telur else "normal")
        self.lbl_petunjuk.config(
            text="Masih berupa telur. Jawab kuis supaya menetas di level 3!" if telur else "")

    # ------------------------------------------------------------------
    # Aksi pemain
    # ------------------------------------------------------------------
    def aksi(self, nama_method):
        """Jalankan aksi perawatan dan tampilkan ekspresi animasi yang sesuai."""
        pet = self.app.pet
        pesan = getattr(pet, nama_method)()
        self.perbarui()
        self.tampil_bubble(pesan)
        if not any(kata in pesan.lower() for kata in ("belum", "terlalu", "masih", "kenyang")):
            self.animasi_aksi(nama_method)

    def animasi_aksi(self, aksi):
        """Ekspresi visual singkat: makan lahap, menari, atau tidur pulas."""
        if self.id_aksi is not None:
            self.after_cancel(self.id_aksi)
        self.kanvas.delete("aksi")
        ekspresi = {
            "makan": ("(๑´ڡ`๑)  NYAM NYAM!", "#B66A24"),
            "bermain": ("♪ ٩(ˊᗜˋ*)و ♪", "#247A61"),
            "tidur": ("(-ᴗ-) z Z Z", "#5576A8")
        }
        teks, warna = ekspresi[aksi]
        self.fase_aksi = 0
        self._gerak_aksi(teks, warna, 0)

    def _gerak_aksi(self, teks, warna, langkah):
        """Gerakkan tulisan ekspresi agar aksi terasa hidup."""
        self.kanvas.delete("aksi")
        if langkah >= 12:
            return
        naik = -abs(6 * math.sin(langkah * 0.65)) if langkah < 9 else 0
        self.kanvas.create_text(PUSAT_X, 105 + naik, text=teks,
                                font=("Arial", 19, "bold"), fill=warna,
                                tags="aksi")
        self.id_aksi = self.after(150, lambda: self._gerak_aksi(
            teks, warna, langkah + 1))

    # ------------------------------------------------------------------
    # Timer dan animasi
    # ------------------------------------------------------------------
    def mulai_loop(self):
        for id_lama in (self.id_tick, self.id_anim):
            if id_lama is not None:
                self.after_cancel(id_lama)
        self.id_tick = self.after(JEDA_TICK, self._tick)
        self._animasi()

    def _tick(self):
        """Tiap 3 detik: status hewan berubah (hanya jika layar ini terlihat)."""
        pet = self.app.pet
        if pet is not None and self.winfo_ismapped():
            pet.kurangi_status()
            self.perbarui()
            pesan = pet.kondisi()
            if pesan and pet.tahap_evolusi() != "Telur":
                self.tampil_bubble(pesan)
        self.id_tick = self.after(JEDA_TICK, self._tick)

    def _animasi(self):
        """Gerak naik-turun halus supaya hewan terlihat hidup."""
        if self.app.pet is not None and self.winfo_ismapped():
            self.fase += 0.25
            dy = 5 * math.sin(self.fase)
            self.kanvas.move("hewan", 0, dy - self.dy_terakhir)
            self.dy_terakhir = dy
        self.id_anim = self.after(JEDA_ANIMASI, self._animasi)
