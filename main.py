"""
main.py - Titik masuk aplikasi PetCare.
PEMILIK: Abby

Jalankan dengan:  python main.py
Aplikasi memakai satu jendela dan berpindah layar lewat show_frame().
"""
import tkinter as tk

from quiz import QuizManager
from storage import Leaderboard
from gui_menu import MenuScreen
from gui_care import CareScreen
from gui_quiz import QuizScreen
from gui_leaderboard import LeaderboardScreen


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PetCare: Rawat Satwa Langka Sambil Belajar")
        self.geometry("1280x820")
        self.minsize(1050, 720)

        # Data yang dipakai bersama oleh semua layar
        self.pet = None                     # diisi saat pemain memilih satwa
        self.quiz = QuizManager()
        self.leaderboard = Leaderboard()

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for layar in (MenuScreen, CareScreen, QuizScreen, LeaderboardScreen):
            frame = layar(container, self)
            self.frames[layar.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MenuScreen")

    def show_frame(self, nama):
        """Tampilkan layar berdasarkan nama kelasnya."""
        frame = self.frames[nama]
        frame.tkraise()
        frame.on_show()


if __name__ == "__main__":
    App().mainloop()
