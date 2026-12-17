"""
quiz.py - Kuis edukasi tentang satwa langka Indonesia.
PEMILIK: Rivaldi

Konsep OOP di file ini:
- Inheritance   : MultipleChoice, TrueFalse, FillBlank mewarisi Question.
- Polymorphism  : check_answer() dan jawaban_teks() di-override di tiap tipe soal
                  (overriding). hitung_skor(benar, bonus=0) meniru overloading
                  lewat parameter default.
- Encapsulation : jawaban benar disimpan private (__jawaban) dan hanya bisa
                  dibaca lewat get_jawaban().
- Struktur data : list untuk bank soal.
"""
import random


class Question:
    """Kelas induk semua tipe soal."""

    def __init__(self, teks, jawaban, poin=10):
        self.teks = teks            # public: teks pertanyaan
        self.__jawaban = jawaban    # private: tidak boleh diubah dari luar
        self._poin = poin           # protected: nilai soal

    def get_jawaban(self):
        """Getter jawaban benar."""
        return self.__jawaban

    @property
    def poin(self):
        return self._poin

    def check_answer(self, jawaban_user):
        """Periksa jawaban pengguna. WAJIB di-override oleh kelas turunan.
        Return True jika benar, False jika salah."""
        raise NotImplementedError("check_answer harus di-override")

    def jawaban_teks(self):
        """Jawaban benar dalam bentuk teks (untuk ditampilkan saat salah).
        Di-override oleh kelas turunan jika bentuk jawabannya bukan teks."""
        return str(self.__jawaban)


class MultipleChoice(Question):
    """Soal pilihan ganda. Urutan opsi diacak setiap soal dibuat."""

    def __init__(self, teks, opsi, indeks_benar, poin=10):
        teks_benar = opsi[indeks_benar]
        opsi_acak = list(opsi)
        random.shuffle(opsi_acak)                       # acak urutan opsi
        super().__init__(teks, opsi_acak.index(teks_benar), poin)
        self.opsi = opsi_acak       # list pilihan jawaban

    def check_answer(self, jawaban_user):               # overriding
        """jawaban_user = indeks opsi yang dipilih pengguna (0, 1, 2, ...)."""
        return jawaban_user == self.get_jawaban()

    def jawaban_teks(self):                             # overriding
        return self.opsi[self.get_jawaban()]


class TrueFalse(Question):
    """Soal benar/salah. Jawaban berupa True atau False."""

    def check_answer(self, jawaban_user):               # overriding
        """jawaban_user = True (Benar) atau False (Salah)."""
        return bool(jawaban_user) == self.get_jawaban()

    def jawaban_teks(self):                             # overriding
        return "Benar" if self.get_jawaban() else "Salah"


class FillBlank(Question):
    """Soal isian singkat. Jawaban berupa teks."""

    def check_answer(self, jawaban_user):               # overriding
        """Abaikan huruf besar/kecil dan spasi di awal/akhir."""
        bersih = str(jawaban_user).strip().lower()
        return bersih == str(self.get_jawaban()).strip().lower()


class QuizManager:
    """Mengelola bank soal dan perhitungan skor."""

    def __init__(self):
        self.__bank = []            # list of Question
        self.muat_soal_default()

    def tambah_soal(self, soal):
        self.__bank.append(soal)

    def jumlah_soal(self):
        return len(self.__bank)

    def ambil_soal(self, jumlah=5):
        """Ambil `jumlah` soal acak tanpa pengulangan."""
        return random.sample(self.__bank, min(jumlah, len(self.__bank)))

    def hitung_skor(self, benar, bonus=0):
        """Hitung skor. Parameter default `bonus` meniru method overloading:
        hitung_skor(3) dan hitung_skor(3, bonus=10) sama-sama valid."""
        return benar * 10 + bonus

    def muat_soal_default(self):
        """Bank soal awal: Komodo, Orangutan, Jalak Bali, dan konservasi."""
        t = self.tambah_soal
        # --- Komodo ---
        t(MultipleChoice("Di mana komodo hidup di alam liar?",
                         ["Pulau Komodo dan sekitarnya (NTT)",
                          "Pulau Jawa bagian barat", "Pulau Bali"], 0))
        t(TrueFalse("Komodo adalah kadal terbesar di dunia.", True))
        t(MultipleChoice("Komodo termasuk golongan hewan apa?",
                         ["Reptil", "Mamalia", "Amfibi"], 0))
        # --- Orangutan ---
        t(TrueFalse("Orangutan liar hanya ditemukan di Kalimantan dan Sumatra.", True))
        t(MultipleChoice("Makanan utama orangutan adalah...",
                         ["Buah-buahan", "Daging", "Ikan"], 0))
        t(FillBlank("Kata 'orangutan' dalam bahasa Melayu berarti 'orang ...'", "hutan"))
        # --- Jalak Bali ---
        t(FillBlank("Jalak Bali adalah burung endemik pulau ...", "Bali"))
        t(MultipleChoice("Warna bulu utama Jalak Bali adalah...",
                         ["Putih", "Hitam", "Merah"], 0))
        t(TrueFalse("Jalak Bali termasuk satwa yang terancam punah.", True))
        # --- Konservasi ---
        t(MultipleChoice("Apa arti satwa endemik?",
                         ["Hanya ditemukan di satu wilayah tertentu",
                          "Ada di seluruh dunia", "Hanya hidup di laut"], 0))
        t(TrueFalse("Merusak hutan dapat membuat populasi satwa langka menurun.", True))
        t(MultipleChoice("Apa nama ilmiah komodo?", ["Varanus komodoensis", "Python reticulatus", "Crocodylus porosus"], 0))
        t(TrueFalse("Komodo memiliki indra penciuman yang tajam melalui lidahnya.", True))
        t(MultipleChoice("Orangutan menggunakan bagian tubuh apa untuk berpindah antarpohon?", ["Lengan panjang", "Sirip", "Sayap"], 0))
        t(TrueFalse("Orangutan termasuk kelompok primata.", True))
        t(MultipleChoice("Apa ancaman besar bagi habitat orangutan?", ["Deforestasi", "Salju tebal", "Letusan gunung di kutub"], 0))
        t(MultipleChoice("Jalak Bali memiliki ciri khas berupa kulit biru di sekitar...", ["Mata", "Kaki", "Paruh"], 0))
        t(TrueFalse("Jalak Bali merupakan satwa endemik Indonesia.", True))
        t(MultipleChoice("Apa tujuan utama konservasi satwa?", ["Melindungi kelestarian satwa", "Memelihara untuk diperjualbelikan", "Mengubah habitat alaminya"], 0))
        t(MultipleChoice("Apa yang sebaiknya dilakukan saat menemukan satwa liar?", ["Menjaga jarak dan melapor petugas", "Membawanya pulang", "Memberinya makanan sembarangan"], 0))
        t(TrueFalse("Menjaga hutan membantu melindungi satwa yang hidup di dalamnya.", True))
        t(MultipleChoice("Komodo secara alami berasal dari wilayah...", ["Nusa Tenggara Timur", "Jawa Barat", "Sumatra Utara"], 0))
        t(MultipleChoice("Orangutan dikenal sebagai satwa yang...", ["Cerdas dan hidup di pepohonan", "Hidup seluruhnya di laut", "Tidak memiliki rambut"], 0))
        t(TrueFalse("Memberi makan satwa liar dengan makanan manusia selalu aman.", False))
        t(MultipleChoice("Apa yang dimaksud habitat?", ["Tempat hidup alami suatu makhluk", "Jenis makanan hewan", "Nama kelompok hewan"], 0))
        t(MultipleChoice("Salah satu cara membantu konservasi adalah...", ["Tidak membeli produk satwa ilegal", "Merusak sarang", "Membuang sampah ke hutan"], 0))
        t(TrueFalse("Satwa langka perlu dilindungi agar tidak mengalami kepunahan.", True))
        t(MultipleChoice("Jalak Bali termasuk jenis...", ["Burung", "Reptil", "Mamalia"], 0))
        t(MultipleChoice("Mengapa satwa membutuhkan habitat yang sehat?", ["Untuk makan, berlindung, dan berkembang biak", "Agar bisa hidup tanpa air", "Supaya tidak perlu bergerak"], 0))
        t(TrueFalse("Kegiatan konservasi hanya bisa dilakukan oleh petugas kebun binatang.", False))
        t(MultipleChoice("Apa tindakan yang tepat untuk menjaga lingkungan?", ["Menanam pohon dan mengurangi sampah", "Membakar hutan", "Mengambil telur satwa liar"], 0))

