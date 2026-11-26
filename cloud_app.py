"""
Fargʻona Bozor-AI — Bulutli Server (Cloud 24/7) ishga tushiruvchisi.
Render.com / Railway / Koyeb kabi bepul bulutli serverlarda ham Telegram botni,
ham Bozor Mini App veb-saytini bitta portda ishga tushiradi.
"""
import os
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
import bot

PORT = int(os.environ.get("PORT", 10000))
WEBAPP_DIR = os.path.join(os.path.dirname(__file__), "webapp")


class CloudWebHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEBAPP_DIR, **kwargs)

    def log_message(self, format, *args):
        pass  # Konsolni toza saqlash


def run_web_server():
    server = HTTPServer(("0.0.0.0", PORT), CloudWebHandler)
    print(f"🌐 Mini App va Health-check serveri {PORT}-portda ishga tushdi!")
    server.serve_forever()


if __name__ == "__main__":
    # 1. Veb-serverni (Mini App + Render port tekshiruvi) fonda yoqish
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()

    # 2. Asosiy Telegram botni ishga tushirish
    bot.main()
