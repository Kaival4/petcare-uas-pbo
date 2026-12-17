"""
gambar_satwa.py - Menggambar satwa, telur, dan latar pemandangan lewat kode.

Semua gambar dibuat dari bentuk dasar Canvas Tkinter (oval, polygon, garis),
jadi tidak perlu file PNG. Tiap satwa punya bentuk khas sendiri:
- Komodo     : kadal besar bersisik, lidah bercabang, ekor panjang.
- Orangutan  : berbulu oranye, wajah dan pipi cokelat muda, lengan panjang.
- Jalak Bali : burung putih, jambul, kulit biru di sekitar mata, ujung sayap hitam.

Konsep OOP di file ini:
- Abstraction   : GambarSatwa adalah kelas abstrak (ABC). Method _gambar_tubuh()
                  dan _gambar_latar() ditandai @abstractmethod sehingga WAJIB
                  diimplementasikan oleh setiap kelas turunan.
- Inheritance   : GambarKomodo, GambarOrangutan, GambarJalakBali mewarisi
                  GambarSatwa (telur dan alur menggambar diwariskan).
- Polymorphism  : gambar() memanggil _gambar_tubuh() yang hasilnya berbeda
                  tiap satwa, tetapi cara pemanggilannya sama.
- Encapsulation : alat bantu menggambar dibungkus di kelas Kuas.
"""
import math
from abc import ABC, abstractmethod

TEPI = "#3A2E22"       # warna garis tepi gaya kartun


# ----------------------------------------------------------------------
# Fungsi bantu warna
# ----------------------------------------------------------------------
def campur(warna1, warna2, t):
    """Campur dua warna hex. t=0 -> warna1, t=1 -> warna2."""
    a = [int(warna1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(warna2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Kuas:
    """Pembungkus Canvas: semua koordinat lokal otomatis digeser dan diskalakan.

    Dengan begini bentuk satwa cukup ditulis sekali, lalu bisa digambar besar
    (dewasa), kecil (anak), atau sangat kecil (pratinjau di menu).
    """

    def __init__(self, kanvas, ox, oy, skala=1.0, tag="hewan", tepi=TEPI,
                 sx=1.0, sy=1.0, ukuran=1.0):
        self.k = kanvas
        self.ox, self.oy, self.s = ox, oy, skala
        self.sx, self.sy = sx, sy
        # Posisi latar boleh melebar mengikuti canvas, tetapi detail kecil
        # (matahari, batu, bunga) tetap memakai skala seragam agar tidak gepeng.
        self.ukuran = ukuran
        self.tag = tag
        self.tepi = tepi            # "" = tanpa garis tepi

    def anak_kuas(self, dx, dy, faktor=1.0):
        """Kuas baru dengan titik asal di (dx, dy) lokal, mis. untuk kepala."""
        return Kuas(self.k, self.ox + dx * self.s * self.sx,
                    self.oy + dy * self.s * self.sy,
                    self.s * faktor, self.tag, self.tepi,
                    self.sx, self.sy, self.ukuran)

    def _xy(self, titik):
        hasil = []
        for px, py in titik:
            hasil += [self.ox + px * self.s * self.sx,
                      self.oy + py * self.s * self.sy]
        return hasil

    def _tebal(self, w):
        return max(1, round(w * self.s)) if self.tepi else 0

    def oval(self, cx, cy, rx, ry, fill, w=2, tepi=True):
        """Gambar oval berpusat di (cx, cy) dengan jari-jari rx dan ry."""
        pusat_x = self.ox + cx * self.s * self.sx
        pusat_y = self.oy + cy * self.s * self.sy
        rx *= self.s * self.ukuran
        ry *= self.s * self.ukuran
        x0, y0 = pusat_x - rx, pusat_y - ry
        x1, y1 = pusat_x + rx, pusat_y + ry
        warna_tepi = self.tepi if (tepi and self.tepi) else ""
        return self.k.create_oval(x0, y0, x1, y1, fill=fill, outline=warna_tepi,
                                  width=self._tebal(w) if warna_tepi else 0,
                                  tags=self.tag)

    def poly(self, titik, fill, smooth=True, w=2, tepi=True):
        """Gambar bangun datar dari daftar titik (smooth=True -> sisi melengkung)."""
        warna_tepi = self.tepi if (tepi and self.tepi) else ""
        return self.k.create_polygon(self._xy(titik), fill=fill, smooth=smooth,
                                     outline=warna_tepi,
                                     width=self._tebal(w) if warna_tepi else 0,
                                     tags=self.tag)

    def garis(self, titik, warna, w=2, smooth=False):
        """Gambar garis (ujung membulat)."""
        return self.k.create_line(self._xy(titik), fill=warna,
                                  width=max(1, round(w * self.s)), smooth=smooth,
                                  capstyle="round", joinstyle="round", tags=self.tag)

    def mata(self, cx, cy, r, warna_putih="#FFFFFF"):
        """Mata kartun: bola putih, pupil, dan kilau kecil."""
        self.oval(cx, cy, r, r, warna_putih, w=1.5)
        self.oval(cx + r * 0.2, cy + r * 0.05, r * 0.62, r * 0.62, "#1B1410", tepi=False)
        self.oval(cx + r * 0.4, cy - r * 0.3, r * 0.22, r * 0.22, "#FFFFFF", tepi=False)

    def daun(self, x, y, panjang, sudut, lebar, fill):
        """Selembar daun/pelepah dari titik (x, y) ke arah `sudut` (derajat)."""
        a = math.radians(sudut)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        tengah = (x + ux * panjang * 0.5, y + uy * panjang * 0.5)
        return self.poly([(x, y),
                          (tengah[0] + px * lebar, tengah[1] + py * lebar),
                          (x + ux * panjang, y + uy * panjang),
                          (tengah[0] - px * lebar, tengah[1] - py * lebar)], fill)


# ----------------------------------------------------------------------
# Kelas abstrak
# ----------------------------------------------------------------------
class GambarSatwa(ABC):
    """Kelas induk abstrak untuk semua penggambar satwa.

    Alur menggambar (gambar, _gambar_telur, gambar_latar) ada di kelas ini.
    Bagian yang berbeda tiap satwa dibuat abstrak dan diisi kelas turunan.
    """

    NAMA = ""
    TELAPAK = 80              # jarak titik tengah gambar ke telapak kaki
    SKALA_DEWASA = 1.0
    LEBAR_BAYANGAN = 80       # setengah lebar bayangan (skala lokal)
    SKALA_PRATINJAU = 0.5     # ukuran gambar di kartu menu
    LANGIT_ATAS = "#DCEBF5"   # warna gradasi langit (atas -> bawah)
    LANGIT_BAWAH = "#F4FAFE"
    WARNA_TELUR = "#FFF8E7"
    WARNA_BINTIK = "#E8D9B5"
    WARNA_BAYANGAN = "#C9D8CE"   # None = tanpa bayangan (mis. burung di dahan)

    def __init__(self, kanvas):
        self.kanvas = kanvas

    # ----- alur umum (dipakai semua satwa) -----
    def gambar(self, tahap, x, tanah, skala=1.0, level=1):
        """Gambar satwa sesuai tahap ('Telur' / 'Anak' / 'Dewasa').

        x, tanah = posisi tengah dan garis tanah di kanvas.
        Polymorphism: _gambar_tubuh() berbeda di tiap kelas turunan.
        """
        if tahap == "Telur":
            s = skala
            kuas = Kuas(self.kanvas, x, tanah - 80 * s, s)
            self._gambar_bayangan(x, tanah, 62 * s)
            self._gambar_telur(kuas, level)
            return
        anak = tahap == "Anak"
        s = skala * (self.SKALA_DEWASA * (0.68 if anak else 1.0))
        kuas = Kuas(self.kanvas, x, tanah - self.TELAPAK * s, s)
        self._gambar_bayangan(x, tanah, self.LEBAR_BAYANGAN * s)
        self._gambar_tubuh(kuas, anak)

    def _gambar_bayangan(self, x, tanah, lebar):
        """Bayangan lonjong di tanah (tidak ikut bergerak naik-turun)."""
        if self.WARNA_BAYANGAN:
            self.kanvas.create_oval(x - lebar, tanah - 7, x + lebar, tanah + 9,
                                    fill=self.WARNA_BAYANGAN, outline="",
                                    tags="bayangan")

    def _gambar_telur(self, k, level):
        """Telur bundar berbintik di atas sarang jerami.

        level 1 = utuh, level 2 = sudah retak (hampir menetas).
        """
        # sarang
        k.oval(0, 66, 66, 15, "#A9824F")
        k.oval(0, 62, 56, 10, "#C79F66", tepi=False)
        for dx in range(-48, 49, 16):
            k.garis([(dx - 4, 66), (dx + 6, 60)], "#7C5C32", 2)
        # badan telur: lebih sempit di atas, lebih lebar di bawah
        titik = []
        for derajat in range(0, 360, 6):
            t = math.radians(derajat)
            titik.append((54 * math.sin(t) * (1 - 0.16 * math.cos(t)),
                          -72 * math.cos(t) + 2))
        k.poly(titik, self.WARNA_TELUR, smooth=False, w=3)
        # bintik bundar
        for dx, dy, r in ((-20, -36, 7), (13, -42, 5), (2, -16, 10), (-30, 0, 7),
                          (24, 4, 9), (-9, 24, 7), (18, 34, 7), (-26, 38, 5),
                          (4, 50, 5), (32, -22, 4)):
            k.oval(dx, dy, r, r, self.WARNA_BINTIK, tepi=False)
        # kilau
        k.oval(-26, -22, 5, 12, "#FFFFFF", tepi=False)
        k.oval(-18, -44, 3, 3, "#FFFFFF", tepi=False)
        if level >= 2:                        # retakan
            k.garis([(-34, -6), (-18, 8), (-8, -8), (6, 10), (18, -4), (34, 12)],
                    TEPI, 3)
            k.garis([(-8, -8), (-12, -22)], TEPI, 2)
            k.garis([(6, 10), (10, 24)], TEPI, 2)

    def gambar_latar(self, lebar, tinggi, tanah):
        """Gambar latar (langit gradasi, lalu pemandangan khas satwa)."""
        self.kanvas.delete("latar")
        n = 24
        for i in range(n):
            warna = campur(self.LANGIT_ATAS, self.LANGIT_BAWAH, i / (n - 1))
            self.kanvas.create_rectangle(0, i * tinggi / n, lebar, (i + 1) * tinggi / n + 1,
                                         fill=warna, outline="", tags="latar")
        # Ilustrasi habitat awal dirancang pada bidang 460 x 700. Pada layar
        # Full HD, posisi elemen diperluas secara horizontal agar memenuhi
        # canvas. Ukuran detail (matahari, batu, bunga) tetap seragam sehingga
        # tidak berubah menjadi oval/gepeng.
        sx = max(1.0, lebar / 460.0)
        sy = max(1.0, tinggi / 700.0)
        ukuran = min(sx, sy)
        self._gambar_latar(Kuas(self.kanvas, 0, 0, 1.0, "latar", tepi="",
                                sx=sx, sy=sy, ukuran=ukuran),
                           lebar, tinggi, tanah)
        self.kanvas.tag_lower("latar")

    # ----- bagian abstrak: WAJIB diisi kelas turunan -----
    @abstractmethod
    def _gambar_tubuh(self, k, anak):
        """Gambar tubuh satwa (anak=True -> versi anak: kecil, kepala besar)."""

    @abstractmethod
    def _gambar_latar(self, k, lebar, tinggi, tanah):
        """Gambar pemandangan khas habitat satwa."""


# ----------------------------------------------------------------------
# Komodo
# ----------------------------------------------------------------------
class GambarKomodo(GambarSatwa):
    """Komodo: kadal besar bersisik menghadap kanan."""

    NAMA = "Komodo"
    TELAPAK = 76
    SKALA_DEWASA = 0.95
    LEBAR_BAYANGAN = 140
    SKALA_PRATINJAU = 0.4
    LANGIT_ATAS = "#FDEBC8"
    LANGIT_BAWAH = "#F6C98C"
    WARNA_TELUR = "#F6EFD9"
    WARNA_BINTIK = "#B9AA78"
    WARNA_BAYANGAN = "#C9A96B"

    def _gambar_tubuh(self, k, anak):
        if anak:
            badan, perut, bintik, kaki = "#8CBF63", "#D8EBA9", "#5E9448", "#6FA24E"
        else:
            badan, perut, bintik, kaki = "#8A7B4E", "#D2C48F", "#645832", "#6F6338"

        # kaki jauh (lebih gelap), lalu ekor, badan, kaki dekat
        for x0 in (-38, 62):
            self._kaki(k, x0 + 14, kaki)
        k.poly([(-62, -22), (-110, -12), (-150, 12), (-182, 46), (-196, 56),
                (-168, 56), (-120, 42), (-66, 26)], badan)
        k.poly([(-82, 0), (-60, -38), (-10, -48), (40, -40), (78, -16), (84, 12),
                (52, 40), (-10, 47), (-60, 36)], badan)
        k.oval(2, 27, 52, 15, perut, tepi=False)             # perut
        for dx, dy, r in ((-55, -22, 6), (-30, -34, 7), (-2, -38, 6), (26, -33, 7),
                          (52, -20, 5), (-72, -2, 5), (-40, -12, 5), (-12, -18, 6),
                          (18, -14, 5), (44, -4, 5), (-110, 0, 5), (-140, 18, 4)):
            k.oval(dx, dy, r, r * 0.75, bintik, tepi=False)
        for x0 in (-38, 62):                                  # kaki dekat
            self._kaki(k, x0, badan)

        # kepala (sistem koordinat sendiri; titik 0,0 = leher)
        h = k.anak_kuas(72, -8, 1.35 if anak else 1.0)
        # lidah bercabang
        h.garis([(92, 6), (114, 10)], "#D6334B", 3)
        h.garis([(114, 10), (124, 4)], "#D6334B", 3)
        h.garis([(114, 10), (124, 16)], "#D6334B", 3)
        h.poly([(-12, -18), (24, -32), (72, -24), (98, -8), (95, 9),
                (46, 19), (-6, 19)], badan)
        h.oval(50, 14, 38, 6, perut, tepi=False)              # dagu
        h.oval(88, -5, 3, 2, TEPI, tepi=False)                # lubang hidung
        h.garis([(94, 6), (72, 13), (48, 11)], TEPI, 2, smooth=True)   # mulut
        h.mata(34, -11, 8 if not anak else 9, "#F8E58A")      # mata kuning
        h.garis([(24, -22), (44, -22)], TEPI, 2)              # alis

    def _kaki(self, k, x0, warna):
        """Satu kaki Komodo dengan tiga cakar."""
        k.poly([(x0 - 15, 18), (x0 + 15, 18), (x0 + 16, 50), (x0 + 28, 72),
                (x0 - 20, 72), (x0 - 12, 50)], warna)
        for dx in (10, 18, 26):
            k.oval(x0 + dx, 74, 3.5, 2.5, "#F3E9C6", w=1)

    def _gambar_latar(self, k, lebar, tinggi, tanah):
        # matahari
        k.oval(372, 82, 50, 50, "#FBD79A")
        k.oval(372, 82, 36, 36, "#FBC873")
        k.oval(372, 82, 26, 26, "#FFD166")
        # bukit
        k.poly([(0, 255), (80, 205), (170, 238), (262, 190), (350, 232), (460, 205),
                (460, 330), (0, 330)], "#E2B877")
        k.poly([(0, 285), (110, 250), (230, 280), (340, 252), (460, 276),
                (460, 340), (0, 340)], "#D6A961")
        # tanah
        k.poly([(0, tanah - 22), (120, tanah - 32), (300, tanah - 24),
                (460, tanah - 34), (460, tinggi), (0, tinggi)], "#EAD39F")
        # pohon lontar
        k.poly([(36, tanah - 12), (52, tanah - 12), (57, 235), (52, 170),
                (43, 172), (46, 235)], "#8B5E3C")
        for sudut, p in ((-160, 62), (-125, 58), (-90, 52), (-55, 58), (-20, 62),
                         (-175, 50), (5, 50)):
            k.daun(48, 172, p, sudut, 9, "#5E9A4F")
        # batu dan rumput kering
        k.oval(406, tanah + 2, 26, 15, "#A89577")
        k.oval(398, tanah - 4, 12, 7, "#C2B08F")
        k.oval(70, tanah + 10, 20, 11, "#B2A07E")
        for x0 in (110, 150, 340, 432, 20):
            for dx in (-6, 0, 6):
                k.garis([(x0, tanah + 14), (x0 + dx, tanah - 2)], "#B8963F", 2)


# ----------------------------------------------------------------------
# Orangutan
# ----------------------------------------------------------------------
class GambarOrangutan(GambarSatwa):
    """Orangutan: duduk menghadap depan, lengan panjang, bulu oranye."""

    NAMA = "Orangutan"
    TELAPAK = 90
    SKALA_DEWASA = 1.0
    LANGIT_ATAS = "#CDEBD7"
    LANGIT_BAWAH = "#A9D8B7"
    WARNA_TELUR = "#FDEBD3"
    WARNA_BINTIK = "#EBA86E"
    WARNA_BAYANGAN = "#7DAF7B"

    def _gambar_tubuh(self, k, anak):
        if anak:
            bulu, perut, gelap, wajah = "#E08A3C", "#F2AB62", "#C26E25", "#F3CFA7"
        else:
            bulu, perut, gelap, wajah = "#B9501B", "#DB7B3A", "#8F3A12", "#E3B084"

        # lengan (di belakang badan)
        for sisi in (-1, 1):
            k.poly([(sisi * 48, -14), (sisi * 80, -4), (sisi * 108, 34),
                    (sisi * 114, 74), (sisi * 100, 90), (sisi * 84, 86),
                    (sisi * 82, 52), (sisi * 62, 22), (sisi * 42, 16)], bulu)
            k.oval(sisi * 98, 88, 15, 13, gelap)                       # tangan
        # kaki
        for sisi in (-1, 1):
            k.oval(sisi * 28, 72, 24, 17, bulu)
            k.oval(sisi * 28, 80, 15, 8, wajah, tepi=False)            # telapak
        # badan
        k.oval(0, 24, 64, 60, bulu)
        k.oval(0, 36, 40, 40, perut, tepi=False)
        for dx, dy in ((-54, 2), (-58, 24), (-52, 46), (54, 2), (58, 24), (52, 46),
                       (-20, 64), (20, 64)):
            k.garis([(dx, dy), (dx + (4 if dx < 0 else -4), dy + 9)], gelap, 3)

        # kepala (titik 0,0 = pusat kepala)
        h = k.anak_kuas(0, -56, 1.3 if anak else 1.0)
        # rambut jambul
        h.poly([(-46, -8), (-42, -38), (-24, -52), (-10, -62), (6, -56), (22, -64),
                (36, -46), (48, -30), (50, -4), (0, 8)], bulu)
        for dx, dy in ((-34, -42), (-16, -56), (12, -60), (34, -48)):
            h.garis([(dx, dy), (dx + 2, dy - 9)], bulu, 4)
        if not anak:                                                    # bantalan pipi
            h.oval(-46, 10, 13, 20, "#D59E70")
            h.oval(46, 10, 13, 20, "#D59E70")
        h.oval(-48, 4, 8, 11, wajah, w=1.5)                             # telinga
        h.oval(48, 4, 8, 11, wajah, w=1.5)
        h.oval(0, 6, 37, 36, wajah)                                     # wajah
        h.oval(0, 20, 22, 16, "#F2D4B2", tepi=False)                    # moncong
        h.oval(-6, 15, 2.5, 2.5, TEPI, tepi=False)                      # hidung
        h.oval(6, 15, 2.5, 2.5, TEPI, tepi=False)
        h.garis([(-10, 26), (0, 31), (10, 26)], TEPI, 2.5, smooth=True) # senyum
        h.mata(-15, -2, 6.5 if not anak else 7.5)
        h.mata(15, -2, 6.5 if not anak else 7.5)
        h.garis([(-24, -12), (-8, -11)], gelap, 3)                      # alis
        h.garis([(8, -11), (24, -12)], gelap, 3)

    def _gambar_latar(self, k, lebar, tinggi, tanah):
        # kanopi hutan
        for cx, cy, r, w in ((10, 5, 52, "#2E7D4F"), (80, -8, 46, "#3E9B62"),
                             (165, -14, 40, "#2E7D4F"), (260, -18, 42, "#3E9B62"),
                             (350, -8, 48, "#2E7D4F"), (440, 6, 54, "#3E9B62"),
                             (30, 48, 30, "#58B67A"), (430, 50, 32, "#58B67A"),
                             (120, 22, 26, "#58B67A"), (320, 24, 28, "#58B67A")):
            k.oval(cx, cy, r, r * 0.8, w)
        # batang pohon di kiri dan kanan
        k.poly([(0, 40), (30, 40), (34, tinggi), (0, tinggi)], "#7A5230", smooth=False)
        k.poly([(430, 40), (460, 40), (460, tinggi), (426, tinggi)], "#7A5230",
               smooth=False)
        for y0 in (90, 160, 230):
            k.garis([(6, y0), (22, y0 + 20)], "#5C3B1E", 3)
            k.garis([(442, y0 + 10), (454, y0 + 30)], "#5C3B1E", 3)
        # sulur
        for x0, panjang in ((105, 120), (365, 150)):
            k.garis([(x0, 8), (x0 + 12, panjang * 0.4), (x0 - 6, panjang * 0.75),
                     (x0 + 4, panjang)], "#3E8E5A", 4, smooth=True)
            for f in (0.35, 0.6, 0.9):
                k.daun(x0 + 2, panjang * f, 22, 20, 6, "#58B67A")
        # tanah berumput
        k.poly([(0, tanah - 18), (150, tanah - 30), (320, tanah - 20),
                (460, tanah - 30), (460, tinggi), (0, tinggi)], "#86C386")
        k.poly([(0, tanah + 8), (200, tanah - 2), (460, tanah + 6), (460, tinggi),
                (0, tinggi)], "#74B374")
        for x0 in (60, 130, 330, 400):
            for dx, ang in ((-7, -110), (0, -90), (7, -70)):
                k.daun(x0 + dx, tanah + 12, 16, ang, 3, "#4F9E5E")
        for x0, y0, w in ((84, tanah + 22, "#FF8FB1"), (370, tanah + 18, "#FFD166"),
                          (150, tanah + 26, "#FFFFFF"), (420, tanah + 28, "#FF8FB1")):
            k.oval(x0, y0, 4, 4, w)


# ----------------------------------------------------------------------
# Jalak Bali
# ----------------------------------------------------------------------
class GambarJalakBali(GambarSatwa):
    """Jalak Bali: burung putih bertengger di dahan, menghadap kanan."""

    NAMA = "Jalak Bali"
    TELAPAK = 76
    SKALA_DEWASA = 1.15
    SKALA_PRATINJAU = 0.42
    LANGIT_ATAS = "#BFE3F7"
    LANGIT_BAWAH = "#EBF7FD"
    WARNA_TELUR = "#E6F3FA"
    WARNA_BINTIK = "#7FB8DD"
    WARNA_BAYANGAN = None          # burung bertengger di dahan: tanpa bayangan

    def _gambar_tubuh(self, k, anak):
        bulu = "#F1F3F5" if anak else "#FFFFFF"
        biru = "#4BA3E3"

        # ekor (ujung hitam) dan kaki
        k.poly([(-44, 8), (-96, 38), (-138, 70), (-122, 82), (-80, 64), (-38, 36)], bulu)
        k.poly([(-106, 52), (-138, 70), (-122, 82), (-96, 66)], "#2B2B33")
        for x0 in (-6, 18):
            k.garis([(x0, 48), (x0, 74)], "#E0A93B", 4)
            for dx in (-7, 0, 7):
                k.garis([(x0, 74), (x0 + dx + 3, 77)], "#E0A93B", 3)
        # badan
        k.poly([(-46, 10), (-30, -26), (10, -36), (46, -14), (56, 16), (36, 50),
                (-10, 54), (-38, 40)], bulu)
        k.oval(8, 32, 32, 14, "#E8EDF2", tepi=False)
        # sayap dengan ujung hitam
        k.poly([(-36, -10), (0, -26), (26, 0), (10, 36), (-30, 42), (-52, 22)],
               "#F7F9FA")
        k.poly([(-50, 24), (-30, 41), (8, 37), (14, 28), (-18, 30)], "#2B2B33")
        for dx in (-34, -16, 2):
            k.garis([(dx, 4), (dx - 4, 26)], "#D5DCE2", 2)

        # kepala
        h = k.anak_kuas(42, -40, 1.3 if anak else 1.0)
        if not anak:                       # jambul
            h.poly([(-14, -16), (-34, -40), (-8, -28)], bulu, smooth=False)
            h.poly([(-4, -24), (-12, -52), (10, -28)], bulu, smooth=False)
            h.poly([(8, -22), (14, -46), (24, -18)], bulu, smooth=False)
        else:                              # anak: jambul pendek
            h.poly([(-8, -22), (-12, -36), (6, -26)], bulu, smooth=False)
            h.poly([(4, -24), (10, -38), (18, -20)], bulu, smooth=False)
        h.poly([(26, -4), (58, 3), (26, 12)], "#E6CB7A", smooth=False)   # paruh
        h.garis([(26, 4), (50, 5)], TEPI, 1.5)
        h.oval(0, 0, 31, 29, bulu)
        h.oval(8, -1, 17, 13, biru, w=1.5)                              # kulit biru
        h.mata(10, -2, 5.5, "#FFFFFF")

    def _gambar_latar(self, k, lebar, tinggi, tanah):
        # awan
        for cx, cy, sc in ((80, 70, 1.0), (330, 110, 0.8), (400, 55, 0.6)):
            for dx, dy, rx, ry in ((0, 0, 34, 16), (-22, 8, 24, 12), (24, 8, 26, 12),
                                   (4, -10, 22, 14)):
                k.oval(cx + dx * sc, cy + dy * sc, rx * sc, ry * sc, "#FFFFFF")
        # bukit hijau
        k.poly([(0, 270), (90, 235), (190, 262), (300, 228), (460, 262),
                (460, tinggi), (0, tinggi)], "#A8D5A2")
        k.poly([(0, 300), (140, 272), (300, 298), (460, 276), (460, tinggi),
                (0, tinggi)], "#8CC58B")
        # dahan tempat bertengger (puncak dahan = garis tanah)
        k.garis([(-10, tanah + 10), (200, tanah + 8), (470, tanah + 6)], "#7A5230",
                16, smooth=True)
        k.garis([(-10, tanah + 4), (200, tanah + 2), (470, tanah)], "#9A6E43", 4,
                smooth=True)
        k.garis([(380, tanah + 8), (420, tanah + 30), (440, tanah + 50)], "#7A5230", 6)
        for x0, y0, ang in ((40, tanah + 6, -130), (70, tanah + 8, -60),
                            (400, tanah + 4, -120), (440, tanah + 6, -50),
                            (430, tanah + 44, 20), (350, tanah + 6, -70)):
            k.daun(x0, y0, 30, ang, 8, "#58B67A")


# ----------------------------------------------------------------------
# Pabrik: pilih kelas penggambar berdasarkan nama satwa
# ----------------------------------------------------------------------
PENGGAMBAR = {"Komodo": GambarKomodo, "Orangutan": GambarOrangutan,
              "Jalak Bali": GambarJalakBali}


def buat_penggambar(jenis, kanvas):
    """Return objek penggambar yang cocok untuk `jenis` satwa."""
    return PENGGAMBAR[jenis](kanvas)
