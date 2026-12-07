"""
storage.py - Penyimpanan leaderboard (JSON) dan export data (CSV).
PEMILIK: Rivaldi

Struktur data: list of dictionary, tiap elemen berisi
{"nama": ..., "satwa": ..., "level": ..., "poin": ...}
"""
import csv
import json
import os


class Leaderboard:
    """Menyimpan dan mengurutkan skor pemain."""

    FILE_JSON = os.path.join("data", "leaderboard.json")

    def __init__(self):
        self.__data = []            # private: list of dict
        self.muat()

    def tambah(self, entri):
        """TODO (Rivaldi): tambahkan dictionary `entri` (hasil Pet.ke_dict())
        ke __data, lalu simpan()."""
        pass

    def top(self, n=10):
        """TODO (Rivaldi): kembalikan n entri teratas, urut dari poin tertinggi
        (pakai sorted dengan key)."""
        pass

    def simpan(self):
        """TODO (Rivaldi): tulis __data ke FILE_JSON dengan json.dump."""
        pass

    def muat(self):
        """TODO (Rivaldi): baca FILE_JSON ke __data. Jika file belum ada,
        biarkan __data kosong (jangan error)."""
        pass

    def export_csv(self, path):
        """TODO (Rivaldi): tulis __data ke file CSV dengan modul csv.
        Kolom: nama, satwa, level, poin."""
        pass
