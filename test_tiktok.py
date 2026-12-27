import asyncio
import os
import sys
import logging

from TikTokLive import TikTokLiveClient
from TikTokLive.events import (
    ConnectEvent, DisconnectEvent, CommentEvent, GiftEvent, EnvelopeEvent
)
from TikTokLive.client.web.web_settings import WebDefaults
from telegram import Bot

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("tiktok_bot")

# ---------------------------------------------------------------- Konfiqurasiya
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
TARGET_CHAT_ID = os.getenv("TARGET_CHAT_ID", "").strip()
EULER_API_KEY = os.getenv("EULER_API_KEY", "").strip()
USERS = [u.strip().lstrip("@") for u in os.getenv("TIKTOK_USERS", "").split(",") if u.strip()]

if not BOT_TOKEN or not TARGET_CHAT_ID or not USERS:
    log.error("BOT_TOKEN, TARGET_CHAT_ID, TIKTOK_USERS mütləqdir")
    sys.exit(1)

if EULER_API_KEY:
    WebDefaults.tiktok_sign_api_key = EULER_API_KEY
    log.info("Euler Stream API açarı təyin edildi")
else:
    log.warning("EULER_API_KEY yoxdur, anonim limitlər tətbiq olunacaq")

bot = Bot(token=BOT_TOKEN)


# ---------------------------------------------------------------- Telegram
async def send_to_telegram(text: str, url: str = None):
    try:
        markup = None
        if url:
            markup = {"inline_keyboard": [[{"text": "🔗 CANLI YAYIMA KEÇ", "url": url}]]}
        await bot.send_message(
            chat_id=TARGET_CHAT_ID,
            text=text,
            reply_markup=markup,
            disable_web_page_preview=True,
        )
    except Exception as e:
        log.error("Telegram xətası: %s", e)


# ---------------------------------------------------------------- TikTok izləmə
async def watch_user(username: str):
    client = TikTokLiveClient(unique_id=username)

    @client.on(ConnectEvent)
    async def on_connect(event: ConnectEvent):
        log.info("✅ @%s qoşuldu (Room ID: %s)", username, client.room_id)

    @client.on(DisconnectEvent)
    async def on_disconnect(event: DisconnectEvent):
        log.info("❌ @%s bağlantı kəsildi", username)

    @client.on(CommentEvent)
    async def on_comment(event: CommentEvent):
        text = getattr(event, "comment", "") or ""
        if "box" in text.lower() or "sandıq" in text.lower() or "çanta" in text.lower():
            log.info("💬 @%s: %s", username, text)

    @client.on(EnvelopeEvent)
    async def on_envelope(event: EnvelopeEvent):
        log.info("📦 @%s SANDIQ/ZARF GƏLDİ!", username)
        url = f"https://www.tiktok.com/@{username}/live"
        text = (
            f"🎁 TİKTOK CANLI YAYIM MÜKAFATI\n\n"
            f"👤 İstifadəçi: @{username}\n"
            f"📦 Sandıq: {event.envelope_info.diamond_count}\n"
            f"👁 İzləyici: {event.envelope_info.people_count}\n"
            f"🎯 Şans: %100\n\n"
            f"📢 Canlı yayıma keçid edin:\n"
        )
        await send_to_telegram(text, url)

    try:
        await client.start()
        await client.run_until_disconnected()
    except Exception as e:
        log.error("❌ @%s xəta: %s", username, e)


# ---------------------------------------------------------------- Health server
async def handle_http(reader, writer):
    try:
        await reader.read(1024)
        writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()


async def start_health_server():
    port = int(os.getenv("PORT", "10000"))
    await asyncio.start_server(handle_http, "0.0.0.0", port)
    log.info("Health server port=%s", port)


# ---------------------------------------------------------------- Main
async def main():
    await start_health_server()
    log.info("İzlənəcək hesablar: %s", USERS)

    tasks = []
    for u in USERS:
        tasks.append(asyncio.create_task(watch_user(u)))
        await asyncio.sleep(2)  # hesablar arasında 2 saniyə fasilə

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
