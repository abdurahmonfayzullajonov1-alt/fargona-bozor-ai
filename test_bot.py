"""Bazadagi maʻlumotlarni tekshirish va botga test yuborish."""
import database as db
from price_comparator import narxlarni_solishtir, solishtirish_hisoboti

# Statistika
stat = db.statistika()
print("=" * 50)
print("FARGONA BOZOR-AI — BAZA HOLATI")
print("=" * 50)
print(f"Bozorlar:       {stat['bozorlar']}")
print(f"Mahsulotlar:    {stat['mahsulotlar']}")
print(f"Jami narxlar:   {stat['jami_narxlar']}")
print(f"Bugungi:        {stat['bugungi_narxlar']}")
print()

# Barcha narxlar
print("BUGUNGI NARXLAR:")
print("-" * 60)
narxlar = db.barcha_narxlar_bugungi()
for n in narxlar:
    print(f"  {n['mahsulot_nomi']:15} | {n['bozor_nomi']:25} | {n['narx']:>10,.0f} / {n['olchov']}")

print()
print("=" * 50)
print("TEST: Xarid royxati solishtirish")
print("=" * 50)

# Test solishtirish
xarid = [
    {"mahsulot": "kartoshka", "miqdor": 5, "olchov": "kg"},
    {"mahsulot": "gosht", "miqdor": 2, "olchov": "kg"},
    {"mahsulot": "sut", "miqdor": 1, "olchov": "litr"},
    {"mahsulot": "non", "miqdor": 3, "olchov": "dona"},
    {"mahsulot": "tuxum", "miqdor": 10, "olchov": "dona"},
]

natija = narxlarni_solishtir(xarid)
hisobot = solishtirish_hisoboti(natija)
print(hisobot)
