<div align="center">

# 📐 ZeroRev
### Portal Layanan Perapian & Tata Letak Dokumen Akademik

Sistem manajemen pemesanan berbasis web untuk layanan *formatting*, *layouting*, dan tata letak dokumen akademik (**Makalah**, **Laporan Praktikum**, **Laporan Tugas Besar**, **Logbook**, dan **PPT Presentasi**) yang dirancang dari tahap validasi prototipe hingga implementasi produksi *real-time*.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-zerorev--official.github.io-4F46E5?style=for-the-badge&logo=githubpages&logoColor=white)](https://zerorev-official.github.io/)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/docs/Web/HTML)
[![JavaScript ES6+](https://img.shields.io/badge/JavaScript-ES6%2B-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-CDN-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL%20%26%20Auth-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com/)
[![Python](https://img.shields.io/badge/Python%203-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

**[Kunjungi Website Produksi (Live Demo) →](https://zerorev-official.github.io/)**

</div>

---

## Ringkasan Proyek

**ZeroRev** dibangun untuk mendigitalisasi alur pemesanan layanan perapian dokumen akademik secara transparan, terstruktur, dan mudah diawasi. Sistem ini menggantikan proses estimasi harga manual dan pencatatan pesanan berbasis chat dengan arsitektur web terintegrasi yang mencakup kalkulasi biaya otomatis, pelacakan progres mandiri, dan panel kendali operasional terpusat.

Proyek ini dikembangkan melalui dua fase rekayasa sistem:
1. **Fase Prototipe (v1.0):** Validasi rumus tarif, logika pembagian pembayaran DP 50%, serta simulasi interaksi klien–admin menggunakan Python & Streamlit.
2. **Fase Produksi (v2.0):** Migrasi ke antarmuka web modern (HTML5, Vanilla JavaScript, Tailwind CSS) di GitHub Pages yang terhubung langsung ke basis data *cloud* Supabase secara *real-time*.

| Informasi | Detail |
| :--- | :--- |
| **Nama Sistem** | ZeroRev — Portal Layanan Perapian & Tata Letak Dokumen Akademik |
| **Live Production URL** | [https://zerorev-official.github.io/](https://zerorev-official.github.io/) |
| **Repositori** | `zerorev-official/zerorev-official.github.io` |
| **Jenis Aplikasi** | Web App Pemesanan, Estimasi Biaya Dinamis, Tracking Order & Admin Panel |
| **Status** | Aktif (Produksi v2.0 + Arsip Prototipe v1.0) |

---

## 🔄 Alur Kerja Sistem

```mermaid
flowchart TD
    subgraph F1["1️⃣ FASE 1 · Pemesanan & Estimasi (Client Portal)"]
        A["🧮 <b>Hitung Estimasi Biaya</b><br/>Paket bab/modul + add-on"]
        B["📂 <b>Lengkapi Data Pesanan</b><br/>Unggah format kampus<br/>atau link Google Drive"]
        C["🔖 <b>Generate Kode Order</b><br/>Otomatis: ZR-XXXX"]
        A --> B --> C
    end

    subgraph F2["2️⃣ FASE 2 · Transaksi & Validasi Admin"]
        D["💳 <b>Bayar DP 50%</b><br/>via QRIS dinamis"]
        E["🛡️ <b>Verifikasi Bukti Bayar</b><br/>Admin Dashboard (Supabase)"]
        F{"🔍 <b>Bukti bayar<br/>valid?</b>"}
        G["📥 <b>Masuk Antrean</b><br/>Siap dikerjakan"]
        X["❌ <b>Pesanan Dibatalkan</b><br/>Status: Dibatalkan"]
        D --> E --> F
        F -- "✅ Valid" --> G
        F -- "⛔ Tidak valid" --> X
    end

    subgraph F3["3️⃣ FASE 3 · Produksi & Serah Terima"]
        H["⚙️ <b>Proses Layouting</b><br/>Tracking progres real-time"]
        I["📄 <b>Preview PDF</b><br/>Berisi watermark"]
        J{"📝 <b>Perlu revisi<br/>minor?</b>"}
        K["✏️ <b>Revisi Minor</b><br/>Sesuai kuota revisi"]
        L["💰 <b>Pelunasan 50%</b><br/>Sisa pembayaran"]
        M["🎉 <b>Serah Terima</b><br/>File final siap diunduh"]
        H --> I --> J
        J -- "🔁 Ya" --> K
        K --> I
        J -- "👍 Tidak" --> L
        L --> M
    end

    C --> D
    G --> H

    classDef client fill:#4338ca,stroke:#a5b4fc,stroke-width:2px,color:#ffffff
    classDef admin fill:#0369a1,stroke:#7dd3fc,stroke-width:2px,color:#ffffff
    classDef produksi fill:#0f766e,stroke:#5eead4,stroke-width:2px,color:#ffffff
    classDef decision fill:#b45309,stroke:#fcd34d,stroke-width:2px,color:#ffffff
    classDef cancel fill:#be123c,stroke:#fda4af,stroke-width:2px,color:#ffffff
    classDef done fill:#15803d,stroke:#86efac,stroke-width:2px,color:#ffffff

    class A,B,C client
    class D,E,G admin
    class H,I,K,L produksi
    class F,J decision
    class X cancel
    class M done

    style F1 fill:#6366f11a,stroke:#6366f1,stroke-width:2px
    style F2 fill:#0ea5e91a,stroke:#0ea5e9,stroke-width:2px
    style F3 fill:#14b8a61a,stroke:#14b8a6,stroke-width:2px
```

## Fitur Utama Sistem

### 1. Portal Klien (`index.html`)
* **Kalkulator Estimasi Biaya Otomatis:** Menghitung tarif secara *real-time* berdasarkan volume dokumen (per bab, modul, slide, atau lembar) beserta opsi ukuran kertas dan skema tarif minimum.
* **Pemilihan Add-on Terstruktur:** Mendukung penambahan layanan teknis seperti *Page Number* (penomoran Romawi/Arab), sitasi *Mendeley*, pengolahan tabel & grafik *Excel*, pembuatan bagan/*flowchart*, penulisan *equation*/rumus, bundel logbook, dan layanan kilat *Express* (< 24 jam).
* **Unggah Panduan & Integrasi Google Drive:** Klien dapat melampirkan file format/pedoman penulisan dari kampus atau jurusan sekaligus menyertakan tautan draf Google Drive.
* **Pembayaran QRIS dengan Skema DP 50%:** Memisahkan tagihan secara otomatis menjadi **DP 50%** (awal pengerjaan) dan **Pelunasan 50%** (setelah *preview* disetujui) melalui kanal QRIS aktif.
* **Pelacakan Status Real-Time (Tracking Order):** Klien dapat memantau progres pengerjaan, riwayat log aktivitas, kuota revisi minor, dan status verifikasi pembayaran kapan saja cukup menggunakan **Kode Order**.

### 2. Admin Control Panel (`admin.html`)
* **Autentikasi Admin Terproteksi:** Akses dasbor dibatasi hanya bagi akun admin terverifikasi melalui Supabase Auth dan lapisan pengamanan tambahan di sisi antarmuka.
* **Pengaturan Tarif & QRIS Dinamis Real-Time:** Seluruh tarif dasar layanan, biaya ukuran kertas, tarif add-on, persentase *express*, batas revisi minor, potongan MDR, nomor WhatsApp konfirmasi, hingga gambar QRIS (*Supabase Storage*) dapat diperbarui langsung tanpa mengubah kode sumber.
* **Manajemen Antrean & Tahap Pengerjaan:** Pencarian pesanan, filter status, pengurutan berdasarkan tanggal masuk maupun *deadline* terdekat, pembaruan kuota revisi minor, pencatatan log progres, tombol pintas WhatsApp klien, serta fitur *backup* data dalam format JSON.
* **Verifikasi Pembayaran & Ringkasan KPI:** Verifikasi status DP 50% dan Pelunasan 50% secara terpisah, disertai metrik otomatis total pesanan, antrean verifikasi, pemasukan terverifikasi (beserta estimasi potongan MDR QRIS), dan piutang aktif.

### 3. Prototype Engine (`app_asisten_laporan.py`)
* **Validasi Rumus Kalkulasi:** Prototipe awal berbasis Python & Streamlit untuk menguji akurasi perhitungan berbasis volume, aturan tarif minimum Logbook, add-on, dan simulasi pembagian DP 50%.
* **Simulasi Alur Kerja & Data Demo:** Dilengkapi *dummy data* bawaan (`ZR-2601`, `ZR-2602`, `ZR-2603`), indikator *progress bar*, grafik ringkasan omzet dan distribusi status, serta perbandingan evolusi arsitektur dari prototipe menuju produksi.

---

## Referensi Layanan & Skema Tarif Dasar

> **Catatan:** Seluruh nominal di bawah merupakan tarif dasar bawaan dan dapat berubah secara dinamis kapan saja melalui **Admin Control Panel**.

| Layanan Utama | Satuan | Tarif Dasar | Keterangan |
| :--- | :--- | :--- | :--- |
| **Makalah & Resume** | per bab | Rp 5.000 | Struktur bab, margin, spasi, dan sitasi rapi |
| **Laporan Tugas Besar (TB)** | per bab | Rp 10.000 | Kompilasi multi-bab, daftar isi/gambar, dan lampiran |
| **Laporan Praktikum (Laprak)** | per modul | Rp 25.000 | Tata letak pedoman lab, tabel data, dan grafik |
| **Logbook & Asistensi** | per lembar | Rp 3.000 | Tarif minimum Rp 15.000 per pesanan |
| **PPT Presentasi Kelompok** | per slide | Rp 3.000 | Desain slide bersih dan hierarki visual konsisten |

**Add-on Opsional:** *Page Number* (Rp 1.000/halaman), *Mendeley* (Rp 15.000/10 referensi), *Tabel & Grafik Excel* (Rp 20.000), *Bagan / Flowchart* (Rp 12.000/item), *Equation / Rumus* (Rp 15.000), *Bundel Logbook TB* (Rp 15.000), dan *Express < 24 Jam* (+50%).

---

## Arsitektur & Teknologi (Tech Stack)

| Layer | Teknologi | Peran dalam Sistem |
| :--- | :--- | :--- |
| **Frontend (Produksi)** | HTML5, Vanilla JavaScript (ES6+), Tailwind CSS *(via CDN)* | Antarmuka responsif (*mobile-first*), dukungan mode terang/gelap (*dark mode*), kalkulator *real-time*, dan interaksi asinkron ke API |
| **Hosting & Deployment** | GitHub Pages | Distribusi aplikasi web statis cepat tanpa *cold start* melalui domain publik |
| **Backend & Database** | Supabase *(PostgreSQL, RLS, RPC Functions)* | Penyimpanan data pesanan dan konfigurasi tarif terpusat, validasi keamanan di level baris, serta fungsi database sisi server |
| **Autentikasi & Storage** | Supabase Auth & Supabase Storage | Manajemen sesi login admin serta penyimpanan aset gambar QRIS dan dokumen panduan format klien |
| **Prototyping & Validasi** | Python 3, Streamlit, Pandas | Pemodelan awal algoritma tarif, visualisasi data simulasi, dan pengujian alur bisnis sebelum migrasi ke produksi |

---

## Struktur File Repositori

```text
zerorev-official.github.io/
├── .devcontainer/             # Konfigurasi opsional lingkungan pengembangan (Codespaces)
├── .streamlit/                # Konfigurasi lokal/deployment untuk aplikasi Streamlit
├── .gitignore                 # Daftar file lokal/rahasia yang dikecualikan dari Git
├── index.html                 # Portal Klien produksi (katalog, kalkulator, order, tracking)
├── admin.html                 # Admin Control Panel produksi (terhubung ke Supabase)
├── app_asisten_laporan.py     # Prototype Engine v1.0 berbasis Python & Streamlit
├── requirements.txt           # Daftar dependensi Python untuk menjalankan prototipe
└── README.md                  # Dokumentasi repositori proyek
```

| File Utama | Fungsi Singkat |
| :--- | :--- |
| `index.html` | Halaman publik utama bagi klien untuk melihat layanan, menghitung estimasi harga, mengunggah panduan/draf, memilih pembayaran QRIS DP 50%, dan melacak Kode Order. |
| `admin.html` | Panel operasional khusus pengelola untuk autentikasi admin, mengelola status pengerjaan & verifikasi pembayaran, mengubah tarif layanan secara *real-time*, dan mengunggah QRIS. |
| `app_asisten_laporan.py` | Aplikasi *showcase* prototipe v1.0 berbasis Streamlit untuk validasi logika bisnis, simulasi pemesanan dengan data contoh, dan demo alur sistem. |
| `requirements.txt` | Berisi daftar pustaka Python yang diperlukan (seperti `streamlit` dan `pandas`) agar prototipe dapat dijalankan secara lokal maupun di Streamlit Community Cloud. |

---

## Menjalankan Prototipe Secara Lokal

Antarmuka produksi (`index.html` dan `admin.html`) dapat diakses langsung melalui GitHub Pages tanpa instalasi. Untuk menjalankan ulang **Prototype Engine (`app_asisten_laporan.py`)** di komputer lokal:

```bash
# 1. Clone repositori
git clone [https://github.com/zerorev-official/zerorev-official.github.io.git](https://github.com/zerorev-official/zerorev-official.github.io.git)
cd zerorev-official.github.io

# 2. Instal dependensi Python
pip install -r requirements.txt

# 3. Jalankan aplikasi prototipe Streamlit
streamlit run app_asisten_laporan.py
```

Setelah perintah dijalankan, prototipe akan terbuka otomatis di peramban pada alamat `http://localhost:8501`. Data transaksi pada mode prototipe bersifat simulasi lokal dan tidak memengaruhi database produksi.

---

## Catatan Keamanan & Kredensial

Untuk menjaga kerahasiaan data pelanggan dan integritas operasional sistem, repositori publik ini menerapkan pendekatan keamanan sebagai berikut:

* **Row Level Security (RLS) & RPC di Supabase:** Akses baca, tulis, pembaruan, dan penghapusan pada tabel database maupun *storage bucket* diatur secara ketat melalui kebijakan RLS di sisi server serta fungsi RPC terukur, bukan sekadar bergantung pada validasi antarmuka.
* **Autentikasi & Perlindungan Berlapis pada Panel Admin:** Akses ke `admin.html` dilindungi oleh **Supabase Auth**, validasi ketat identitas admin pasca-autentikasi, pembatasan akses halaman berbasis kunci tersembunyi (*gatekeeping*), penguncian sementara saat terjadi percobaan login gagal berulang (*anti brute-force lockout*), serta pengakhiran sesi otomatis saat tidak aktif (*idle auto-logout*).
* **Pemisahan Kredensial Rahasia:** Repositori dan dokumentasi ini **tidak mencantumkan** alamat akses rahasia admin, email/kata sandi admin, *service role key*, maupun kredensial sensitif lainnya. Kunci privat (*secrets*) hanya dikelola secara tertutup pada environment/dashboard server terkait.
* **Pencegahan Kebocoran Data:** *Anon/publishable key* pada aplikasi *client-side* dirancang untuk bekerja berdampingan dengan kebijakan RLS yang ketat; pastikan `service_role` key dan file `.env` / `secrets.toml` tidak pernah diunggah ke repositori publik.

---

<div align="center">

Dikembangkan sebagai bagian dari portofolio pengembangan sistem informasi dan operasional layanan **ZeroRev**.

**[Buka Website ZeroRev](https://zerorev-official.github.io/)** · **[Lihat Repositori](https://github.com/zerorev-official/zerorev-official.github.io)**

</div>
