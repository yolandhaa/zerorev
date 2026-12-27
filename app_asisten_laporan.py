import base64
import html
import os
import re
from io import BytesIO

import pandas as pd
import streamlit as st
from docx import Document
from docx.shared import Cm, Pt

st.set_page_config(
    page_title="ZeroRev | Studio Penyusunan Dokumen & Laporan",
    page_icon="🎓",
    layout="wide",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

.stApp {
    background-color: #F4F6F9 !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background-color: transparent !important; }

[data-testid="stSidebar"] {
    background-color: #161922 !important;
    border-right: 1px solid #262A36;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div {
    color: #E2E8F0 !important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #222634 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #3B4254 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    fill: #FFFFFF !important;
}
[data-testid="stSidebar"] button {
    background-color: #252A38 !important;
    border: 1px solid #3B4254 !important;
    color: #FFFFFF !important;
}

.login-left-panel {
    background: linear-gradient(160deg, #1E296B 0%, #151D52 100%);
    border-radius: 20px;
    padding: 3rem 2.5rem;
    min-height: 540px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border-radius: 16px !important;
    border: 1px solid #CBD5E1 !important;
}
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] h1,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] h2,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] h3,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] h4,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] label,
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] span {
    color: #0F172A !important;
}

[data-testid="stAppViewContainer"] input,
[data-testid="stAppViewContainer"] textarea,
[data-testid="stAppViewContainer"] [data-baseweb="select"] > div,
[data-testid="stAppViewContainer"] [data-baseweb="input"] > div {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1.5px solid #94A3B8 !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
}
[data-testid="stAppViewContainer"] input::placeholder,
[data-testid="stAppViewContainer"] textarea::placeholder {
    color: #334155 !important;
    -webkit-text-fill-color: #334155 !important;
    opacity: 1 !important;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: #F8FAFC !important;
    color: #0F172A !important;
    border: 1.5px dashed #1D63DC !important;
}
[data-testid="stFileUploaderDropzone"] * {
    color: #0F172A !important;
}

.stButton>button[kind="primary"], [data-testid="stFormSubmitButton"]>button {
    background-color: #1D63DC !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.2rem !important;
    font-weight: 600 !important;
}
.stButton>button[kind="primary"] p, [data-testid="stFormSubmitButton"]>button p {
    color: #FFFFFF !important;
}
.stButton>button[kind="secondary"] {
    background-color: #FFFFFF !important;
    color: #1D63DC !important;
    border: 1.5px solid #1D63DC !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stButton>button[kind="secondary"] p {
    color: #1D63DC !important;
}
</style>
""",
    unsafe_allow_html=True,
)


MARGIN_PRESETS = {
    "3-4-3-3 cm (Atas 3, Kiri 4, Bawah 3, Kanan 3)": (3, 4, 3, 3),
    "3-3-3-3 cm (Rata Semua Sisi)": (3, 3, 3, 3),
    "2,54-2,54-2,54-2,54 cm (Standar Word 1 Inci)": (2.54, 2.54, 2.54, 2.54),
}

AI_PROVIDERS = {
    "Google Gemini": {
        "code": "gemini",
        "secret_name": "GEMINI_API_KEY",
        "placeholder": "Tempel API Key Gemini (AIza...)...",
        "help_text": "Ambil kunci di Google AI Studio.",
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
        ],
        "custom_placeholder": "Contoh: gemini-2.5-flash",
    },
    "Anthropic Claude AI": {
        "code": "claude",
        "secret_name": "ANTHROPIC_API_KEY",
        "placeholder": "Tempel API Key Claude (sk-ant-...)...",
        "help_text": "Ambil kunci di Anthropic Console.",
        "models": [
            "claude-sonnet-4-5",
            "claude-sonnet-4-20250514",
            "claude-opus-4-20250514",
            "claude-haiku-4-5",
        ],
        "custom_placeholder": "Contoh: claude-sonnet-4-5",
    },
    "OpenAI ChatGPT": {
        "code": "openai",
        "secret_name": "OPENAI_API_KEY",
        "placeholder": "Tempel API Key OpenAI (sk-...)...",
        "help_text": "Ambil kunci di OpenAI Platform.",
        "models": [
            "gpt-4o-mini",
            "gpt-4o",
            "gpt-4.1-mini",
            "gpt-4.1",
        ],
        "custom_placeholder": "Contoh: gpt-4o-mini",
    },
}

CUSTOM_MODEL_LABEL = "Model Kustom (ketik sendiri)"


def validasi_email(email: str) -> bool:
    pola = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pola, email.strip()))


def normalisasi_mime(mime_type: str, filename: str) -> str:
    nama_kecil = filename.lower()
    if nama_kecil.endswith(".pdf"):
        return "application/pdf"
    if nama_kecil.endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    if nama_kecil.endswith(".png"):
        return "image/png"
    if mime_type == "image/jpg":
        return "image/jpeg"
    return mime_type or "application/octet-stream"


def ekstrak_teks_docx(file_obj) -> str:
    doc_ref = Document(file_obj)
    bagian = [p.text.strip() for p in doc_ref.paragraphs if p.text.strip()]
    for table in doc_ref.tables:
        for row in table.rows:
            sel_teks = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if sel_teks:
                bagian.append(sel_teks)
    return "\n".join(bagian)[:8000]


def ekstrak_teks_pdf(raw_bytes: bytes) -> str:
    try:
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(raw_bytes))
        halaman = []
        for page in reader.pages[:15]:
            teks = (page.extract_text() or "").strip()
            if teks:
                halaman.append(teks)
        return "\n\n".join(halaman)[:8000]
    except Exception:
        return ""


def ambil_api_key_server(secret_name: str) -> str:
    try:
        key_secret = st.secrets.get(secret_name, "")
        if key_secret:
            return str(key_secret).strip()
    except Exception:
        pass
    return os.environ.get(secret_name, "").strip()


def generate_dengan_ai(
    provider_label: str,
    api_key: str,
    model_name: str,
    prompt_teks: str,
    attachment_bytes: bytes | None = None,
    attachment_mime: str | None = None,
    attachment_name: str | None = None,
) -> str:
    if provider_label == "Google Gemini":
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        konten = [prompt_teks]
        if attachment_bytes and attachment_mime:
            konten.append(
                types.Part.from_bytes(
                    data=attachment_bytes,
                    mime_type=attachment_mime,
                )
            )
        res = client.models.generate_content(
            model=model_name,
            contents=konten,
        )
        return (res.text or "").strip()

    if provider_label == "Anthropic Claude AI":
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        content_blocks = []
        if attachment_bytes and attachment_mime:
            data_b64 = base64.standard_b64encode(attachment_bytes).decode("utf-8")
            if attachment_mime == "application/pdf":
                content_blocks.append(
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": data_b64,
                        },
                    }
                )
            elif attachment_mime.startswith("image/"):
                content_blocks.append(
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": attachment_mime,
                            "data": data_b64,
                        },
                    }
                )
        content_blocks.append({"type": "text", "text": prompt_teks})
        message = client.messages.create(
            model=model_name,
            max_tokens=8192,
            messages=[{"role": "user", "content": content_blocks}],
        )
        potongan = [
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ]
        return "".join(potongan).strip()

    if provider_label == "OpenAI ChatGPT":
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        content_blocks = [{"type": "text", "text": prompt_teks}]
        if attachment_bytes and attachment_mime:
            data_b64 = base64.standard_b64encode(attachment_bytes).decode("utf-8")
            if attachment_mime.startswith("image/"):
                content_blocks.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{attachment_mime};base64,{data_b64}"},
                    }
                )
            elif attachment_mime == "application/pdf":
                content_blocks.append(
                    {
                        "type": "file",
                        "file": {
                            "filename": attachment_name or "pedoman.pdf",
                            "file_data": f"data:application/pdf;base64,{data_b64}",
                        },
                    }
                )
        resp = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": content_blocks}],
        )
        isi = resp.choices[0].message.content if resp.choices else ""
        return (isi or "").strip()

    raise ValueError(f"Provider tidak dikenali: {provider_label}")


def tambah_teks_berformat(paragraf, teks: str, font_name: str, font_size: int) -> None:
    """Konversi markup bold sederhana (**teks**) ke run bold di Word."""
    potongan = re.split(r"(\*\*.*?\*\*)", teks)
    for bagian in potongan:
        if not bagian:
            continue
        is_bold = bagian.startswith("**") and bagian.endswith("**") and len(bagian) > 4
        isi = bagian[2:-2] if is_bold else bagian
        run = paragraf.add_run(isi)
        run.bold = is_bold
        run.font.name = font_name
        run.font.size = Pt(font_size)


def buat_dokumen_word(
    judul: str,
    hasil_teks: str,
    font_name: str,
    font_size: int,
    margin_cm: tuple[float, float, float, float],
) -> BytesIO:
    doc = Document()
    style_normal = doc.styles["Normal"]
    style_normal.font.name = font_name
    style_normal.font.size = Pt(font_size)

    atas, kiri, bawah, kanan = margin_cm
    for section in doc.sections:
        section.top_margin = Cm(atas)
        section.left_margin = Cm(kiri)
        section.bottom_margin = Cm(bawah)
        section.right_margin = Cm(kanan)

    judul_p = doc.add_heading(judul.strip().upper(), level=1)
    for run in judul_p.runs:
        run.font.name = font_name

    for raw_line in hasil_teks.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("### "):
            h = doc.add_heading(line[4:].strip(), level=3)
            for run in h.runs:
                run.font.name = font_name
        elif line.startswith("## "):
            h = doc.add_heading(line[3:].strip(), level=2)
            for run in h.runs:
                run.font.name = font_name
        elif line.startswith("# "):
            h = doc.add_heading(line[2:].strip(), level=1)
            for run in h.runs:
                run.font.name = font_name
        elif line.startswith(("- ", "* ")):
            p = doc.add_paragraph(style="List Bullet")
            tambah_teks_berformat(p, line[2:].strip(), font_name, font_size)
        else:
            p = doc.add_paragraph()
            tambah_teks_berformat(p, line, font_name, font_size)

    buf_word = BytesIO()
    doc.save(buf_word)
    buf_word.seek(0)
    return buf_word


# Inisialisasi Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_email = ""
    st.session_state.nama_user = ""
    st.session_state.instansi_user = "Pengguna Umum"

if "selected_doc" not in st.session_state:
    st.session_state.selected_doc = "Laporan Praktikum Reguler"

if "menu_aktif" not in st.session_state:
    st.session_state.menu_aktif = "Dasbor"


# ======================
# HALAMAN LOGIN (UMUM)
# ======================
if not st.session_state.logged_in:
    col_kiri_login, col_kanan_login = st.columns([1.15, 1], gap="large")
    with col_kiri_login:
        st.markdown(
            """
        <div class="login-left-panel">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="font-weight: 800; font-size: 1.2rem; color: #FFFFFF;">
                    🎓 <span style="color:#38BDF8;">Zero</span><span style="color:#F87171;">Rev</span>
                </div>
                <span style="background: rgba(255,255,255,0.15); color: #FFFFFF; padding: 0.3rem 0.8rem; border-radius: 20px; font-size: 0.75rem;">
                    ● AKSES UMUM • SEMUA KAMPUS
                </span>
            </div>
            <div style="margin: 2rem 0;">
                <p style="font-size: 0.8rem; letter-spacing: 1px; color: #CBD5E1; margin-bottom: 0.5rem;">
                    STUDIO DOKUMEN & LAPORAN
                </p>
                <h1 style="font-size: 2.2rem; line-height: 1.25; color: #FFFFFF; margin: 0 0 1rem 0;">
                    Struktur rapi, format presisi, minim revisi.
                </h1>
                <p style="font-size: 0.95rem; color: #E2E8F0; line-height: 1.5;">
                    Susun kerangka laporan praktikum, makalah, risalah, dan pengolahan data Excel dengan pilihan AI (Gemini, Claude AI, atau ChatGPT) dalam satu ruang kerja terintegrasi.
                </p>
            </div>
            <div style="background-color: #FFFFFF; border-radius: 14px; padding: 1.2rem; display: flex; align-items: center; gap: 1rem;">
                <div style="font-size: 2.2rem;">📑</div>
                <div>
                    <div style="font-weight: 700; color: #0F172A; font-size: 0.95rem;">
                        Multi-AI & Margin Otomatis 3-4-3-3
                    </div>
                    <div style="font-size: 0.8rem; color: #334155;">
                        Pilih Gemini, Claude AI, atau ChatGPT, lalu langsung unduh file .docx rapi.
                    </div>
                </div>
            </div>
            <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 1.5rem;">
                ZeroRev • Version 2.1
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col_kanan_login:
        st.write("")
        with st.container(border=True):
            st.markdown(
                '<span style="background:#E0E7FF; color:#1E296B; padding:0.3rem 0.8rem; border-radius:20px; font-size:0.75rem; font-weight:700;">● ZEROREV WORKSPACE</span>',
                unsafe_allow_html=True,
            )
            st.markdown("## Selamat datang")
            st.write("Masuk menggunakan email aktif untuk membuka ZeroRev.")
            with st.form("login_form_zerorev"):
                nama_in = st.text_input("Nama Lengkap", placeholder="Contoh: Budi Santoso")
                email_in = st.text_input("Email Aktif", placeholder="Contoh: nama@gmail.com")
                instansi_in = st.text_input(
                    "Asal Kampus / Instansi (Opsional)",
                    placeholder="Contoh: Universitas / Sekolah / Umum",
                )
                sandi_in = st.text_input(
                    "Kata Sandi / Kode Akses",
                    type="password",
                    placeholder="Minimal 4 karakter",
                )
                st.checkbox("Tetap masuk di sesi ini", value=True)
                if st.form_submit_button("Masuk ke ZeroRev →", type="primary", use_container_width=True):
                    if validasi_email(email_in) and len(sandi_in.strip()) >= 4:
                        st.session_state.logged_in = True
                        st.session_state.user_email = email_in.strip()
                        st.session_state.nama_user = (
                            nama_in.strip() if nama_in.strip() else email_in.strip().split("@")[0]
                        )
                        st.session_state.instansi_user = (
                            instansi_in.strip() if instansi_in.strip() else "Pengguna Umum"
                        )
                        st.rerun()
                    else:
                        st.error("Masukkan email yang valid (misal: nama@gmail.com) dan kata sandi minimal 4 karakter.")
    st.stop()


# ======================
# SIDEBAR NAVIGASI & AI
# ======================
with st.sidebar:
    st.markdown(
        """
    <div style="padding: 0.5rem 0 1.2rem 0; border-bottom: 1px solid #262A36; margin-bottom: 1rem;">
        <span style="font-size: 1.4rem; font-weight: 800; color: #38BDF8 !important;">Zero</span><span style="font-size: 1.4rem; font-weight: 800; color: #F87171 !important;">Rev</span>
        <div style="font-size: 0.75rem; color: #94A3B8 !important;">Struktur rapi, minim revisi</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
    st.caption("MENU UTAMA")
    if st.button("📊 Dasbor Penyusunan", use_container_width=True):
        st.session_state.menu_aktif = "Dasbor"
    if st.button("📖 Panduan Format Dokumen", use_container_width=True):
        st.session_state.menu_aktif = "Panduan"

    st.divider()
    st.caption("KONFIGURASI AI")
    provider_aktif = st.selectbox(
        "Pilih Provider AI:",
        list(AI_PROVIDERS.keys()),
        index=0,
    )
    cfg = AI_PROVIDERS[provider_aktif]

    pilihan_model = st.selectbox(
        "Pilih Model:",
        cfg["models"] + [CUSTOM_MODEL_LABEL],
        index=0,
        key=f"model_select_{cfg['code']}",
    )
    if pilihan_model == CUSTOM_MODEL_LABEL:
        model_aktif = st.text_input(
            "Nama Model Kustom:",
            placeholder=cfg["custom_placeholder"],
            key=f"model_custom_{cfg['code']}",
        ).strip()
    else:
        model_aktif = pilihan_model

    server_api_key = ambil_api_key_server(cfg["secret_name"])
    api_key_input = st.text_input(
        f"API Key {provider_aktif}:",
        type="password",
        placeholder=cfg["placeholder"],
        key=f"api_key_input_{cfg['code']}",
    )
    api_key = api_key_input.strip() or server_api_key

    if api_key_input.strip():
        st.caption("✅ Menggunakan API Key manual.")
    elif server_api_key:
        st.caption(f"✅ Menggunakan Secrets server ({cfg['secret_name']}).")
    else:
        st.caption(cfg["help_text"])

    st.divider()
    if st.button("🚪 Keluar Akun", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()


# ======================
# TOPBAR HEADER
# ======================
nama_aman = html.escape(st.session_state.nama_user)
email_aman = html.escape(st.session_state.user_email)
instansi_aman = html.escape(st.session_state.instansi_user)
menu_aman = html.escape(st.session_state.menu_aktif)
provider_aman = html.escape(provider_aktif)
model_aman = html.escape(model_aktif or "(belum diisi)")

st.markdown(
    f"""
<div style="background-color: #FFFFFF; padding: 0.9rem 1.5rem; border-radius: 12px; border: 1px solid #CBD5E1; display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.2rem;">
    <div>
        <strong style="color: #0F172A; font-size: 1rem;">ZeroRev</strong>
        <span style="color: #94A3B8; margin: 0 0.5rem;">|</span>
        <span style="color: #475569; font-size: 0.9rem;">{menu_aman}</span>
    </div>
    <div style="text-align: right;">
        <div style="font-weight: 700; color: #0F172A; font-size: 0.9rem;">👤 {nama_aman}</div>
        <div style="color: #475569; font-size: 0.78rem;">{instansi_aman} • {email_aman}</div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)


# ======================
# MENU PANDUAN
# ======================
if st.session_state.menu_aktif == "Panduan":
    with st.container(border=True):
        st.markdown("### 📖 Panduan Penggunaan & Standar Format Dokumen")
        st.write("- **Pilih Provider AI di Sidebar Kiri:** Mendukung **Google Gemini**, **Anthropic Claude AI**, dan **OpenAI ChatGPT**. Pilih provider, model, lalu tempel API Key yang sesuai.")
        st.write("- **Model Kustom:** Jika provider merilis nama model terbaru atau menghentikan model lama, pilih opsi **Model Kustom (ketik sendiri)** lalu masukkan nama model aktif dari dokumentasi provider.")
        st.write("- **Pilihan Margin Otomatis:** Default **3-4-3-3 cm** (Atas 3 cm, Kiri 4 cm, Bawah 3 cm, Kanan 3 cm), atau sesuaikan dengan ketentuan kampus/instansi.")
        st.write("- **Lampiran Contoh Format:** Unggah file `.docx`, `.pdf`, atau gambar panduan dari dosen/asisten agar susunan bab mengikuti contoh yang diminta.")
        st.write("- **Integrasi Excel / CSV:** Unggah data mentah agar otomatis dihitung statistik deskriptifnya dan dilampirkan sebagai narasi analisis.")
        st.write("- **Keamanan Kunci Server (Opsional):** Pemilik web dapat menyimpan `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, dan/atau `OPENAI_API_KEY` di **Streamlit Cloud → Settings → Secrets** tanpa menulisnya di GitHub.")
    st.stop()


# ======================
# MENU DASBOR
# ======================
st.markdown(
    f"""
<div style="background-color: #EBF5FF; border: 1px solid #BAE0FF; border-radius: 12px; padding: 1.1rem 1.4rem; margin-bottom: 0.8rem; color: #0C4A6E;">
    <strong>ℹ️ KETENTUAN FORMAT DOKUMEN:</strong> Hasil unduhan Word (.docx) otomatis memakai margin pilihanmu (default <strong>3-4-3-3 cm</strong>) dan menyesuaikan lampiran pedoman format yang diunggah.
</div>
<div style="background-color: #ECFDF5; border: 1px solid #A7F3D0; border-radius: 12px; padding: 1.1rem 1.4rem; margin-bottom: 1.2rem; color: #065F46;">
    <strong>✅ STATUS RUANG KERJA: AKTIF & SIAP</strong> — Mesin AI aktif: <strong>{provider_aman}</strong> (<code>{model_aman}</code>).
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div style="background: linear-gradient(90deg, #1D63DC 0%, #2575FC 100%); border-radius: 14px; padding: 1.8rem 2rem; color: #FFFFFF; margin-bottom: 1.5rem;">
    <div style="font-size: 0.9rem; color: #E0F2FE;">Selamat datang</div>
    <h2 style="margin: 0.2rem 0 0.6rem 0; font-size: 1.7rem; color: #FFFFFF;">{nama_aman}</h2>
    <div style="font-size: 0.9rem; color: #E0F2FE;">{instansi_aman} • ZeroRev Studio</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown("### Pilih Jenis Dokumen")
opsi_doc = [
    ("Laporan Praktikum Reguler", "🧪", "Modul mingguan & analisis"),
    ("Laporan Akhir Praktikum", "📘", "Kompilasi seluruh modul"),
    ("Risalah Akhir", "📑", "Ringkasan teknis & simpulan"),
    ("Makalah Ilmiah", "🖋️", "Kajian literatur & pustaka"),
    ("Laporan Analisis Excel", "📊", "Olah statistik & interpretasi"),
]

cols = st.columns(5)
for i, (nama, ikon, desc) in enumerate(opsi_doc):
    with cols[i]:
        st.markdown(
            f"""
        <div style="background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 12px; padding: 1.1rem 0.8rem; text-align: center; margin-bottom: 0.4rem;">
            <div style="font-size: 1.8rem;">{ikon}</div>
            <div style="font-weight: 700; color: #0F172A; font-size: 0.92rem; margin-top: 0.3rem;">{nama}</div>
            <div style="color: #475569; font-size: 0.78rem;">{desc}</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
        if st.button("Pilih Template", key=f"doc_{i}", use_container_width=True):
            st.session_state.selected_doc = nama

st.info(f"📌 Template Dokumen Terpilih: **{st.session_state.selected_doc}**")

c_kiri, c_kanan = st.columns(2, gap="large")
with c_kiri:
    with st.container(border=True):
        st.markdown("### Detail Materi & Tujuan")
        judul = st.text_input(
            "Judul Laporan / Makalah",
            placeholder="Contoh: Analisis Pengendalian Kualitas Statistik...",
        )
        matkul = st.text_input(
            "Mata Kuliah / Topik & Dosen Pembimbing",
            placeholder="Contoh: Statistika Industri - Dr. Andi Wijaya",
        )
        materi = st.text_area(
            "Catatan Percobaan / Rumusan Masalah:",
            height=195,
            placeholder="Contoh: Tujuan laporan ini adalah menghitung distribusi probabilitas diskrit...",
        )

with c_kanan:
    with st.container(border=True):
        st.markdown("### Aturan & Lampiran Format")
        f1, f2 = st.columns(2)
        font_name = f1.selectbox("Jenis Huruf (Font):", ["Times New Roman", "Arial", "Calibri"])
        font_size = int(f2.number_input("Ukuran Huruf (pt):", 10, 14, 12))
        margin_label = st.selectbox("Pengaturan Margin Kertas:", list(MARGIN_PRESETS.keys()))
        file_format = st.file_uploader(
            "Lampirkan Contoh Format / Pedoman (.docx, .pdf, atau gambar):",
            type=["docx", "pdf", "png", "jpg", "jpeg"],
        )
        aturan = st.text_area(
            "Catatan Tambahan Susunan Bab:",
            height=90,
            placeholder="Contoh: BAB I Pendahuluan, BAB II Landasan Teori, BAB III Pengolahan Data, BAB IV Analisis, BAB V Kesimpulan.",
        )

with st.container(border=True):
    st.markdown("### Lampirkan Data Mentah Excel / CSV (Opsional)")
    file_excel = st.file_uploader(
        "Unggah file data (.xlsx atau .csv)",
        type=["xlsx", "csv"],
    )
    stats_str = "Tidak ada lampiran data Excel."
    df_data = None
    df_stats = None
    if file_excel is not None:
        try:
            df_data = (
                pd.read_csv(file_excel)
                if file_excel.name.lower().endswith(".csv")
                else pd.read_excel(file_excel)
            )
            st.dataframe(df_data.head(), use_container_width=True)
            numeric_cols = df_data.select_dtypes(include="number")
            if not numeric_cols.empty:
                df_stats = numeric_cols.describe().round(2)
            else:
                df_stats = df_data.describe(include="all")
            stats_str = df_stats.to_string()
        except Exception as err:
            st.error(f"File data tidak dapat dibaca: {err}")
            df_data = None
            df_stats = None

st.write("")

if st.button("Susun Draf Laporan & Olah Excel Sekarang", type="primary", use_container_width=True):
    if not api_key:
        st.warning(f"Masukkan API Key {provider_aktif} di sidebar kiri terlebih dahulu.")
    elif not model_aktif:
        st.warning(f"Nama model untuk {provider_aktif} belum diisi.")
    elif not judul.strip():
        st.warning("Isi Judul Laporan terlebih dahulu.")
    else:
        with st.spinner(f"Sedang menyusun draf menggunakan {provider_aktif} ({model_aktif})..."):
            try:
                teks_contoh_format = ""
                lampiran_bytes = None
                lampiran_mime = None
                lampiran_nama = None

                if file_format is not None:
                    nama_lampiran = file_format.name
                    if nama_lampiran.lower().endswith(".docx"):
                        teks_contoh_format = ekstrak_teks_docx(file_format)
                    else:
                        raw_bytes = file_format.getvalue()
                        mime_norm = normalisasi_mime(file_format.type, nama_lampiran)
                        if mime_norm == "application/pdf" and provider_aktif == "OpenAI ChatGPT":
                            teks_pdf = ekstrak_teks_pdf(raw_bytes)
                            if len(teks_pdf.strip()) >= 40:
                                teks_contoh_format = teks_pdf
                            else:
                                lampiran_bytes = raw_bytes
                                lampiran_mime = mime_norm
                                lampiran_nama = nama_lampiran
                        else:
                            lampiran_bytes = raw_bytes
                            lampiran_mime = mime_norm
                            lampiran_nama = nama_lampiran

                prompt_teks = f"""
Anda adalah asisten akademik profesional yang membantu menyusun kerangka dan draf awal dokumen terstruktur.
Buatkan draf {st.session_state.selected_doc} berjudul '{judul.strip()}' untuk mata kuliah/topik {matkul.strip()}.
Catatan Materi & Tujuan: {materi.strip()}.
Instruksi Tambahan Susunan Bab: {aturan.strip()}.
Referensi Teks Contoh Format: {teks_contoh_format}.
Data Statistik Excel: {stats_str}.

Instruksi Penting:
1. Ikuti persis struktur bab, subbab, dan gaya penulisan dari contoh format yang dilampirkan.
2. Jika ada data statistik Excel, buat narasi analisis berdasarkan nilai rata-rata, minimum, dan maksimum.
3. Gunakan bahasa Indonesia akademik baku yang rapi dan siap disunting kembali.
"""
                hasil = generate_dengan_ai(
                    provider_label=provider_aktif,
                    api_key=api_key,
                    model_name=model_aktif,
                    prompt_teks=prompt_teks,
                    attachment_bytes=lampiran_bytes,
                    attachment_mime=lampiran_mime,
                    attachment_name=lampiran_nama,
                )

                if not hasil:
                    st.warning("Model mengembalikan respons kosong. Coba ulangi atau ganti model.")
                else:
                    st.success(f"Draf dokumen berhasil disusun menggunakan {provider_aktif} ({model_aktif})!")
                    with st.expander("Lihat Pratinjau Draf Lengkap", expanded=True):
                        st.markdown(hasil)

                    margin_tuple = MARGIN_PRESETS[margin_label]
                    buf_w = buat_dokumen_word(
                        judul=judul,
                        hasil_teks=hasil,
                        font_name=font_name,
                        font_size=font_size,
                        margin_cm=margin_tuple,
                    )

                    nama_file_docx = f"Draf_{st.session_state.selected_doc.replace(' ', '_')}.docx"
                    dl1, dl2 = st.columns(2)
                    dl1.download_button(
                        f"Unduh File Word (.docx) — Margin {margin_label.split(' ')[0]}",
                        buf_w,
                        file_name=nama_file_docx,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                    )
                    if df_data is not None and df_stats is not None:
                        buf_x = BytesIO()
                        with pd.ExcelWriter(buf_x, engine="openpyxl") as writer:
                            df_data.to_excel(writer, sheet_name="Data_Mentah", index=False)
                            df_stats.to_excel(writer, sheet_name="Ringkasan_Statistik")
                        buf_x.seek(0)
                        dl2.download_button(
                            "Unduh Hasil Olah Excel (.xlsx)",
                            buf_x,
                            file_name="Hasil_Olah_Data.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True,
                        )
            except Exception as e:
                st.error(
                    f"Terjadi kesalahan saat memproses dengan {provider_aktif} ({model_aktif}): {e}"
                )
