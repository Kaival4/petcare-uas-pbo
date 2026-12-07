"""
gui_quiz.py - Layar kuis edukasi.
PEMILIK: Rivaldi
"""
import tkinter as tk


class QuizScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        tk.Label(self, text="Kuis Edukasi", font=("Arial", 20, "bold")).pack(pady=20)
        # TODO (Rivaldi): tampilkan soal dari app.quiz.soal_acak(); tampilan
        # berbeda untuk MultipleChoice (Radiobutton), TrueFalse (2 tombol),
        # FillBlank (Entry). Panggil soal.check_answer(...), jika benar
        # panggil app.pet.tambah_poin(soal.poin).

    def on_show(self):
        """Dipanggil setiap kali layar ini ditampilkan."""
        pass
