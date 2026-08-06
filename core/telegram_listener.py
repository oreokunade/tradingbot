import os
import asyncio
from telethon import TelegramClient, events
from core.signal_parser import SignalParser

class TelegramSignalListener:
    def __init__(self, api_id: int, api_hash: str, phone_number: str, channel_id: int, on_signal_callback):
        self.api_id = api_id
        self.api_hash = api_hash
        self.phone_number = phone_number
        
        # Telethon uses sessions file (e.g. session_name.session) to maintain login
        # We store it in ./sessions so it persists across Docker container restarts
        os.makedirs('sessions', exist_ok=True)
        self.client = TelegramClient('sessions/telegram_user', self.api_id, self.api_hash)
        
        self.channel_id = channel_id
        self.parser = SignalParser()
        self.on_signal_callback = on_signal_callback

    async def start(self):
        """Connect and start listening for signals"""
        # If not logged in, it will print instructions to stdout. 
        # For a headless docker container, this requires interactive setup the first time.
        await self.client.start(phone=self.phone_number)
        print(f"✅ Connected to Telegram! Listening to channel: {self.channel_id}")
        
        @self.client.on(events.NewMessage(chats=self.channel_id))
        async def handler(event):
            message_text = event.message.message
            signal_data = self.parser.parse_message(message_text)
            
            if signal_data:
                print(f"🔔 Parsed New Signal: {signal_data['direction']} {signal_data['asset']} for {signal_data['duration']}m")
                # Fire the callback with the parsed signal
                await self.on_signal_callback(signal_data)
        
        # Run until disconnected
        await self.client.run_until_disconnected()
