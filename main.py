import os
import asyncio
from core.telegram_listener import TelegramSignalListener
from core.strategy_manager import MartingaleManager
from core.human_browser import HumanBrowserController
from core.proxy_manager import IPRoyalProxyManager
from core.iq_option_ui import IQOptionUI
from core.trading_executor import HumanTradingExecutor

class MockFingerprint:
    """Temporary class to feed mock data to browser initialization"""
    def get_fingerprint(self):
        return {
            'screen_width': 1920, 
            'screen_height': 1080, 
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

class IQOptionBot:
    def __init__(self):
        # Load environment variables
        self.telegram_api_id = int(os.getenv('TELEGRAM_API_ID', 0))
        self.telegram_api_hash = os.getenv('TELEGRAM_API_HASH', '')
        self.telegram_phone = os.getenv('TELEGRAM_PHONE', '')
        self.channel_id = int(os.getenv('TELEGRAM_CHANNEL_ID', 0))
        
        self.iq_email = os.getenv('IQ_EMAIL', '')
        self.iq_pass = os.getenv('IQ_PASSWORD', '')

        # Core modules
        self.proxy_manager = IPRoyalProxyManager({})
        self.browser_controller = HumanBrowserController(self.proxy_manager, MockFingerprint())
        
        # The trading executor wraps the browser and enforces limits/warmups
        self.executor = HumanTradingExecutor(self.browser_controller, None)
        
        # Set up Martingale strategy (Base trade: $10, 2x multiplier, Max 3 recovery levels)
        self.strategy_manager = MartingaleManager(base_amount=10.0, multiplier=2.0, max_levels=3)
        self.ui = None
        
    async def start(self):
        print("🤖 Starting IQ Option Trading Bot...")
        
        # 1. Initialize browser (this loads the saved session state if available)
        browser, page = await self.browser_controller.initialize_browser()
        self.ui = IQOptionUI(page)
        
        # 2. Perform UI Login (or bypass if valid cookies exist)
        if self.iq_email and self.iq_pass:
            await self.ui.login_if_needed(self.iq_email, self.iq_pass)
        else:
            print("⚠️ Skipping login - IQ_EMAIL or IQ_PASSWORD not provided in environment.")
        
        # 3. Start Telegram Listener
        if self.telegram_api_id != 0:
            listener = TelegramSignalListener(
                api_id=self.telegram_api_id,
                api_hash=self.telegram_api_hash,
                phone_number=self.telegram_phone,
                channel_id=self.channel_id,
                on_signal_callback=self.handle_new_signal
            )
            await listener.start()
        else:
            print("⚠️ TELEGRAM_API_ID is 0. Please set your API keys to listen to signals.")
            # Keep browser open if telegram fails
            await asyncio.sleep(99999)

    async def handle_new_signal(self, signal: dict):
        """Called automatically whenever a new signal is posted in the Telegram channel"""
        # Calculate investment size based on Martingale level
        amount = self.strategy_manager.get_trade_amount()
        
        print(f"\n🚀 Processing Signal! Preparing trade for ${amount}...")
        
        # Evaluate limits and simulate pre-trade warm up
        validation = await self.executor.execute_signal(signal)
        
        if validation.get('status') == 'executed':
            # Execute physical clicks on the screen
            # await self.ui.select_asset(signal['asset_formatted'])
            # await self.ui.place_trade(amount, signal['duration'], signal['direction'])
            
            # Mocking outcome for demonstration purposes
            self.strategy_manager.record_trade_result(validation.get('is_win', False))
        else:
            print(f"⏭️ Signal rejected or limits exceeded: {validation.get('reason')}")
        
if __name__ == "__main__":
    bot = IQOptionBot()
    asyncio.run(bot.start())
