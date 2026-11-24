"""
Fargʻona Bozor-AI — Asosiy Telegram Bot
Narxlar va mahsulotlar solishtirgichi
"""
import logging
import os
import tempfile
from io import BytesIO

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

import database as db
from ocr_engine import rasmdan_narxlar_olish, xarid_royxati_tahlil, mahsulot_kategoriyasini_top
from price_comparator import narxlarni_solishtir, solishtirish_hisoboti, mahsulot_narx_tarixi
from config import TELEGRAM_BOT_TOKEN, BOZORLAR

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Conversation states
BOZOR_TANLASH, NARX_TASDIQLASH = range(2)


# ══════════════════════════════════════════════════════════
#  ASOSIY BUYRUQʻLAR
# ══════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot bilan tanishish."""
    user = update.effective_user
    db.foydalanuvchi_saqlash(user.id, user.first_name, user.username)

    salom = (
        f"🛒 **Assalomu alaykum, {user.first_name}!**\n\n"
        f"**Fargʻona Bozor-AI**ga xush kelibsiz!\n\n"
        f"Men sizga Fargʻona bozorlaridagi narxlarni solishtirish "
        f"va eng arzon xarid qilish joyini topishda yordam beraman.\n\n"
        f"📸 **Rasm yuboring** — peshtaxtadagi narxlarni rasmga oling, "
        f"men OCR texnologiyasi bilan oʻqib olaman.\n\n"
        f"📝 **Xarid roʻyxati yuboring** — masalan:\n"
        f"`5 kg kartoshka, 2 kg goʻsht, 1 litr sut`\n\n"
        f"Buyruqlar:\n"
        f"/narx — Mahsulot narxini tekshirish\n"
        f"/solishtir — Xarid roʻyxatini solishtirish\n"
        f"/bozorlar — Bozorlar roʻyxati\n"
        f"/narx\\_qosh — Narx qoʻlda kiritish\n"
        f"/statistika — Umumiy statistika\n"
        f"/yordam — Batafsil yordam\n"
    )

    await update.message.reply_text(salom, parse_mode=ParseMode.MARKDOWN)


async def yordam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Batafsil yordam."""
    matn = (
        "📖 **Fargʻona Bozor-AI — Qoʻllanma**\n\n"
        "**1. 📸 Rasm bilan narx kiritish:**\n"
        "Bozordagi narxlar yozilgan peshtaxtani rasmga oling va menga yuboring. "
        "AI rasmdagi mahsulot va narxlarni avtomatik oʻqib oladi.\n\n"
        "**2. 📝 Xarid roʻyxatini solishtirish:**\n"
        "Xarid qilmoqchi boʻlgan mahsulotlaringizni yozing:\n"
        "`5 kg kartoshka, 2 kg goʻsht, 3 kg sabzi, 10 dona tuxum`\n"
        "Men qaysi bozorga borsangiz arzonroq tushishini hisoblab beraman.\n\n"
        "**3. 💰 Narx tekshirish:**\n"
        "`/narx kartoshka` — kartoshkaning barcha bozorlardagi narxini koʻrish\n\n"
        "**4. ✏️ Narx qoʻlda kiritish:**\n"
        "`/narx_qosh kartoshka 5000 markaziy` — Markaziy bozordagi kartoshka 5000 soʻm\n\n"
        "**5. 📊 Statistika:**\n"
        "`/statistika` — bazadagi maʻlumotlar haqida\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "💡 **Maslahat:** Qancha koʻp odam narx kiritsa, "
        "maʻlumotlar shuncha aniq boʻladi. Oʻz bozoringizdagi "
        "narxlarni ham kiritib qoʻying!"
    )
    await update.message.reply_text(matn, parse_mode=ParseMode.MARKDOWN)


# ══════════════════════════════════════════════════════════
#  RASM BILAN ISHLASH (OCR)
# ══════════════════════════════════════════════════════════

async def rasm_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi yuborgan rasmni OCR bilan oʻqish."""
    await update.message.reply_text("🔍 Rasmni tahlil qilyapman... Biroz kuting.")

    try:
        # Rasmni yuklab olish
        photo = update.message.photo[-1]  # Eng katta oʻlcham
        file = await photo.get_file()

        rasm_bytes = BytesIO()
        await file.download_to_memory(rasm_bytes)
        rasm_bytes = rasm_bytes.getvalue()

        # OCR
        narxlar = rasmdan_narxlar_olish(rasm_bytes=rasm_bytes)

        if not narxlar:
            await update.message.reply_text(
                "😕 Rasmdagi narxlarni oʻqib boʻlmadi.\n\n"
                "💡 Maslahatlar:\n"
                "• Rasmni yaqinroqdan oling\n"
                "• Narxlar aniq koʻrinishi kerak\n"
                "• Yoriqlashtirib qayta yuboring"
            )
            return

        # Natijalarni koʻrsatish va bozor tanlashni soʻrash
        matn = f"✅ **{len(narxlar)} ta mahsulot topildi:**\n\n"
        for i, n in enumerate(narxlar, 1):
            matn += f"{i}. {n['mahsulot'].capitalize()} — **{n['narx']:,.0f} soʻm**/{n.get('olchov', 'kg')}\n"

        matn += "\n📍 Qaysi bozorda rasmga oldingiz?"

        # Bozor tanlash tugmalari
        keyboard = []
        for kod, nomi in BOZORLAR.items():
            keyboard.append([InlineKeyboardButton(nomi, callback_data=f"bozor_{kod}")])

        context.user_data["ocr_narxlar"] = narxlar
        context.user_data["rasm_id"] = file.file_unique_id

        await update.message.reply_text(
            matn,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    except Exception as e:
        logger.error(f"OCR xatolik: {e}")
        await update.message.reply_text(
            "❌ Rasmni qayta ishlashda xatolik yuz berdi.\n"
            "Iltimos, qayta urinib koʻring."
        )


async def bozor_tanlash_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi bozor tanlagandan keyin narxlarni bazaga saqlash."""
    query = update.callback_query
    await query.answer()

    data = query.data
    if not data.startswith("bozor_"):
        return

    bozor_kodi = data.replace("bozor_", "")
    bozor_nomi = BOZORLAR.get(bozor_kodi, bozor_kodi)
    narxlar = context.user_data.get("ocr_narxlar", [])
    rasm_id = context.user_data.get("rasm_id")
    user_id = update.effective_user.id

    if not narxlar:
        await query.edit_message_text("⚠️ Narxlar topilmadi. Qayta urinib koʻring.")
        return

    # Bozorni bazaga qoʻshish
    bozor = db.bozor_topish(bozor_kodi)
    if not bozor:
        db.bozor_qoshish(bozor_kodi, bozor_nomi)
        bozor = db.bozor_topish(bozor_kodi)

    saqlangan = 0
    for n in narxlar:
        try:
            kategoriya = mahsulot_kategoriyasini_top(n["mahsulot"])
            mahsulot_id = db.mahsulot_qoshish(
                n["mahsulot"], kategoriya, n.get("olchov", "kg")
            )
            db.narx_qoshish(
                mahsulot_id=mahsulot_id,
                bozor_id=bozor["id"],
                narx=n["narx"],
                olchov=n.get("olchov", "kg"),
                manba="ocr",
                foydalanuvchi_id=user_id,
                rasm_id=rasm_id,
            )
            saqlangan += 1
        except Exception as e:
            logger.error(f"Narx saqlash xatolik: {e}")

    await query.edit_message_text(
        f"✅ **{saqlangan} ta narx saqlandi!**\n\n"
        f"🏪 Bozor: {bozor_nomi}\n"
        f"📅 Sana: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        f"Rahmat! Siz bozor narxlari bazasiga hissa qoʻshdingiz! 🙏",
        parse_mode=ParseMode.MARKDOWN,
    )

    # Tozalash
    context.user_data.pop("ocr_narxlar", None)
    context.user_data.pop("rasm_id", None)


# ══════════════════════════════════════════════════════════
#  XARID ROʻYXATI VA SOLISHTIRISH
# ══════════════════════════════════════════════════════════

async def solishtir_buyruq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/solishtir buyruqi — xarid roʻyxatini kiritish."""
    if context.args:
        matn = " ".join(context.args)
        await _xarid_solishtirish(update, matn)
    else:
        await update.message.reply_text(
            "📝 **Xarid roʻyxatingizni yozing:**\n\n"
            "Misol:\n"
            "`5 kg kartoshka, 2 kg goʻsht, 1 litr sut, 10 dona tuxum`\n\n"
            "Yoki har bir mahsulotni alohida qatorda yozing:\n"
            "```\n"
            "5 kg kartoshka\n"
            "2 kg goʻsht\n"
            "3 kg sabzi\n"
            "1 litr sut\n"
            "```",
            parse_mode=ParseMode.MARKDOWN,
        )
        context.user_data["kutilmoqda"] = "xarid_royxati"


async def matn_qabul_qilish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Oddiy matn xabarini qayta ishlash."""
    matn = update.message.text.strip()
    kutilmoqda = context.user_data.get("kutilmoqda")

    if kutilmoqda == "xarid_royxati":
        context.user_data.pop("kutilmoqda", None)
        await _xarid_solishtirish(update, matn)
        return

    if kutilmoqda == "narx_qoshish_mahsulot":
        context.user_data["narx_qoshish"] = {"mahsulot": matn}
        context.user_data["kutilmoqda"] = "narx_qoshish_narx"
        await update.message.reply_text(
            f"💰 **{matn.capitalize()}** uchun narxni kiriting (faqat son):\n"
            f"Misol: `5000`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    if kutilmoqda == "narx_qoshish_narx":
        try:
            narx = float(matn.replace(" ", "").replace(",", ""))
            context.user_data["narx_qoshish"]["narx"] = narx
            context.user_data["kutilmoqda"] = "narx_qoshish_bozor"

            keyboard = []
            for kod, nomi in BOZORLAR.items():
                keyboard.append([InlineKeyboardButton(nomi, callback_data=f"narxqosh_{kod}")])

            await update.message.reply_text(
                f"📍 Qaysi bozordan?",
                reply_markup=InlineKeyboardMarkup(keyboard),
            )
        except ValueError:
            await update.message.reply_text("⚠️ Faqat son kiriting. Masalan: `5000`", parse_mode=ParseMode.MARKDOWN)
        return

    # Oddiy matn — xarid roʻyxati sifatida qayta ishlash
    # Agar matnda vergul yoki "\n" boʻlsa, xarid roʻyxati deb olamiz
    if "," in matn or "\n" in matn or any(w in matn.lower() for w in ["kg", "dona", "litr"]):
        await _xarid_solishtirish(update, matn)
    else:
        # Bitta mahsulot narxini tekshirish
        narxlar = db.oxirgi_narxlar(matn, kunlar=7)
        if narxlar:
            hisobot = mahsulot_narx_tarixi(matn, kunlar=7)
            await update.message.reply_text(hisobot, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(
                f"🤔 \"{matn}\" uchun narx topilmadi.\n\n"
                f"💡 Buyruqlarni koʻrish: /yordam\n"
                f"📸 Yoki bozordagi narxlar rasmini yuboring!",
            )


async def _xarid_solishtirish(update: Update, matn: str):
    """Xarid roʻyxatini tahlil qilish va narxlarni solishtirish."""
    await update.message.reply_text("🔄 Xarid roʻyxatingizni tahlil qilyapman...")

    try:
        # AI bilan tahlil
        royxat = xarid_royxati_tahlil(matn)

        if not royxat:
            await update.message.reply_text(
                "😕 Xarid roʻyxatini tushunib boʻlmadi.\n\n"
                "💡 Masalan yozing:\n"
                "`5 kg kartoshka, 2 kg goʻsht, 1 litr sut`",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        # Nima topilganini koʻrsatish
        matn_royxat = "📋 **Xarid roʻyxatingiz:**\n"
        for item in royxat:
            matn_royxat += f"  • {item['mahsulot'].capitalize()} — {item['miqdor']} {item['olchov']}\n"

        await update.message.reply_text(matn_royxat, parse_mode=ParseMode.MARKDOWN)

        # Narxlarni solishtirish
        natija = narxlarni_solishtir(royxat)
        hisobot = solishtirish_hisoboti(natija)
        await update.message.reply_text(hisobot, parse_mode=ParseMode.MARKDOWN)

    except Exception as e:
        logger.error(f"Solishtirish xatolik: {e}")
        await update.message.reply_text(
            "❌ Solishtirish jarayonida xatolik yuz berdi.\n"
            "Iltimos, qayta urinib koʻring."
        )


# ══════════════════════════════════════════════════════════
#  NARX TEKSHIRISH VA QOʻSHISH
# ══════════════════════════════════════════════════════════

async def narx_tekshirish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/narx mahsulot_nomi — mahsulot narxini tekshirish."""
    if not context.args:
        await update.message.reply_text(
            "📝 Mahsulot nomini yozing:\n"
            "`/narx kartoshka`\n"
            "`/narx gosht`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    mahsulot = " ".join(context.args)
    hisobot = mahsulot_narx_tarixi(mahsulot, kunlar=7)
    await update.message.reply_text(hisobot, parse_mode=ParseMode.MARKDOWN)


async def narx_qoshish_buyruq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /narx_qosh — narxni qoʻlda kiritish.
    Format: /narx_qosh mahsulot narx bozor_kodi
    Misol: /narx_qosh kartoshka 5000 markaziy
    """
    if len(context.args) >= 3:
        mahsulot = context.args[0]
        try:
            narx = float(context.args[1])
        except ValueError:
            await update.message.reply_text("⚠️ Narx notoʻgʻri. Misol: `/narx_qosh kartoshka 5000 markaziy`",
                                            parse_mode=ParseMode.MARKDOWN)
            return

        bozor_kodi = context.args[2].lower()

        # Bozor
        bozor = db.bozor_topish(bozor_kodi)
        if not bozor:
            bozor_nomi = BOZORLAR.get(bozor_kodi, bozor_kodi)
            db.bozor_qoshish(bozor_kodi, bozor_nomi)
            bozor = db.bozor_topish(bozor_kodi)

        kategoriya = mahsulot_kategoriyasini_top(mahsulot)
        mahsulot_id = db.mahsulot_qoshish(mahsulot, kategoriya)
        db.narx_qoshish(
            mahsulot_id=mahsulot_id,
            bozor_id=bozor["id"],
            narx=narx,
            manba="qolda",
            foydalanuvchi_id=update.effective_user.id,
        )

        await update.message.reply_text(
            f"✅ Narx saqlandi!\n\n"
            f"📦 {mahsulot.capitalize()}\n"
            f"💰 {narx:,.0f} soʻm/kg\n"
            f"🏪 {bozor['nomi']}",
            parse_mode=ParseMode.MARKDOWN,
        )
    elif len(context.args) == 0:
        # Interaktiv rejim
        await update.message.reply_text(
            "📦 Mahsulot nomini yozing (masalan: `kartoshka`):",
            parse_mode=ParseMode.MARKDOWN,
        )
        context.user_data["kutilmoqda"] = "narx_qoshish_mahsulot"
    else:
        await update.message.reply_text(
            "⚠️ Format: `/narx_qosh mahsulot narx bozor`\n"
            "Misol: `/narx_qosh kartoshka 5000 markaziy`\n\n"
            "Yoki `/narx_qosh` bosib interaktiv kiritish.",
            parse_mode=ParseMode.MARKDOWN,
        )


async def narx_qoshish_bozor_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Interaktiv narx qoʻshish — bozor tanlash."""
    query = update.callback_query
    await query.answer()

    data = query.data
    if not data.startswith("narxqosh_"):
        return

    bozor_kodi = data.replace("narxqosh_", "")
    narx_data = context.user_data.get("narx_qoshish", {})
    mahsulot = narx_data.get("mahsulot", "")
    narx = narx_data.get("narx", 0)

    bozor = db.bozor_topish(bozor_kodi)
    if not bozor:
        bozor_nomi = BOZORLAR.get(bozor_kodi, bozor_kodi)
        db.bozor_qoshish(bozor_kodi, bozor_nomi)
        bozor = db.bozor_topish(bozor_kodi)

    kategoriya = mahsulot_kategoriyasini_top(mahsulot)
    mahsulot_id = db.mahsulot_qoshish(mahsulot, kategoriya)
    db.narx_qoshish(
        mahsulot_id=mahsulot_id,
        bozor_id=bozor["id"],
        narx=narx,
        manba="qolda",
        foydalanuvchi_id=update.effective_user.id,
    )

    await query.edit_message_text(
        f"✅ Narx saqlandi!\n\n"
        f"📦 {mahsulot.capitalize()}\n"
        f"💰 {narx:,.0f} soʻm/kg\n"
        f"🏪 {bozor['nomi']}",
        parse_mode=ParseMode.MARKDOWN,
    )

    context.user_data.pop("narx_qoshish", None)
    context.user_data.pop("kutilmoqda", None)


# ══════════════════════════════════════════════════════════
#  BOZORLAR VA STATISTIKA
# ══════════════════════════════════════════════════════════

async def bozorlar_royxati(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/bozorlar — bazadagi bozorlar."""
    bozorlar = db.bozorlar_royxati()

    if not bozorlar:
        matn = (
            "🏪 **Hozircha bozorlar kiritilmagan.**\n\n"
            "Bozor qoʻshish uchun narx rasmini yuboring "
            "yoki `/narx_qosh` buyruqi bilan narx kiriting."
        )
    else:
        matn = "🏪 **Fargʻona bozorlari:**\n\n"
        for b in bozorlar:
            matn += f"  • **{b['nomi']}** (`{b['kod']}`)"
            if b.get("manzil"):
                matn += f"\n    📍 {b['manzil']}"
            matn += "\n"

    await update.message.reply_text(matn, parse_mode=ParseMode.MARKDOWN)


async def statistika(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/statistika — umumiy statistika."""
    stat = db.statistika()
    matn = (
        "📊 **Fargʻona Bozor-AI Statistika**\n\n"
        f"🏪 Bozorlar: **{stat['bozorlar']}**\n"
        f"📦 Mahsulotlar: **{stat['mahsulotlar']}**\n"
        f"💰 Jami narxlar: **{stat['jami_narxlar']}**\n"
        f"📅 Bugungi narxlar: **{stat['bugungi_narxlar']}**\n"
        f"👥 Foydalanuvchilar: **{stat['foydalanuvchilar']}**\n"
    )
    await update.message.reply_text(matn, parse_mode=ParseMode.MARKDOWN)


# ══════════════════════════════════════════════════════════
#  DEMO MAʻLUMOTLAR (test uchun)
# ══════════════════════════════════════════════════════════

async def demo_yuklash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/demo — test maʻlumotlarini yuklash."""
    await update.message.reply_text("🔄 Demo maʻlumotlar yuklanmoqda...")

    # Bozorlar
    for kod, nomi in BOZORLAR.items():
        db.bozor_qoshish(kod, nomi)

    # Demo narxlar (soʻmda)
    demo_narxlar = {
        "markaziy": {
            "kartoshka": 5000, "sabzi": 6000, "piyoz": 4000,
            "pomidor": 12000, "bodring": 8000, "gosht": 85000,
            "tovuq": 38000, "sut": 8000, "tuxum": 2000,
            "guruch": 18000, "un": 7000, "shakar": 12000,
            "paxtayog": 28000, "non": 3000, "olma": 15000,
        },
        "ulgurji": {
            "kartoshka": 4000, "sabzi": 5000, "piyoz": 3000,
            "pomidor": 10000, "bodring": 6500, "gosht": 80000,
            "tovuq": 35000, "sut": 7500, "tuxum": 1800,
            "guruch": 16000, "un": 6000, "shakar": 11000,
            "paxtayog": 25000, "non": 2500, "olma": 12000,
        },
        "kichik_bozor": {
            "kartoshka": 5500, "sabzi": 6500, "piyoz": 4500,
            "pomidor": 13000, "bodring": 9000, "gosht": 88000,
            "tovuq": 40000, "sut": 8500, "tuxum": 2200,
            "guruch": 19000, "un": 7500, "shakar": 13000,
            "paxtayog": 29000, "non": 3500, "olma": 16000,
        },
        "mahalla_dokon": {
            "kartoshka": 6000, "sabzi": 7000, "piyoz": 5000,
            "pomidor": 15000, "bodring": 10000, "gosht": 90000,
            "tovuq": 42000, "sut": 9000, "tuxum": 2500,
            "guruch": 20000, "un": 8000, "shakar": 14000,
            "paxtayog": 30000, "non": 4000, "olma": 18000,
        },
        "super_market": {
            "kartoshka": 7000, "sabzi": 7500, "piyoz": 5500,
            "pomidor": 16000, "bodring": 11000, "gosht": 95000,
            "tovuq": 45000, "sut": 10000, "tuxum": 2800,
            "guruch": 22000, "un": 9000, "shakar": 15000,
            "paxtayog": 32000, "non": 5000, "olma": 20000,
        },
    }

    jami = 0
    for bozor_kodi, mahsulotlar in demo_narxlar.items():
        bozor = db.bozor_topish(bozor_kodi)
        for mahsulot_nomi, narx in mahsulotlar.items():
            kategoriya = mahsulot_kategoriyasini_top(mahsulot_nomi)
            olchov = "dona" if mahsulot_nomi == "tuxum" else "kg"
            if mahsulot_nomi == "sut":
                olchov = "litr"

            mahsulot_id = db.mahsulot_qoshish(mahsulot_nomi, kategoriya, olchov)
            db.narx_qoshish(
                mahsulot_id=mahsulot_id,
                bozor_id=bozor["id"],
                narx=narx,
                olchov=olchov,
                manba="demo",
            )
            jami += 1

    await update.message.reply_text(
        f"✅ **Demo maʻlumotlar yuklandi!**\n\n"
        f"🏪 {len(BOZORLAR)} ta bozor\n"
        f"💰 {jami} ta narx\n\n"
        f"Endi `/solishtir 5 kg kartoshka, 2 kg gosht` buyruqini sinab koʻring!",
        parse_mode=ParseMode.MARKDOWN,
    )


# ══════════════════════════════════════════════════════════
#  XATOLIK QAYTA ISHLASH
# ══════════════════════════════════════════════════════════

async def xatolik_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xatoliklarni qayta ishlash."""
    logger.error(f"Xatolik: {context.error}", exc_info=context.error)
    if update and update.message:
        await update.message.reply_text(
            "⚠️ Kutilmagan xatolik yuz berdi. Iltimos, qayta urinib koʻring."
        )


# ══════════════════════════════════════════════════════════
#  ASOSIY ISHGA TUSHIRISH
# ══════════════════════════════════════════════════════════

def main():
    """Botni ishga tushirish."""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN oʻrnatilmagan!")
        print("📝 .env faylida TELEGRAM_BOT_TOKEN= ni toʻldiring.")
        return

    # Ma'lumotlar bazasini yaratish
    db.init_db()
    logger.info("✅ Ma'lumotlar bazasi tayyor")

    # Bot yaratish
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Buyruqlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("yordam", yordam))
    app.add_handler(CommandHandler("help", yordam))
    app.add_handler(CommandHandler("solishtir", solishtir_buyruq))
    app.add_handler(CommandHandler("narx", narx_tekshirish))
    app.add_handler(CommandHandler("narx_qosh", narx_qoshish_buyruq))
    app.add_handler(CommandHandler("bozorlar", bozorlar_royxati))
    app.add_handler(CommandHandler("statistika", statistika))
    app.add_handler(CommandHandler("demo", demo_yuklash))

    # Rasm handler
    app.add_handler(MessageHandler(filters.PHOTO, rasm_qabul_qilish))

    # Callback (inline tugmalar)
    app.add_handler(CallbackQueryHandler(bozor_tanlash_callback, pattern=r"^bozor_"))
    app.add_handler(CallbackQueryHandler(narx_qoshish_bozor_callback, pattern=r"^narxqosh_"))

    # Matn handler (eng oxirida)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, matn_qabul_qilish))

    # Xatolik handler
    app.add_error_handler(xatolik_handler)

    # Ishga tushirish
    logger.info("🚀 Fargʻona Bozor-AI ishga tushdi!")
    print("🛒 Fargʻona Bozor-AI — Telegram Bot ishga tushdi!")
    print("📱 Telegram'da botingizni oching va /start bosing")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
