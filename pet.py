"""
pet.py - Kelas hewan untuk aplikasi PetCare.
PEMILIK: Khayla

Konsep OOP di file ini:
- Encapsulation : atribut private (__lapar, __energi, __mood, __poin, __level)
                  diakses lewat getter dan setter (property).
- Inheritance   : Komodo, Orangutan, JalakBali mewarisi kelas Pet.
- Polymorphism  : suara() dan bermain() di-override di tiap satwa (overriding),
                  makan(porsi=20) meniru overloading lewat parameter default.
"""


class Pet:
    """Kelas induk semua satwa."""

    STATUS_MIN = 0
    STATUS_MAX = 100
    LEVEL_EVOLUSI = {1: "Telur", 3: "Anak", 5: "Dewasa"}  # level -> tahap

    def __init__(self, nama, jenis):
        self.nama = nama          # public    : bebas diakses dari luar
        self._jenis = jenis       # protected : dipakai kelas turunan
        # private: hanya boleh diubah lewat setter / method di bawah
        self.__lapar = 50         # 0 = kenyang, 100 = sangat lapar
        self.__energi = 100
        self.__mood = 100
        self.__poin = 0
        self.__level = 1

    # ------------------------------------------------------------------
    # Encapsulation: getter dan setter (nilai selalu dijaga 0 - 100)
    # ------------------------------------------------------------------
    @staticmethod
    def _batasi(nilai):
        """Jaga nilai status tetap di antara STATUS_MIN dan STATUS_MAX."""
        return max(Pet.STATUS_MIN, min(Pet.STATUS_MAX, nilai))

    @property
    def lapar(self):
        return self.__lapar

    @lapar.setter
    def lapar(self, nilai):
        self.__lapar = self._batasi(nilai)

    @property
    def energi(self):
        return self.__energi

    @energi.setter
    def energi(self, nilai):
        self.__energi = self._batasi(nilai)

    @property
    def mood(self):
        return self.__mood

    @mood.setter
    def mood(self, nilai):
        self.__mood = self._batasi(nilai)

    @property
    def poin(self):
        return self.__poin          # hanya getter: poin diubah lewat tambah_poin()

    @property
    def level(self):
        return self.__level         # hanya getter: level naik lewat naik_level()

    @property
    def jenis(self):
        return self._jenis

    # ------------------------------------------------------------------
    # Aksi perawatan
    # ------------------------------------------------------------------
    def makan(self, porsi=20):
        """Beri makan. Parameter default `porsi` meniru method overloading:
        makan() -> porsi 20, makan(40) -> porsi 40."""
        self.lapar -= porsi
        self.mood += 5

    def tidur(self):
        """Memulihkan energi dan membuat hewan sedikit lapar."""
        self.energi = 100
        self.lapar += 10

    def bermain(self):
        """Hewan bermain untuk meningkatkan mood."""
        self.mood += 20
        self.energi -= 15
        self.lapar += 10

    def suara(self):
        """Suara hewan. Di-override oleh kelas turunan (polymorphism)."""
        return "..."

    # ------------------------------------------------------------------
    # Poin, level, evolusi
    # ------------------------------------------------------------------
    
    def tambah_poin(self, jumlah):
        """Menambahkan poin dan memeriksa kenaikan level."""
        if jumlah <= 0:
            return

        self.__poin += jumlah

        # Poin kumulatif untuk mencapai level berikutnya
        while self.__level < 5 and self.__poin >= self.__level * 20:
            self.naik_level()

    def naik_level(self):
        """Menaikkan level maksimal sampai level 5."""
        if self.__level < 5:
            self.__level += 1

    def tahap_evolusi(self):
        """Mengembalikan tahap evolusi berdasarkan level."""
        if self.__level >= 5:
            return "Dewasa"
        elif self.__level >= 3:
            return "Anak"
        else:
            return "Telur"


    # ------------------------------------------------------------------
    # Waktu berjalan
    # ------------------------------------------------------------------
    def kurangi_status(self):
        """Mengurangi status hewan seiring berjalannya waktu."""
        self.lapar += 5
        self.energi -= 5

        if self.lapar > 80:
            self.mood -= 5

    def ke_dict(self):
        """Data hewan dalam bentuk dictionary (untuk leaderboard / CSV)."""
        return {
            "nama": self.nama,
            "satwa": self._jenis,
            "level": self.__level,
            "poin": self.__poin,
        }


class Komodo(Pet):
    """Komodo: berjemur untuk menambah energi."""

    def __init__(self, nama="Komodo"):
        super().__init__(nama, "Komodo")

    def suara(self):                       # overriding
        return "Sssshhh..."

    def bermain(self):
        super().bermain()
        return "Komodo sedang berburu mangsa!"


class Orangutan(Pet):
    """Orangutan: suka buah dan memanjat."""

    def __init__(self, nama="Orangutan"):
        super().__init__(nama, "Orangutan")

    def suara(self):                       # overriding
        return "Long call!"

    def bermain(self):
        super().bermain()
        return "Orangutan sedang berayun di pohon!"


class JalakBali(Pet):
    """Jalak Bali: burung endemik Pulau Bali."""

    def __init__(self, nama="Jalak Bali"):
        super().__init__(nama, "Jalak Bali")

    def suara(self):                       # overriding
        return "Cuit cuit~"

    def bermain(self):
        super().bermain()
        return "Jalak Bali sedang terbang berkeliling!"
