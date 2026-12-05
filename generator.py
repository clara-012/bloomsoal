"""Logika inti BloomSoal: prompt, pemanggilan LLM (Gemini API), validasi hasil, dan ekspor.

Dipisahkan dari app.py agar mudah diuji dan dijelaskan di laporan.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime

BLOOM_LEVELS = {
    "C1": "Mengingat",
    "C2": "Memahami",
    "C3": "Menerapkan",
    "C4": "Menganalisis",
    "C5": "Mengevaluasi",
    "C6": "Mencipta",
}
DIFFICULTIES = ["Mudah", "Sedang", "Sulit"]
MAX_CHARS = 18000  # batas karakter materi yang dikirim ke model (menghemat token)
MIN_CHARS = 80
FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-latest"]


class GeneratorError(Exception):
    """Galat yang pesannya aman ditampilkan langsung ke pengguna.

    `detail` berisi pesan teknis asli dari API (tanpa key) untuk membantu pelacakan.
    """

    def __init__(self, message: str, detail: str = ""):
        super().__init__(message)
        self.detail = detail


@dataclass
class GenerationConfig:
    n_pg: int = 5
    n_esai: int = 2
    levels: list[str] = field(default_factory=lambda: ["C1", "C2", "C3", "C4"])
    difficulty: str = "Campuran"
    jenjang: str = "SMA/SMK"
    topik: str = ""
    language: str = "Bahasa Indonesia"
    temperature: float = 0.6
    model: str = "gemini-3.5-flash"


# ---------------------------------------------------------------- prompt
SYSTEM_PROMPT = """Kamu adalah perancang asesmen pendidikan berpengalaman yang menyusun soal berdasarkan Taksonomi Bloom revisi (C1 Mengingat sampai C6 Mencipta).

Aturan wajib:
1. Gunakan HANYA informasi dari materi yang diberikan. Jangan menambah fakta di luar materi.
2. Setiap soal harus memiliki satu level Bloom dan satu tingkat kesulitan (Mudah, Sedang, atau Sulit).
3. Pilihan ganda: tepat 4 opsi (A, B, C, D), tepat satu jawaban benar, pengecoh masuk akal dan tidak saling tumpang tindih. Sebarkan posisi kunci jawaban secara merata.
4. Esai: sertakan jawaban ideal singkat dan rubrik penilaian ringkas (poin yang harus ada).
5. Setiap soal wajib punya pembahasan singkat yang menjelaskan mengapa jawabannya benar.
6. Sesuaikan bahasa dan kedalaman dengan jenjang yang diminta.
7. Balas HANYA dengan JSON valid, tanpa teks pembuka, penutup, atau pagar markdown.

Skema JSON:
{
  "judul_materi": "string",
  "soal": [
    {
      "tipe": "pilihan_ganda" | "esai",
      "pertanyaan": "string",
      "opsi": {"A": "string", "B": "string", "C": "string", "D": "string"},
      "kunci": "A|B|C|D untuk pilihan ganda, jawaban ideal untuk esai",
      "pembahasan": "string",
      "rubrik": "string (hanya untuk esai)",
      "level_bloom": "C1|C2|C3|C4|C5|C6",
      "kesulitan": "Mudah|Sedang|Sulit"
    }
  ]
}
Untuk soal esai, hilangkan kunci "opsi"."""


def build_user_prompt(materi: str, cfg: GenerationConfig) -> str:
    levels = ", ".join(f"{k} ({BLOOM_LEVELS[k]})" for k in cfg.levels)
    diff = (
        "campuran Mudah, Sedang, dan Sulit secara proporsional"
        if cfg.difficulty == "Campuran"
        else f"semuanya {cfg.difficulty}"
    )
    topik = f"Topik/mata pelajaran: {cfg.topik}\n" if cfg.topik.strip() else ""
    return (
        f"{topik}Jenjang peserta didik: {cfg.jenjang}\n"
        f"Bahasa soal: {cfg.language}\n"
        f"Jumlah soal pilihan ganda: {cfg.n_pg}\n"
        f"Jumlah soal esai: {cfg.n_esai}\n"
        f"Level Bloom yang boleh dipakai (sebarkan merata): {levels}\n"
        f"Tingkat kesulitan: {diff}\n\n"
        "=== MATERI ===\n"
        f"{materi}\n"
        "=== AKHIR MATERI ===\n\n"
        "Buat soal sesuai spesifikasi di atas dan balas dengan JSON sesuai skema."
    )


# ---------------------------------------------------------------- input
def prepare_material(text: str) -> tuple[str, bool]:
    """Bersihkan materi, kembalikan (teks, apakah_dipotong)."""
    text = re.sub(r"[ \t]+", " ", text or "")
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < MIN_CHARS:
        raise GeneratorError(
            f"Materi terlalu pendek. Tulis atau unggah minimal {MIN_CHARS} karakter agar soal bisa disusun."
        )
    if len(text) > MAX_CHARS:
        return text[:MAX_CHARS], True
    return text, False


def extract_pdf_text(file) -> str:
    """Ekstrak teks dari PDF yang diunggah (objek file-like)."""
    try:
        from pypdf import PdfReader

        reader = PdfReader(file)
        pages = [(p.extract_text() or "") for p in reader.pages]
    except Exception as exc:  # PDF rusak / terenkripsi
        raise GeneratorError("PDF tidak dapat dibaca. Pastikan file tidak terkunci atau rusak.") from exc
    text = "\n\n".join(pages).strip()
    if not text:
        raise GeneratorError(
            "PDF tidak berisi teks yang bisa diambil (kemungkinan hasil pindai). Gunakan PDF berbasis teks atau tempel materinya."
        )
    return text


# ---------------------------------------------------------------- LLM
def _call_gemini(api_key: str, system: str, user: str, model: str, temperature: float) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1beta"))

    def run(with_temperature: bool) -> str:
        kwargs = dict(system_instruction=system, response_mime_type="application/json")
        if with_temperature:
            kwargs["temperature"] = temperature
        resp = client.models.generate_content(
            model=model, contents=user, config=types.GenerateContentConfig(**kwargs)
        )
        return resp.text or ""

    try:
        return run(True)
    except Exception as exc:
        # Beberapa model terbaru mengabaikan/menolak parameter temperature: ulangi tanpa itu.
        if "temperature" in str(exc).lower():
            return run(False)
        raise


def _is_not_found(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "404" in msg or "not_found" in msg or "is not found" in msg


def _call_with_fallback(api_key: str, system: str, user: str, model: str, temperature: float) -> str:
    """Coba model pilihan dulu; jika 404 (model tak tersedia), lanjut ke model cadangan."""
    candidates = [model] + [m for m in FALLBACK_MODELS if m != model]
    last: Exception | None = None
    for m in candidates:
        try:
            return _call_gemini(api_key, system, user, m, temperature)
        except Exception as exc:
            last = exc
            if not _is_not_found(exc):
                raise
    raise last  # type: ignore[misc]


def _friendly_api_error(exc: Exception) -> GeneratorError:
    raw = str(exc)
    msg = raw.lower()
    if "api key not valid" in msg or "api_key_invalid" in msg or "unauthenticated" in msg or " 401" in msg or "permission_denied" in msg or " 403" in msg:
        text = "API key ditolak. Periksa kembali key-nya, atau buat key baru di Google AI Studio."
    elif "429" in msg or "resource_exhausted" in msg or "quota" in msg or "rate limit" in msg or "rate_limit" in msg:
        text = "Kuota atau batas laju API tercapai untuk model ini. Tunggu satu menit, atau pilih model lain di pengaturan lanjutan."
    elif "404" in msg or "not_found" in msg or "is not found" in msg:
        text = "Model tidak tersedia untuk key ini. Pilih model lain di pengaturan lanjutan."
    elif "503" in msg or "overloaded" in msg or "unavailable" in msg or "timeout" in msg or "deadline" in msg:
        text = "Layanan model sedang sibuk. Coba lagi beberapa saat."
    else:
        text = "Model gagal merespons. Lihat detail teknis di bawah, lalu coba model lain di pengaturan lanjutan."
    return GeneratorError(text, raw[:700])


# ---------------------------------------------------------------- validasi
def _strip_fences(raw: str) -> str:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    start, end = raw.find("{"), raw.rfind("}")
    return raw[start : end + 1] if start != -1 and end > start else raw


def parse_and_validate(raw: str) -> dict:
    try:
        data = json.loads(_strip_fences(raw))
    except json.JSONDecodeError as exc:
        raise GeneratorError("Jawaban model bukan JSON yang valid.") from exc

    items = data.get("soal") if isinstance(data, dict) else None
    if not isinstance(items, list) or not items:
        raise GeneratorError("Model tidak mengembalikan daftar soal.")

    clean = []
    for it in items:
        if not isinstance(it, dict) or not str(it.get("pertanyaan", "")).strip():
            continue
        tipe = "pilihan_ganda" if str(it.get("tipe", "")).startswith("pilihan") else "esai"
        level = str(it.get("level_bloom", "C2")).upper().strip()
        if level not in BLOOM_LEVELS:
            level = "C2"
        diff = str(it.get("kesulitan", "Sedang")).capitalize()
        if diff not in DIFFICULTIES:
            diff = "Sedang"
        q = {
            "tipe": tipe,
            "pertanyaan": str(it["pertanyaan"]).strip(),
            "pembahasan": str(it.get("pembahasan", "")).strip(),
            "level_bloom": level,
            "kesulitan": diff,
        }
        if tipe == "pilihan_ganda":
            opsi = it.get("opsi") or {}
            opsi = {k: str(opsi.get(k, "")).strip() for k in "ABCD"}
            kunci = str(it.get("kunci", "")).strip().upper()[:1]
            if not all(opsi.values()) or kunci not in "ABCD" or not kunci:
                continue  # soal cacat dibuang
            q.update(opsi=opsi, kunci=kunci)
        else:
            q.update(kunci=str(it.get("kunci", "")).strip(), rubrik=str(it.get("rubrik", "")).strip())
        clean.append(q)

    if not clean:
        raise GeneratorError("Semua soal dari model tidak lengkap. Coba buat ulang.")
    for i, q in enumerate(clean, 1):
        q["nomor"] = i
    return {"judul_materi": str(data.get("judul_materi", "Materi")).strip() or "Materi", "soal": clean}


def generate_questions(materi: str, cfg: GenerationConfig, api_key: str) -> tuple[dict, bool]:
    """Alur utama. Mengembalikan (hasil, materi_dipotong)."""
    if cfg.n_pg + cfg.n_esai < 1:
        raise GeneratorError("Atur jumlah soal minimal satu (pilihan ganda atau esai).")
    if not cfg.levels:
        raise GeneratorError("Pilih minimal satu level Taksonomi Bloom.")
    if not api_key:
        raise GeneratorError("API key belum diisi. Tambahkan GEMINI_API_KEY di secrets atau isi di pengaturan model.")

    materi, truncated = prepare_material(materi)
    user = build_user_prompt(materi, cfg)

    last_err: GeneratorError | None = None
    for _ in range(2):  # satu kali ulang jika JSON rusak
        try:
            raw = _call_with_fallback(api_key, SYSTEM_PROMPT, user, cfg.model, cfg.temperature)
        except Exception as exc:
            raise _friendly_api_error(exc) from exc
        try:
            return parse_and_validate(raw), truncated
        except GeneratorError as exc:
            last_err = exc
    raise last_err or GeneratorError("Gagal menyusun soal.")


# ---------------------------------------------------------------- ekspor
def to_markdown(result: dict, cfg: GenerationConfig, with_key: bool = True) -> str:
    lines = [f"# Soal: {result['judul_materi']}", ""]
    lines.append(f"Jenjang: {cfg.jenjang} | Dibuat: {datetime.now():%d-%m-%Y}")
    lines.append("")
    for q in result["soal"]:
        lines.append(f"**{q['nomor']}.** {q['pertanyaan']}  ")
        lines.append(f"*{q['level_bloom']} {BLOOM_LEVELS[q['level_bloom']]}, {q['kesulitan']}*")
        lines.append("")
        if q["tipe"] == "pilihan_ganda":
            for k in "ABCD":
                lines.append(f"- {k}. {q['opsi'][k]}")
            lines.append("")
    if with_key:
        lines += ["---", "", "## Kunci jawaban dan pembahasan", ""]
        for q in result["soal"]:
            lines.append(f"**{q['nomor']}.** Kunci: {q['kunci']}")
            if q.get("rubrik"):
                lines.append(f"Rubrik: {q['rubrik']}")
            if q["pembahasan"]:
                lines.append(f"Pembahasan: {q['pembahasan']}")
            lines.append("")
    return "\n".join(lines)
