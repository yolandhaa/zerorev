import hashlib
import hmac
import json
import os
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ZeroRev Studio | Klien & Admin",
    page_icon="📐",
    layout="wide",
)

DATA_FILE = "zerorev_orders.json"

DEFAULT_PACKAGES = [
    {"id": "PKG-1", "nama": "Makalah & Resume", "sla": "1–3 Hari", "harga": 25000, "satuan": "paket", "badge": "", "desc": "Struktur rapi, sitasi konsisten, siap revisi ringan."},
    {"id": "PKG-2", "nama": "Laporan Praktikum (Laprak)", "sla": "1–2 Hari", "harga": 35000, "satuan": "modul", "badge": "Popular Sem 1–4", "desc": "Format kampus, tabel/grafik jelas, margin presisi."},
    {"id": "PKG-3", "nama": "Laporan Tugas Besar (TB)", "sla": "2–4 Hari", "harga": 120000, "satuan": "berkas", "badge": "", "desc": "Kompilasi multi-bab, lampiran, dan daftar isi otomatis."},
    {"id": "PKG-4", "nama": "Logbook & Asistensi", "sla": "1–2 Hari", "harga": 3000, "satuan": "halaman", "badge": "", "desc": "Catatan progres harian & rekap revisi pembimbing."},
    {"id": "PKG-5", "nama": "PPT Presentasi Kelompok", "sla": "1–3 Hari", "harga": 8000, "satuan": "slide", "badge": "Siap Tampil Kelas", "desc": "Visual ringkas, hierarki tegas, konsisten per anggota."},
]

DEFAULT_ADDONS = [
    {"nama": "Input Kasar PDF/Foto & OCR", "harga": 15000},
    {"nama": "Olahan Tabel & Grafik Excel", "harga": 20000},
    {"nama": "Formatting Ulang Margin/Lampiran", "harga": 15000},
    {"nama": "Kilat Express (< 24 Jam)", "persen": 35},
]

DEFAULT_ORDERS: List[Dict[str, Any]] = [
    {"order_id": "ZR-101", "klien": "Kelompok 3 TI", "paket": "Laporan Tugas Besar (TB)", "jumlah": 1, "total": 120000, "status": "Menunggu Verifikasi", "qris_status": "Pending", "created_at": "2026-12-27"},
    {"order_id": "ZR-102", "klien": "Yolandha", "paket": "Laporan Praktikum (Laprak)", "jumlah": 2, "total": 70000, "status": "Selesai", "qris_status": "Verified", "created_at": "2026-12-26"},
    {"order_id": "ZR-103", "klien": "Tim Mabim", "paket": "PPT Presentasi Kelompok", "jumlah": 10, "total": 80000, "status": "Diproses", "qris_status": "Verified", "created_at": "2026-12-27"},
]


def load_orders() -> List[Dict[str, Any]]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return list(DEFAULT_ORDERS)


def save_orders(orders: List[Dict[str, Any]]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


def get_admin_passcode() -> str:
    try:
        if "ADMIN_PASSCODE" in st.secrets:
            return str(st.secrets["ADMIN_PASSCODE"])
    except Exception:
        pass
    return os.getenv("ADMIN_PASSCODE", "")


def verify_passcode(input_code: str, expected_code: str) -> bool:
    if not expected_code or not input_code:
        return False
    a = hashlib.sha256(input_code.encode("utf-8")).digest()
    b = hashlib.sha256(expected_code.encode("utf-8")).digest()
    return hmac.compare_digest(a, b)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .zr-hero {
            background: linear-gradient(120deg, #1d4ed8 0%, #2563eb 55%, #3b82f6 100%);
            color: #ffffff;
            padding: 28px 32px;
            border-radius: 16px;
            margin: 12px 0 20px 0;
        }
        .zr-hero h1 { color: #ffffff; margin: 0 0 8px 0; font-size: 2rem; line-height: 1.2; }
        .zr-hero p { color: rgba(255,255,255,0.92); margin: 0; font-size: 1rem; }
        .zr-badge {
            display: inline-block;
            background: #dbeafe;
            color: #1e40af;
            font-size: 0.75rem;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .zr-admin-bar {
            background: #0f172a;
            color: #f8fafc;
            padding: 12px 18px;
            border-radius: 12px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    if "orders" not in st.session_state:
        st.session_state.orders = load_orders()
    if "packages" not in st.session_state:
        st.session_state.packages = list(DEFAULT_PACKAGES)
    if "qris_fee_pct" not in st.session_state:
        st.session_state.qris_fee_pct = 0.7
    if "qris_merchant" not in st.session_state:
        st.session_state.qris_merchant = "ZeroRev Studio QRIS"
    if "admin_authed" not in st.session_state:
        st.session_state.admin_authed = False
    if "client_tab" not in st.session_state:
        st.session_state.client_tab = "Beranda & Katalog"


def render_client_dashboard() -> None:
    st.markdown(
        """
        <div class="zr-hero">
            <h1>Rapikan Makalah, Laprak, TB, Logbook & PPT Kelompok Tanpa Ribet Format</h1>
            <p>Unggah bahan kasar, hitung estimasi transparan, dan lacak progres revisi dalam satu ruang kerja klien.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs([
        "Beranda & Katalog",
        "Kalkulator & Form Order",
        "Tracking Order",
        "Pembayaran QRIS",
        "Syarat & FAQ",
    ])

    with tabs[0]:
        k1, k2, k3, k4 = st.columns(4)
        k1.info("**Kirim Draft & Panduan**\n\nUpload file kasar atau pedoman kampus.")
        k2.info("**Hitung Tarif & DP 50%**\n\nEstimasi jelas sebelum mulai dikerjakan.")
        k3.info("**Cek Preview Watermark**\n\nReview struktur & isi sebelum pelunasan.")
        k4.info("**Lolos & Terima File**\n\nUnduh hasil akhir rapi tanpa ribet.")

        st.subheader("5 Paket Layanan Utama")
        cols = st.columns(3)
        for idx, pkg in enumerate(st.session_state.packages):
            with cols[idx % 3]:
                with st.container(border=True):
                    if pkg["badge"]:
                        st.markdown(f'<span class="zr-badge">{pkg["badge"]}</span>', unsafe_allow_html=True)
                    st.caption(f"SLA: {pkg['sla']}")
                    st.markdown(f"### {pkg['nama']}")
                    st.write(pkg["desc"])
                    st.markdown(f"**Rp {pkg['harga']:,}** / {pkg['satuan']}")
                    if st.button("Pilih Paket Ini", key=f"pick_{pkg['id']}", use_container_width=True):
                        st.session_state.selected_pkg = pkg["nama"]
                        st.toast(f"Paket dipilih: {pkg['nama']}")

        st.subheader("Add-on Opsional")
        add_cols = st.columns(4)
        for col, addon in zip(add_cols, DEFAULT_ADDONS):
            with col:
                with st.container(border=True):
                    st.markdown(f"**{addon['nama']}**")
                    if "harga" in addon:
                        st.caption(f"Rp {addon['harga']:,}")
                    else:
                        st.caption(f"+{addon['persen']}% subtotal")

    with tabs[1]:
        st.subheader("Kalkulator & Form Order")
        pkg_names = [p["nama"] for p in st.session_state.packages]
        default_idx = 0
        if "selected_pkg" in st.session_state and st.session_state.selected_pkg in pkg_names:
            default_idx = pkg_names.index(st.session_state.selected_pkg)

        with st.form("order_form"):
            klien = st.text_input("Nama Klien / Kelompok", placeholder="Contoh: Kelompok 5 TI")
            paket = st.selectbox("Paket Layanan", pkg_names, index=default_idx)
            jumlah = st.number_input("Jumlah Unit / Modul / Slide", min_value=1, value=1)
            express = st.checkbox("Kilat Express (< 24 Jam, +35%)")
            catatan = st.text_area("Catatan Format / Margin")
            submitted = st.form_submit_button("Buat Order & Hitung Total", type="primary")

        pkg_obj = next(p for p in st.session_state.packages if p["nama"] == paket)
        subtotal = pkg_obj["harga"] * int(jumlah)
        total = int(round(subtotal * (1.35 if express else 1.0)))
        dp = int(round(total * 0.5))
        st.metric("Estimasi Total", f"Rp {total:,}", delta=f"DP 50%: Rp {dp:,}")

        if submitted and klien.strip():
            new_id = f"ZR-{100 + len(st.session_state.orders) + 1}"
            st.session_state.orders.append({
                "order_id": new_id,
                "klien": klien.strip(),
                "paket": paket,
                "jumlah": int(jumlah),
                "total": total,
                "status": "Menunggu Verifikasi",
                "qris_status": "Pending",
                "created_at": datetime.now().strftime("%Y-%m-%d"),
                "catatan": catatan,
            })
            save_orders(st.session_state.orders)
            st.success(f"Order **{new_id}** tercatat. Lanjutkan ke tab **Pembayaran QRIS**.")

    with tabs[2]:
        st.subheader("Tracking Order")
        cari = st.text_input("Cari Kode Order atau Nama Klien", placeholder="Contoh: ZR-101 atau Yolandha")
        df = pd.DataFrame(st.session_state.orders)
        if not df.empty:
            if cari.strip():
                mask = (
                    df["order_id"].astype(str).str.contains(cari, case=False, na=False)
                    | df["klien"].astype(str).str.contains(cari, case=False, na=False)
                )
                df = df[mask]
            st.dataframe(df[["order_id", "klien", "paket", "jumlah", "total", "status", "qris_status"]], use_container_width=True)
        else:
            st.info("Belum ada order.")

    with tabs[3]:
        st.subheader("Pembayaran QRIS")
        st.info(f"Merchant aktif: **{st.session_state.qris_merchant}** · Estimasi fee: **{st.session_state.qris_fee_pct}%**")
        pending_ids = [o["order_id"] for o in st.session_state.orders if o["qris_status"] != "Verified"]
        if pending_ids:
            oid = st.selectbox("Pilih Order untuk Konfirmasi Transfer", pending_ids)
            st.file_uploader("Unggah Bukti Transfer (opsional)", type=["png", "jpg", "jpeg", "pdf"])
            if st.button("Kirim Konfirmasi Pembayaran"):
                for o in st.session_state.orders:
                    if o["order_id"] == oid:
                        o["status"] = "Menunggu Verifikasi"
                save_orders(st.session_state.orders)
                st.success("Konfirmasi terkirim. Menunggu verifikasi admin.")
        else:
            st.success("Semua order sudah terverifikasi.")

    with tabs[4]:
        st.subheader("Syarat & FAQ")
        st.markdown("- DP 50% untuk memulai pengerjaan, pelunasan setelah preview disetujui.\n- Revisi minor sesuai catatan awal tidak dikenakan biaya tambahan.")


def render_admin_gate() -> bool:
    if st.session_state.admin_authed:
        return True

    st.subheader("Login Portal Admin")
    expected = get_admin_passcode()
    if not expected:
        st.warning("`ADMIN_PASSCODE` belum diatur di **Streamlit Secrets** (`.streamlit/secrets.toml`). Tambahkan dulu sebelum membuka akses admin.")
        return False

    with st.form("admin_login"):
        code = st.text_input("Kode Akses Admin", type="password")
        ok = st.form_submit_button("Masuk Dashboard Admin", type="primary")
    if ok:
        if verify_passcode(code, expected):
            st.session_state.admin_authed = True
            st.rerun()
        else:
            st.error("Kode akses admin salah.")
    return False


def render_admin_dashboard() -> None:
    if not render_admin_gate():
        st.stop()

    col_title, col_logout = st.columns([6, 1])
    with col_title:
        st.markdown("### Dashboard KPI Keuangan & Operasional (Admin)")
    with col_logout:
        if st.button("Keluar Admin", use_container_width=True):
            st.session_state.admin_authed = False
            st.query_params["role"] = "client"
            st.rerun()

    orders = st.session_state.orders
    df = pd.DataFrame(orders) if orders else pd.DataFrame(columns=["order_id", "klien", "paket", "jumlah", "total", "status", "qris_status"])

    order_aktif = int((df["status"] != "Selesai").sum()) if not df.empty else 0
    order_selesai = int((df["status"] == "Selesai").sum()) if not df.empty else 0
    uang_kotor = int(df.loc[df["qris_status"] == "Verified", "total"].sum()) if not df.empty else 0
    piutang = int(df.loc[df["qris_status"] != "Verified", "total"].sum()) if not df.empty else 0
    est_fee = int(round(uang_kotor * (st.session_state.qris_fee_pct / 100.0)))
    saldo_bersih = uang_kotor - est_fee

    c1, c2, c3 = st.columns(3)
    c1.metric("ORDER AKTIF", order_aktif)
    c2.metric("ORDER SELESAI", order_selesai)
    c3.metric("UANG MASUK KOTOR", f"Rp {uang_kotor:,}")

    c4, c5, c6 = st.columns(3)
    c4.metric("PIUTANG MENUNGGU", f"Rp {piutang:,}")
    c5.metric("ESTIMASI FEE QRIS", f"Rp {est_fee:,}")
    c6.metric("SALDO KAS BERSIH", f"Rp {saldo_bersih:,}")

    admin_tabs = st.tabs(["Dashboard KPI", "Kelola Order (Tabel / Kanban)", "Pengaturan QRIS & Tarif"])

    with admin_tabs[0]:
        st.subheader("Perlu Verifikasi Pembayaran")
        pending = [o for o in orders if o["qris_status"] != "Verified"]
        if not pending:
            st.info("Tidak ada konfirmasi transfer QRIS yang menunggu verifikasi.")
        else:
            for o in pending:
                with st.container(border=True):
                    l, r = st.columns([4, 1])
                    l.write(f"**{o['order_id']}** · {o['klien']} — {o['paket']} (**Rp {o['total']:,}**)")
                    if r.button("Verifikasi", key=f"ver_{o['order_id']}", type="primary"):
                        o["qris_status"] = "Verified"
                        o["status"] = "Diproses"
                        save_orders(st.session_state.orders)
                        st.rerun()

    with admin_tabs[1]:
        view_mode = st.radio("Tampilan", ["Tabel", "Kanban"], horizontal=True)
        if view_mode == "Tabel":
            st.dataframe(df, use_container_width=True)
        else:
            k_cols = st.columns(3)
            for col, st_name in zip(k_cols, ["Menunggu Verifikasi", "Diproses", "Selesai"]):
                with col:
                    st.markdown(f"**{st_name}**")
                    for o in [x for x in orders if x["status"] == st_name]:
                        with st.container(border=True):
                            st.write(f"**{o['order_id']}** — {o['klien']}")
                            st.caption(f"{o['paket']} · Rp {o['total']:,}")
                            nxt = "Diproses" if st_name == "Menunggu Verifikasi" else ("Selesai" if st_name == "Diproses" else "Selesai")
                            if st_name != "Selesai" and st.button(f"Pindah ke {nxt}", key=f"mv_{o['order_id']}"):
                                o["status"] = nxt
                                save_orders(st.session_state.orders)
                                st.rerun()

    with admin_tabs[2]:
        merchant = st.text_input("Nama Merchant QRIS", value=st.session_state.qris_merchant)
        fee = st.number_input("Estimasi Fee QRIS (%)", min_value=0.0, max_value=10.0, value=float(st.session_state.qris_fee_pct), step=0.1)
        if st.button("Simpan Pengaturan"):
            st.session_state.qris_merchant = merchant
            st.session_state.qris_fee_pct = fee
            st.success("Pengaturan tersimpan.")


init_state()
inject_css()

role_param = st.query_params.get("role", "client")
is_admin_route = str(role_param).lower() == "admin"

with st.sidebar:
    st.markdown("### ZeroRev Studio")
    if is_admin_route:
        st.caption("Portal Admin Terpisah")
        if st.button("Kembali ke Portal Klien", use_container_width=True):
            st.query_params["role"] = "client"
            st.rerun()
    else:
        st.caption("Portal Klien")
        with st.expander("Akses Admin", expanded=False):
            if st.button("Buka Halaman Admin (?role=admin)", use_container_width=True):
                st.query_params["role"] = "admin"
                st.rerun()

if is_admin_route:
    render_admin_dashboard()
else:
    render_client_dashboard()
