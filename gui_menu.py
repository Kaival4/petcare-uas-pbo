"""
gui_menu.py - Layar menu utama dan pilih satwa.
PEMILIK: Abby
"""
import tkinter as tk


class MenuScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app              # akses ke app.pet, app.quiz, app.leaderboard
        tk.Label(self, text="PetCare", font=("Arial", 28, "bold")).pack(pady=40)
        # TODO (Abby): tombol pilih satwa (Komodo, Orangutan, Jalak Bali),
        # kotak isi nama hewan, tombol Mulai (buat objek Pet lalu
        # self.app.show_frame("CareScreen")), tombol Leaderboard.
        # Contoh pindah layar:
        tk.Button(self, text="Leaderboard (contoh)",
                  command=lambda: self.app.show_frame("LeaderboardScreen")).pack()

    def on_show(self):
        """Dipanggil setiap kali layar ini ditampilkan."""
        pass
