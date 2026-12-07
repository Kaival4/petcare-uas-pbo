"""
gui_care.py - Layar perawatan hewan (status, makan, main, tidur).
PEMILIK: Khayla
"""
import tkinter as tk
from tkinter import ttk


class CareScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        tk.Label(self, text="Perawatan Hewan", font=("Arial", 20, "bold")).pack(pady=20)
        # TODO (Khayla): ttk.Progressbar untuk lapar, energi, mood;
        # tombol Makan, Main, Tidur (panggil method app.pet);
        # tombol ke kuis (self.app.show_frame("QuizScreen"));
        # timer: self.after(3000, self.tick) untuk memanggil pet.kurangi_status().

    def on_show(self):
        """Dipanggil setiap kali layar ini ditampilkan."""
        pass
