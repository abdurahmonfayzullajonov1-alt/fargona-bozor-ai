"""
Fargʻona Bozor-AI — OCR va AI moduli
Google Gemini API yordamida peshtaxta rasmlaridan narxlarni ajratib olish.
"""
import json
import re
import base64
import logging
from pathlib import Path
from typing import Optional

import google.generativeai as genai
from config import GEMINI_API_KEY, MAHSULOT_KATEGORIYA

logger = logging.getLogger(__name__)

# Gemini sozlamalari
genai.configure(api_key=GEMINI_API_KEY)

# Model — vision qobiliyati bor
MODEL_NAME = "gemini-2.0-flash"


def rasmdan_narxlar_olish(rasm_path: str = None, rasm_bytes: bytes = None) -> list[dict]:
    """
    Peshtaxta yoki narx yozuvi rasmidan mahsulot va narxlarni ajratib oladi.

    Returns:
        [
            {"mahsulot": "kartoshka", "narx": 5000, "olchov": "kg"},
            {"mahsulot": "pomidor", "narx": 8000, "olchov": "kg"},
            ...
        ]
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY oʻrnatilmagan! .env faylini tekshiring.")

    model = genai.GenerativeModel(MODEL_NAME)

    # Rasmni tayyorlash
    if rasm_bytes:
        image_part = {
            "mime_type": "image/jpeg",
            "data": rasm_bytes,
        }
    elif rasm_path:
        path = Path(rasm_path)
        if not path.exists():
            raise FileNotFoundError(f"Rasm topilmadi: {rasm_path}")
        suffix = path.suffix.lower()
        mime_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }
        mime_type = mime_map.get(suffix, "image/jpeg")
        image_part = {
            "mime_type": mime_type,
            "data": path.read_bytes(),
        }
    else:
        raise ValueError("rasm_path yoki rasm_bytes berilishi kerak!")

    # Prompt — oʻzbekcha + aniq format
    prompt = """
Sen bozor peshtaxtasi yoki narxlar yozilgan taxtachaning rasmini koʻryapsan.

Vazifang: Rasmdagi BARCHA mahsulot nomlari va ularning narxlarini aniqlab ber.

Qoidalar:
1. Mahsulot nomini oʻzbek tilida, kichik harflarda yoz (masalan: "kartoshka", "pomidor")
2. Narxni faqat son sifatida yoz (masalan: 5000, 12000)
3. Oʻlchov birligini aniqlashga harakat qil (kg, dona, litr, bogʻlam). Agar aniq boʻlmasa "kg" deb yoz.
4. Valyuta — oʻzbek soʻmi (UZS)
5. Agar rasmda narx yozilmagan boʻlsa yoki oʻqib boʻlmasa, boʻsh roʻyxat qaytar.

Javobni FAQAT JSON formatida ber, boshqa hech narsa yozma:
[
    {"mahsulot": "kartoshka", "narx": 5000, "olchov": "kg"},
    {"mahsulot": "pomidor", "narx": 8000, "olchov": "kg"}
]

Agar hech narsa topilmasa:
[]
"""

    try:
        response = model.generate_content([prompt, image_part])
        raw_text = response.text.strip()

        # JSON ni ajratib olish
        narxlar = _parse_json_response(raw_text)
        logger.info(f"OCR natija: {len(narxlar)} ta mahsulot topildi")
        return narxlar

    except Exception as e:
        logger.error(f"OCR xatolik: {e}")
        raise


def xarid_royxati_tahlil(matn: str) -> list[dict]:
    """
    Foydalanuvchi yozgan xarid roʻyxatini tahlil qilish.

    Misol kiritish:
        "5 kg kartoshka, 2 kg goʻsht, 1 litr sut, 10 dona tuxum"

    Returns:
        [
            {"mahsulot": "kartoshka", "miqdor": 5.0, "olchov": "kg"},
            {"mahsulot": "goʻsht", "miqdor": 2.0, "olchov": "kg"},
            ...
        ]
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY oʻrnatilmagan!")

    model = genai.GenerativeModel(MODEL_NAME)

    prompt = f"""
Foydalanuvchi xarid roʻyxatini yozdi. Uni tahlil qilib, har bir mahsulotning
nomini, miqdorini va oʻlchov birligini aniqla.

Foydalanuvchi matni:
\"\"\"{matn}\"\"\"

Qoidalar:
1. Mahsulot nomini oʻzbek tilida, kichik harflarda yoz.
2. Miqdorni son sifatida yoz (float).
3. Oʻlchov birligini aniqlashga harakat qil: kg, g, dona, litr, bogʻlam, pachka, qop
4. Agar miqdor yozilmagan boʻlsa, 1 deb ol.
5. Agar oʻlchov yozilmagan boʻlsa, "kg" deb ol (dona-li mahsulotlar bundan mustasno).

Javobni FAQAT JSON formatida ber:
[
    {{"mahsulot": "kartoshka", "miqdor": 5.0, "olchov": "kg"}},
    {{"mahsulot": "gosht", "miqdor": 2.0, "olchov": "kg"}}
]
"""

    try:
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        return _parse_json_response(raw_text)
    except Exception as e:
        logger.error(f"Xarid tahlil xatolik: {e}")
        # Oddiy regex bilan ham urinib koʻramiz
        return _oddiy_tahlil(matn)


def _parse_json_response(text: str) -> list[dict]:
    """AI javobidan JSON ni ajratib olish."""
    # Markdown code block ichidan olish
    json_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if json_match:
        text = json_match.group(1)

    # Toʻgʻridan-toʻgʻri JSON
    text = text.strip()
    if text.startswith("["):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

    # JSON qismini topish
    bracket_match = re.search(r"\[.*\]", text, re.DOTALL)
    if bracket_match:
        try:
            return json.loads(bracket_match.group())
        except json.JSONDecodeError:
            pass

    logger.warning(f"JSON parse qilib boʻlmadi: {text[:200]}")
    return []


def _oddiy_tahlil(matn: str) -> list[dict]:
    """
    AI ishlamasa, oddiy regex bilan xarid roʻyxatini tahlil qilish.
    Format: "5 kg kartoshka, 2 kg goʻsht"
    """
    natijalar = []
    # Vergul yoki yangi qator bilan ajratish
    qismlar = re.split(r"[,;\n]+", matn)

    for qism in qismlar:
        qism = qism.strip()
        if not qism:
            continue

        # "5 kg kartoshka" yoki "kartoshka 5 kg" formatlarini topish
        pattern1 = re.match(
            r"(\d+(?:\.\d+)?)\s*(kg|g|dona|litr|bogʻlam|pachka|qop)?\s+(.+)",
            qism,
            re.IGNORECASE,
        )
        pattern2 = re.match(
            r"(.+?)\s+(\d+(?:\.\d+)?)\s*(kg|g|dona|litr|bogʻlam|pachka|qop)?",
            qism,
            re.IGNORECASE,
        )

        if pattern1:
            natijalar.append({
                "mahsulot": pattern1.group(3).strip().lower(),
                "miqdor": float(pattern1.group(1)),
                "olchov": (pattern1.group(2) or "kg").lower(),
            })
        elif pattern2:
            natijalar.append({
                "mahsulot": pattern2.group(1).strip().lower(),
                "miqdor": float(pattern2.group(2)),
                "olchov": (pattern2.group(3) or "kg").lower(),
            })
        else:
            # Faqat nom berilgan
            natijalar.append({
                "mahsulot": qism.lower(),
                "miqdor": 1.0,
                "olchov": "kg",
            })

    return natijalar


def mahsulot_kategoriyasini_top(nom: str) -> str:
    """Mahsulot nomiga qarab kategoriyasini aniqlash."""
    nom_lower = nom.lower().strip()
    for kalit, kategoriya in MAHSULOT_KATEGORIYA.items():
        if kalit in nom_lower:
            return kategoriya
    return "boshqa"
