"""
gui_leaderboard.py - Layar leaderboard dan tombol Export CSV.
PEMILIK: Rivaldi
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import tema


class LeaderboardScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=tema.BG)
        self.app = app

        tema.buat_label(self, "Leaderboard", ("Arial", 22, "bold"),
                        tema.DARK).pack(pady=(25, 12))

        gaya = ttk.Style()
        gaya.configure("Treeview", rowheight=28, font=("Arial", 12))
        gaya.configure("Treeview.Heading", font=("Arial", 12, "bold"))

        kolom = ("rank", "nama", "satwa", "level", "poin")
        self.tabel = ttk.Treeview(self, columns=kolom, show="headings", height=10)
        judul = {"rank": "Peringkat", "nama": "Nama", "satwa": "Satwa",
                 "level": "Level", "poin": "Poin"}
        lebar = {"rank": 90, "nama": 220, "satwa": 150, "level": 80, "poin": 100}
        for k in kolom:
            self.tabel.heading(k, text=judul[k])
            self.tabel.column(k, width=lebar[k], anchor="center")
        self.tabel.pack(padx=30)

        self.lbl_kosong = tema.buat_label(self, "", tema.FONT_TEKS)
        self.lbl_kosong.pack(pady=8)

        tema.buat_tombol(self, "Export CSV", self.export_csv, tema.ORANYE).pack(pady=4)
        tema.buat_tombol(self, "Kembali ke Menu", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK).pack(pady=4)

    def on_show(self):
        """Dipanggil setiap layar ini ditampilkan: muat ulang isi tabel."""
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)
        data = self.app.leaderboard.top(10)
        for no, e in enumerate(data, start=1):
            self.tabel.insert("", "end",
                              values=(no, e["nama"], e["satwa"], e["level"], e["poin"]))
        self.lbl_kosong.config(text="" if data else "Belum ada skor. Mainkan kuis dulu ya!")

    def export_csv(self):
        """Simpan leaderboard ke file CSV pilihan pengguna."""
        if self.app.leaderboard.jumlah() == 0:
            messagebox.showinfo("Export CSV", "Belum ada data untuk diexport.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("File CSV", "*.csv")],
            initialfile="leaderboard_petcare.csv")
        if not path:                                  # pengguna menekan Cancel
            return
        try:
            self.app.leaderboard.export_csv(path)
            messagebox.showinfo("Export CSV", "Berhasil disimpan:\n" + path)
        except OSError as err:                        # misal file sedang dibuka di Excel
            messagebox.showerror("Export CSV", "Gagal menyimpan file:\n%s" % err)
