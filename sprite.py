"""
sprite.py - Memuat gambar satwa. Cukup 1 gambar per satwa.

Gambar tahap 'Anak' dibuat dengan memperkecil gambar yang sama, sedangkan tahap
'Telur' digambar lewat kode di gui_care.py. Jika file gambar belum ada,
ambil() mengembalikan None dan layar menampilkan gambar pengganti.

Taruh file di folder assets/ dengan nama persis:
    komodo.png, orangutan.png, jalak_bali.png
(PNG dengan latar transparan, kira-kira 500x500 piksel)
"""
import os
import tkinter as tk

try:                                   # Pillow membuat perubahan ukuran lebih halus
    from PIL import Image, ImageTk
    ADA_PIL = True
except ImportError:
    ADA_PIL = False

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
NAMA_FILE = {"Komodo": "komodo.png", "Orangutan": "orangutan.png",
             "Jalak Bali": "jalak_bali.png"}
SKALA = {"Anak": 0.55, "Dewasa": 1.0}  # ukuran gambar tiap tahap


class PengelolaGambar:
    """Memuat gambar satwa sekali saja, lalu menyimpannya (cache)."""

    def __init__(self, ukuran=260):
        self.ukuran = ukuran           # sisi terpanjang gambar tahap Dewasa
        self._cache = {}

    def ambil(self, jenis, tahap):
        """Return PhotoImage, atau None jika file gambar belum ada."""
        kunci = (jenis, tahap)
        if kunci not in self._cache:
            self._cache[kunci] = self._muat(jenis, tahap)
        return self._cache[kunci]

    def _muat(self, jenis, tahap):
        nama = NAMA_FILE.get(jenis)
        path = os.path.join(FOLDER, nama) if nama else ""
        if not os.path.exists(path):
            return None
        target = int(self.ukuran * SKALA.get(tahap, 1.0))
        try:
            if ADA_PIL:
                gambar = Image.open(path).convert("RGBA")
                gambar.thumbnail((target, target))
                return ImageTk.PhotoImage(gambar)
            foto = tk.PhotoImage(file=path)
            faktor = max(1, -(-max(foto.width(), foto.height()) // target))
            return foto.subsample(faktor) if faktor > 1 else foto
        except Exception:              # file rusak: pakai gambar pengganti
            return None
