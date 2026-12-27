# ZeroRev — Studio Penyusunan Dokumen & Laporan

Aplikasi web berbasis **Streamlit** untuk membantu menyusun draf laporan praktikum, laporan akhir, risalah, makalah ilmiah, serta analisis statistik sederhana dari data Excel/CSV, lengkap dengan ekspor langsung ke **Word (.docx)** sesuai margin pilihan (default **3-4-3-3 cm**).

## Fitur Utama
- **Multi-Provider AI:** Pilih langsung antara **Google Gemini**, **Anthropic Claude AI**, atau **OpenAI ChatGPT** dari sidebar kiri (termasuk opsi **Model Kustom** jika nama model berubah).
- **Akses Umum (Semua Kampus & Pelajar/Umum):** Login cukup menggunakan email aktif dan kata sandi/kode akses minimal 4 karakter.
- **5 Template Dokumen:** Laporan Praktikum Reguler, Laporan Akhir Praktikum, Risalah Akhir, Makalah Ilmiah, dan Laporan Analisis Excel.
- **Lampiran Pedoman Format:** Mendukung unggahan contoh format `.docx`, `.pdf`, atau gambar (`.png`, `.jpg`, `.jpeg`).
- **Olah Data Excel / CSV:** Menghitung ringkasan statistik deskriptif otomatis dan mengekspor hasil ke `.xlsx`.
- **Ekspor Word Bersih:** Nama file unduhan tetap netral (`Draf_<Jenis_Dokumen>.docx`) dengan margin yang bisa disesuaikan (`3-4-3-3 cm`, `3-3-3-3 cm`, atau `2,54 cm`).

## Struktur Folder
```text
zerorev/
├── app_asisten_laporan.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── config.toml
```

## Menjalankan di Laptop (Lokal)
1. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi:
   ```bash
   streamlit run app_asisten_laporan.py
   ```
3. Buka browser sesuai alamat yang muncul di terminal, pilih provider AI di sidebar kiri (**Google Gemini**, **Anthropic Claude AI**, atau **OpenAI ChatGPT**), lalu masukkan API Key yang sesuai.

## Konfigurasi API Key di Streamlit Community Cloud
Secara bawaan, pengguna memasukkan API Key sendiri lewat sidebar kiri agar kuota pemilik aplikasi tetap aman. Jika ingin menyediakan API Key bawaan di server, buka **Settings** → **Secrets** di Streamlit Community Cloud lalu tambahkan satu, dua, atau ketiga baris berikut:

```toml
GEMINI_API_KEY = "AIza_API_KEY_GEMINI_KAMU"
ANTHROPIC_API_KEY = "sk-ant-API_KEY_CLAUDE_KAMU"
OPENAI_API_KEY = "sk-API_KEY_OPENAI_KAMU"
```

> **Catatan Keamanan:** Jangan pernah menulis atau mengunggah API Key langsung ke file `.py` atau repositori GitHub publik.
