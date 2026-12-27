import io
import os
from typing import List, Optional, Tuple

import streamlit as st
from docx import Document
from docx.shared import Cm
from pypdf import PdfReader

# =========================================================
# 1. KONFIGURASI HALAMAN & SESSION STATE
# =========================================================
st.set_page_config(
    page_title="ZeroRev | Studio Penyusunan Dokumen",
    page_icon="📄",
    layout="wide",
)

TEMPLATE_OPTIONS: List[Tuple[str, str]] = [
    ("Laporan Praktikum Reguler", "Model mingguan & analisis"),
    ("Laporan Akhir Praktikum", "Kompilasi seluruh modul"),
    ("Risalah Akhir", "Ringkasan teknis & simpulan"),
    ("Makalah Ilmiah", "Kajian literatur & pustaka"),
    ("Laporan Analisis Excel", "Olah statistik & interpretasi"),
]

PROVIDER_MODELS = {
    "Google Gemini": ["gemini-2.5-flash", "gemini-2.5-pro"],
    "Anthropic Claude": ["claude-sonnet-4-5", "claude-haiku-4-5"],
    "OpenAI ChatGPT": ["gpt-4.1-mini", "gpt-4.1"],
}

DEFAULT_PROFILE = {
    "nama": "Yolandha",
    "institusi": "Institut Teknologi Garut",
    "nim_email": "2503009@itg.ac.id",
}


def init_state() -> None:
    if "selected_template" not in st.session_state:
        st.session_state.selected_template = TEMPLATE_OPTIONS[0][0]
    if "used_templates" not in st.session_state:
        st.session_state.used_templates = [st.session_state.selected_template]
    if "just_selected_template" not in st.session_state:
        st.session_state.just_selected_template = st.session_state.selected_template
    if "active_menu" not in st.session_state:
        st.session_state.active_menu = "Dasbor Penyusunan"
    if "generated_draft" not in st.session_state:
        st.session_state.generated_draft = ""


def get_secret_or_env(key: str) -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, "")


def extract_pdf_text(uploaded_files) -> str:
    if not uploaded_files:
        return ""
    chunks = []
    for f in uploaded_files:
        try:
            reader = PdfReader(f)
            pages_text = [p.extract_text() or "" for p in reader.pages]
            chunks.append(f"[{f.name}]\n" + "\n".join(pages_text))
        except Exception as exc:
            chunks.append(f"[{f.name}] Gagal membaca PDF: {exc}")
    return "\n\n".join(chunks)


def build_docx_bytes(title: str, template_name: str, content: str, margins_cm=(3.0, 4.0, 3.0, 3.0)) -> bytes:
    doc = Document()
    top, right, bottom, left = margins_cm
    for section in doc.sections:
        section.top_margin = Cm(top)
        section.right_margin = Cm(right)
        section.bottom_margin = Cm(bottom)
        section.left_margin = Cm(left)

    doc.add_heading(title or template_name, level=1)
    doc.add_paragraph(f"Jenis Dokumen: {template_name}")
    for line in (content or "").splitlines():
        if line.strip():
            doc.add_paragraph(line)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


def generate_with_ai(provider: str, model: str, api_key: str, prompt: str) -> str:
    if not api_key.strip():
        return (
            f"[Mode Draf Lokal] API Key {provider} belum diisi. "
            "Tempelkan API Key di sidebar atau simpan di Streamlit Secrets untuk hasil AI penuh.\n\n"
            f"Ringkasan prompt:\n{prompt[:1200]}"
        )

    if provider == "Google Gemini":
        from google import genai

        client = genai.Client(api_key=api_key.strip())
        resp = client.models.generate_content(model=model, contents=prompt)
        return resp.text or ""

    if provider == "Anthropic Claude":
        import anthropic

        client = anthropic.Anthropic(api_key=api_key.strip())
        msg = client.messages.create(
            model=model,
            max_tokens=3000,
            messages=[{"role": "user", "content": prompt}],
        )
        parts = [block.text for block in msg.content if getattr(block, "type", "") == "text"]
        return "\n".join(parts)

    if provider == "OpenAI ChatGPT":
        from openai import OpenAI

        client = OpenAI(api_key=api_key.strip())
        resp = client.responses.create(model=model, input=prompt)
        return resp.output_text or ""

    return ""


# =========================================================
# 2. CSS ANIMASI KARTU & RIWAYAT PEMAKAIAN
# =========================================================
def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @keyframes activePulse {
            0%   { box-shadow: 0 0 0 0 rgba(29, 99, 220, 0.38); }
            70%  { box-shadow: 0 0 0 12px rgba(29, 99, 220, 0); }
            100% { box-shadow: 0 0 0 0 rgba(29, 99, 220, 0); }
        }

        @keyframes fadeSlideIn {
            from { opacity: 0; transform: translateY(6px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        .zr-hero-banner {
            background: linear-gradient(135deg, #1D63DC 0%, #1448A8 100%);
            color: #FFFFFF;
            padding: 22px 26px;
            border-radius: 14px;
            margin: 12px 0 18px 0;
            animation: fadeSlideIn 0.35s ease-out;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.zr-card-marker) {
            border-radius: 14px;
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.zr-card-marker):hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 26px rgba(15, 23, 42, 0.12);
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.zr-card-active) {
            border: 2px solid #1D63DC !important;
            background: linear-gradient(180deg, #F4F8FF 0%, #FFFFFF 100%);
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:has(.zr-card-pulse) {
            animation: activePulse 1.4s ease-out 1;
        }

        .zr-badge-active {
            display: inline-block;
            font-size: 11px;
            font-weight: 700;
            color: #1D63DC;
            background: #E8F0FE;
            padding: 2px 8px;
            border-radius: 999px;
            margin-bottom: 6px;
        }

        .zr-badge-used {
            display: inline-block;
            font-size: 11px;
            font-weight: 600;
            color: #0F766E;
            background: #CCFBF1;
            padding: 2px 8px;
            border-radius: 999px;
            margin-bottom: 6px;
        }

        .zr-history-strip {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 8px;
            margin: 6px 0 14px 0;
        }

        .zr-chip {
            font-size: 12px;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid #CBD5E1;
            background: #F8FAFC;
            color: #334155;
            transition: all 0.2s ease;
        }

        .zr-chip.is-current {
            border-color: #1D63DC;
            background: #1D63DC;
            color: #FFFFFF;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


init_state()
inject_styles()

# =========================================================
# 3. SIDEBAR: NAVIGASI & KONFIGURASI AI
# =========================================================
with st.sidebar:
    st.markdown("### ZeroRev")
    st.caption("Struktur rapi, minim revisi")

    st.markdown("**MENU UTAMA**")
    if st.button("Dasbor Penyusunan", use_container_width=True):
        st.session_state.active_menu = "Dasbor Penyusunan"
    if st.button("Panduan Format Dokumen", use_container_width=True):
        st.session_state.active_menu = "Panduan Format Dokumen"

    st.divider()
    st.markdown("**KONFIGURASI AI**")

    provider = st.selectbox("Pilih Provider AI:", list(PROVIDER_MODELS.keys()))
    model = st.selectbox("Pilih Model:", PROVIDER_MODELS[provider])

    env_map = {
        "Google Gemini": ("GEMINI_API_KEY", "AIza..."),
        "Anthropic Claude": ("ANTHROPIC_API_KEY", "sk-ant-..."),
        "OpenAI ChatGPT": ("OPENAI_API_KEY", "sk-..."),
    }
    secret_key_name, placeholder_key = env_map[provider]
    default_key = get_secret_or_env(secret_key_name)
    api_key = st.text_input(
        f"API Key {provider}:",
        value=default_key,
        type="password",
        placeholder=f"Tempel API Key ({placeholder_key})",
    )

# =========================================================
# 4. HEADER & STATUS RUANG KERJA
# =========================================================
top_left, top_right = st.columns([3, 2])
with top_left:
    st.markdown("**ZeroRev** | Dasbor")
with top_right:
    st.markdown(
        f"<div style='text-align:right;'><b>{DEFAULT_PROFILE['nama']}</b><br>"
        f"<small>{DEFAULT_PROFILE['institusi']} · {DEFAULT_PROFILE['nim_email']}</small></div>",
        unsafe_allow_html=True,
    )

st.info(
    "**KETENTUAN FORMAT DOKUMEN:** Hasil unduhan Word (.docx) otomatis memakai margin pilihanmu "
    "(default **3-4-3-3 cm**) dan menyesuaikan lampiran pedoman format yang diunggah."
)
st.success(f"**STATUS RUANG KERJA: AKTIF & SIAP** — Mesin AI aktif: **{provider}** (`{model}`).")

st.markdown(
    f"""
    <div class="zr-hero-banner">
        <div style="font-size:13px;opacity:0.9;">Selamat datang</div>
        <div style="font-size:30px;font-weight:700;margin:2px 0;">{DEFAULT_PROFILE['nama']}</div>
        <div style="font-size:14px;opacity:0.92;">{DEFAULT_PROFILE['institusi']} · ZeroRev Studio</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.active_menu == "Panduan Format Dokumen":
    st.subheader("Panduan Format Dokumen")
    st.markdown(
        "- Margin default Word: atas **3 cm**, kanan **4 cm**, bawah **3 cm**, kiri **3 cm**.\n"
        "- Gunakan **Riwayat Jenis Dokumen** di dasbor untuk melacak template yang sudah dipakai pada sesi ini.\n"
        "- API Key dapat ditempel langsung di sidebar atau disimpan pada **Streamlit Secrets**."
    )
    st.stop()

# =========================================================
# 5. PILIH JENIS DOKUMEN (ANIMASI + RIWAYAT PEMAKAIAN)
# =========================================================
header_col, reset_col = st.columns([5, 1])
with header_col:
    st.subheader("Pilih Jenis Dokumen")
with reset_col:
    if st.button("Reset Riwayat", use_container_width=True):
        st.session_state.used_templates = [st.session_state.selected_template]
        st.session_state.just_selected_template = ""
        st.rerun()

chips_html = "".join(
    f'<span class="zr-chip {"is-current" if name == st.session_state.selected_template else ""}">'
    f'{"● " if name == st.session_state.selected_template else "✓ "}{name}</span>'
    for name in st.session_state.used_templates
)
st.markdown(
    f'<div class="zr-history-strip"><strong>Dipakai di sesi ini:</strong>{chips_html}</div>',
    unsafe_allow_html=True,
)

cols = st.columns(len(TEMPLATE_OPTIONS))
for col, (name, desc) in zip(cols, TEMPLATE_OPTIONS):
    is_active = st.session_state.selected_template == name
    was_used = name in st.session_state.used_templates
    should_pulse = is_active and (st.session_state.just_selected_template == name)

    with col:
        with st.container(border=True):
            marker_classes = ["zr-card-marker"]
            if is_active:
                marker_classes.append("zr-card-active")
            if should_pulse:
                marker_classes.append("zr-card-pulse")

            st.markdown(f'<div class="{" ".join(marker_classes)}"></div>', unsafe_allow_html=True)

            if is_active:
                st.markdown('<span class="zr-badge-active">● Sedang Dipakai</span>', unsafe_allow_html=True)
            elif was_used:
                st.markdown('<span class="zr-badge-used">✓ Pernah Dipakai</span>', unsafe_allow_html=True)

            st.markdown(f"**{name}**")
            st.caption(desc)

            btn_label = "Terpilih" if is_active else "Pilih Template"
            if st.button(btn_label, key=f"tpl_{name}", use_container_width=True):
                st.session_state.selected_template = name
                st.session_state.just_selected_template = name
                if name not in st.session_state.used_templates:
                    st.session_state.used_templates.append(name)
                st.rerun()

# =========================================================
# 6. FORM PENYUSUNAN & EKSPOR .DOCX
# =========================================================
st.divider()
st.markdown(f"**Template Dokumen Terpilih:** `{st.session_state.selected_template}`")

doc_title = st.text_input("Judul / Topik Dokumen", placeholder="Contoh: Laporan Modul VIII - Regresi & ANOVA")
notes = st.text_area("Catatan / Instruksi Tambahan", height=130)
uploaded_pdfs = st.file_uploader("Unggah Lampiran PDF (opsional)", type=["pdf"], accept_multiple_files=True)

if st.button("Susun Draf Dokumen", type="primary"):
    pdf_context = extract_pdf_text(uploaded_pdfs)
    prompt = (
        f"Susun {st.session_state.selected_template} berbahasa Indonesia yang rapi dan akademis.\n"
        f"Judul: {doc_title or st.session_state.selected_template}\n"
        f"Catatan: {notes}\n"
        f"Konteks PDF:\n{pdf_context[:8000]}"
    )
    with st.spinner("Menyusun draf..."):
        st.session_state.generated_draft = generate_with_ai(provider, model, api_key, prompt)

if st.session_state.generated_draft:
    st.markdown("### Pratinjau Draf")
    st.write(st.session_state.generated_draft)

    docx_bytes = build_docx_bytes(
        title=doc_title or st.session_state.selected_template,
        template_name=st.session_state.selected_template,
        content=st.session_state.generated_draft,
    )
    st.download_button(
        label="Unduh Hasil (.docx)",
        data=docx_bytes,
        file_name="ZeroRev_Draft.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
