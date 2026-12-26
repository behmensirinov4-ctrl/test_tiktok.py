import asyncio
import os
import sys
import logging

from TikTokLive import TikTokLiveClient
from TikTokLive.events import (
    ConnectEvent, DisconnectEvent, CommentEvent, GiftEvent, EnvelopeEvent
)

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("tiktok_test")

USERNAME = os.getenv("TIKTOK_USER", "").strip().lstrip("@")

if not USERNAME:
    log.error("TIKTOK_USER environment dəyişəni yoxdur")
    sys.exit(1)

client = TikTokLiveClient(unique_id=USERNAME)


@client.on(ConnectEvent)
async def on_connect(event: ConnectEvent):
    log.info("✅ Qoşuldu: @%s (Room ID: %s)", event.unique_id, client.room_id)


@client.on(DisconnectEvent)
async def on_disconnect(event: DisconnectEvent):
    log.info("❌ Bağlantı kəsildi")


@client.on(CommentEvent)
async def on_comment(event: CommentEvent):
    log.info("💬 %s: %s", event.user.unique_id, event.comment)


@client.on(GiftEvent)
async def on_gift(event: GiftEvent):
    log.info("🎁 Hədiyyə: %s -> %s x%s",
             event.user.unique_id, event.gift.name, event.repeat_count)


@client.on(EnvelopeEvent)
async def on_envelope(event: EnvelopeEvent):
    log.info("📦 SANDIQ/ZARF GƏLDİ!")
    log.info("   envelope_id: %s", event.envelope_info.envelope_id)
    log.info("   diamond_count: %s", event.envelope_info.diamond_count)
    log.info("   people_count: %s", event.envelope_info.people_count)
    log.info("   unpack_at: %s", event.envelope_info.unpack_at)


async def handle_http(reader, writer):
    try:
        await reader.read(1024)
        body = b"OK"
        writer.write(
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n"
            b"Content-Length: " + str(len(body)).encode() +
            b"\r\nConnection: close\r\n\r\n" + body
        )
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()


async def start_health_server():
    port = int(os.getenv("PORT", "10000"))
    await asyncio.start_server(handle_http, "0.0.0.0", port)
    log.info("Health server port=%s", port)


async def main():
    await start_health_server()
    log.info("🔍 @%s yoxlanılır...", USERNAME)

    while True:
        try:
            await client.start()
        except Exception as e:
            log.error("❌ Xəta: %s", e)
        log.info("60 saniyə sonra yenidən cəhd...")
        await asyncio.sleep(60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
