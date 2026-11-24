"""
Fargʻona Bozor-AI — Konfiguratsiya fayli
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# Google Gemini API (OCR uchun)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Ma'lumotlar bazasi
DATABASE_PATH = os.getenv("DATABASE_PATH", "bozor_ai.db")

# Bozorlar roʻyxati (Fargʻona shahri)
BOZORLAR = {
    "markaziy": "Markaziy Dehqon Bozori",
    "ulgurji": "Ulgurji Bozor",
    "kichik_bozor": "Kichik Bozor",
    "mahalla_dokon": "Mahalla Doʻkoni",
    "super_market": "Supermarket",
}

# Oʻlchov birliklari
OLCHOV_BIRLIKLARI = {
    "kg": "kilogramm",
    "g": "gramm",
    "dona": "dona",
    "litr": "litr",
    "bog'lam": "bogʻlam",
    "pachka": "pachka",
    "qop": "qop",
}

# Mahsulot kategoriyalari
KATEGORIYALAR = {
    "sabzavotlar": "🥬 Sabzavotlar",
    "mevalar": "🍎 Mevalar",
    "gosht": "🥩 Goʻsht mahsulotlari",
    "sut": "🥛 Sut mahsulotlari",
    "don": "🌾 Don mahsulotlari",
    "yog": "🫒 Yogʻ mahsulotlari",
    "boshqa": "📦 Boshqa",
}

# Mahsulot nomlari — kategoriya bogʻlash (kengaytirish mumkin)
MAHSULOT_KATEGORIYA = {
    "kartoshka": "sabzavotlar",
    "sabzi": "sabzavotlar",
    "piyoz": "sabzavotlar",
    "pomidor": "sabzavotlar",
    "bodring": "sabzavotlar",
    "qalampir": "sabzavotlar",
    "karam": "sabzavotlar",
    "baqlajon": "sabzavotlar",
    "rediska": "sabzavotlar",
    "ukrop": "sabzavotlar",
    "kinza": "sabzavotlar",
    "olma": "mevalar",
    "nok": "mevalar",
    "uzum": "mevalar",
    "anor": "mevalar",
    "banan": "mevalar",
    "apelsin": "mevalar",
    "limon": "mevalar",
    "mol gosht": "gosht",
    "gosht": "gosht",
    "qoʻy gosht": "gosht",
    "tovuq": "gosht",
    "baliq": "gosht",
    "kolbasa": "gosht",
    "sut": "sut",
    "qatiq": "sut",
    "tvorog": "sut",
    "sariyog": "sut",
    "pishloq": "sut",
    "un": "don",
    "guruch": "don",
    "makaron": "don",
    "non": "don",
    "oʻsimlik yogi": "yog",
    "paxtayog": "yog",
    "shakar": "boshqa",
    "tuz": "boshqa",
    "choy": "boshqa",
    "tuxum": "boshqa",
}
