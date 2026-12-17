"""
tema.py - Warna, font, dan fungsi bantu tampilan yang dipakai semua layar.
PEMILIK: Rivaldi
Tujuannya supaya tampilan seluruh aplikasi seragam (hijau, bersih).
"""
import tkinter as tk

# Warna
BG = "#EAF4EE"        # latar belakang hijau muda
DARK = "#1F4D3A"      # hijau tua (judul)
HIJAU = "#2E7D5B"     # warna utama tombol
HIJAU_MUDA = "#8FC9A5"
ORANYE = "#D9822B"
PUTIH = "#FFFFFF"
TEKS = "#1B2B24"
MERAH = "#B3261E"

# Font
FONT_JUDUL = ("Arial", 26, "bold")
FONT_SUB = ("Arial", 14)
FONT_TEKS = ("Arial", 13)
FONT_TOMBOL = ("Arial", 12, "bold")


def buat_label(parent, teks, font=FONT_TEKS, warna=TEKS, **opsi):
    """Buat Label dengan warna latar yang sama seperti tema."""
    return tk.Label(parent, text=teks, font=font, fg=warna, bg=BG, **opsi)


def gelapkan(warna, faktor=0.82):
    """Hasilkan warna hex yang lebih gelap (dipakai untuk efek hover)."""
    rgb = [int(warna[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(int(c * faktor) for c in rgb)


def buat_tombol(parent, teks, perintah, warna=HIJAU, lebar=22):
    """Buat Button bergaya datar dengan warna tema dan efek hover."""
    tombol = tk.Button(parent, text=teks, command=perintah, font=FONT_TOMBOL,
                       bg=warna, fg=PUTIH, activebackground=gelapkan(warna, 0.7),
                       activeforeground=PUTIH, relief="flat", width=lebar,
                       pady=7, cursor="hand2", bd=0)
    # hover: warna menggelap saat kursor di atas tombol (kecuali tombol nonaktif)
    tombol.bind("<Enter>", lambda e: tombol["state"] == "normal"
                and tombol.config(bg=gelapkan(warna)))
    tombol.bind("<Leave>", lambda e: tombol.config(bg=warna))
    return tombol


def buat_banner(parent, judul, sub="", tinggi=84):
    """Banner hijau di bagian atas layar (judul + hiasan lingkaran).
    Digambar ulang otomatis mengikuti lebar jendela."""
    kanvas = tk.Canvas(parent, height=tinggi, bg=DARK, highlightthickness=0)

    def gambar(event):
        kanvas.delete("all")
        w = event.width
        kanvas.create_oval(w - 150, -70, w + 30, 110, fill=HIJAU, outline="")
        kanvas.create_oval(w - 260, 20, w - 190, 90, fill="#29684B", outline="")
        kanvas.create_oval(-30, tinggi - 40, 60, tinggi + 40, fill="#29684B", outline="")
        kanvas.create_text(32, tinggi / 2 - (10 if sub else 0), text=judul, anchor="w",
                           font=("Arial", 22, "bold"), fill=PUTIH)
        if sub:
            kanvas.create_text(32, tinggi / 2 + 18, text=sub, anchor="w",
                               font=("Arial", 11), fill=HIJAU_MUDA)
    kanvas.bind("<Configure>", gambar)
    return kanvas


def gambar_bintang(kanvas, cx, cy, r, warna):
    """Gambar bintang lima di kanvas (dipakai untuk penilaian hasil kuis)."""
    import math
    titik = []
    for i in range(10):
        sudut = math.radians(-90 + i * 36)
        jari = r if i % 2 == 0 else r * 0.45
        titik += [cx + jari * math.cos(sudut), cy + jari * math.sin(sudut)]
    kanvas.create_polygon(titik, fill=warna, outline="#B8860B" if warna != "#D5DED8" else "#B5C2BA",
                          width=2, joinstyle="round")
