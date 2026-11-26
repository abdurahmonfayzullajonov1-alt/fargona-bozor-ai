"""
Fargʻona Bozor-AI — Asosiy Telegram Bot
24/7 ishlaydigan aqlli narxlar va mahsulotlar solishtirgichi.
Yangi imkoniyatlar:
- 🚕 Masofa va yoʻlkira kalkulyatori (Geolokatsiya)
- 📱 Telegram Mini App (Web App) integratsiyasi
- 🔔 Narx arzonlashganda avtomatik xabar berish (Alerts)
"""
import logging
import os
import tempfile
from io import BytesIO

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

import database as db
from ocr_engine import rasmdan_narxlar_olish, xarid_royxati_tahlil, mahsulot_kategoriyasini_top
from price_comparator import narxlarni_solishtir, solishtirish_hisoboti, mahsulot_narx_tarixi
from distance_calculator import xaridni_yolkira_bilan_solishtir, bozorlar_masofasi_va_yolkira
from config import TELEGRAM_BOT_TOKEN, BOZORLAR, WEBAPP_URL

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════
#  KLAVIATURA VA YORDAMCHI MENULAR
# ══════════════════════════════════════════════════════════

def asosiy_klaviatura():
    """Asosiy pastki klaviatura."""
    keyboard = [
        [
            KeyboardButton("📱 Bozor Mini App", web_app=WebAppInfo(url=WEBAPP_URL)),
            KeyboardButton("📍 Lokatsiyamni yuborish", request_location=True),
        ],
        [
            KeyboardButton("📝 Xaridni solishtirish"),
            KeyboardButton("📊 Statistika"),
        ],
        [
            KeyboardButton("🔔 Narx signallari"),
            KeyboardButton("📖 Yordam"),
        ],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ══════════════════════════════════════════════════════════
#  ASOSIY BUYRUQLAR
# ══════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot bilan tanishish."""
    user = update.effective_user
    db.foydalanuvchi_saqlash(user.id, user.first_name, user.username)

    salom = (
        f"🛒 *Assalomu alaykum, {user.first_name}!*\n\n"
        f"🌟 *Fargʻona Bozor-AI* ga xush kelibsiz!\n\n"
        f"Men sizga Fargʻona bozorlaridagi narxlarni solishtirish "
        f"va xaridingizni 20-30% arzonroq qilishda yordam beraman.\n\n"
        f"🆕 *Yangi imkoniyatlar:*\n"
        f"• 📱 *Bozor Mini App* — interaktiv savatcha va vitrina!\n"
        f"• 🚕 *Yoʻlkira hisoblagichi* — lokatsiyangizga qarab taksi xarajatini hisoblaydi!\n"
        f"• 🔔 *Narx signallari* — goʻsht yoki yogʻ arzonlashsa darhol xabar beradi!\n\n"
        f"📸 *Rasm yuboring* — peshtaxta rasmini AI oʻzi oʻqiydi!\n"
        f"📝 *Xarid roʻyxati yuboring* — masalan: `5 kg kartoshka, 2 kg goʻsht`"
    )

    logo_path = os.path.join(os.path.dirname(__file__), "bozor_logo.jpg")
    if os.path.exists(logo_path):
        try:
            with open(logo_path, "rb") as photo:
                await update.message.reply_photo(
                    photo=photo,
                    caption=salom,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=asosiy_klaviatura(),
                )
                return
        except Exception as e:
            logger.error(f"Rasm yuborishda xatolik: {e}")

    await update.message.reply_text(
        salom,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=asosiy_klaviatura(),
    )


async def yordam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Batafsil yordam."""
    matn = (
        "📖 *Fargʻona Bozor-AI — Toʻliq Qoʻllanma*\n\n"
        "1. 📱 *Mini App:* Pastdagi 'Bozor Mini App' tugmasini bosing — mahsulotlarni tanlab, savat orqali solishtiring.\n\n"
        "2. 📝 *Xarid solishtirish:* Shunchaki mahsulotlarni yozing:\n"
        "`5 kg kartoshka, 2 kg goʻsht, 1 litr sut`\n\n"
        "3. 🚕 *Yoʻlkira hisoblash:* '📍 Lokatsiyamni yuborish' tugmasini bosing — bozorga borish taksisi xariddan qimmatga tushmaydimi, hisoblab beradi.\n\n"
        "4. 🔔 *Narx signali (Alert):*\n"
        "`/signal gosht 105000` — goʻsht 105 mingdan tushsa xabar keladi.\n"
        "`/signallar` — barcha faol signallaringiz.\n\n"
        "5. 📸 *Rasm yuborish:* Peshtaxtadagi narxlar suratini yuborsangiz, AI avtomatik bazaga kiritadi."
    )
    await update.message.reply_text(matn, parse_mode=ParseMode.MARKDOWN)


# ══════════════════════════════════════════════════════════
#  LOKATSIYA VA YOʻLKIRA (MASOFA)
# ══════════════════════════════════════════════════════════

async def lokatsiya_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi yuborgan lokatsiya boʻyicha masofa va yoʻlkirani hisoblash."""
    loc = update.message.location
    user_lat, user_lon = loc.latitude, loc.longitude
    context.user_data["user_lat"] = user_lat
    context.user_data["user_lon"] = user_lon

    oxirgi_xarid = context.user_data.get("oxirgi_solishtirish")

    if oxirgi_xarid:
        natija = xaridni_yolkira_bilan_solishtir(oxirgi_xarid, user_lat, user_lon)
        
        msg = "🚕 *YOʻLKIRA VA SOF TEJASH TAHLILI*\n\n"
        msg += f"📍 Sizning joylashuvingiz qabul qilindi.\n"
        msg += "━" * 30 + "\n"

        for bozor, data in sorted(natija["bozorlar"].items(), key=lambda x: x[1]["umumiy_xarajat"]):
            msg += f"\n🏪 *{bozor}*\n"
            msg += f"  • Masofa: ~{data['masofa_km']} km\n"
            msg += f"  • Mahsulotlar: {data['mahsulot_jami']:,.0f} soʻm\n"
            if data["yolkira"] > 0:
                msg += f"  • Borib-kelish taksisi: {data['yolkira']:,.0f} soʻm\n"
            else:
                msg += f"  • Yoʻlkira: 0 soʻm (Piyoda yaqin)\n"
            msg += f"  💰 *Jami xarajat: {data['umumiy_xarajat']:,.0f} soʻm*\n"

        msg += "\n" + "━" * 30 + "\n"
        msg += f"🏆 *Eng tejamkor tanlov:* {natija['eng_yaxshi']['bozor']}\n\n"
        msg += natija["maslahat"]

        await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
    else:
        masofalar = bozorlar_masofasi_va_yolkira(user_lat, user_lon)
        msg = "📍 *Bozorlargacha masofa va taksi narxlari (borib-kelish):*\n\n"
        for bozor, info in masofalar.items():
            if info["yolkira"] > 0:
                msg += f"🏪 *{bozor}*: ~{info['masofa_km']} km (Taksi: ~{info['yolkira']:,.0f} soʻm)\n"
            else:
                msg += f"🏪 *{bozor}*: Piyoda yaqin (0 soʻm)\n"
        msg += "\n💡 Endi xarid roʻyxatingizni yozing (masalan: `5 kg kartoshka, 2 kg gosht`), sof foydani hisoblab beraman!"
        await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)


# ══════════════════════════════════════════════════════════
#  NARX SIGNALLARI (ALERTS)
# ══════════════════════════════════════════════════════════

async def signal_qoshish_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /signal mahsulot narx
    Misol: /signal gosht 105000
    """
    if len(context.args) < 2:
        await update.message.reply_text(
            "🔔 *Narx signali oʻrnatish:*\n\n"
            "Format: `/signal [mahsulot] [istalgan_narx]`\n\n"
            "Misollar:\n"
            "• `/signal gosht 105000` (Goʻsht 105 ming yoki arzonroq boʻlsa xabar beradi)\n"
            "• `/signal kartoshka 4500`\n"
            "• `/signal yog 17000`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    mahsulot = context.args[0].lower().strip()
    try:
        narx = float(context.args[1].replace(" ", "").replace(",", ""))
    except ValueError:
        await update.message.reply_text("⚠️ Narxni son shaklida kiriting. Masalan: `/signal gosht 105000`",
                                        parse_mode=ParseMode.MARKDOWN)
        return

    user_id = update.effective_user.id
    db.signal_qoshish(user_id, mahsulot, narx)

    await update.message.reply_text(
        f"✅ *Signal saqlandi!*\n\n"
        f"📦 Mahsulot: *{mahsulot.capitalize()}*\n"
        f"🎯 Kutilayotgan narx: *{narx:,.0f} soʻm* yoki arzonroq\n\n"
        f"Bozorlardan biri ushbu narxni qayd etishi bilan sizga darhol xabar yuboraman! 🔔",
        parse_mode=ParseMode.MARKDOWN,
    )


async def signallar_royxati(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/signallar — foydalanuvchining barcha faol signallari."""
    user_id = update.effective_user.id
    signallar = db.foydalanuvchi_signallari(user_id)

    if not signallar:
        await update.message.reply_text(
            "🔔 Sizda hozircha faol narx signallari yoʻq.\n\n"
            "Signal qoʻshish: `/signal gosht 105000`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    msg = "🔔 *Sizning faol narx signallaringiz:*\n\n"
    keyboard = []
    for s in signallar:
        msg += f"• *{s['mahsulot_nomi'].capitalize()}* — {s['maqsad_narx']:,.0f} soʻm yoki arzonroq\n"
        keyboard.append([
            InlineKeyboardButton(f"❌ Oʻchirish: {s['mahsulot_nomi']}", callback_data=f"delsig_{s['id']}")
        ])

    await update.message.reply_text(
        msg,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def signal_ochirish_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Signalni oʻchirish callback."""
    query = update.callback_query
    await query.answer()

    data = query.data
    if data.startswith("delsig_"):
        sig_id = int(data.replace("delsig_", ""))
        user_id = update.effective_user.id
        db.signal_ochirish(sig_id, user_id)
        await query.edit_message_text("✅ Signal oʻchirildi.")


async def signallarni_tekshirib_ogohlantir(bot, mahsulot_nomi: str, narx: float, bozor_nomi: str):
    """Yangi narx kiritilganda mos signallarga bildirishnoma yuborish."""
    try:
        moslar = db.mos_signallarni_topish(mahsulot_nomi, narx)
        for s in moslar:
            user_id = s["user_id"]
            xabar = (
                f"🎉 *NARX SIGNALI ISHLADI!*\n\n"
                f"Siz kutgan mahsulot arzonlashdi:\n"
                f"📦 *{mahsulot_nomi.capitalize()}*\n"
                f"💰 Narxi: *{narx:,.0f} soʻm*\n"
                f"🏪 Bozor: *{bozor_nomi}*\n"
                f"🎯 Siz belgilagan narx: {s['maqsad_narx']:,.0f} soʻm\n\n"
                f"Hoziroq xarid qilishingiz mumkin! 🛒"
            )
            await bot.send_message(chat_id=user_id, text=xabar, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        logger.error(f"Signallarni ogohlantirishda xatolik: {e}")


# ══════════════════════════════════════════════════════════
#  TELEGRAM WEB APP MAʼLUMOTLARINI QABUL QILISH
# ══════════════════════════════════════════════════════════

async def webapp_data_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mini App orqali yuborilgan savat maʼlumotlarini qabul qilish."""
    data = update.message.web_app_data.data
    logger.info(f"Web App maʼlumot keldi: {data}")
    await update.message.reply_text(f"📱 *Mini App'dan qabul qilindi:*\n`{data}`", parse_mode=ParseMode.MARKDOWN)
    await _xarid_solishtirish(update, context, data)


# ══════════════════════════════════════════════════════════
#  XARID ROʻYXATI VA SOLISHTIRISH
# ══════════════════════════════════════════════════════════

async def solishtir_buyruq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/solishtir buyrugʻi."""
    if context.args:
        matn = " ".join(context.args)
        await _xarid_solishtirish(update, context, matn)
    else:
        await update.message.reply_text(
            "📝 *Xarid roʻyxatingizni yozing:*\n\n"
            "Misol: `5 kg kartoshka, 2 kg goʻsht, 1 litr sut`",
            parse_mode=ParseMode.MARKDOWN,
        )
        context.user_data["kutilmoqda"] = "xarid_royxati"


async def matn_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Matnli xabarlar."""
    matn = update.message.text.strip()

    if matn == "📝 Xaridni solishtirish":
        await solishtir_buyruq(update, context)
        return
    elif matn == "📊 Statistika":
        await statistika(update, context)
        return
    elif matn == "🔔 Narx signallari":
        await signallar_royxati(update, context)
        return
    elif matn == "📖 Yordam":
        await yordam(update, context)
        return

    kutilmoqda = context.user_data.get("kutilmoqda")
    if kutilmoqda == "xarid_royxati":
        context.user_data.pop("kutilmoqda", None)
        await _xarid_solishtirish(update, context, matn)
        return

    if "," in matn or "\n" in matn or any(w in matn.lower() for w in ["kg", "dona", "litr"]):
        await _xarid_solishtirish(update, context, matn)
    else:
        narxlar = db.oxirgi_narxlar(matn, kunlar=7)
        if narxlar:
            hisobot = mahsulot_narx_tarixi(matn, kunlar=7)
            await update.message.reply_text(hisobot, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(
                f"🤔 \"{matn}\" uchun narx topilmadi.\n"
                f"Xarid solishtirish uchun: `5 kg kartoshka, 2 kg gosht` deb yozing.",
            )


async def _xarid_solishtirish(update: Update, context: ContextTypes.DEFAULT_TYPE, matn: str):
    """Xarid roʻyxatini tahlil qilish va narxlarni solishtirish."""
    await update.message.reply_text("🔄 Xarid roʻyxati tahlil qilinmoqda...")

    try:
        royxat = xarid_royxati_tahlil(matn)
        if not royxat:
            await update.message.reply_text(
                "😕 Xarid roʻyxatini tushunib boʻlmadi.\nMasalan: `5 kg kartoshka, 2 kg gosht`"
            )
            return

        natija = narxlarni_solishtir(royxat)
        hisobot = solishtirish_hisoboti(natija)

        context.user_data["oxirgi_solishtirish"] = natija

        keyboard = [
            [InlineKeyboardButton("🚕 Yoʻlkira bilan sof tejashni hisoblash", callback_data="calc_taxi")]
        ]

        await update.message.reply_text(
            hisobot,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    except Exception as e:
        logger.error(f"Solishtirish xatolik: {e}")
        await update.message.reply_text("❌ Solishtirishda xatolik yuz berdi.")


async def calc_taxi_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yoʻlkirani hisoblash tugmasi bosilganda."""
    query = update.callback_query
    await query.answer()

    user_lat = context.user_data.get("user_lat")
    user_lon = context.user_data.get("user_lon")
    oxirgi_xarid = context.user_data.get("oxirgi_solishtirish")

    if not oxirgi_xarid:
        await query.message.reply_text("⚠️ Avval xarid roʻyxatini yuboring.")
        return

    if user_lat and user_lon:
        natija = xaridni_yolkira_bilan_solishtir(oxirgi_xarid, user_lat, user_lon)
        msg = f"🚕 *Yoʻlkira hisobga olinganda:*\n\n"
        msg += f"🏆 Eng tejamkor: *{natija['eng_yaxshi']['bozor']}*\n"
        msg += f"💰 Jami xarajat (mahsulot + taksi): *{natija['eng_yaxshi']['jami']:,.0f} soʻm*\n\n"
        msg += natija["maslahat"]
        await query.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
    else:
        await query.message.reply_text(
            "📍 Aniq taksi yoʻlkirasini hisoblash uchun pastdagi **'📍 Lokatsiyamni yuborish'** tugmasini bosing!",
            parse_mode=ParseMode.MARKDOWN,
        )


# ══════════════════════════════════════════════════════════
#  RASM OCR VA NARX SAQLASH
# ══════════════════════════════════════════════════════════

async def rasm_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Peshtaxta rasmini qabul qilish."""
    await update.message.reply_text("🔍 Rasmdagi narxlar oʻqilmoqda... Kuting.")

    try:
        photo = update.message.photo[-1]
        file = await photo.get_file()

        rasm_bytes = BytesIO()
        await file.download_to_memory(rasm_bytes)
        rasm_bytes = rasm_bytes.getvalue()

        narxlar = rasmdan_narxlar_olish(rasm_bytes=rasm_bytes)
        if not narxlar:
            await update.message.reply_text("😕 Narxlarni oʻqib boʻlmadi. Yaqinroqdan va aniqroq oling.")
            return

        matn = f"✅ *{len(narxlar)} ta mahsulot topildi:*\n\n"
        for i, n in enumerate(narxlar, 1):
            matn += f"{i}. {n['mahsulot'].capitalize()} — *{n['narx']:,.0f} soʻm*/{n.get('olchov', 'kg')}\n"
        matn += "\n📍 Qaysi bozorda rasmga oldingiz?"

        keyboard = []
        for kod, info in BOZORLAR.items():
            keyboard.append([InlineKeyboardButton(info["nomi"], callback_data=f"bozor_{kod}")])

        context.user_data["ocr_narxlar"] = narxlar
        context.user_data["rasm_id"] = file.file_unique_id

        await update.message.reply_text(
            matn,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    except Exception as e:
        logger.error(f"OCR xatolik: {e}")
        await update.message.reply_text("❌ Rasmni qayta ishlashda xatolik yuz berdi.")


async def bozor_tanlash_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bozor tanlangandan soʻng narxlarni bazaga yozish va signallarni ogohlantirish."""
    query = update.callback_query
    await query.answer()

    bozor_kodi = query.data.replace("bozor_", "")
    bozor_info = BOZORLAR.get(bozor_kodi, {"nomi": bozor_kodi})
    bozor_nomi = bozor_info["nomi"]
    narxlar = context.user_data.get("ocr_narxlar", [])
    user_id = update.effective_user.id

    bozor = db.bozor_topish(bozor_kodi)
    if not bozor:
        db.bozor_qoshish(bozor_kodi, bozor_nomi, bozor_info.get("manzil"), bozor_info.get("lat"), bozor_info.get("lon"))
        bozor = db.bozor_topish(bozor_kodi)

    saqlangan = 0
    for n in narxlar:
        try:
            m_id = db.mahsulot_qoshish(n["mahsulot"], mahsulot_kategoriyasini_top(n["mahsulot"]), n.get("olchov", "kg"))
            db.narx_qoshish(m_id, bozor["id"], n["narx"], n.get("olchov", "kg"), "ocr", user_id)
            saqlangan += 1

            await signallarni_tekshirib_ogohlantir(context.bot, n["mahsulot"], n["narx"], bozor_nomi)
        except Exception as e:
            logger.error(f"Narx yozishda xatolik: {e}")

    await query.edit_message_text(
        f"✅ *{saqlangan} ta narx saqlandi!*\n🏪 Bozor: *{bozor_nomi}*\nKatta rahmat! 🙏",
        parse_mode=ParseMode.MARKDOWN,
    )


async def statistika(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Statistika."""
    stat = db.statistika()
    matn = (
        "📊 *Fargʻona Bozor-AI — Statistika*\n\n"
        f"🏪 Bozorlar: *{stat['bozorlar']}*\n"
        f"📦 Mahsulotlar: *{stat['mahsulotlar']}*\n"
        f"💰 Narxlar: *{stat['jami_narxlar']}*\n"
        f"📅 Bugungi narxlar: *{stat['bugungi_narxlar']}*\n"
        f"👥 Foydalanuvchilar: *{stat['foydalanuvchilar']}*\n"
    )
    await update.message.reply_text(matn, parse_mode=ParseMode.MARKDOWN)


# ══════════════════════════════════════════════════════════
#  BOTNI ISHGA TUSHIRISH
# ══════════════════════════════════════════════════════════

def main():
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN yoʻq!")
        return

    db.init_db()
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("yordam", yordam))
    app.add_handler(CommandHandler("solishtir", solishtir_buyruq))
    app.add_handler(CommandHandler("signal", signal_qoshish_cmd))
    app.add_handler(CommandHandler("signallar", signallar_royxati))
    app.add_handler(CommandHandler("statistika", statistika))

    app.add_handler(MessageHandler(filters.LOCATION, lokatsiya_qabul_qilish))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, webapp_data_qabul_qilish))
    app.add_handler(MessageHandler(filters.PHOTO, rasm_qabul_qilish))

    app.add_handler(CallbackQueryHandler(bozor_tanlash_callback, pattern=r"^bozor_"))
    app.add_handler(CallbackQueryHandler(signal_ochirish_callback, pattern=r"^delsig_"))
    app.add_handler(CallbackQueryHandler(calc_taxi_callback, pattern=r"^calc_taxi$"))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, matn_qabul_qilish))

    logger.info("🚀 Fargʻona Bozor-AI barcha yangi funksiyalar bilan ishga tushdi!")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
