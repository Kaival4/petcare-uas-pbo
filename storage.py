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
    """Menyimpan, mengurutkan, dan mengekspor skor pemain."""

    # Lokasi file dihitung dari lokasi storage.py, jadi aman dijalankan dari mana saja
    FILE_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "data", "leaderboard.json")
    KOLOM = ["nama", "satwa", "level", "poin"]

    def __init__(self):
        self.__data = []            # private: list of dict
        self.muat()

    def tambah(self, entri):
        """Tambah satu entri (dictionary) lalu langsung simpan ke file."""
        self.__data.append({k: entri.get(k, "") for k in self.KOLOM})
        self.simpan()

    def top(self, n=10):
        """Kembalikan n entri teratas, urut dari poin tertinggi."""
        urut = sorted(self.__data, key=lambda e: e["poin"], reverse=True)
        return urut[:n]

    def jumlah(self):
        return len(self.__data)

    def simpan(self):
        """Tulis semua data ke file JSON."""
        os.makedirs(os.path.dirname(self.FILE_JSON), exist_ok=True)
        with open(self.FILE_JSON, "w", encoding="utf-8") as f:
            json.dump(self.__data, f, indent=2, ensure_ascii=False)

    def muat(self):
        """Baca data dari file JSON. Jika file belum ada atau rusak, mulai kosong."""
        try:
            with open(self.FILE_JSON, "r", encoding="utf-8") as f:
                self.__data = json.load(f)
        except (OSError, json.JSONDecodeError):
            self.__data = []

    def export_csv(self, path):
        """Tulis data (urut poin tertinggi) ke file CSV yang bisa dibuka di Excel."""
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            penulis = csv.DictWriter(f, fieldnames=self.KOLOM)
            penulis.writeheader()
            penulis.writerows(self.top(len(self.__data)))
