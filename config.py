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

# Bozorlar roʻyxati va ularning Fargʻona shahridagi taxminiy koordinatalari (lat, lon)
BOZORLAR = {
    "markaziy": {
        "nomi": "Markaziy Dehqon Bozori",
        "lat": 40.3864,
        "lon": 71.7864,
        "manzil": "Fargʻona sh., Al-Fargʻoniy koʻchasi",
    },
    "ulgurji": {
        "nomi": "Ulgurji Bozor (Optoviy)",
        "lat": 40.4120,
        "lon": 71.7450,
        "manzil": "Fargʻona sh., Toshkent halqa yoʻli",
    },
    "kichik_bozor": {
        "nomi": "Kichik Bozor (Qirguli)",
        "lat": 40.4280,
        "lon": 71.8020,
        "manzil": "Qirguli mavzesi",
    },
    "mahalla_dokon": {
        "nomi": "Mahalla Doʻkoni",
        "lat": None, # Har bir mahallada yaqin (0.5 km)
        "lon": None,
        "manzil": "Uyingiz yaqinidagi doʻkon",
    },
    "super_market": {
        "nomi": "Supermarket (Korzinka/Makro)",
        "lat": 40.3890,
        "lon": 71.7820,
        "manzil": "Markaziy koʻchalar",
    },
}

# Taksi / yoʻlkira narxi (Fargʻona boʻyicha oʻrtacha):
# Boshlangʻich narx (posadka): 6 000 soʻm, har bir km: 2 000 soʻm (borish va qaytish uchun 2 baravar)
TAKSI_POSADKA = 6000
TAKSI_KM_NARXI = 2200

# Mini App URL (Avtomatik Render URL yoki Cloudflare tunnel)
WEBAPP_URL = os.getenv(
    "WEBAPP_URL",
    os.getenv("RENDER_EXTERNAL_URL", "https://symbol-mutual-affordable-rrp.trycloudflare.com")
)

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
