# PetCare: Rawat Satwa Langka Sambil Belajar

Proyek UAS Pemrograman Berorientasi Objek, Kelompok 6 2025B.
Aplikasi simulasi desktop (Python + Tkinter) untuk merawat satwa langka Indonesia
(Komodo, Orangutan, Jalak Bali) sambil menjawab kuis edukasi.

## Pembaruan PetCare 2.1 — Full HD Sanctuary
- Target jendela Full HD 1920 × 1080 dengan mode maximize dan ukuran minimum agar kontrol tetap terbaca.
- Kartu satwa diperbesar, panel misi ditambahkan, dan area perawatan diperluas.
- Adegan habitat mengikuti perubahan ukuran area tampilan.
- Navigasi dan sistem permainan lama tetap menggunakan kelas serta pengelola data yang sama.
- Animasi ekspresi singkat untuk makan, bermain, dan tidur.
- Bank soal berisi 31 pertanyaan; 10 soal acak ditampilkan setiap sesi.
- Progres hewan tetap tersimpan saat berpindah ke leaderboard atau menu.
- Tersedia tombol "Lanjut Rawat Hewan" dari leaderboard dan menu utama.

## Cara menjalankan
```
python main.py
```

## Struktur dan pemilik file
| File | Isi | Pemilik |
|---|---|---|
| `pet.py` | Pet, Komodo, Orangutan, JalakBali | Khayla |
| `gui_care.py` | Layar perawatan hewan | Khayla |
| `gambar_satwa.py` | Gambar hewan, telur, latar (kelas abstrak + turunan) | Khayla |
| `quiz.py` | Question, MultipleChoice, TrueFalse, FillBlank, QuizManager | Rivaldi |
| `storage.py` | Leaderboard (JSON), export CSV | Rivaldi |
| `gui_quiz.py`, `gui_leaderboard.py` | Layar kuis dan leaderboard | Rivaldi |
| `main.py`, `gui_menu.py` | Aplikasi utama, menu, pilih satwa | Abby |
| `assets/` | PNG hewan (opsional, gambar default dibuat lewat kode) | Abby |
| `docs/` | Laporan PDF, class diagram, screenshot | Abby (gabung), semua anggota |

## Aturan Git
- Satu orang satu branch (`khayla`, `rival`, `abby`), jangan push langsung ke `main`.
- Gabung ke `main` lewat Pull Request.
- Pesan commit jelas, contoh: `Tambah kelas Komodo dengan override suara()`.
- Setiap kelas dan method wajib punya komentar penjelasan.

## Pembaruan tampilan kuis Full HD
- Progress 10 soal kini membentang mengikuti lebar jendela.
- Area pertanyaan dan pilihan jawaban memakai kolom fleksibel agar tidak terpotong.
- Panel kanan menampilkan ilustrasi satwa dari penggambar internal dan fakta konservasi terkait.
- Ilustrasi memakai skala proporsional, bukan ditarik untuk memenuhi area.
