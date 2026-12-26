import asyncio
import os
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, DisconnectEvent, CommentEvent, GiftEvent, EnvelopeEvent

USERNAME = os.getenv("TIKTOK_USER", "test_username")

client = TikTokLiveClient(unique_id=USERNAME)

@client.on(ConnectEvent)
async def on_connect(event: ConnectEvent):
    print(f"✅ Qoşuldu: @{event.unique_id} (Room ID: {client.room_id})")

@client.on(DisconnectEvent)
async def on_disconnect(event: DisconnectEvent):
    print("❌ Bağlantı kəsildi")

@client.on(CommentEvent)
async def on_comment(event: CommentEvent):
    print(f"💬 {event.user.unique_id}: {event.comment}")

@client.on(GiftEvent)
async def on_gift(event: GiftEvent):
    print(f"🎁 Hədiyyə: {event.user.unique_id} -> {event.gift.name} x{event.repeat_count}")

@client.on(EnvelopeEvent)
async def on_envelope(event: EnvelopeEvent):
    print(f"📦 SANDIQ/ZARF GƏLDİ!")
    print(f"   envelope_id: {event.envelope_info.envelope_id}")
    print(f"   diamond_count: {event.envelope_info.diamond_count}")
    print(f"   people_count: {event.envelope_info.people_count}")
    print(f"   unpack_at: {event.envelope_info.unpack_at}")

async def main():
    print(f"🔍 @{USERNAME} yoxlanılır...")
    try:
        await client.start()
    except Exception as e:
        print(f"❌ Xəta: {e}")

if __name__ == "__main__":
    asyncio.run(main())
