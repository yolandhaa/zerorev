import copy
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Tuple

import pandas as pd
import streamlit as st

# ==========================================================
# KONFIGURASI HALAMAN
# ==========================================================
st.set_page_config(
    page_title="ZeroRev v1.0 — Prototype Showcase",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

LIVE_URL = "https://zerorev-official.github.io/"
DATA_FILE = "zerorev_prototype_orders.json"
MDR_PERCENT = 0.7

# ==========================================================
# SKEMA TARIF TERBARU ZEROREV
# ==========================================================
SERVICES: Dict[str, Dict[str, Any]] = {
    "makalah": {
        "id": "PKG-1",
        "nama": "Makalah & Resume",
        "harga": 5000,
        "min_total": 0,
        "satuan": "bab",
        "default_qty": 4,
        "sla": "1–2 Hari",
        "badge": "Hemat Mahasiswa",
        "desc": "Perapian struktur bab, margin, spasi, sitasi konsisten, dan daftar isi otomatis.",
    },
    "tb": {
        "id": "PKG-2",
        "nama": "Laporan Tugas Besar (TB)",
        "harga": 10000,
        "min_total": 0,
        "satuan": "bab",
        "default_qty": 5,
        "sla": "2–4 Hari",
        "badge": "Paling Populer",
        "desc": "Kompilasi multi-bab, penomoran gambar/tabel otomatis, dan lampiran standar kampus.",
    },
    "laprak": {
        "id": "PKG-3",
        "nama": "Laporan Praktikum (Laprak)",
        "harga": 25000,
        "min_total": 0,
        "satuan": "modul",
        "default_qty": 2,
        "sla": "1–2 Hari",
        "badge": "Favorit Sem 1–4",
        "desc": "Layout sesuai pedoman lab, perapian tabel data pengamatan, grafik, dan analisis.",
    },
    "logbook": {
        "id": "PKG-4",
        "nama": "Logbook & Asistensi",
        "harga": 3000,
        "min_total": 15000,
        "satuan": "lembar",
        "default_qty": 6,
        "sla": "1–2 Hari",
        "badge": "Min. Rp 15.000",
        "desc": "Rekap catatan progres harian & lembar asistensi rapi (tarif minimum Rp 15.000).",
    },
    "ppt": {
        "id": "PKG-5",
        "nama": "PPT Presentasi Kelompok",
        "harga": 3000,
        "min_total": 0,
        "satuan": "slide",
        "default_qty": 12,
        "sla": "1–2 Hari",
        "badge": "Siap Tampil Kelas",
        "desc": "Desain slide bersih, hierarki teks jelas, dan tata letak konsisten untuk presentasi.",
    },
}

ADDON_RATES = {
    "page_number_per_page": 1000,
    "excel_flat": 20000,
    "mendeley_per_10": 15000,
    "equation_flat": 15000,
    "express_percent": 50,
}

STAGES: List[Dict[str, Any]] = [
    {"key": "Antre / Menunggu DP", "progress": 15, "short": "Antre / DP"},
    {"key": "Dikerjakan", "progress": 45, "short": "Dikerjakan"},
    {"key": "Preview PDF (Watermark)", "progress": 75, "short": "Preview PDF"},
    {"key": "Revisi Minor / Menunggu Pelunasan", "progress": 90, "short": "Revisi / Sisa"},
    {"key": "Selesai & File Terkirim", "progress": 100, "short": "Selesai"},
    {"key": "Dibatalkan", "progress": 0, "short": "Dibatalkan"},
]

STAGE_KEYS = [s["key"] for s in STAGES]
STAGE_PROGRESS = {s["key"]: s["progress"] for s in STAGES}
PAYMENT_STATUSES = ["Belum Bayar", "Menunggu Verifikasi", "Lunas (Verified)"]

# ==========================================================
# DATA SIMULASI BAWAAN (DUMMY DATA DEMO)
# ==========================================================
DEFAULT_ORDERS: List[Dict[str, Any]] = [
    {
        "order_id": "ZR-2601",
        "klien": "Kelompok 3 — Teknik Industri",
        "judul": "Perancangan Tata Letak Fasilitas Pabrik",
        "service_key": "tb",
        "paket": "Laporan Tugas Besar (TB)",
        "jumlah": 5,
        "satuan": "bab",
        "page_number_qty": 25,
        "addons": "Page Number (25 hal), Tabel & Grafik Excel",
        "express": False,
        "subtotal": 95000,
        "express_fee": 0,
        "total": 95000,
        "dp_amount": 47500,
        "final_amount": 47500,
        "stage": "Preview PDF (Watermark)",
        "dp_status": "Lunas (Verified)",
        "final_status": "Belum Bayar",
        "created_at": "2026-12-26 14:20",
        "catatan": "Margin 4-4-3-3, daftar isi & daftar gambar otomatis.",
        "logs": [
            {"time": "26 Des, 14:20", "text": "Pesanan simulasi dibuat oleh klien."},
            {"time": "26 Des, 15:05", "text": "DP 50% (Rp 47.500) diverifikasi admin."},
            {"time": "28 Des, 11:30", "text": "Preview PDF ber-watermark dikirim ke klien untuk pengecekan."},
        ],
    },
    {
        "order_id": "ZR-2602",
        "klien": "Nadia Putri (Sem 3)",
        "judul": "Laprak Fisika Dasar — Modul 1 & 2",
        "service_key": "laprak",
        "paket": "Laporan Praktikum (Laprak)",
        "jumlah": 2,
        "satuan": "modul",
        "page_number_qty": 15,
        "addons": "Page Number (15 hal)",
        "express": False,
        "subtotal": 65000,
        "express_fee": 0,
        "total": 65000,
        "dp_amount": 32500,
        "final_amount": 32500,
        "stage": "Selesai & File Terkirim",
        "dp_status": "Lunas (Verified)",
        "final_status": "Lunas (Verified)",
        "created_at": "2026-12-25 09:40",
        "catatan": "Format pedoman lab A4, penomoran Romawi di halaman awal.",
        "logs": [
            {"time": "25 Des, 09:40", "text": "Pesanan simulasi dibuat oleh klien."},
            {"time": "25 Des, 10:15", "text": "DP 50% (Rp 32.500) diverifikasi admin."},
            {"time": "26 Des, 16:00", "text": "Pelunasan 50% diverifikasi & file final DOCX + PDF terkirim."},
        ],
    },
    {
        "order_id": "ZR-2603",
        "klien": "Tim Seminar Kewirausahaan",
        "judul": "Pitch Deck Bisnis Mahasiswa (15 Slide)",
        "service_key": "ppt",
        "paket": "PPT Presentasi Kelompok",
        "jumlah": 15,
        "satuan": "slide",
        "page_number_qty": 0,
        "addons": "Express < 24 Jam (+50%)",
        "express": True,
        "subtotal": 45000,
        "express_fee": 22500,
        "total": 67500,
        "dp_amount": 33750,
        "final_amount": 33750,
        "stage": "Antre / Menunggu DP",
        "dp_status": "Menunggu Verifikasi",
        "final_status": "Belum Bayar",
        "created_at": "2026-12-28 20:10",
        "catatan": "Rasio 16:9, palet warna biru-putih minimalis.",
        "logs": [
            {"time": "28 Des, 20:10", "text": "Pesanan simulasi dibuat oleh klien (mode Express)."},
            {"time": "28 Des, 20:18", "text": "Klien mengonfirmasi transfer DP 50%, menunggu verifikasi admin."},
        ],
    },
]


# ==========================================================
# HELPER FORMAT, PERHITUNGAN & PERSISTENSI JSON
# ==========================================================
def format_rp(amount: Any) -> str:
    try:
        val = int(round(float(amount)))
    except Exception:
        val = 0
    return f"Rp {val:,}".replace(",", ".")


def calculate_price(
    service_key: str,
    qty: int,
    page_number_qty: int = 0,
    addon_excel: bool = False,
    addon_mendeley_blocks: int = 0,
    addon_equation: bool = False,
    express: bool = False,
) -> Tuple[List[Tuple[str, int]], int, int, int, int, int]:
    svc = SERVICES[service_key]
    raw_base = qty * svc["harga"]
    min_applied = svc["min_total"] > 0 and raw_base < svc["min_total"]
    base_cost = max(svc["min_total"], raw_base)

    lines: List[Tuple[str, int]] = []
    if min_applied:
        lines.append(
            (
                f"{svc['nama']} ({qty} {svc['satuan']} × {format_rp(svc['harga'])} → min. {format_rp(svc['min_total'])})",
                base_cost,
            )
        )
    else:
        lines.append(
            (
                f"{svc['nama']} ({qty} {svc['satuan']} × {format_rp(svc['harga'])})",
                base_cost,
            )
        )

    addons_cost = 0
    if page_number_qty > 0:
        pn_cost = page_number_qty * ADDON_RATES["page_number_per_page"]
        addons_cost += pn_cost
        lines.append(
            (
                f"Add-on Page Number ({page_number_qty} hal × {format_rp(ADDON_RATES['page_number_per_page'])})",
                pn_cost,
            )
        )

    if addon_excel:
        addons_cost += ADDON_RATES["excel_flat"]
        lines.append(("Add-on Olahan Tabel & Grafik Excel", ADDON_RATES["excel_flat"]))

    if addon_mendeley_blocks > 0:
        m_cost = addon_mendeley_blocks * ADDON_RATES["mendeley_per_10"]
        addons_cost += m_cost
        lines.append(
            (
                f"Add-on Sitasi Mendeley ({addon_mendeley_blocks * 10} referensi)",
                m_cost,
            )
        )

    if addon_equation:
        addons_cost += ADDON_RATES["equation_flat"]
        lines.append(("Add-on Penulisan Equation / Rumus", ADDON_RATES["equation_flat"]))

    subtotal = base_cost + addons_cost
    express_fee = int(round(subtotal * (ADDON_RATES["express_percent"] / 100.0))) if express else 0
    if express_fee > 0:
        lines.append((f"Kilat Express < 24 Jam (+{ADDON_RATES['express_percent']}%)", express_fee))

    total = subtotal + express_fee
    dp_amount = int(round(total * 0.5))
    final_amount = total - dp_amount
    return lines, subtotal, express_fee, total, dp_amount, final_amount


def load_orders() -> List[Dict[str, Any]]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and len(data) > 0 and "dp_amount" in data[0]:
                return data
        except Exception:
            pass
    seeded = copy.deepcopy(DEFAULT_ORDERS)
    save_orders(seeded)
    return seeded


def save_orders(orders: List[Dict[str, Any]]) -> None:
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(orders, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def reset_simulation_data() -> None:
    seeded = copy.deepcopy(DEFAULT_ORDERS)
    st.session_state.orders = seeded
    save_orders(seeded)


def next_order_id(orders: List[Dict[str, Any]]) -> str:
    nums = []
    for o in orders:
        oid = str(o.get("order_id", ""))
        if oid.startswith("ZR-"):
            try:
                nums.append(int(oid.split("-")[1]))
            except Exception:
                pass
    nxt = max(nums) + 1 if nums else 2601
    return f"ZR-{nxt}"


def init_state() -> None:
    if "orders" not in st.session_state:
        st.session_state.orders = load_orders()
    if "selected_service" not in st.session_state:
        st.session_state.selected_service = "tb"


# ==========================================================
# STYLING CSS PROFESIONAL
# ==========================================================
def inject_css() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }
        .zr-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 45%, #3730a3 100%);
            color: #ffffff;
            padding: 26px 30px;
            border-radius: 18px;
            border: 1px solid rgba(129, 140, 248, 0.35);
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.18);
            margin-bottom: 1.25rem;
        }
        .zr-pill {
            display: inline-block;
            background: rgba(99, 102, 241, 0.28);
            border: 1px solid rgba(165, 180, 252, 0.5);
            color: #e0e7ff;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 10px;
        }
        .zr-banner h1 {
            color: #ffffff !important;
            margin: 0 0 8px 0;
            font-size: 1.75rem;
            font-weight: 800;
            line-height: 1.25;
        }
        .zr-banner p {
            color: rgba(226, 232, 240, 0.92);
            margin: 0;
            font-size: 0.95rem;
            line-height: 1.55;
            max-width: 860px;
        }
        .zr-goals {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 14px;
        }
        .zr-goal-chip {
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.18);
            color: #f8fafc;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 5px 11px;
            border-radius: 10px;
        }
        .zr-card-badge {
            display: inline-block;
            background: rgba(79, 70, 229, 0.14);
            color: #6366f1;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 2px 9px;
            border-radius: 999px;
            margin-bottom: 6px;
        }
        .zr-price {
            font-size: 1.2rem;
            font-weight: 800;
            color: #4f46e5;
            margin: 6px 0 4px 0;
        }
        .zr-stage-box {
            padding: 10px 12px;
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.25);
            text-align: center;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .zr-stage-done {
            background: rgba(13, 148, 136, 0.14);
            border-color: rgba(13, 148, 136, 0.45);
            color: #0d9488;
        }
        .zr-stage-active {
            background: rgba(79, 70, 229, 0.18);
            border-color: rgba(79, 70, 229, 0.6);
            color: #4f46e5;
        }
        .zr-stage-todo {
            opacity: 0.55;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# SIDEBAR PROFIL PROYEK & KONTROL DEMO
# ==========================================================
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## 📐 ZeroRev")
        st.caption("Jasa Perapian & Layout Dokumen Akademik")
        st.divider()

        st.markdown("### Profil Proyek")
        st.markdown(
            """
            - **Versi Demo:** Prototipe v1.0 (MVP)
            - **Stack Prototipe:** Python, Streamlit, Pandas, JSON Lokal
            - **Fokus Pengujian:** Kalkulator dinamis, alur DP 50%, tracking order, & dasbor admin
            """
        )

        st.link_button(
            "🚀 Buka Versi Produksi (Live)",
            LIVE_URL,
            use_container_width=True,
            type="primary",
        )
        st.caption(f"Live URL: `{LIVE_URL}`")

        st.divider()
        st.markdown("### Kontrol Data Simulasi")
        st.caption(
            f"Saat ini tersimpan **{len(st.session_state.orders)} pesanan** pada `{DATA_FILE}`."
        )
        if st.button("🔄 Reset Data Simulasi (3 Order Bawaan)", use_container_width=True):
            reset_simulation_data()
            st.toast("Data simulasi dikembalikan ke ZR-2601, ZR-2602, dan ZR-2603.")
            st.rerun()

        st.divider()
        st.info(
            "💡 **Catatan Presentasi:** Seluruh transaksi di aplikasi ini bersifat simulasi lokal untuk mendemonstrasikan logika sistem sebelum migrasi penuh ke Supabase.",
        )


# ==========================================================
# BANNER UTAMA PROTOTYPE SHOWCASE
# ==========================================================
def render_header_banner() -> None:
    st.markdown(
        """
        <div class="zr-banner">
            <div class="zr-pill">Portfolio System Prototype · MVP Validation</div>
            <h1>PROTOTYPE SHOWCASE — ZeroRev v1.0</h1>
            <p>
                Purwarupa sistem manajemen layanan perapian &amp; layout dokumen akademik (Makalah, Laporan Tugas Besar,
                Laporan Praktikum, Logbook, dan PPT). Dirancang untuk membuktikan kelayakan alur bisnis sebelum
                implementasi versi produksi berbasis web modern dan cloud database.
            </p>
            <div class="zr-goals">
                <span class="zr-goal-chip">✓ Validasi Rumus Kalkulator Biaya Dinamis</span>
                <span class="zr-goal-chip">✓ Pelacakan Status Pengerjaan Transparan</span>
                <span class="zr-goal-chip">✓ Simulasi Dasbor Admin &amp; Verifikasi DP 50%</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# TAB 1: PORTAL KLIEN & KALKULATOR
# ==========================================================
def render_tab_client() -> None:
    st.subheader("Katalog Paket Layanan (Skema Tarif Terbaru)")
    st.caption("Klik paket untuk langsung memilihnya pada kalkulator simulasi di bawah.")

    service_items = list(SERVICES.items())
    row1 = st.columns(3)
    for idx in range(3):
        key, svc = service_items[idx]
        with row1[idx]:
            with st.container(border=True):
                st.markdown(f'<span class="zr-card-badge">{svc["badge"]}</span>', unsafe_allow_html=True)
                st.markdown(f"#### {svc['nama']}")
                st.caption(f"Estimasi SLA: {svc['sla']}")
                st.write(svc["desc"])
                st.markdown(
                    f'<div class="zr-price">{format_rp(svc["harga"])} <span style="font-size:0.85rem;font-weight:600;opacity:0.75;">/ {svc["satuan"]}</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button("Gunakan di Kalkulator", key=f"pick_{key}", use_container_width=True):
                    st.session_state.selected_service = key
                    st.toast(f"Layanan dipilih: {svc['nama']}")

    row2 = st.columns(3)
    for idx in range(2):
        key, svc = service_items[3 + idx]
        with row2[idx]:
            with st.container(border=True):
                st.markdown(f'<span class="zr-card-badge">{svc["badge"]}</span>', unsafe_allow_html=True)
                st.markdown(f"#### {svc['nama']}")
                st.caption(f"Estimasi SLA: {svc['sla']}")
                st.write(svc["desc"])
                extra_note = f" (min. {format_rp(svc['min_total'])})" if svc["min_total"] > 0 else ""
                st.markdown(
                    f'<div class="zr-price">{format_rp(svc["harga"])} <span style="font-size:0.85rem;font-weight:600;opacity:0.75;">/ {svc["satuan"]}{extra_note}</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button("Gunakan di Kalkulator", key=f"pick_{key}", use_container_width=True):
                    st.session_state.selected_service = key
                    st.toast(f"Layanan dipilih: {svc['nama']}")

    with row2[2]:
        with st.container(border=True):
            st.markdown('<span class="zr-card-badge">Add-on Populer</span>', unsafe_allow_html=True)
            st.markdown("#### Page Number & Add-on")
            st.caption("Tambahan opsional sesuai kebutuhan dokumen")
            st.markdown(
                f"""
                - **Page Number:** {format_rp(ADDON_RATES['page_number_per_page'])} / halaman
                - **Tabel & Grafik Excel:** {format_rp(ADDON_RATES['excel_flat'])}
                - **Sitasi Mendeley:** {format_rp(ADDON_RATES['mendeley_per_10'])} / 10 ref
                - **Equation / Rumus:** {format_rp(ADDON_RATES['equation_flat'])}
                - **Kilat Express (< 24 Jam):** +{ADDON_RATES['express_percent']}%
                """
            )

    st.divider()
    st.subheader("Simulasi Kalkulator Biaya Dinamis & Form Pemesanan")

    left_col, right_col = st.columns([1.25, 1], gap="large")

    with left_col:
        service_keys = list(SERVICES.keys())
        default_idx = (
            service_keys.index(st.session_state.selected_service)
            if st.session_state.selected_service in service_keys
            else 0
        )

        selected_key = st.selectbox(
            "Pilih Jenis Layanan",
            options=service_keys,
            index=default_idx,
            format_func=lambda k: (
                f"{SERVICES[k]['nama']} — {format_rp(SERVICES[k]['harga'])}/{SERVICES[k]['satuan']}"
                + (f" (Min. {format_rp(SERVICES[k]['min_total'])})" if SERVICES[k]["min_total"] > 0 else "")
            ),
        )
        st.session_state.selected_service = selected_key
        svc = SERVICES[selected_key]

        c_qty, c_pn = st.columns(2)
        with c_qty:
            qty = st.number_input(
                f"Jumlah ({svc['satuan'].capitalize()})",
                min_value=1,
                max_value=200,
                value=svc["default_qty"],
                step=1,
            )
        with c_pn:
            page_number_qty = st.number_input(
                "Add-on Page Number (Halaman · Rp 1.000/hal)",
                min_value=0,
                max_value=500,
                value=0 if selected_key == "ppt" else 10,
                step=1,
                help="Isi 0 jika tidak membutuhkan pengaturan penomoran halaman Romawi/Arab.",
            )

        a1, a2, a3 = st.columns(3)
        addon_excel = a1.checkbox("Tabel & Grafik Excel (+Rp 20.000)")
        addon_equation = a2.checkbox("Equation / Rumus (+Rp 15.000)")
        express = a3.checkbox("Kilat Express < 24 Jam (+50%)")

        addon_mendeley_blocks = st.slider(
            "Add-on Sitasi Mendeley (kelipatan 10 referensi · Rp 15.000 / 10 ref)",
            min_value=0,
            max_value=5,
            value=0,
            format="%d × 10 ref",
        )

        st.markdown("##### Data Pemesan (Simulasi)")
        klien_name = st.text_input("Nama Klien / Kelompok", placeholder="Contoh: Kelompok 5 — Sistem Informasi")
        judul_doc = st.text_input("Judul Dokumen", placeholder="Contoh: Makalah Manajemen Proyek TI")
        catatan = st.text_area(
            "Catatan Format / Panduan Kampus (opsional)",
            placeholder="Contoh: Kertas A4, Times New Roman 12pt, spasi 1.5, margin 4-4-3-3.",
            height=80,
        )

    lines, subtotal, express_fee, total, dp_amount, final_amount = calculate_price(
        service_key=selected_key,
        qty=int(qty),
        page_number_qty=int(page_number_qty),
        addon_excel=addon_excel,
        addon_mendeley_blocks=int(addon_mendeley_blocks),
        addon_equation=addon_equation,
        express=express,
    )

    with right_col:
        with st.container(border=True):
            st.markdown("#### Rincian Biaya Otomatis")
            st.caption("Berubah real-time mengikuti parameter di sebelah kiri.")

            breakdown_df = pd.DataFrame(
                [{"Komponen Biaya": label, "Nominal": format_rp(cost)} for label, cost in lines]
            )
            st.dataframe(breakdown_df, use_container_width=True, hide_index=True)

            if selected_key == "logbook" and int(qty) * svc["harga"] < svc["min_total"]:
                st.info(
                    f"ℹ️ Aturan tarif minimum Logbook aktif: {int(qty)} lembar × Rp 3.000 = {format_rp(int(qty) * svc['harga'])}, dibulatkan ke minimal **Rp 15.000**."
                )

            st.divider()
            m1, m2 = st.columns(2)
            m1.metric("Total Estimasi", format_rp(total))
            m2.metric("Subtotal Dasar", format_rp(subtotal), delta=(f"+{format_rp(express_fee)} Express" if express_fee else "Reguler"))

            p1, p2 = st.columns(2)
            p1.success(f"**DP 50% (Awal)**\n\n### {format_rp(dp_amount)}")
            p2.info(f"**Pelunasan 50% (Final)**\n\n### {format_rp(final_amount)}")

            if st.button("➕ Buat Pesanan Simulasi", type="primary", use_container_width=True):
                if not klien_name.strip() or not judul_doc.strip():
                    st.error("Mohon isi **Nama Klien / Kelompok** dan **Judul Dokumen** terlebih dahulu.")
                else:
                    addons_desc = []
                    if int(page_number_qty) > 0:
                        addons_desc.append(f"Page Number ({int(page_number_qty)} hal)")
                    if addon_excel:
                        addons_desc.append("Tabel & Grafik Excel")
                    if int(addon_mendeley_blocks) > 0:
                        addons_desc.append(f"Mendeley ({int(addon_mendeley_blocks) * 10} ref)")
                    if addon_equation:
                        addons_desc.append("Equation / Rumus")
                    if express:
                        addons_desc.append("Express < 24 Jam (+50%)")

                    oid = next_order_id(st.session_state.orders)
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
                    short_time = datetime.now().strftime("%d %b, %H:%M")

                    new_order = {
                        "order_id": oid,
                        "klien": klien_name.strip(),
                        "judul": judul_doc.strip(),
                        "service_key": selected_key,
                        "paket": svc["nama"],
                        "jumlah": int(qty),
                        "satuan": svc["satuan"],
                        "page_number_qty": int(page_number_qty),
                        "addons": ", ".join(addons_desc) if addons_desc else "Tidak ada",
                        "express": express,
                        "subtotal": subtotal,
                        "express_fee": express_fee,
                        "total": total,
                        "dp_amount": dp_amount,
                        "final_amount": final_amount,
                        "stage": "Antre / Menunggu DP",
                        "dp_status": "Menunggu Verifikasi",
                        "final_status": "Belum Bayar",
                        "created_at": now_str,
                        "catatan": catatan.strip() or "-",
                        "logs": [
                            {
                                "time": short_time,
                                "text": f"Pesanan simulasi {oid} dibuat ({svc['nama']} · {format_rp(total)}).",
                            }
                        ],
                    }
                    st.session_state.orders.insert(0, new_order)
                    save_orders(st.session_state.orders)
                    st.success(
                        f"Pesanan simulasi **{oid}** berhasil dibuat! Cek progresnya di tab **Tracking Status Order** atau verifikasi di **Simulasi Dasbor Admin**."
                    )
                    st.toast(f"Order {oid} tersimpan!")


# ==========================================================
# TAB 2: TRACKING STATUS ORDER
# ==========================================================
def render_tab_tracking() -> None:
    st.subheader("Tracking Status Pengerjaan Order")
    st.caption("Masukkan kode pesanan atau pilih langsung dari daftar simulasi untuk memantau progres secara real-time.")

    orders = st.session_state.orders
    if not orders:
        st.warning("Belum ada data pesanan. Klik tombol **Reset Data Simulasi** di sidebar.")
        return

    c_pick, c_search = st.columns([1.2, 1])
    order_options = [f"{o['order_id']} — {o['klien']} ({o['paket']})" for o in orders]
    with c_pick:
        selected_label = st.selectbox("Pilih Pesanan Cepat (Demo)", order_options)
    with c_search:
        query = st.text_input("Atau Cari Kode / Nama Klien", placeholder="Contoh: ZR-2601 atau Nadia")

    target_order = None
    if query.strip():
        q = query.strip().lower()
        matches = [
            o
            for o in orders
            if q in o["order_id"].lower() or q in o["klien"].lower() or q in o["judul"].lower()
        ]
        if matches:
            target_order = matches[0]
            if len(matches) > 1:
                st.caption(f"Ditemukan {len(matches)} pesanan cocok. Menampilkan hasil teratas: **{target_order['order_id']}**.")
        else:
            st.error(f"Tidak ditemukan pesanan dengan kata kunci `{query}`.")
            return
    else:
        idx = order_options.index(selected_label)
        target_order = orders[idx]

    pct = STAGE_PROGRESS.get(target_order["stage"], 0)

    with st.container(border=True):
        top_l, top_r = st.columns([2, 1])
        with top_l:
            st.markdown(f"### `{target_order['order_id']}` · {target_order['judul']}")
            st.caption(
                f"Klien: **{target_order['klien']}** · Layanan: **{target_order['paket']}** "
                f"({target_order['jumlah']} {target_order['satuan']}) · Dibuat: {target_order['created_at']}"
            )
        with top_r:
            st.metric("Progres Pengerjaan", f"{pct}%", delta=target_order["stage"])

        st.progress(pct / 100.0, text=f"Tahap saat ini: {target_order['stage']} ({pct}%)")

        # Visual stepper 5 tahap aktif
        active_stages = STAGES[:5]
        step_cols = st.columns(5)
        current_idx = STAGE_KEYS.index(target_order["stage"]) if target_order["stage"] in STAGE_KEYS else -1
        for i, stg in enumerate(active_stages):
            if target_order["stage"] == "Dibatalkan":
                cls = "zr-stage-todo"
                icon = "✕"
            elif i < current_idx or (current_idx == 4 and i == 4):
                cls = "zr-stage-done"
                icon = "✓"
            elif i == current_idx:
                cls = "zr-stage-active"
                icon = "●"
            else:
                cls = "zr-stage-todo"
                icon = f"{i + 1}"
            step_cols[i].markdown(
                f'<div class="zr-stage-box {cls}">{icon} {stg["short"]}<br/><span style="font-size:0.7rem;font-weight:600;">{stg["progress"]}%</span></div>',
                unsafe_allow_html=True,
            )

        st.divider()
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Total Tagihan", format_rp(target_order["total"]))
        d2.metric("DP 50%", format_rp(target_order["dp_amount"]), delta=target_order["dp_status"])
        d3.metric("Pelunasan 50%", format_rp(target_order["final_amount"]), delta=target_order["final_status"])
        d4.metric("Add-on", "Express" if target_order.get("express") else "Reguler")

        st.markdown(f"**Rincian Add-on:** {target_order.get('addons', '-')}")
        st.markdown(f"**Catatan Format:** {target_order.get('catatan', '-')}")

        st.markdown("##### Riwayat Log Progres")
        logs = target_order.get("logs", [])
        if logs:
            for item in reversed(logs):
                st.markdown(f"- `{item['time']}` — {item['text']}")
        else:
            st.caption("Belum ada catatan progres.")

    with st.expander("Lihat Ringkasan Semua Pesanan Aktif", expanded=False):
        overview_df = pd.DataFrame(
            [
                {
                    "Kode": o["order_id"],
                    "Klien": o["klien"],
                    "Layanan": o["paket"],
                    "Total": format_rp(o["total"]),
                    "Tahap": o["stage"],
                    "Progres (%)": STAGE_PROGRESS.get(o["stage"], 0),
                    "DP 50%": o["dp_status"],
                    "Pelunasan 50%": o["final_status"],
                }
                for o in orders
            ]
        )
        st.dataframe(overview_df, use_container_width=True, hide_index=True)


# ==========================================================
# TAB 3: SIMULASI DASBOR ADMIN
# ==========================================================
def render_tab_admin() -> None:
    st.subheader("Simulasi Dasbor Admin — KPI Keuangan & Kontrol Pesanan")
    st.caption(
        "Mode demo interaktif untuk mempresentasikan alur kerja admin (pada versi produksi, panel ini dilindungi Supabase Auth, URL rahasia, lockout brute-force, dan auto-logout)."
    )

    orders = st.session_state.orders
    if not orders:
        st.warning("Tidak ada pesanan untuk ditampilkan. Gunakan tombol **Reset Data Simulasi** di sidebar.")
        return

    active_orders = [o for o in orders if o["stage"] != "Dibatalkan"]
    total_orders = len(orders)
    selesai_count = sum(1 for o in orders if o["stage"] == "Selesai & File Terkirim")
    perlu_verif = sum(
        1
        for o in active_orders
        if o["dp_status"] == "Menunggu Verifikasi" or o["final_status"] == "Menunggu Verifikasi"
    )

    total_omzet_bruto = sum(o["total"] for o in active_orders)
    uang_terverifikasi = sum(
        (o["dp_amount"] if o["dp_status"] == "Lunas (Verified)" else 0)
        + (o["final_amount"] if o["final_status"] == "Lunas (Verified)" else 0)
        for o in orders
    )
    piutang_aktif = sum(
        (o["dp_amount"] if o["dp_status"] != "Lunas (Verified)" else 0)
        + (o["final_amount"] if o["final_status"] != "Lunas (Verified)" else 0)
        for o in active_orders
    )
    est_mdr = int(round(uang_terverifikasi * (MDR_PERCENT / 100.0)))
    kas_bersih = uang_terverifikasi - est_mdr

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Pesanan", f"{total_orders} Order", delta=f"{selesai_count} Selesai")
    k2.metric("Perlu Verifikasi Bayar", f"{perlu_verif} Item", delta="Cek Bukti QRIS" if perlu_verif else "Aman")
    k3.metric("Pemasukan Terverifikasi", format_rp(uang_terverifikasi), delta=f"Bersih: {format_rp(kas_bersih)}")
    k4.metric("Piutang Aktif", format_rp(piutang_aktif), delta=f"Potensi Omzet: {format_rp(total_omzet_bruto)}")

    st.caption(f"Estimasi potongan MDR QRIS ({MDR_PERCENT}%): **{format_rp(est_mdr)}**")

    # Grafik Ringkasan Hidup
    g1, g2 = st.columns(2)
    df_raw = pd.DataFrame(orders)
    with g1:
        with st.container(border=True):
            st.markdown("##### Omzet Simulasi per Layanan (Rp)")
            rev_by_pkg = (
                df_raw[df_raw["stage"] != "Dibatalkan"]
                .groupby("paket", as_index=True)["total"]
                .sum()
                .sort_values(ascending=False)
            )
            st.bar_chart(rev_by_pkg, height=230, color="#4f46e5")
    with g2:
        with st.container(border=True):
            st.markdown("##### Distribusi Status Pengerjaan")
            stage_counts = df_raw["stage"].value_counts()
            st.bar_chart(stage_counts, height=230, color="#0d9488")

    st.markdown("#### Tabel Seluruh Pesanan")
    table_df = pd.DataFrame(
        [
            {
                "Kode": o["order_id"],
                "Tanggal": o["created_at"],
                "Klien": o["klien"],
                "Judul": o["judul"],
                "Layanan": f"{o['paket']} ({o['jumlah']} {o['satuan']})",
                "Total": format_rp(o["total"]),
                "DP 50%": o["dp_status"],
                "Pelunasan 50%": o["final_status"],
                "Status Pengerjaan": o["stage"],
            }
            for o in orders
        ]
    )
    st.dataframe(table_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("#### Panel Aksi Interaktif — Ubah Status Pengerjaan & Pembayaran")
    edit_labels = [f"{o['order_id']} — {o['klien']} ({o['stage']})" for o in orders]
    chosen_edit = st.selectbox("Pilih Pesanan yang Akan Diperbarui", edit_labels, key="admin_pick_order")
    edit_idx = edit_labels.index(chosen_edit)
    ord_obj = orders[edit_idx]

    with st.container(border=True):
        st.markdown(
            f"**{ord_obj['order_id']}** · {ord_obj['judul']} — Total **{format_rp(ord_obj['total'])}** "
            f"(DP: {format_rp(ord_obj['dp_amount'])} | Sisa: {format_rp(ord_obj['final_amount'])})"
        )
        u1, u2, u3 = st.columns(3)
        new_stage = u1.selectbox(
            "Status Pengerjaan",
            options=STAGE_KEYS,
            index=STAGE_KEYS.index(ord_obj["stage"]) if ord_obj["stage"] in STAGE_KEYS else 0,
            key=f"stg_{ord_obj['order_id']}",
        )
        new_dp = u2.selectbox(
            "Status DP 50%",
            options=PAYMENT_STATUSES,
            index=PAYMENT_STATUSES.index(ord_obj["dp_status"]) if ord_obj["dp_status"] in PAYMENT_STATUSES else 0,
            key=f"dp_{ord_obj['order_id']}",
        )
        new_final = u3.selectbox(
            "Status Pelunasan 50%",
            options=PAYMENT_STATUSES,
            index=PAYMENT_STATUSES.index(ord_obj["final_status"]) if ord_obj["final_status"] in PAYMENT_STATUSES else 0,
            key=f"fin_{ord_obj['order_id']}",
        )

        custom_log = st.text_input(
            "Tambahkan Catatan Progres (opsional)",
            placeholder="Contoh: Margin Bab 1–3 sudah dirapikan, lanjut daftar pustaka.",
            key=f"log_{ord_obj['order_id']}",
        )

        b1, b2 = st.columns([2, 1])
        if b1.button("💾 Simpan Perubahan Status", type="primary", use_container_width=True):
            changes = []
            if new_stage != ord_obj["stage"]:
                changes.append(f'Status pengerjaan → "{new_stage}"')
                ord_obj["stage"] = new_stage
            if new_dp != ord_obj["dp_status"]:
                changes.append(f'DP 50% → "{new_dp}"')
                ord_obj["dp_status"] = new_dp
            if new_final != ord_obj["final_status"]:
                changes.append(f'Pelunasan 50% → "{new_final}"')
                ord_obj["final_status"] = new_final

            now_lbl = datetime.now().strftime("%d %b, %H:%M")
            if changes:
                ord_obj.setdefault("logs", []).append(
                    {"time": now_lbl, "text": "Admin memperbarui: " + "; ".join(changes) + "."}
                )
            if custom_log.strip():
                ord_obj.setdefault("logs", []).append(
                    {"time": now_lbl, "text": f"Catatan admin: {custom_log.strip()}"}
                )

            save_orders(st.session_state.orders)
            st.toast(f"Pesanan {ord_obj['order_id']} berhasil diperbarui!")
            st.rerun()

        if b2.button("⚡ Tandai Lunas & Selesai", use_container_width=True):
            ord_obj["stage"] = "Selesai & File Terkirim"
            ord_obj["dp_status"] = "Lunas (Verified)"
            ord_obj["final_status"] = "Lunas (Verified)"
            ord_obj.setdefault("logs", []).append(
                {
                    "time": datetime.now().strftime("%d %b, %H:%M"),
                    "text": "Admin menyelesaikan pesanan & memverifikasi seluruh pembayaran (Lunas).",
                }
            )
            save_orders(st.session_state.orders)
            st.toast(f"{ord_obj['order_id']} ditandai Selesai & Lunas!")
            st.rerun()


# ==========================================================
# TAB 4: ARSITEKTUR & EVOLUSI SISTEM
# ==========================================================
def render_tab_architecture() -> None:
    st.subheader("Arsitektur & Evolusi Sistem ZeroRev")
    st.caption(
        "Dokumentasi transisi dari tahap validasi prototipe lokal (v1.0) menuju aplikasi produksi multi-perangkat (v2.0)."
    )

    comp_df = pd.DataFrame(
        [
            {
                "Aspek Teknis": "Frontend & UI",
                "Prototipe v1.0 (Aplikasi Ini)": "Python + Streamlit (single-file rapid prototyping)",
                "Produksi v2.0 (Live Web)": "HTML5 + Tailwind CSS + Vanilla JS modular (responsif mobile-first & dark mode)",
            },
            {
                "Aspek Teknis": "Penyimpanan Data",
                "Prototipe v1.0 (Aplikasi Ini)": "File JSON lokal (zerorev_prototype_orders.json) & session_state",
                "Produksi v2.0 (Live Web)": "Supabase PostgreSQL (sinkron real-time lintas perangkat)",
            },
            {
                "Aspek Teknis": "Penyimpanan Berkas",
                "Prototipe v1.0 (Aplikasi Ini)": "Simulasi metadata tanpa object storage permanen",
                "Produksi v2.0 (Live Web)": "Supabase Storage Bucket (upload QRIS & format dokumen klien)",
            },
            {
                "Aspek Teknis": "Keamanan Admin",
                "Prototipe v1.0 (Aplikasi Ini)": "Mode simulasi terbuka untuk presentasi / demo kelas",
                "Produksi v2.0 (Live Web)": "Supabase Auth, RLS Policy, Secret URL Key, Anti Brute-Force Lockout, Auto-Logout Idle",
            },
            {
                "Aspek Teknis": "Deployment & Akses",
                "Prototipe v1.0 (Aplikasi Ini)": "Lokal (localhost:8501) / Streamlit Community Cloud",
                "Produksi v2.0 (Live Web)": "GitHub Pages (https://zerorev-official.github.io/) — akses cepat tanpa cold start",
            },
            {
                "Aspek Teknis": "Alur Pembayaran & Notifikasi",
                "Prototipe v1.0 (Aplikasi Ini)": "Simulasi kalkulasi DP 50% & toggle verifikasi status",
                "Produksi v2.0 (Live Web)": "QRIS DANA Bisnis & BRI + integrasi konfirmasi otomatis ke WhatsApp Admin",
            },
        ]
    )
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    st.markdown("#### Mengapa Dimulai dari Prototipe Python/Streamlit?")
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown("##### 1. Validasi Cepat Rumus Harga")
            st.write(
                "Menguji struktur tarif per unit (bab, modul, lembar, slide), batas minimal Logbook Rp 15.000, add-on Page Number Rp 1.000/hal, dan pembagian DP 50% secara transparan sebelum membangun antarmuka produksi."
            )
    with c2:
        with st.container(border=True):
            st.markdown("##### 2. Simulasi Alur Klien ↔ Admin")
            st.write(
                "Memastikan transisi status dari Antre/DP → Dikerjakan → Preview PDF (Watermark) → Revisi → Selesai mudah dipahami oleh klien maupun pengelola operasional."
            )
    with c3:
        with st.container(border=True):
            st.markdown("##### 3. Migrasi Terukur ke Produksi")
            st.write(
                "Setelah model data dan KPI keuangan tervalidasi di prototipe ini, sistem dipindahkan ke HTML5/Tailwind + Supabase + GitHub Pages demi kecepatan akses dan keamanan multi-user."
            )

    st.divider()
    cta_l, cta_r = st.columns([3, 1.2])
    with cta_l:
        st.markdown("#### Siap Melihat Versi Produksi Secara Langsung?")
        st.caption(
            "Kunjungi portal publik ZeroRev yang sudah terhubung dengan database Supabase dan sistem pemesanan aktif."
        )
    with cta_r:
        st.link_button("🌐 Kunjungi ZeroRev Live", LIVE_URL, type="primary", use_container_width=True)


# ==========================================================
# MAIN ENTRYPOINT
# ==========================================================
def main() -> None:
    init_state()
    inject_css()
    render_sidebar()
    render_header_banner()

    tab_client, tab_track, tab_admin, tab_arch = st.tabs(
        [
            "🧮 Portal Klien & Kalkulator",
            "📦 Tracking Status Order",
            "📊 Simulasi Dasbor Admin",
            "🏗️ Arsitektur & Evolusi Sistem",
        ]
    )

    with tab_client:
        render_tab_client()
    with tab_track:
        render_tab_tracking()
    with tab_admin:
        render_tab_admin()
    with tab_arch:
        render_tab_architecture()


if __name__ == "__main__":
    main()
