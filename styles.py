"""Gaya visual BloomSoal: palet tinta-laguna dengan tangga Bloom sebagai elemen khas."""

BLOOM_COLORS = {
    "C1": "#5B7DB1",
    "C2": "#3E8E9A",
    "C3": "#2F8F6B",
    "C4": "#B58B2A",
    "C5": "#C0662E",
    "C6": "#8A4F9E",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --ink: #1B2A49;
  --ink-soft: #4A5876;
  --lagoon: #0F766E;
  --lagoon-deep: #0B5A54;
  --paper: #F6F8FB;
  --card: #FFFFFF;
  --line: #D9E0EA;
  --gold: #C99A2E;
}

.stApp { background: var(--paper); font-family: 'Plus Jakarta Sans', system-ui, sans-serif; color: var(--ink); }
.stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button, .stApp [data-baseweb] {
  font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
}
[data-testid="stIconMaterial"], .material-symbols-rounded { font-family: 'Material Symbols Rounded' !important; }
h1, h2, h3 { font-family: 'Newsreader', Georgia, serif !important; color: var(--ink); letter-spacing: -0.01em; }
h2, h3 { font-weight: 600; }

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1120px; padding-top: 2.2rem; padding-bottom: 4rem; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid var(--line); }
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 { font-size: 1.15rem; }
.side-brand { display: flex; align-items: center; gap: .7rem; margin-bottom: .4rem; }
.side-brand img { width: 40px; height: 40px; border-radius: 10px; }
.side-brand b { font-family: 'Newsreader', Georgia, serif; font-size: 1.35rem; color: var(--ink); }
.side-note { font-size: .8rem; color: var(--ink-soft); line-height: 1.5; }

/* ---------- hero ---------- */
.hero { display: grid; grid-template-columns: 1.15fr .85fr; gap: 2.5rem; align-items: end;
        padding: 1.2rem 0 2.2rem; border-bottom: 1px solid var(--line); margin-bottom: 1.8rem; }
.hero h1 { font-size: clamp(2rem, 4.2vw, 3.1rem); line-height: 1.08; margin: 0 0 1rem; font-weight: 600; }
.hero p { font-size: 1.02rem; line-height: 1.65; color: var(--ink-soft); max-width: 46ch; margin: 0; }

.ladder { display: flex; align-items: flex-end; gap: 6px; height: 190px; }
.step { flex: 1; border-radius: 10px 10px 4px 4px; background: var(--c); color: #fff; padding: .55rem .4rem;
        display: flex; flex-direction: column; justify-content: flex-start; gap: 2px;
        transform-origin: bottom; animation: rise .7s cubic-bezier(.2,.8,.2,1) both; animation-delay: var(--d); }
.step b { font-size: .8rem; font-weight: 700; }
.step span { font-size: .66rem; line-height: 1.2; opacity: .92; }
@keyframes rise { from { transform: scaleY(.15); opacity: 0; } to { transform: scaleY(1); opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .step { animation: none; } }
@media (max-width: 820px) { .hero { grid-template-columns: 1fr; gap: 1.6rem; } .ladder { height: 150px; } }

/* ---------- input & tombol ---------- */
.stTextArea textarea { border-radius: 12px; border: 1px solid var(--line); background: #fff; line-height: 1.6; }
.stTextArea textarea:focus { border-color: var(--lagoon); box-shadow: 0 0 0 1px var(--lagoon); }
.stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 600; padding: .6rem 1.1rem; border: 1px solid var(--line); }
.stButton > button[kind="primary"] { background: var(--lagoon); border-color: var(--lagoon); color: #fff; }
.stButton > button[kind="primary"]:hover { background: var(--lagoon-deep); border-color: var(--lagoon-deep); }
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible { outline: 3px solid rgba(15,118,110,.35); outline-offset: 2px; }
.stTabs [data-baseweb="tab-list"] { gap: 1.4rem; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { padding: .7rem .1rem; font-weight: 600; }

/* ---------- hasil ---------- */
[data-testid="stMetric"] { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: .9rem 1.1rem; }
[data-testid="stMetricValue"] { font-family: 'Newsreader', Georgia, serif; font-size: 2rem; }
[data-testid="stMetricLabel"] p { color: var(--ink-soft); font-size: .82rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; border-color: var(--line); background: var(--card); }
.q-meta { display: flex; flex-wrap: wrap; align-items: center; gap: .6rem; margin-bottom: .5rem; font-size: .78rem; color: var(--ink-soft); }
.badge { background: var(--c); color: #fff; font-weight: 700; padding: .18rem .6rem; border-radius: 999px; }
.chips { display: flex; flex-wrap: wrap; gap: .5rem; margin: .3rem 0 1.2rem; }
.chip { border: 1.5px solid var(--c); color: var(--c); font-weight: 600; font-size: .8rem; padding: .2rem .7rem; border-radius: 999px; background: #fff; }
.key { display: inline-block; background: #E6F3F1; color: var(--lagoon-deep); font-weight: 700; padding: .1rem .6rem; border-radius: 8px; }
.owner { margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid var(--line); font-size: .85rem; color: var(--ink-soft); line-height: 1.6; }
</style>
"""

LEVELS_META = [
    ("C1", "Mengingat"), ("C2", "Memahami"), ("C3", "Menerapkan"),
    ("C4", "Menganalisis"), ("C5", "Mengevaluasi"), ("C6", "Mencipta"),
]


def hero_html() -> str:
    steps = "".join(
        f'<div class="step" style="--c:{BLOOM_COLORS[k]};--d:{i*90}ms;height:{36 + i*13}%"><b>{k}</b><span>{n}</span></div>'
        for i, (k, n) in enumerate(LEVELS_META)
    )
    return (
        '<div class="hero"><div>'
        "<h1>Dari ringkasan materi menjadi soal yang terukur.</h1>"
        "<p>Tempel materi atau unggah PDF. BloomSoal menyusun soal pilihan ganda dan esai "
        "lengkap dengan kunci jawaban, pembahasan, dan level Taksonomi Bloom.</p></div>"
        f'<div class="ladder" role="img" aria-label="Enam level Taksonomi Bloom dari C1 sampai C6">{steps}</div></div>'
    )
