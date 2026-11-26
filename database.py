"""
Fargʻona Bozor-AI — Ma'lumotlar bazasi moduli
SQLite yordamida narxlar, bozorlar va mahsulotlarni saqlash.
"""
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """Bazaga ulanish."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Jadvallarni yaratish."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS bozorlar (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            kod         TEXT UNIQUE NOT NULL,
            nomi        TEXT NOT NULL,
            manzil      TEXT,
            lat         REAL,
            lon         REAL,
            yaratilgan  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS mahsulotlar (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nomi        TEXT UNIQUE NOT NULL,
            kategoriya  TEXT,
            olchov      TEXT DEFAULT 'kg',
            yaratilgan  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS narxlar (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            mahsulot_id     INTEGER NOT NULL REFERENCES mahsulotlar(id),
            bozor_id        INTEGER NOT NULL REFERENCES bozorlar(id),
            narx            REAL NOT NULL,
            olchov          TEXT DEFAULT 'kg',
            manba           TEXT DEFAULT 'qolda',   -- 'ocr' yoki 'qolda'
            foydalanuvchi_id INTEGER,
            sana            TEXT DEFAULT (datetime('now')),
            rasm_id         TEXT,
            UNIQUE(mahsulot_id, bozor_id, sana)
        );

        CREATE TABLE IF NOT EXISTS foydalanuvchilar (
            id              INTEGER PRIMARY KEY,
            ism             TEXT,
            username        TEXT,
            til             TEXT DEFAULT 'uz',
            yaratilgan      TEXT DEFAULT (datetime('now')),
            oxirgi_faollik  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS narx_signallari (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            mahsulot_nomi   TEXT NOT NULL,
            maqsad_narx     REAL NOT NULL,
            faol            INTEGER DEFAULT 1,
            yaratilgan      TEXT DEFAULT (datetime('now'))
        );

        CREATE INDEX IF NOT EXISTS idx_narxlar_mahsulot ON narxlar(mahsulot_id);
        CREATE INDEX IF NOT EXISTS idx_narxlar_bozor ON narxlar(bozor_id);
        CREATE INDEX IF NOT EXISTS idx_narxlar_sana ON narxlar(sana);
        CREATE INDEX IF NOT EXISTS idx_signallar_user ON narx_signallari(user_id);
    """)

    conn.commit()
    conn.close()


# ── Bozorlar ──────────────────────────────────────────────

def bozor_qoshish(kod: str, nomi: str, manzil: str = None, lat: float = None, lon: float = None) -> int:
    """Yangi bozor qoʻshish yoki koordinatalarini yangilash."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO bozorlar (kod, nomi, manzil, lat, lon) VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(kod) DO UPDATE SET
               nomi = excluded.nomi,
               manzil = COALESCE(excluded.manzil, manzil),
               lat = COALESCE(excluded.lat, lat),
               lon = COALESCE(excluded.lon, lon)
        """,
        (kod, nomi, manzil, lat, lon),
    )
    conn.commit()
    bozor_id = cur.lastrowid
    conn.close()
    return bozor_id


def bozorlar_royxati() -> list[dict]:
    """Barcha bozorlar roʻyxati."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM bozorlar ORDER BY nomi").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def bozor_topish(kod: str) -> Optional[dict]:
    """Bozorni kod boʻyicha topish."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM bozorlar WHERE kod = ?", (kod,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Mahsulotlar ───────────────────────────────────────────

def mahsulot_qoshish(nomi: str, kategoriya: str = "boshqa", olchov: str = "kg") -> int:
    """Yangi mahsulot qoʻshish yoki mavjudini qaytarish."""
    nomi_lower = nomi.lower().strip()
    conn = get_connection()
    cur = conn.cursor()

    row = conn.execute(
        "SELECT id FROM mahsulotlar WHERE LOWER(nomi) = ?", (nomi_lower,)
    ).fetchone()
    if row:
        conn.close()
        return row["id"]

    cur.execute(
        "INSERT INTO mahsulotlar (nomi, kategoriya, olchov) VALUES (?, ?, ?)",
        (nomi_lower, kategoriya, olchov),
    )
    conn.commit()
    mahsulot_id = cur.lastrowid
    conn.close()
    return mahsulot_id


def mahsulot_qidirish(nom: str) -> list[dict]:
    """Mahsulot nomini qidirish (qisman mos)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM mahsulotlar WHERE LOWER(nomi) LIKE ?",
        (f"%{nom.lower().strip()}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Narxlar ───────────────────────────────────────────────

def narx_qoshish(
    mahsulot_id: int,
    bozor_id: int,
    narx: float,
    olchov: str = "kg",
    manba: str = "qolda",
    foydalanuvchi_id: int = None,
    rasm_id: str = None,
) -> int:
    """Narx kiritish yoki yangilash."""
    conn = get_connection()
    cur = conn.cursor()
    bugun = datetime.now().strftime("%Y-%m-%d")

    # Bugungi narx bormi?
    mavjud = conn.execute(
        """SELECT id FROM narxlar
           WHERE mahsulot_id = ? AND bozor_id = ? AND DATE(sana) = ?""",
        (mahsulot_id, bozor_id, bugun),
    ).fetchone()

    if mavjud:
        cur.execute(
            "UPDATE narxlar SET narx = ?, manba = ?, foydalanuvchi_id = ?, rasm_id = ? WHERE id = ?",
            (narx, manba, foydalanuvchi_id, rasm_id, mavjud["id"]),
        )
        narx_id = mavjud["id"]
    else:
        cur.execute(
            """INSERT INTO narxlar
               (mahsulot_id, bozor_id, narx, olchov, manba, foydalanuvchi_id, rasm_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (mahsulot_id, bozor_id, narx, olchov, manba, foydalanuvchi_id, rasm_id),
        )
        narx_id = cur.lastrowid

    conn.commit()
    conn.close()
    return narx_id


def normalizatsiya(matn: str) -> str:
    """Matnni apostrof va maxsus belgilardan tozalash."""
    if not matn:
        return ""
    m = matn.lower().strip()
    # Har xil apostroflarni olib tashlash yoki oddiylashtirish
    for ch in ["ʻ", "ʼ", "'", "‘", "’", "`", '"']:
        m = m.replace(ch, "")
    return m


def oxirgi_narxlar(mahsulot_nomi: str, kunlar: int = 7) -> list[dict]:
    """Mahsulotning soʻnggi N kundagi barcha bozorlardagi narxlari."""
    conn = get_connection()
    chegarasi = (datetime.now() - timedelta(days=kunlar)).strftime("%Y-%m-%d")
    
    qidiruv_norm = normalizatsiya(mahsulot_nomi)
    
    # Avval to'g'ridan-to'g'ri qidiruv
    rows = conn.execute(
        """
        SELECT n.narx, n.olchov, n.sana, n.manba,
               b.nomi AS bozor_nomi, b.kod AS bozor_kodi,
               m.nomi AS mahsulot_nomi, m.kategoriya
        FROM narxlar n
        JOIN bozorlar b ON b.id = n.bozor_id
        JOIN mahsulotlar m ON m.id = n.mahsulot_id
        WHERE (
            LOWER(m.nomi) LIKE ? 
            OR REPLACE(REPLACE(REPLACE(REPLACE(LOWER(m.nomi), "ʻ", ""), "'", ""), "‘", ""), "’", "") LIKE ?
        )
          AND n.sana >= ?
        ORDER BY n.narx ASC
        """,
        (f"%{mahsulot_nomi.lower().strip()}%", f"%{qidiruv_norm}%", chegarasi),
    ).fetchall()
    
    conn.close()
    return [dict(r) for r in rows]


def eng_arzon_narx(mahsulot_nomi: str) -> Optional[dict]:
    """Mahsulotning eng arzon bugungi narxini topish."""
    bugun = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    row = conn.execute(
        """
        SELECT n.narx, n.olchov, n.sana,
               b.nomi AS bozor_nomi, b.kod AS bozor_kodi,
               m.nomi AS mahsulot_nomi
        FROM narxlar n
        JOIN bozorlar b ON b.id = n.bozor_id
        JOIN mahsulotlar m ON m.id = n.mahsulot_id
        WHERE LOWER(m.nomi) LIKE ?
          AND DATE(n.sana) = ?
        ORDER BY n.narx ASC
        LIMIT 1
        """,
        (f"%{mahsulot_nomi.lower().strip()}%", bugun),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def barcha_narxlar_bugungi() -> list[dict]:
    """Bugungi barcha narxlar."""
    bugun = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT n.narx, n.olchov,
               b.nomi AS bozor_nomi, b.kod AS bozor_kodi,
               m.nomi AS mahsulot_nomi, m.kategoriya
        FROM narxlar n
        JOIN bozorlar b ON b.id = n.bozor_id
        JOIN mahsulotlar m ON m.id = n.mahsulot_id
        WHERE DATE(n.sana) = ?
        ORDER BY m.nomi, n.narx ASC
        """,
        (bugun,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Foydalanuvchilar ─────────────────────────────────────

def foydalanuvchi_saqlash(user_id: int, ism: str = None, username: str = None):
    """Foydalanuvchini saqlash yoki yangilash."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO foydalanuvchilar (id, ism, username)
           VALUES (?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
               ism = COALESCE(excluded.ism, ism),
               username = COALESCE(excluded.username, username),
               oxirgi_faollik = datetime('now')
        """,
        (user_id, ism, username),
    )
    conn.commit()
    conn.close()


# ── Narx signallari (Alerts) ─────────────────────────────

def signal_qoshish(user_id: int, mahsulot_nomi: str, maqsad_narx: float) -> int:
    """Foydalanuvchi uchun yangi narx signali qoʻshish."""
    nom = normalizatsiya(mahsulot_nomi)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO narx_signallari (user_id, mahsulot_nomi, maqsad_narx)
           VALUES (?, ?, ?)""",
        (user_id, nom, maqsad_narx),
    )
    conn.commit()
    sig_id = cur.lastrowid
    conn.close()
    return sig_id


def foydalanuvchi_signallari(user_id: int) -> list[dict]:
    """Foydalanuvchining barcha faol signallari."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM narx_signallari WHERE user_id = ? AND faol = 1 ORDER BY yaratilgan DESC""",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def signal_ochirish(signal_id: int, user_id: int) -> bool:
    """Signalni oʻchirish."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE narx_signallari SET faol = 0 WHERE id = ? AND user_id = ?",
        (signal_id, user_id),
    )
    conn.commit()
    rows = cur.rowcount
    conn.close()
    return rows > 0


def mos_signallarni_topish(mahsulot_nomi: str, narx: float) -> list[dict]:
    """Ushbu mahsulot narxi belgilangan narxdan arzon yoki teng boʻlgan signallarni topish."""
    nom = normalizatsiya(mahsulot_nomi)
    conn = get_connection()
    rows = conn.execute(
        """SELECT s.id, s.user_id, s.mahsulot_nomi, s.maqsad_narx
           FROM narx_signallari s
           WHERE s.faol = 1 
             AND ? LIKE '%' || s.mahsulot_nomi || '%'
             AND ? <= s.maqsad_narx""",
        (nom, narx),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Statistika ────────────────────────────────────────────

def statistika() -> dict:
    """Umumiy statistika."""
    conn = get_connection()
    bugun = datetime.now().strftime("%Y-%m-%d")

    bozor_soni = conn.execute("SELECT COUNT(*) FROM bozorlar").fetchone()[0]
    mahsulot_soni = conn.execute("SELECT COUNT(*) FROM mahsulotlar").fetchone()[0]
    narx_soni = conn.execute("SELECT COUNT(*) FROM narxlar").fetchone()[0]
    bugungi = conn.execute(
        "SELECT COUNT(*) FROM narxlar WHERE DATE(sana) = ?", (bugun,)
    ).fetchone()[0]
    foyd_soni = conn.execute("SELECT COUNT(*) FROM foydalanuvchilar").fetchone()[0]

    conn.close()
    return {
        "bozorlar": bozor_soni,
        "mahsulotlar": mahsulot_soni,
        "jami_narxlar": narx_soni,
        "bugungi_narxlar": bugungi,
        "foydalanuvchilar": foyd_soni,
    }


# Dastur ishga tushganda jadvallarni yaratish
if __name__ == "__main__":
    init_db()
    print("✅ Ma'lumotlar bazasi tayyor!")
