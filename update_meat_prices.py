"""Goʻsht va boshqa mahsulotlar narxini Fargʻona qassobxonalari va bozorlarining toza lahm narxlariga moslash."""
import database as db

db.init_db()

# Fargʻona bozorlari va doʻkonlaridagi bugungi goʻsht (mol goʻshti) narxlari:
# Ulgurji / Qassobxona ulgurji: ~105 000 - 110 000 soʻm (suyakli) / 120 000 (lahm)
# Markaziy Dehqon Bozori: 115 000 - 125 000 soʻm
# Mahalla qassobi / doʻkoni: 120 000 - 130 000 soʻm
# Supermarket (lahm / qadoqlangan): 135 000 - 150 000 soʻm

narxlar_gosht = {
    "ulgurji": 105000,
    "markaziy": 118000,
    "kichik_bozor": 122000,
    "mahalla_dokon": 128000,
    "super_market": 140000,
}

for bozor_kodi, narx in narxlar_gosht.items():
    bozor = db.bozor_topish(bozor_kodi)
    if bozor:
        # "gosht"
        m_id1 = db.mahsulot_qoshish("gosht", "gosht", "kg")
        db.narx_qoshish(mahsulot_id=m_id1, bozor_id=bozor["id"], narx=narx, olchov="kg", manba="real_qassob")
        
        # "mol gosht"
        m_id2 = db.mahsulot_qoshish("mol gosht", "gosht", "kg")
        db.narx_qoshish(mahsulot_id=m_id2, bozor_id=bozor["id"], narx=narx, olchov="kg", manba="real_qassob")

print("Goʻsht narxlari muvaffaqiyatli yangilandi!")
