import database as db
from config import BOZORLAR
from ocr_engine import mahsulot_kategoriyasini_top

db.init_db()

for kod, nomi in BOZORLAR.items():
    db.bozor_qoshish(kod, nomi)

demo = {
    "markaziy": {
        "kartoshka": 5000, "sabzi": 6000, "piyoz": 4000,
        "pomidor": 12000, "bodring": 8000, "gosht": 85000,
        "tovuq": 38000, "sut": 8000, "tuxum": 2000,
        "guruch": 18000, "un": 7000, "shakar": 12000,
        "paxtayog": 28000, "non": 3000, "olma": 15000,
        "banan": 25000, "pishloq": 90000, "makaron": 12000,
        "qatiq": 10000, "limon": 30000, "anor": 20000,
    },
    "ulgurji": {
        "kartoshka": 4000, "sabzi": 5000, "piyoz": 3000,
        "pomidor": 10000, "bodring": 6500, "gosht": 80000,
        "tovuq": 35000, "sut": 7500, "tuxum": 1800,
        "guruch": 16000, "un": 6000, "shakar": 11000,
        "paxtayog": 25000, "non": 2500, "olma": 12000,
        "banan": 22000, "pishloq": 82000, "makaron": 10000,
        "qatiq": 8500, "limon": 26000, "anor": 17000,
    },
    "kichik_bozor": {
        "kartoshka": 5500, "sabzi": 6500, "piyoz": 4500,
        "pomidor": 13000, "bodring": 9000, "gosht": 88000,
        "tovuq": 40000, "sut": 8500, "tuxum": 2200,
        "guruch": 19000, "un": 7500, "shakar": 13000,
        "paxtayog": 29000, "non": 3500, "olma": 16000,
        "banan": 26000, "pishloq": 92000, "makaron": 13000,
        "qatiq": 11000, "limon": 32000, "anor": 21000,
    },
    "mahalla_dokon": {
        "kartoshka": 6000, "sabzi": 7000, "piyoz": 5000,
        "pomidor": 15000, "bodring": 10000, "gosht": 90000,
        "tovuq": 42000, "sut": 9000, "tuxum": 2500,
        "guruch": 20000, "un": 8000, "shakar": 14000,
        "paxtayog": 30000, "non": 4000, "olma": 18000,
        "banan": 28000, "pishloq": 95000, "makaron": 14000,
        "qatiq": 12000, "limon": 35000, "anor": 23000,
    },
    "super_market": {
        "kartoshka": 7000, "sabzi": 7500, "piyoz": 5500,
        "pomidor": 16000, "bodring": 11000, "gosht": 95000,
        "tovuq": 45000, "sut": 10000, "tuxum": 2800,
        "guruch": 22000, "un": 9000, "shakar": 15000,
        "paxtayog": 32000, "non": 5000, "olma": 20000,
        "banan": 30000, "pishloq": 100000, "makaron": 15000,
        "qatiq": 13000, "limon": 38000, "anor": 25000,
    },
}

jami = 0
for bozor_kodi, mahsulotlar in demo.items():
    bozor = db.bozor_topish(bozor_kodi)
    for mahsulot_nomi, narx in mahsulotlar.items():
        kategoriya = mahsulot_kategoriyasini_top(mahsulot_nomi)
        olchov = "dona" if mahsulot_nomi == "tuxum" else ("litr" if mahsulot_nomi in ["sut", "qatiq"] else "kg")
        mahsulot_id = db.mahsulot_qoshish(mahsulot_nomi, kategoriya, olchov)
        db.narx_qoshish(mahsulot_id=mahsulot_id, bozor_id=bozor["id"], narx=narx, olchov=olchov, manba="demo")
        jami += 1

stat = db.statistika()
print(f"Yuklandi: {jami} ta narx")
print(f"Bozorlar: {stat['bozorlar']}")
print(f"Mahsulotlar: {stat['mahsulotlar']}")
print(f"Jami narxlar: {stat['jami_narxlar']}")
