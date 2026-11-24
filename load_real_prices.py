"""
Fargʻona shahri boʻyicha haqiqiy joriy narxlar (2026-yil noyabr holatiga).
"""
import database as db
from config import BOZORLAR
from ocr_engine import mahsulot_kategoriyasini_top

db.init_db()

# Bozorlarni qoʻshish/yangilash
for kod, nomi in BOZORLAR.items():
    db.bozor_qoshish(kod, nomi)

# Haqiqiy real narxlar (soʻmda)
real_narxlar = {
    # 1. Ulgurji Bozor (Eng arzon, optom savdo)
    "ulgurji": {
        "kartoshka": 4500,
        "piyoz": 2800,
        "sabzi": 4000,
        "pomidor": 14000,
        "bodring": 12000,
        "gosht": 88000,      # Mol go'shti suyakli
        "tovuq": 36000,
        "tuxum": 1500,       # 1 dona
        "sut": 7500,         # 1 litr
        "qatiq": 8500,
        "guruch": 18000,     # Alanga
        "un": 6500,          # 1-nav
        "oʻsimlik yogi": 16500,
        "shakar": 11500,
        "non": 2500,         # Oddiy obi non
        "olma": 11000,
        "anor": 16000,
        "banan": 21000,
        "limon": 25000,
        "makaron": 9500,
        "pishloq": 78000,
    },
    # 2. Fargʻona Markaziy Dehqon Bozori
    "markaziy": {
        "kartoshka": 5500,
        "piyoz": 3500,
        "sabzi": 5000,
        "pomidor": 17000,
        "bodring": 15000,
        "gosht": 95000,
        "tovuq": 40000,
        "tuxum": 1700,
        "sut": 8500,
        "qatiq": 10000,
        "guruch": 21000,
        "un": 7500,
        "oʻsimlik yogi": 18000,
        "shakar": 12500,
        "non": 3000,
        "olma": 14000,
        "anor": 20000,
        "banan": 24000,
        "limon": 30000,
        "makaron": 11500,
        "pishloq": 88000,
    },
    # 3. Kichik Bozor
    "kichik_bozor": {
        "kartoshka": 6000,
        "piyoz": 4000,
        "sabzi": 5500,
        "pomidor": 19000,
        "bodring": 17000,
        "gosht": 98000,
        "tovuq": 42000,
        "tuxum": 1800,
        "sut": 9000,
        "qatiq": 11000,
        "guruch": 22000,
        "un": 8000,
        "oʻsimlik yogi": 19000,
        "shakar": 13000,
        "non": 3500,
        "olma": 16000,
        "anor": 22000,
        "banan": 26000,
        "limon": 33000,
        "makaron": 12500,
        "pishloq": 92000,
    },
    # 4. Mahalla Doʻkoni
    "mahalla_dokon": {
        "kartoshka": 6500,
        "piyoz": 4500,
        "sabzi": 6000,
        "pomidor": 22000,
        "bodring": 19000,
        "gosht": 105000,
        "tovuq": 44000,
        "tuxum": 2000,
        "sut": 10000,
        "qatiq": 12000,
        "guruch": 24000,
        "un": 8500,
        "oʻsimlik yogi": 21000,
        "shakar": 14000,
        "non": 4000,
        "olma": 18000,
        "anor": 25000,
        "banan": 28000,
        "limon": 36000,
        "makaron": 13500,
        "pishloq": 96000,
    },
    # 5. Supermarket (Korzinka / Makro tarmoqlari)
    "super_market": {
        "kartoshka": 7200,
        "piyoz": 4900,
        "sabzi": 6800,
        "pomidor": 24000,
        "bodring": 21000,
        "gosht": 115000,
        "tovuq": 47000,
        "tuxum": 2200,
        "sut": 11500,
        "qatiq": 13500,
        "guruch": 26000,
        "un": 9500,
        "oʻsimlik yogi": 23000,
        "shakar": 14500,
        "non": 4500,
        "olma": 20000,
        "anor": 28000,
        "banan": 29000,
        "limon": 39000,
        "makaron": 15000,
        "pishloq": 108000,
    },
}

jami = 0
for bozor_kodi, mahsulotlar in real_narxlar.items():
    bozor = db.bozor_topish(bozor_kodi)
    for mahsulot_nomi, narx in mahsulotlar.items():
        kategoriya = mahsulot_kategoriyasini_top(mahsulot_nomi)
        olchov = "dona" if mahsulot_nomi in ["tuxum", "non"] else ("litr" if mahsulot_nomi in ["sut", "qatiq", "oʻsimlik yogi"] else "kg")
        mahsulot_id = db.mahsulot_qoshish(mahsulot_nomi, kategoriya, olchov)
        db.narx_qoshish(
            mahsulot_id=mahsulot_id,
            bozor_id=bozor["id"],
            narx=narx,
            olchov=olchov,
            manba="real_monitoring",
        )
        jami += 1

stat = db.statistika()
print(f"✅ Yangilandi! Jami: {jami} ta narx bazaga kiritildi.")
print(f"Bozorlar: {stat['bozorlar']}, Mahsulotlar: {stat['mahsulotlar']}, Narxlar: {stat['jami_narxlar']}")
