"""
Fargʻona Bozor-AI — Narx solishtirish moduli
Xarid roʻyxati boʻyicha bozorlarni solishtirish va eng arzon variantni topish.
"""
import logging
from typing import Optional
from datetime import datetime

import database as db

logger = logging.getLogger(__name__)


def narxlarni_solishtir(xarid_royxati: list[dict]) -> dict:
    """
    Xarid roʻyxati boʻyicha barcha bozorlardagi narxlarni solishtirish.

    Args:
        xarid_royxati: [{"mahsulot": "kartoshka", "miqdor": 5, "olchov": "kg"}, ...]

    Returns:
        {
            "bozorlar": {
                "Markaziy Bozor": {
                    "jami": 150000,
                    "mahsulotlar": [
                        {"nomi": "kartoshka", "miqdor": 5, "narx_birlik": 5000, "jami": 25000},
                        ...
                    ],
                    "topilmagan": ["baliq"]
                },
                ...
            },
            "eng_arzon": {
                "bozor": "Ulgurji Bozor",
                "jami": 120000
            },
            "eng_qimmat": {
                "bozor": "Supermarket",
                "jami": 180000
            },
            "tejash": {
                "summa": 60000,
                "foiz": 33.3
            },
            "aralash_optimal": {
                "jami": 110000,
                "mahsulotlar": [
                    {"nomi": "kartoshka", "bozor": "Ulgurji Bozor", "narx": 4500, "miqdor": 5, "jami": 22500},
                    ...
                ]
            }
        }
    """
    bozor_narxlari = {}   # {bozor_nomi: {"jami": X, "mahsulotlar": [], "topilmagan": []}}
    optimal_royxat = []   # Har bir mahsulotning eng arzon varianti

    for item in xarid_royxati:
        mahsulot = item["mahsulot"]
        miqdor = item.get("miqdor", 1)
        olchov = item.get("olchov", "kg")

        # Bazadan oxirgi narxlarni olish
        narxlar = db.oxirgi_narxlar(mahsulot, kunlar=3)

        if not narxlar:
            logger.info(f"'{mahsulot}' uchun narx topilmadi")
            continue

        eng_arzon = None

        for narx_info in narxlar:
            bozor_nomi = narx_info["bozor_nomi"]
            birlik_narx = narx_info["narx"]
            jami_narx = birlik_narx * miqdor

            # Bozor maʻlumotlarini toʻplash
            if bozor_nomi not in bozor_narxlari:
                bozor_narxlari[bozor_nomi] = {
                    "jami": 0,
                    "mahsulotlar": [],
                    "topilmagan": [],
                }

            bozor_narxlari[bozor_nomi]["mahsulotlar"].append({
                "nomi": mahsulot,
                "miqdor": miqdor,
                "olchov": olchov,
                "narx_birlik": birlik_narx,
                "jami": jami_narx,
            })
            bozor_narxlari[bozor_nomi]["jami"] += jami_narx

            # Eng arzon variant (aralash uchun)
            if eng_arzon is None or birlik_narx < eng_arzon["narx_birlik"]:
                eng_arzon = {
                    "nomi": mahsulot,
                    "bozor": bozor_nomi,
                    "narx_birlik": birlik_narx,
                    "miqdor": miqdor,
                    "olchov": olchov,
                    "jami": jami_narx,
                }

        if eng_arzon:
            optimal_royxat.append(eng_arzon)

    # Topilmagan mahsulotlarni aniqlash
    barcha_mahsulotlar = {item["mahsulot"] for item in xarid_royxati}
    for bozor_nomi, data in bozor_narxlari.items():
        topilganlar = {m["nomi"] for m in data["mahsulotlar"]}
        data["topilmagan"] = list(barcha_mahsulotlar - topilganlar)

    # Eng arzon va eng qimmat bozor
    eng_arzon_bozor = None
    eng_qimmat_bozor = None

    # Faqat barcha mahsulotlar mavjud bozorlarni hisobga olish
    toʻliq_bozorlar = {
        nom: data for nom, data in bozor_narxlari.items()
        if len(data["topilmagan"]) == 0
    }

    # Agar toʻliq bozor boʻlmasa, barchasini ishlatamiz
    taqqoslash = toʻliq_bozorlar if toʻliq_bozorlar else bozor_narxlari

    if taqqoslash:
        eng_arzon_bozor = min(taqqoslash.items(), key=lambda x: x[1]["jami"])
        eng_qimmat_bozor = max(taqqoslash.items(), key=lambda x: x[1]["jami"])

    # Optimal (aralash) variant jami
    optimal_jami = sum(m["jami"] for m in optimal_royxat)

    # Tejash hisoblash
    tejash = {}
    if eng_arzon_bozor and eng_qimmat_bozor:
        farq = eng_qimmat_bozor[1]["jami"] - eng_arzon_bozor[1]["jami"]
        foiz = (farq / eng_qimmat_bozor[1]["jami"] * 100) if eng_qimmat_bozor[1]["jami"] > 0 else 0
        tejash = {"summa": farq, "foiz": round(foiz, 1)}

    return {
        "bozorlar": bozor_narxlari,
        "eng_arzon": {
            "bozor": eng_arzon_bozor[0],
            "jami": eng_arzon_bozor[1]["jami"],
        } if eng_arzon_bozor else None,
        "eng_qimmat": {
            "bozor": eng_qimmat_bozor[0],
            "jami": eng_qimmat_bozor[1]["jami"],
        } if eng_qimmat_bozor else None,
        "tejash": tejash,
        "aralash_optimal": {
            "jami": optimal_jami,
            "mahsulotlar": optimal_royxat,
        },
    }


def solishtirish_hisoboti(natija: dict) -> str:
    """
    Solishtirish natijasini chiroyli matn formatiga oʻtkazish.
    """
    if not natija.get("bozorlar"):
        return (
            "❌ Afsuski, xarid roʻyxatingizdagi mahsulotlar uchun "
            "bazada narx topilmadi.\n\n"
            "💡 Iltimos, avval bozordagi narxlar rasmini yuboring "
            "yoki /narx_qosh buyruʻgʻi bilan narx kiriting."
        )

    chiqish = []
    chiqish.append("📊 **NARXLAR SOLISHTIRILDI**\n")
    chiqish.append(f"📅 Sana: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    # Har bir bozor
    chiqish.append("━" * 30)
    for bozor_nomi, data in sorted(natija["bozorlar"].items(), key=lambda x: x[1]["jami"]):
        chiqish.append(f"\n🏪 **{bozor_nomi}**")
        for m in data["mahsulotlar"]:
            chiqish.append(
                f"  • {m['nomi'].capitalize()} — "
                f"{m['miqdor']} {m['olchov']} × {_format_narx(m['narx_birlik'])} = "
                f"**{_format_narx(m['jami'])}**"
            )
        if data["topilmagan"]:
            chiqish.append(f"  ⚠️ Topilmadi: {', '.join(data['topilmagan'])}")
        chiqish.append(f"  💰 **Jami: {_format_narx(data['jami'])}**")

    chiqish.append("\n" + "━" * 30)

    # Eng arzon bozor
    if natija.get("eng_arzon"):
        chiqish.append(
            f"\n✅ **Eng arzon:** {natija['eng_arzon']['bozor']} — "
            f"{_format_narx(natija['eng_arzon']['jami'])}"
        )

    # Eng qimmat bozor
    if natija.get("eng_qimmat"):
        chiqish.append(
            f"❌ **Eng qimmat:** {natija['eng_qimmat']['bozor']} — "
            f"{_format_narx(natija['eng_qimmat']['jami'])}"
        )

    # Tejash
    if natija.get("tejash") and natija["tejash"].get("summa", 0) > 0:
        chiqish.append(
            f"\n💸 **Tejash:** {_format_narx(natija['tejash']['summa'])} "
            f"({natija['tejash']['foiz']}%)"
        )

    # Aralash optimal
    if natija.get("aralash_optimal") and natija["aralash_optimal"]["mahsulotlar"]:
        chiqish.append(f"\n🎯 **ARALASH OPTIMAL VARIANT** (eng arzon kombinatsiya)")
        chiqish.append(f"💰 Jami: **{_format_narx(natija['aralash_optimal']['jami'])}**")
        for m in natija["aralash_optimal"]["mahsulotlar"]:
            chiqish.append(
                f"  📍 {m['nomi'].capitalize()} → {m['bozor']} "
                f"({_format_narx(m['narx_birlik'])}/{m['olchov']})"
            )

    return "\n".join(chiqish)


def mahsulot_narx_tarixi(mahsulot_nomi: str, kunlar: int = 7) -> str:
    """Mahsulot narxining soʻnggi kunlardagi oʻzgarishi."""
    narxlar = db.oxirgi_narxlar(mahsulot_nomi, kunlar=kunlar)

    if not narxlar:
        return f"❌ \"{mahsulot_nomi}\" uchun narx maʻlumoti topilmadi."

    chiqish = [f"📈 **{mahsulot_nomi.capitalize()}** narx tarixi ({kunlar} kun)\n"]

    for n in narxlar:
        chiqish.append(
            f"  🏪 {n['bozor_nomi']}: **{_format_narx(n['narx'])}**/{n['olchov']} "
            f"({n['sana'][:10]}) [{n['manba']}]"
        )

    return "\n".join(chiqish)


def _format_narx(narx: float) -> str:
    """Narxni chiroyli formatda koʻrsatish: 15,000 soʻm."""
    return f"{narx:,.0f} soʻm".replace(",", " ")
