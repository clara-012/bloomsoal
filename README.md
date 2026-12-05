# BloomSoal: Asisten Pembuat Soal & Evaluasi Otomatis

Aplikasi Streamlit (Tema A) yang mengubah ringkasan materi (teks/PDF) menjadi soal pilihan ganda dan esai
beserta kunci jawaban, pembahasan, level Taksonomi Bloom (C1 sampai C6), dan tingkat kesulitan.

- Pengembang: Gusti Clara Tsunami (NIM 2301100048)
- Model: Gemini API (Opsi 1, API-based) dengan system prompt terstruktur dan parameter temperature
- Antarmuka: Streamlit (sidebar, tabs, columns, spinner, penanganan error)

## Fitur
- Input teks atau PDF (ekstraksi dengan pypdf)
- Atur jumlah soal PG/esai, level Bloom, kesulitan, jenjang, bahasa, dan temperature
- Keluaran JSON tervalidasi (soal cacat otomatis dibuang, satu kali ulang bila JSON rusak)
- Unduh soal + kunci (.md), lembar soal saja (.md), dan data mentah (.json)

## Menjalankan secara lokal
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # lalu isi GEMINI_API_KEY
streamlit run app.py
```
API key gratis dapat dibuat di Google AI Studio. Key tidak pernah ditulis di kode: gunakan `st.secrets` atau `.env`.

## Deployment (Streamlit Community Cloud)
1. Push proyek ke repositori GitHub (pastikan `.env` dan `secrets.toml` tidak ikut: sudah ada di `.gitignore`).
2. Buka share.streamlit.io, pilih repositori, branch, dan file utama `app.py`.
3. Di Advanced settings > Secrets, isi `GEMINI_API_KEY = "..."`.
4. Klik Deploy dan salin URL aplikasi untuk dikumpulkan.

## Struktur
```
app.py            antarmuka Streamlit
generator.py      prompt, panggilan Gemini, validasi JSON, ekspor
styles.py         CSS dan elemen hero
make_icons.py     pembuat favicon/ikon (PNG, ICO)
assets/           favicon.png, favicon.ico, icon-192/512.png, apple-touch-icon.png
.streamlit/       config.toml (tema), secrets.toml.example
```

## Keterbatasan
Soal dibuat AI sehingga dapat keliru atau berhalusinasi, dan materi dipotong pada 18.000 karakter.
Guru tetap perlu meninjau soal dan kunci sebelum dipakai.
