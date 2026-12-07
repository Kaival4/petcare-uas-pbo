"""
gui_leaderboard.py - Layar leaderboard dan tombol Export CSV.
PEMILIK: Rivaldi
"""
import tkinter as tk


class LeaderboardScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        tk.Label(self, text="Leaderboard", font=("Arial", 20, "bold")).pack(pady=20)
        # TODO (Rivaldi): ttk.Treeview berisi app.leaderboard.top();
        # tombol Export CSV (filedialog.asksaveasfilename lalu
        # app.leaderboard.export_csv(path)); tombol kembali ke menu.

    def on_show(self):
        """Dipanggil setiap kali layar ini ditampilkan."""
        pass
