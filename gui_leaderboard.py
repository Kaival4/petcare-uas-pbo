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

        tema.buat_banner(self, "Leaderboard", "10 skor tertinggi pemain PetCare").pack(fill="x")

        gaya = ttk.Style()
        gaya.theme_use("clam")                      # tema yang mudah diberi warna
        gaya.configure("Treeview", rowheight=34, font=("Arial", 12), background=tema.PUTIH,
                       fieldbackground=tema.PUTIH, foreground=tema.TEKS, borderwidth=0)
        gaya.configure("Treeview.Heading", font=("Arial", 12, "bold"), background=tema.HIJAU,
                       foreground=tema.PUTIH, relief="flat", padding=8)
        gaya.map("Treeview.Heading", background=[("active", tema.DARK)])
        gaya.map("Treeview", background=[("selected", tema.HIJAU_MUDA)],
                 foreground=[("selected", tema.TEKS)])

        kolom = ("rank", "nama", "satwa", "level", "poin")
        self.tabel = ttk.Treeview(self, columns=kolom, show="headings", height=14,
                                  selectmode="none")
        judul = {"rank": "Peringkat", "nama": "Nama", "satwa": "Satwa",
                 "level": "Level", "poin": "Poin"}
        lebar = {"rank": 90, "nama": 220, "satwa": 150, "level": 80, "poin": 100}
        for k in kolom:
            self.tabel.heading(k, text=judul[k])
            self.tabel.column(k, width=lebar[k], anchor="center")
        # warna baris: juara 1-3 dan baris selang-seling
        self.tabel.tag_configure("emas", background="#FFEFB3", font=("Arial", 12, "bold"))
        self.tabel.tag_configure("perak", background="#E6ECF0", font=("Arial", 12, "bold"))
        self.tabel.tag_configure("perunggu", background="#F5DDC5", font=("Arial", 12, "bold"))
        self.tabel.tag_configure("genap", background="#F2F8F4")
        self.tabel.pack(padx=180, pady=(34, 0), fill="x")

        self.lbl_kosong = tema.buat_label(self, "", tema.FONT_TEKS)
        self.lbl_kosong.pack(pady=8)

        tombol = tk.Frame(self, bg=tema.BG)
        tombol.pack(pady=4)
        tema.buat_tombol(tombol, "Export CSV", self.export_csv, tema.ORANYE).grid(
            row=0, column=0, padx=5)
        tema.buat_tombol(tombol, "Lanjut Rawat Hewan", self.lanjut_rawat,
                         tema.HIJAU, lebar=22).grid(row=0, column=1, padx=5)
        tema.buat_tombol(tombol, "Menu Utama", lambda: self.app.show_frame(
            "MenuScreen"), tema.DARK, lebar=18).grid(row=0, column=2, padx=5)


    def lanjut_rawat(self):
        """Kembali ke hewan yang sedang dirawat tanpa membuat sesi baru."""
        if self.app.pet is not None:
            self.app.show_frame("CareScreen")
        else:
            self.app.show_frame("MenuScreen")

    def on_show(self):
        """Dipanggil setiap layar ini ditampilkan: muat ulang isi tabel."""
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)
        data = self.app.leaderboard.top(10)
        for no, e in enumerate(data, start=1):
            tag = {1: "emas", 2: "perak", 3: "perunggu"}.get(no, "genap" if no % 2 == 0 else "")
            self.tabel.insert("", "end", tags=(tag,),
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
