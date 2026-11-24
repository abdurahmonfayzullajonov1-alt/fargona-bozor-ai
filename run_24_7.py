"""
Fargʻona Bozor-AI — 24/7 Nazoratchi (Watchdog / Supervisor).
Agar bot kutilmaganda toʻxtab qolsa yoki internet uzilsa,
uni darhol avtomatik qayta ishga tushiradi.
"""
import subprocess
import sys
import time
from pathlib import Path

PYTHON_EXE = sys.executable
BOT_SCRIPT = Path(__file__).parent / "bot.py"

print("=" * 60)
print("🚀 FARGʻONA BOZOR-AI — 24/7 NAZORATCHI ISHGA TUSHDI")
print("Bot uzluksiz ishlaydi va xatolik boʻlsa avtomatik qayta yoqiladi.")
print("=" * 60)

restarts = 0

while True:
    try:
        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Bot ishga tushirilmoqda...")
        process = subprocess.Popen([PYTHON_EXE, str(BOT_SCRIPT)])
        process.wait()
        
        restarts += 1
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ⚠️ Bot toʻxtadi! (Qayta ishga tushish soni: {restarts})")
        print("5 soniyadan soʻng qayta yoqiladi...")
        time.sleep(5)
        
    except KeyboardInterrupt:
        print("\nNazoratchi foydalanuvchi tomonidan toʻxtatildi.")
        if process:
            process.terminate()
        break
    except Exception as e:
        print(f"Nazoratchi xatoligi: {e}")
        time.sleep(10)
