"""BloomSoal: asisten pembuat soal & evaluasi otomatis (Tema A) berbasis Gemini API + Streamlit."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from generator import (
    BLOOM_LEVELS,
    DIFFICULTIES,
    GenerationConfig,
    GeneratorError,
    extract_pdf_text,
    generate_questions,
    to_markdown,
)
from styles import BLOOM_COLORS, CSS, hero_html

ASSETS = Path(__file__).parent / "assets"
load_dotenv()

st.set_page_config(
    page_title="BloomSoal | Asisten Pembuat Soal",
    page_icon=str(ASSETS / "favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "BloomSoal: pembuat soal berbasis Taksonomi Bloom. Dikembangkan oleh Gusti Clara Tsunami (2301100048)."},
)
st.logo(str(ASSETS / "icon-512.png"), size="large")
st.markdown(CSS, unsafe_allow_html=True)

SAMPLE = (
    "Basis data relasional menyimpan data dalam tabel yang terdiri dari baris (record) dan kolom (atribut). "
    "Setiap tabel memiliki primary key, yaitu kolom yang nilainya unik dan mengidentifikasi satu baris. "
    "Hubungan antartabel dibuat dengan foreign key, yaitu kolom yang merujuk ke primary key tabel lain, "
    "sehingga data pelanggan dan data pesanan dapat dihubungkan tanpa diulang. Proses normalisasi bertujuan "
    "mengurangi redundansi dan anomali data dengan memecah tabel menjadi bagian-bagian yang lebih kecil: "
    "bentuk normal pertama (1NF) mensyaratkan setiap sel berisi satu nilai atomik, bentuk normal kedua (2NF) "
    "menghilangkan ketergantungan parsial pada primary key, dan bentuk normal ketiga (3NF) menghilangkan "
    "ketergantungan transitif. Bahasa SQL dipakai untuk mengelola data, misalnya SELECT untuk membaca, "
    "INSERT untuk menambah, UPDATE untuk mengubah, dan DELETE untuk menghapus. Perintah JOIN menggabungkan "
    "baris dari dua tabel berdasarkan kecocokan nilai kolom."
)


def get_api_key(typed: str) -> str:
    """Urutan: input pengguna, st.secrets, lalu variabel lingkungan/.env. Tidak ada key di kode."""
    if typed.strip():
        return typed.strip()
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # secrets.toml tidak ada saat lokal
        key = ""
    return key or os.getenv("GEMINI_API_KEY", "")


def use_sample():
    st.session_state["materi"] = SAMPLE


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("## Pengaturan soal")
    jenjang = st.selectbox("Jenjang", ["SMP", "SMA/SMK", "Perguruan tinggi"], index=1)
    topik = st.text_input("Topik atau mata pelajaran", placeholder="Contoh: Basis Data")
    c1, c2 = st.columns(2)
    n_pg = c1.number_input("Pilihan ganda", 0, 20, 5)
    n_esai = c2.number_input("Esai", 0, 10, 2)
    levels = st.multiselect(
        "Level Bloom",
        options=list(BLOOM_LEVELS),
        default=["C1", "C2", "C3", "C4"],
        format_func=lambda k: f"{k} {BLOOM_LEVELS[k]}",
    )
    difficulty = st.selectbox("Tingkat kesulitan", ["Campuran", *DIFFICULTIES])
    language = st.selectbox("Bahasa soal", ["Bahasa Indonesia", "English"])

    with st.expander("Pengaturan model (lanjutan)", icon=":material/tune:"):
        default_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
        model_opts = list(dict.fromkeys([default_model, "gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-latest"]))
        model = st.selectbox("Model Gemini", model_opts)
        temperature = st.slider(
            "Temperature", 0.0, 1.0, 0.6, 0.1,
            help="Rendah: soal konsisten dan aman. Tinggi: soal lebih bervariasi.",
        )
        typed_key = st.text_input("API key (opsional)", type="password", help="Dipakai hanya untuk sesi ini. Tidak disimpan.")

    st.markdown(
        '<p class="side-note">Soal dibuat oleh AI dan dapat memuat kekeliruan. '
        "Tinjau setiap soal dan kuncinya sebelum dipakai di kelas.</p>",
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------ hero & input
st.markdown(hero_html(), unsafe_allow_html=True)

st.markdown("### Materi pelajaran")
tab_text, tab_pdf = st.tabs([":material/edit_note: Tulis atau tempel", ":material/upload_file: Unggah PDF"])

materi_text = ""
with tab_text:
    st.text_area(
        "Ringkasan materi",
        key="materi",
        height=230,
        placeholder="Tempel ringkasan materi di sini (minimal 80 karakter).",
        label_visibility="collapsed",
    )
    st.button("Pakai contoh materi", on_click=use_sample, icon=":material/article:")
    materi_text = st.session_state.get("materi", "")

pdf_text = ""
with tab_pdf:
    pdf = st.file_uploader("PDF materi", type=["pdf"], label_visibility="collapsed", help="PDF berbasis teks, bukan hasil pindai.")
    if pdf is not None:
        try:
            pdf_text = extract_pdf_text(pdf)
            st.success(f"Teks terbaca: {len(pdf_text):,} karakter.".replace(",", "."), icon=":material/check_circle:")
        except GeneratorError as err:
            st.error(str(err), icon=":material/error:")

source = pdf_text or materi_text  # PDF diutamakan jika ada
go = st.button("Buat soal", type="primary", icon=":material/auto_awesome:", width="stretch")

if go:
    cfg = GenerationConfig(
        n_pg=int(n_pg), n_esai=int(n_esai), levels=levels, difficulty=difficulty,
        jenjang=jenjang, topik=topik, language=language, temperature=temperature, model=model,
    )
    if not source.strip():
        st.error("Materi masih kosong. Tulis materi atau unggah PDF terlebih dahulu.", icon=":material/error:")
    else:
        try:
            with st.spinner("Menyusun soal dan pembahasan. Ini bisa memakan waktu hingga satu menit."):
                result, truncated = generate_questions(source, cfg, get_api_key(typed_key))
            st.session_state.update(result=result, cfg=cfg, truncated=truncated)
        except GeneratorError as err:
            st.error(str(err), icon=":material/error:")
            if err.detail:
                with st.expander("Detail teknis", icon=":material/bug_report:"):
                    st.code(err.detail, language=None)
        except Exception as err:
            st.error("Terjadi kendala tak terduga. Coba lagi beberapa saat.", icon=":material/error:")
            with st.expander("Detail teknis", icon=":material/bug_report:"):
                st.code(f"{type(err).__name__}: {err}"[:700], language=None)


# ------------------------------------------------------------------ hasil
def render_question(q: dict) -> None:
    with st.container(border=True):
        tipe = "Pilihan ganda" if q["tipe"] == "pilihan_ganda" else "Esai"
        st.markdown(
            f'<div class="q-meta"><span class="badge" style="--c:{BLOOM_COLORS[q["level_bloom"]]}">'
            f'{q["level_bloom"]} {BLOOM_LEVELS[q["level_bloom"]]}</span>'
            f'<span>{q["kesulitan"]}</span><span>{tipe}</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"**{q['nomor']}.** {q['pertanyaan']}")
        if q["tipe"] == "pilihan_ganda":
            for k in "ABCD":
                st.markdown(f"**{k}.** {q['opsi'][k]}")


result = st.session_state.get("result")
if result:
    cfg: GenerationConfig = st.session_state["cfg"]
    soal = result["soal"]
    if st.session_state.get("truncated"):
        st.warning("Materi sangat panjang, jadi hanya bagian awalnya yang dipakai untuk menyusun soal.", icon=":material/info:")

    st.markdown(f"## {result['judul_materi']}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total soal", len(soal))
    m2.metric("Pilihan ganda", sum(q["tipe"] == "pilihan_ganda" for q in soal))
    m3.metric("Esai", sum(q["tipe"] == "esai" for q in soal))
    used = sorted({q["level_bloom"] for q in soal})
    m4.metric("Level Bloom", len(used))
    st.markdown(
        '<div class="chips">'
        + "".join(
            f'<span class="chip" style="--c:{BLOOM_COLORS[k]}">{k} {BLOOM_LEVELS[k]}: {sum(q["level_bloom"] == k for q in soal)}</span>'
            for k in used
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    t_soal, t_kunci, t_unduh = st.tabs([":material/quiz: Soal", ":material/key: Kunci dan pembahasan", ":material/download: Unduh"])
    with t_soal:
        for q in soal:
            render_question(q)
    with t_kunci:
        for q in soal:
            with st.container(border=True):
                if q["tipe"] == "pilihan_ganda":
                    st.markdown(f"**{q['nomor']}.** Kunci: <span class='key'>{q['kunci']}</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"**{q['nomor']}.** Jawaban ideal")
                    st.markdown(q["kunci"])
                    if q.get("rubrik"):
                        st.markdown(f"**Rubrik:** {q['rubrik']}")
                if q["pembahasan"]:
                    st.markdown(f"**Pembahasan:** {q['pembahasan']}")
    with t_unduh:
        stamp = datetime.now().strftime("%Y%m%d-%H%M")
        d1, d2, d3 = st.columns(3)
        d1.download_button("Soal dan kunci (.md)", to_markdown(result, cfg, True), f"bloomsoal-{stamp}.md", "text/markdown", icon=":material/description:", width="stretch")
        d2.download_button("Lembar soal saja (.md)", to_markdown(result, cfg, False), f"bloomsoal-lembar-{stamp}.md", "text/markdown", icon=":material/assignment:", width="stretch")
        d3.download_button("Data mentah (.json)", json.dumps(result, ensure_ascii=False, indent=2), f"bloomsoal-{stamp}.json", "application/json", icon=":material/data_object:", width="stretch")

st.markdown(
    '<div class="owner">Dikembangkan oleh <b>Gusti Clara Tsunami</b>, NIM 2301100048.<br>'
    "Dibangun dengan Streamlit dan Gemini API untuk tugas Pertemuan 11: AI Generatif pada bidang pendidikan.</div>",
    unsafe_allow_html=True,
)
