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


def buat_tombol(parent, teks, perintah, warna=HIJAU, lebar=22):
    """Buat Button bergaya datar dengan warna tema."""
    return tk.Button(parent, text=teks, command=perintah, font=FONT_TOMBOL,
                     bg=warna, fg=PUTIH, activebackground=DARK,
                     activeforeground=PUTIH, relief="flat", width=lebar,
                     pady=6, cursor="hand2")
