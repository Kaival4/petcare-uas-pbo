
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
        self.after_id = None

        # Judul halaman
        tk.Label(
            self,
            text="Perawatan Hewan",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        # Informasi hewan
        self.info_label = tk.Label(
            self,
            text="Informasi Hewan",
            font=("Arial", 12)
        )
        self.info_label.pack(pady=5)

        # Frame status hewan
        status_frame = tk.Frame(self)
        status_frame.pack(pady=15, padx=30, fill="x")

        # Status lapar
        tk.Label(
            status_frame,
            text="Lapar",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.lapar_bar = ttk.Progressbar(
            status_frame,
            maximum=100,
            length=300
        )
        self.lapar_bar.pack(fill="x", pady=5)

        self.lapar_label = tk.Label(status_frame, text="50/100")
        self.lapar_label.pack(anchor="e")

        # Status energi
        tk.Label(
            status_frame,
            text="Energi",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(10, 0))

        self.energi_bar = ttk.Progressbar(
            status_frame,
            maximum=100,
            length=300
        )
        self.energi_bar.pack(fill="x", pady=5)

        self.energi_label = tk.Label(status_frame, text="100/100")
        self.energi_label.pack(anchor="e")

        # Status mood
        tk.Label(
            status_frame,
            text="Mood",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(10, 0))

        self.mood_bar = ttk.Progressbar(
            status_frame,
            maximum=100,
            length=300
        )
        self.mood_bar.pack(fill="x", pady=5)

        self.mood_label = tk.Label(status_frame, text="100/100")
        self.mood_label.pack(anchor="e")

        # Tombol perawatan
        tk.Label(
            self,
            text="Pilih aktivitas perawatan:",
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Makan",
            width=12,
            command=self.aksi_makan
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            button_frame,
            text="Bermain",
            width=12,
            command=self.aksi_bermain
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            button_frame,
            text="Tidur",
            width=12,
            command=self.aksi_tidur
        ).grid(row=0, column=2, padx=5)

        # Pesan aktivitas
        self.feedback_label = tk.Label(
            self,
            text="Rawat hewanmu agar tetap sehat!",
            font=("Arial", 10)
        )
        self.feedback_label.pack(pady=10)

        # Tombol menuju kuis
        tk.Button(
            self,
            text="Mulai Kuis",
            width=20,
            command=self.go_to_quiz
        ).pack(pady=15)

    def on_show(self):
        """Dipanggil setiap kali layar ini ditampilkan."""
        self.refresh_status()

        if self.after_id is None:
            self.after_id = self.after(3000, self.tick)

    def refresh_status(self):
        """Memperbarui tampilan status hewan."""
        pet = self.app.pet

        if pet is None:
            self.info_label.config(text="Belum ada hewan yang dipilih.")
            return

        self.info_label.config(
            text=f"{pet.nama} | {pet.jenis} | "
                 f"Level {pet.level} - {pet.tahap_evolusi()}"
        )

        self.lapar_bar["value"] = pet.lapar
        self.lapar_label.config(text=f"{pet.lapar}/100")

        self.energi_bar["value"] = pet.energi
        self.energi_label.config(text=f"{pet.energi}/100")

        self.mood_bar["value"] = pet.mood
        self.mood_label.config(text=f"{pet.mood}/100")

    def aksi_makan(self):
        """Memberikan makanan kepada hewan."""
        pet = self.app.pet

        if pet is not None:
            pet.makan()
            self.feedback_label.config(
                text=f"{pet.nama} sudah diberi makan!"
            )
            self.refresh_status()

    def aksi_bermain(self):
        """Mengajak hewan bermain."""
        pet = self.app.pet

        if pet is not None:
            pesan = pet.bermain()
            self.feedback_label.config(text=pesan)
            self.refresh_status()

    def aksi_tidur(self):
        """Membuat hewan beristirahat."""
        pet = self.app.pet

        if pet is not None:
            pet.tidur()
            self.feedback_label.config(
                text=f"{pet.nama} sedang beristirahat!"
            )
            self.refresh_status()

    def tick(self):
        """Mengurangi status hewan setiap 3 detik."""
        self.after_id = None

        pet = self.app.pet

        if pet is not None:
            pet.kurangi_status()
            self.refresh_status()

        self.after_id = self.after(3000, self.tick)

    def go_to_quiz(self):
        """Berpindah ke halaman kuis."""
        self.app.show_frame("QuizScreen")
