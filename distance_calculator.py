"""
Fargʻona Bozor-AI — Masofa va yoʻlkira xarajatlarini hisoblash moduli.
Haversine formulasi orqali masofani aniqlash va sof tejashni hisoblash.
"""
import math
from typing import Optional
from config import BOZORLAR, TAKSI_POSADKA, TAKSI_KM_NARXI
import database as db


def haversine_masofa(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Ikki nuqta oʻrtasidagi masofani kilometrda hisoblash (Haversine formulasi).
    """
    R = 6371.0  # Yer radiusi (km)

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


def yoʻlkira_hisoblash(masofa_km: float) -> float:
    """
    Borish va qaytish uchun taksi xarajatini hisoblash.
    """
    if masofa_km <= 0.8:
        # Piyoda yurish masofasi — 0 soʻm
        return 0.0

    bitta_tomon = TAKSI_POSADKA + (masofa_km * TAKSI_KM_NARXI)
    borish_qaytish = bitta_tomon * 2
    # Yaxlitlash (500 soʻmgacha)
    return round(borish_qaytish / 500) * 500


def bozorlar_masofasi_va_yolkira(user_lat: float, user_lon: float) -> dict:
    """
    Foydalanuvchi koordinatalaridan barcha bozorlargacha masofa va yoʻlkira.
    """
    natija = {}
    db_bozorlar = {b["kod"]: b for b in db.bozorlar_royxati()}

    for kod, info in BOZORLAR.items():
        nomi = info["nomi"]
        lat = info.get("lat")
        lon = info.get("lon")

        # Agar bazada koordinata boʻlsa
        db_b = db_bozorlar.get(kod)
        if db_b and db_b.get("lat") and db_b.get("lon"):
            lat = db_b["lat"]
            lon = db_b["lon"]

        if lat is not None and lon is not None:
            masofa = haversine_masofa(user_lat, user_lon, lat, lon)
            yolkira = yoʻlkira_hisoblash(masofa)
        else:
            # Mahalla doʻkoni uydan 300-500m masofada
            masofa = 0.5
            yolkira = 0.0

        natija[nomi] = {
            "kod": kod,
            "masofa_km": masofa,
            "yolkira": yolkira,
        }

    return natija


def xaridni_yolkira_bilan_solishtir(solishtirish_natijasi: dict, user_lat: float, user_lon: float) -> dict:
    """
    Xarid roʻyxati boʻyicha hisoblangan narxlarga yoʻlkira xarajatini qoʻshib,
    haqiqiy 'Sof tejash'ni hisoblash.
    """
    masofalar = bozorlar_masofasi_va_yolkira(user_lat, user_lon)
    bozor_tahlili = {}

    for bozor_nomi, data in solishtirish_natijasi.get("bozorlar", {}).items():
        masofa_info = masofalar.get(bozor_nomi, {"masofa_km": 2.0, "yolkira": 15000.0})
        mahsulot_jami = data["jami"]
        yolkira = masofa_info["yolkira"]
        umumiy_xarajat = mahsulot_jami + yolkira

        bozor_tahlili[bozor_nomi] = {
            "mahsulot_jami": mahsulot_jami,
            "masofa_km": masofa_info["masofa_km"],
            "yolkira": yolkira,
            "umumiy_xarajat": umumiy_xarajat,
            "topilmagan": data.get("topilmagan", []),
        }

    if not bozor_tahlili:
        return {}

    # Eng tejamkor variant (mahsulot + yoʻlkira)
    eng_arzon_variant = min(bozor_tahlili.items(), key=lambda x: x[1]["umumiy_xarajat"])
    eng_qimmat_variant = max(bozor_tahlili.items(), key=lambda x: x[1]["umumiy_xarajat"])

    sof_tejash = eng_qimmat_variant[1]["umumiy_xarajat"] - eng_arzon_variant[1]["umumiy_xarajat"]
    
    # Maslahat matni
    arzon_nomi = eng_arzon_variant[0]
    arzon_data = eng_arzon_variant[1]

    if arzon_data["yolkira"] == 0:
        maslahat = (
            f"💡 **Tavsiya:** Xaridlarni **{arzon_nomi}**dan olganingiz maʼqul! "
            f"Bozorga borishga ketadigan taksi yoʻlkirasi tejashdan koʻp boʻladi."
        )
    else:
        maslahat = (
            f"💡 **Tavsiya:** **{arzon_nomi}**ga borish toʻliq arziydi! "
            f"Borib-kelish taksisi ({arzon_data['yolkira']:,.0f} soʻm) hisobga olinganda ham, "
            f"siz **{sof_tejash:,.0f} soʻm sof foyda** qilasiz."
        )

    return {
        "bozorlar": bozor_tahlili,
        "eng_yaxshi": {
            "bozor": arzon_nomi,
            "mahsulot": arzon_data["mahsulot_jami"],
            "yolkira": arzon_data["yolkira"],
            "jami": arzon_data["umumiy_xarajat"],
        },
        "sof_tejash": sof_tejash,
        "maslahat": maslahat,
    }
