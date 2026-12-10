"""
gui_care.py - Layar perawatan hewan (status, makan, main, tidur).

Hewan terlihat hidup walau hanya 1 gambar: gambar bergerak naik-turun,
ada gelembung ucapan, warna bar berubah sesuai kondisi, dan ukuran gambar
berubah saat berevolusi (telur -> anak -> dewasa).
"""
import math
import tkinter as tk
from tkinter import messagebox

import tema
from sprite import PengelolaGambar

LATAR = {"Komodo": "#F3E9D2", "Orangutan": "#E1EFD8", "Jalak Bali": "#DCEBF5"}
LEBAR, TINGGI = 460, 380
PUSAT_X, PUSAT_Y = LEBAR // 2, 215
JEDA_TICK = 3000        # ms: status hewan berubah tiap 3 detik
JEDA_ANIMASI = 80       # ms: kecepatan gerak naik-turun


class BarStatus(tk.Canvas):
    """Bar status berwarna: hijau (baik), oranye (waspada), merah (buruk)."""

    def __init__(self, parent, judul, tinggi_buruk=False, lebar=240):
        super().__init__(parent, width=lebar, height=34, bg=tema.BG,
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
        self.create_text(0, 8, text="%s: %d" % (self.judul, nilai), anchor="w",
                         font=("Arial", 11, "bold"), fill=tema.TEKS)
        self.create_rectangle(0, 18, self.lebar, 30, fill="#CFE0D5", outline="")
        self.create_rectangle(0, 18, self.lebar * nilai / 100, 30,
                              fill=self._warna(nilai), outline="")


class CareScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app
        self.gambar = PengelolaGambar()
        self.tahap_tampil = None        # tahap yang sedang digambar
        self.pet_terakhir = None        # untuk mendeteksi evolusi antar kunjungan
        self.tahap_terakhir = None
        self.fase = 0.0                 # untuk gerak naik-turun
        self.dy_terakhir = 0.0
        self.id_bubble = None
        self.id_tick = None
        self.id_anim = None

        self.lbl_nama = tema.buat_label(self, "", ("Arial", 20, "bold"), tema.DARK)
        self.lbl_nama.pack(pady=(14, 0))
        self.lbl_info = tema.buat_label(self, "", tema.FONT_SUB)
        self.lbl_info.pack(pady=(0, 8))

        isi = tk.Frame(self, bg=tema.BG)
        isi.pack()
        self.kanvas = tk.Canvas(isi, width=LEBAR, height=TINGGI, highlightthickness=0)
        self.kanvas.grid(row=0, column=0, padx=(20, 12))
        self.kanvas.create_rectangle(0, 0, LEBAR, TINGGI, fill=tema.BG,
                                     outline="", tags="latar")
        self.kanvas.create_oval(PUSAT_X - 110, 315, PUSAT_X + 110, 355,
                                fill="#C9D8CE", outline="", tags="tanah")

        panel = tk.Frame(isi, bg=tema.BG)
        panel.grid(row=0, column=1, sticky="n", padx=(0, 20))
        self.bar_lapar = BarStatus(panel, "Lapar", tinggi_buruk=True)
        self.bar_energi = BarStatus(panel, "Energi")
        self.bar_mood = BarStatus(panel, "Mood")
        for bar in (self.bar_lapar, self.bar_energi, self.bar_mood):
            bar.pack(pady=3)
        self.lbl_poin = tema.buat_label(panel, "", tema.FONT_TEKS)
        self.lbl_poin.pack(pady=(8, 10))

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
        self.lbl_petunjuk = tk.Label(panel, text="", font=("Arial", 11),
                                     fg=tema.MERAH, bg=tema.BG, wraplength=240,
                                     justify="left")
        self.lbl_petunjuk.pack(pady=(8, 0))

    # ------------------------------------------------------------------
    # Dipanggil App setiap layar ini ditampilkan
    # ------------------------------------------------------------------
    def on_show(self):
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
        """Gambar hewan sesuai tahap evolusinya."""
        pet = self.app.pet
        tahap = pet.tahap_evolusi()
        self.kanvas.itemconfig("latar", fill=LATAR.get(pet.jenis, tema.BG))
        self.kanvas.delete("hewan")
        self.dy_terakhir = 0.0
        if tahap == "Telur":
            self._gambar_telur()
        else:
            foto = self.gambar.ambil(pet.jenis, tahap)
            if foto is not None:
                self.kanvas.create_image(PUSAT_X, PUSAT_Y, image=foto, tags="hewan")
            else:
                self._gambar_pengganti(pet, tahap)
        self.tahap_tampil = tahap

    def _gambar_telur(self):
        x, y = PUSAT_X, PUSAT_Y + 20
        self.kanvas.create_oval(x - 55, y - 75, x + 55, y + 75, fill="#FFF8E7",
                                outline="#C9B58A", width=3, tags="hewan")
        for dx, dy, r in ((-20, -25, 8), (18, -5, 10), (-8, 25, 7), (25, 35, 6)):
            self.kanvas.create_oval(x + dx - r, y + dy - r, x + dx + r, y + dy + r,
                                    fill="#E8D9B5", outline="", tags="hewan")

    def _gambar_pengganti(self, pet, tahap):
        """Dipakai jika file gambar belum ada di folder assets/."""
        r = 60 if tahap == "Anak" else 95
        x, y = PUSAT_X, PUSAT_Y
        self.kanvas.create_oval(x - r, y - r, x + r, y + r, fill=tema.HIJAU_MUDA,
                                outline=tema.DARK, width=3, tags="hewan")
        for sisi in (-1, 1):
            self.kanvas.create_oval(x + sisi * r * 0.35 - 7, y - r * 0.25 - 7,
                                    x + sisi * r * 0.35 + 7, y - r * 0.25 + 7,
                                    fill=tema.TEKS, outline="", tags="hewan")
        self.kanvas.create_text(x, y + r * 0.45, text=pet.jenis, fill=tema.DARK,
                                font=("Arial", 12, "bold"), tags="hewan")

    def tampil_bubble(self, teks, durasi=2500):
        """Gelembung ucapan di atas hewan; hilang sendiri setelah `durasi` ms."""
        self.kanvas.delete("bubble")
        if self.id_bubble is not None:
            self.after_cancel(self.id_bubble)
        t = self.kanvas.create_text(PUSAT_X, 45, text=teks, width=320,
                                    font=("Arial", 12, "bold"), fill=tema.TEKS,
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
        if tahap != self.tahap_tampil:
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
        """Jalankan makan / bermain / tidur pada hewan.
        Polymorphism: bermain() menghasilkan efek dan pesan berbeda tiap satwa."""
        pet = self.app.pet
        pesan = getattr(pet, nama_method)()
        self.perbarui()
        self.tampil_bubble(pesan)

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
