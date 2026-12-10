"""
pet.py - Kelas hewan untuk aplikasi PetCare.

Konsep OOP di file ini:
- Encapsulation : atribut private (__lapar, __energi, __mood, __poin, __level)
                  diakses lewat getter dan setter (property) yang menjaga nilai 0-100.
- Inheritance   : Komodo, Orangutan, JalakBali mewarisi kelas Pet.
- Polymorphism  : bermain() di-override di tiap satwa (overriding) sehingga efek
                  dan pesannya berbeda. makan(porsi=20) meniru overloading lewat
                  parameter default.
"""


class Pet:
    """Kelas induk semua satwa."""

    STATUS_MIN = 0
    STATUS_MAX = 100
    MAX_LEVEL = 5
    POIN_PER_LEVEL = 15                                  # tiap 15 poin naik 1 level
    LEVEL_EVOLUSI = {1: "Telur", 3: "Anak", 5: "Dewasa"}  # level minimal -> tahap

    def __init__(self, nama, jenis):
        self.nama = nama          # public    : bebas diakses dari luar
        self._jenis = jenis       # protected : dipakai kelas turunan
        # private: hanya boleh diubah lewat setter / method di bawah
        self.__lapar = 30         # 0 = kenyang, 100 = sangat lapar
        self.__energi = 100
        self.__mood = 80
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
    # Poin, level, evolusi
    # ------------------------------------------------------------------
    def tambah_poin(self, jumlah):
        """Tambah poin, lalu naikkan level jika poinnya sudah cukup.
        Return True jika level naik."""
        self.__poin += jumlah
        level_baru = min(self.MAX_LEVEL, 1 + self.__poin // self.POIN_PER_LEVEL)
        naik = False
        while self.__level < level_baru:
            self.naik_level()
            naik = True
        return naik

    def naik_level(self):
        """Level + 1 (maksimal MAX_LEVEL) dan mood kembali penuh."""
        if self.__level < self.MAX_LEVEL:
            self.__level += 1
            self.mood = 100

    def tahap_evolusi(self):
        """Kembalikan 'Telur' / 'Anak' / 'Dewasa' sesuai level."""
        for level_min in sorted(self.LEVEL_EVOLUSI, reverse=True):
            if self.__level >= level_min:
                return self.LEVEL_EVOLUSI[level_min]
        return "Telur"

    def _masih_telur(self):
        return self.tahap_evolusi() == "Telur"

    # ------------------------------------------------------------------
    # Aksi perawatan (semua mengembalikan pesan untuk ditampilkan di layar)
    # ------------------------------------------------------------------
    def makan(self, porsi=20):
        """Beri makan. Parameter default `porsi` meniru method overloading:
        makan() -> porsi 20, makan(40) -> porsi 40."""
        if self._masih_telur():
            return "Masih berupa telur, belum bisa makan."
        if self.lapar <= 5:
            return "%s masih kenyang." % self.nama
        self.lapar -= porsi
        self.mood += 5
        return "Nyam nyam! %s makan dengan lahap." % self.nama

    def tidur(self):
        """Energi pulih penuh, tetapi lapar naik pelan."""
        if self._masih_telur():
            return "Masih berupa telur."
        self.energi = self.STATUS_MAX
        self.lapar += 10
        return "Zzz... energi %s pulih penuh." % self.nama

    def _cek_bermain(self, energi_min=10):
        """Dipakai bermain() di kelas turunan. Return pesan gagal, atau None
        jika hewan boleh bermain."""
        if self._masih_telur():
            return "Masih berupa telur, belum bisa diajak main."
        if self.energi < energi_min:
            return "%s terlalu lelah. Tidurkan dulu ya." % self.nama
        return None

    def bermain(self):
        """Perilaku dasar bermain. Di-override oleh tiap satwa (polymorphism)."""
        gagal = self._cek_bermain()
        if gagal:
            return gagal
        self.mood += 15
        self.energi -= 10
        self.lapar += 10
        return "%s bermain dengan riang." % self.nama

    def suara(self):
        """Suara hewan. Di-override oleh kelas turunan (polymorphism)."""
        return "..."

    # ------------------------------------------------------------------
    # Waktu berjalan
    # ------------------------------------------------------------------
    def kurangi_status(self):
        """Dipanggil timer tiap beberapa detik: lapar naik, energi turun.
        Jika sangat lapar, mood turun lebih cepat. Telur tidak terpengaruh."""
        if self._masih_telur():
            return
        self.lapar += 3
        self.energi -= 2
        self.mood -= 3 if self.lapar > 80 else 1

    def kondisi(self):
        """Pesan jika hewan butuh perhatian, atau None jika kondisinya baik."""
        if self._masih_telur():
            return "Telurnya terasa hangat dan bergoyang pelan."
        if self.lapar >= 80:
            return "Aku lapar..."
        if self.energi <= 20:
            return "Aku ngantuk..."
        if self.mood <= 30:
            return "Aku bosan, ayo main!"
        return None

    def ke_dict(self):
        """Data hewan dalam bentuk dictionary (untuk leaderboard / CSV)."""
        return {"nama": self.nama, "satwa": self._jenis,
                "level": self.__level, "poin": self.__poin}


class Komodo(Pet):
    """Komodo: berjemur untuk menambah energi, bermain dengan berburu."""

    def __init__(self, nama="Komodo"):
        super().__init__(nama, "Komodo")

    def suara(self):                       # overriding
        return "Sssshhh..."

    def bermain(self):                     # overriding
        gagal = self._cek_bermain()
        if gagal:
            return gagal
        self.mood += 10
        self.energi -= 15
        self.lapar += 15
        return "%s berburu mangsa!" % self.nama


class Orangutan(Pet):
    """Orangutan: suka buah dan memanjat."""

    def __init__(self, nama="Orangutan"):
        super().__init__(nama, "Orangutan")

    def suara(self):                       # overriding
        return "Uuuooo! (long call)"

    def bermain(self):                     # overriding
        gagal = self._cek_bermain()
        if gagal:
            return gagal
        self.mood += 20
        self.energi -= 15
        self.lapar += 10
        return "%s berayun di pohon!" % self.nama


class JalakBali(Pet):
    """Jalak Bali: burung endemik Pulau Bali."""

    def __init__(self, nama="Jalak Bali"):
        super().__init__(nama, "Jalak Bali")

    def suara(self):                       # overriding
        return "Cuit cuit~"

    def bermain(self):                     # overriding
        gagal = self._cek_bermain()
        if gagal:
            return gagal
        self.mood += 15
        self.energi -= 10
        self.lapar += 8
        return "%s terbang berkeliling!" % self.nama
