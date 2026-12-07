"""
quiz.py - Kuis edukasi tentang satwa langka Indonesia.
PEMILIK: Rivaldi

Konsep OOP di file ini:
- Inheritance   : MultipleChoice, TrueFalse, FillBlank mewarisi Question.
- Polymorphism  : check_answer() di-override di tiap tipe soal (overriding),
                  hitung_skor(benar, bonus=0) meniru overloading.
- Encapsulation : jawaban benar disimpan private (__jawaban).
- Struktur data : list untuk bank soal.
"""
import random


class Question:
    """Kelas induk semua tipe soal."""

    def __init__(self, teks, jawaban, poin=10):
        self.teks = teks            # public
        self.__jawaban = jawaban    # private: tidak boleh dibaca langsung dari luar
        self._poin = poin           # protected

    def get_jawaban(self):
        """Getter jawaban benar (dipakai untuk menampilkan penjelasan)."""
        return self.__jawaban

    @property
    def poin(self):
        return self._poin

    def check_answer(self, jawaban_user):
        """Periksa jawaban pengguna. WAJIB di-override oleh kelas turunan.
        Return True jika benar, False jika salah."""
        raise NotImplementedError("TODO (Rivaldi): override di kelas turunan")


class MultipleChoice(Question):
    """Soal pilihan ganda. `jawaban` = indeks opsi yang benar (0, 1, 2, ...)."""

    def __init__(self, teks, opsi, jawaban, poin=10):
        super().__init__(teks, jawaban, poin)
        self.opsi = opsi            # list pilihan jawaban

    def check_answer(self, jawaban_user):   # overriding
        """TODO (Rivaldi): bandingkan indeks pilihan pengguna dengan jawaban."""
        raise NotImplementedError("TODO (Rivaldi)")


class TrueFalse(Question):
    """Soal benar/salah. `jawaban` = True atau False."""

    def check_answer(self, jawaban_user):   # overriding
        """TODO (Rivaldi): bandingkan True/False pengguna dengan jawaban."""
        raise NotImplementedError("TODO (Rivaldi)")


class FillBlank(Question):
    """Soal isian singkat. `jawaban` = teks jawaban benar."""

    def check_answer(self, jawaban_user):   # overriding
        """TODO (Rivaldi): bandingkan teks (abaikan huruf besar/kecil dan spasi
        di awal/akhir)."""
        raise NotImplementedError("TODO (Rivaldi)")


class QuizManager:
    """Mengelola bank soal dan perhitungan skor."""

    def __init__(self):
        self.__bank = []            # list of Question
        self.muat_soal_default()

    def tambah_soal(self, soal):
        self.__bank.append(soal)

    def jumlah_soal(self):
        return len(self.__bank)

    def soal_acak(self):
        """Ambil satu soal secara acak dari bank soal."""
        return random.choice(self.__bank)

    def hitung_skor(self, benar, bonus=0):
        """Hitung skor. Parameter default `bonus` meniru method overloading:
        hitung_skor(3) dan hitung_skor(3, bonus=5)."""
        return benar * 10 + bonus

    def muat_soal_default(self):
        """Contoh soal awal. TODO (Rivaldi): tambah sampai 10-15 soal tentang
        Komodo, Orangutan, Jalak Bali, dan konservasi satwa."""
        self.tambah_soal(MultipleChoice(
            "Di mana komodo hidup di alam liar?",
            ["Pulau Komodo, Nusa Tenggara Timur", "Pulau Jawa bagian barat", "Pulau Bali"],
            0))
        self.tambah_soal(TrueFalse(
            "Orangutan hanya hidup di Pulau Kalimantan dan Sumatra.", True))
        self.tambah_soal(FillBlank(
            "Jalak Bali adalah burung endemik pulau ...", "Bali"))
