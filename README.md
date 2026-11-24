# 🛒 Fargʻona Bozor-AI

**Narxlar va mahsulotlar solishtirgichi** — Fargʻona bozorlaridagi narxlarni OCR texnologiyasi bilan oʻqib, eng arzon xarid joyini topib beruvchi Telegram bot.

## 📋 Imkoniyatlar

| Funksiya | Tavsif |
|----------|--------|
| 📸 OCR narx oʻqish | Peshtaxta rasmidan mahsulot va narxlarni avtomatik aniqlash |
| 📝 Xarid solishtirish | Roʻyxat boʻyicha bozorlarni solishtirish |
| 🎯 Optimal variant | Aralash (turli bozorlardan) eng arzon kombinatsiyani hisoblash |
| 💰 Tejash foizi | Qancha tejash mumkinligini koʻrsatish |
| 📊 Narx tarixi | Mahsulot narxining vaqt boʻyicha oʻzgarishi |

## 🏗️ Arxitektura

```
┌────────────────┐     ┌───────────────┐     ┌──────────────┐
│  Telegram Bot  │────▶│  OCR Engine   │────▶│   Gemini AI  │
│   (bot.py)     │     │(ocr_engine.py)│     │   (Vision)   │
└───────┬────────┘     └───────────────┘     └──────────────┘
        │
        ▼
┌────────────────┐     ┌───────────────┐
│   Database     │◀───▶│    Price      │
│ (database.py)  │     │  Comparator   │
│   SQLite       │     │(price_comp.py)│
└────────────────┘     └───────────────┘
```

## 🚀 Oʻrnatish

### 1. Repozitoriyani klonlash
```bash
cd alijon
```

### 2. Virtual muhit yaratish
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# yoki
source venv/bin/activate  # Linux/Mac
```

### 3. Kutubxonalarni oʻrnatish
```bash
pip install -r requirements.txt
```

### 4. Sozlamalar
```bash
copy .env.example .env
```

`.env` faylini oching va quyidagilarni toʻldiring:
- `TELEGRAM_BOT_TOKEN` — [@BotFather](https://t.me/BotFather) dan oling
- `GEMINI_API_KEY` — [Google AI Studio](https://aistudio.google.com/apikey) dan oling

### 5. Ishga tushirish
```bash
python bot.py
```

## 📱 Bot buyruqlari

| Buyruq | Tavsif |
|--------|--------|
| `/start` | Botni ishga tushirish |
| `/solishtir` | Xarid roʻyxatini solishtirish |
| `/narx kartoshka` | Mahsulot narxini tekshirish |
| `/narx_qosh kartoshka 5000 markaziy` | Narx qoʻlda kiritish |
| `/bozorlar` | Bozorlar roʻyxati |
| `/statistika` | Umumiy statistika |
| `/demo` | Demo maʻlumotlarni yuklash (test uchun) |
| `/yordam` | Batafsil yordam |

## 🔄 Ishlash jarayoni

### Narx kiritish (OCR)
```
Foydalanuvchi → Peshtaxta rasmi → AI OCR → Mahsulot + Narx → Bozor tanlash → Bazaga saqlash
```

### Xarid solishtirish
```
Foydalanuvchi → "5 kg kartoshka, 2 kg goʻsht" → AI tahlil → Bazadan narxlarni olish → Solishtirish → Natija
```

## 📂 Fayl tuzilishi

```
alijon/
├── bot.py                  # Asosiy Telegram bot
├── config.py               # Konfiguratsiya
├── database.py             # SQLite ma'lumotlar bazasi
├── ocr_engine.py           # Gemini AI bilan OCR
├── price_comparator.py     # Narx solishtirish logikasi
├── requirements.txt        # Python kutubxonalari
├── .env.example            # Muhit oʻzgaruvchilari namunasi
└── README.md               # Hujjat (shu fayl)
```

## 🧪 Tez test

1. Botni ishga tushiring
2. Telegram'da `/demo` buyruqini yuboring — 5 ta bozor va 75 ta demo narx yuklanadi
3. `/solishtir 5 kg kartoshka, 2 kg gosht, 1 litr sut` yuboring
4. Bot qaysi bozor arzonroq ekanini koʻrsatadi!

## 🤝 Hissa qoʻshish

Har bir foydalanuvchi bozordagi narxlarni rasmga olib yuborishi mumkin. Qancha koʻp maʻlumot — shuncha aniq solishtirish!

## 📄 Litsenziya

MIT License

---
*Fargʻona shahar bozorlarida narxlarni solishtiring va tejang! 🛒💰*
