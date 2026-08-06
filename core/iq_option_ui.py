import asyncio
from playwright.async_api import Page

class IQOptionUI:
    """Handles interactions with the IQ Option Web interface using Playwright"""
    def __init__(self, page: Page):
        self.page = page
        self.base_url = "https://iqoption.com/en/traderoom"

    async def login_if_needed(self, email: str, password: str):
        """Check if logged in by looking for login form, otherwise perform login"""
        print("🌍 Navigating to Traderoom...")
        await self.page.goto(self.base_url)
        await asyncio.sleep(5) # Wait for page load
        
        # Check if the login form exists (meaning our session is empty/invalid)
        # Note: These selectors are placeholders and would need to be inspected on the live site
        login_form_count = await self.page.locator('input[type="email"]').count()
        if login_form_count > 0:
            print("🔐 No active session found. Performing Login...")
            await self.page.fill('input[type="email"]', email)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            await self.page.fill('input[type="password"]', password)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            await self.page.click('button[type="submit"]')
            await self.page.wait_for_load_state('networkidle')
            print("✅ Logged in successfully!")
            
            # Context state (cookies/storage) is automatically saved by Playwright 
            # to the path we defined in browser initialization
        else:
            print("✅ Valid session found! Logged in automatically.")
            
    async def select_asset(self, asset_formatted: str):
        """Use the UI search to select the specific asset pair"""
        print(f"🔎 Selecting asset: {asset_formatted}")
        
        # Placeholder UI interaction logic
        # 1. Click the [+] button to add a new asset tab
        # await self.page.click('.add-asset-btn')
        # await asyncio.sleep(1)
        
        # 2. Type the asset into the search bar
        # await self.page.fill('.search-asset-input', asset_formatted)
        # await asyncio.sleep(1)
        
        # 3. Click the specific result
        # await self.page.click('.asset-search-result-item')
        # await asyncio.sleep(2)
        
    async def place_trade(self, amount: float, duration: int, direction: str):
        """Input investment amount, timeframe, and click the final Call/Put button"""
        print(f"💰 Setting investment amount to ${amount}")
        # await self.page.fill('.investment-amount-input', str(amount))
        await asyncio.sleep(0.5)
        
        print(f"⏳ Setting expiration to {duration} minutes")
        # Logic to click time dropdown and select the nearest expiry block
        
        if direction.upper() in ["BUY", "CALL"]:
            print("🟢 Clicking CALL (Buy) button")
            # await self.page.click('.btn-call')
        else:
            print("🔴 Clicking PUT (Sell) button")
            # await self.page.click('.btn-put')
            
        await asyncio.sleep(1)
