"""Qoʻy goʻshti va uning barcha yozilish shakllarini bazaga qoʻshish."""
import database as db

db.init_db()

# Fargʻona boʻyicha qoʻy goʻshti narxlari (2026-yil noyabr)
qoy_narxlari = {
    "ulgurji": 112000,
    "markaziy": 125000,
    "kichik_bozor": 128000,
    "mahalla_dokon": 135000,
    "super_market": 150000,
}

# Foydalanuvchilar har xil yozishi mumkin:
nomlar = [
    "qoy goshti",
    "qo'y go'shti",
    "qoʻy goʻshti",
    "qoy gosht",
    "qo'y gosht",
    "qoʻy gosht",
    "qoy",
]

for bozor_kodi, narx in qoy_narxlari.items():
    bozor = db.bozor_topish(bozor_kodi)
    if bozor:
        for n in nomlar:
            m_id = db.mahsulot_qoshish(n, "gosht", "kg")
            db.narx_qoshish(mahsulot_id=m_id, bozor_id=bozor["id"], narx=narx, olchov="kg", manba="real_qassob")

print("Qoʻy goʻshti narxlari barcha variantlar bilan muvaffaqiyatli saqlandi!")
