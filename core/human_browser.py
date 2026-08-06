import asyncio
import random
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
import numpy as np

class HumanBrowserController:
    """Controls browser with human-like behavior"""
    
    def __init__(self, proxy_manager, fingerprint_manager):
        self.proxy_manager = proxy_manager
        self.fingerprint_manager = fingerprint_manager
        self.browser = None
        self.context = None
        self.page = None
        self.activity_history = []
        
    async def initialize_browser(self) -> Tuple[Browser, Page]:
        """Initialize browser with human-like settings"""
        playwright = await async_playwright().start()
        
        # Get proxy configuration
        proxy = self.proxy_manager.create_playwright_proxy()
        
        # Get fingerprint
        fingerprint = self.fingerprint_manager.get_fingerprint()
        
        # Launch browser with anti-detection settings
        self.browser = await playwright.chromium.launch(
            headless=False,  # Must be False for better anti-detection
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-site-isolation-trials',
                '--disable-webgl',
                '--disable-ipc-flooding-protection',
                '--disable-renderer-backgrounding',
                '--disable-backgrounding-occluded-windows',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                f'--window-size={fingerprint["screen_width"]},{fingerprint["screen_height"]}',
            ],
            proxy=proxy,
            chromium_sandbox=False
        )
        
        # Create context with human-like properties
        self.context = await self.browser.new_context(
            viewport={
                'width': fingerprint['screen_width'],
                'height': fingerprint['screen_height']
            },
            user_agent=fingerprint['user_agent'],
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['geolocation'],
            geolocation={
                'latitude': 40.7128,
                'longitude': -74.0060
            },
            device_scale_factor=1,
            has_touch=False,
            color_scheme='light',
            extra_http_headers={
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': '"Windows"',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Upgrade-Insecure-Requests': '1'
            }
        )
        
        # Create page and apply stealth
        self.page = await self.context.new_page()
        await self._apply_stealth_scripts()
        
        return self.browser, self.page
    
    async def _apply_stealth_scripts(self):
        """Apply anti-detection scripts"""
        await self.page.add_init_script("""
            // Remove webdriver
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Override navigator properties
            Object.defineProperty(navigator, 'plugins', {
                get: () => {
                    return {
                        length: 5,
                        item: (i) => {
                            const plugins = [
                                {name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer'},
                                {name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai'},
                                {name: 'Native Client', filename: 'internal-nacl-plugin'},
                            ];
                            return plugins[i] || null;
                        }
                    };
                }
            });
            
            // Override chrome object
            Object.defineProperty(window, 'chrome', {
                get: () => {
                    return {
                        runtime: {
                            connect: () => {},
                            sendMessage: () => {}
                        },
                        loadTimes: () => ({
                            connectionInfo: '',
                            npnNegotiatedProtocol: 'h2',
                            firstPaintAfterLoadTime: 0,
                            requestTime: 0,
                            startLoadTime: 0,
                            commitLoadTime: 0,
                            finishDocumentLoadTime: 0,
                            finishLoadTime: 0,
                            firstPaintTime: 0
                        })
                    };
                }
            });
            
            // Override permissions
            const originalQuery = navigator.permissions?.query;
            if (originalQuery) {
                navigator.permissions.query = async (parameters) => {
                    if (parameters.name === 'notifications') {
                        return {state: 'denied', onchange: null};
                    }
                    return originalQuery(parameters);
                };
            }
            
            // Add canvas noise
            const originalGetImageData = CanvasRenderingContext2D.prototype.getImageData;
            CanvasRenderingContext2D.prototype.getImageData = function(...args) {
                const data = originalGetImageData.apply(this, args);
                if (data.data) {
                    for (let i = 0; i < data.data.length; i += 4) {
                        if (Math.random() < 0.002) {
                            data.data[i] += Math.floor(Math.random() * 4 - 2);
                            data.data[i+1] += Math.floor(Math.random() * 4 - 2);
                            data.data[i+2] += Math.floor(Math.random() * 4 - 2);
                        }
                    }
                }
                return data;
            };
        """)
    
    async def navigate_like_human(self, url: str, min_wait: int = 2000, max_wait: int = 5000):
        """Navigate with human-like delays"""
        # Mouse movement to address bar (simulation)
        await self._simulate_mouse_movement(
            random.randint(100, 800),
            random.randint(50, 100)
        )
        
        # Type URL with human speed
        await self.page.keyboard.type(url, delay=random.randint(30, 80))
        await self.page.keyboard.press('Enter')
        
        # Wait for page load
        await self.page.wait_for_load_state('networkidle')
        
        # Natural wait after loading
        await asyncio.sleep(random.uniform(1.0, 3.0))
        
        # Random scroll
        await self._random_scroll()
        
        # Log activity
        self.activity_history.append({
            'timestamp': datetime.now(),
            'action': 'navigate',
            'url': url
        })
    
    async def _simulate_mouse_movement(self, target_x: int, target_y: int, duration: float = 0.5):
        """Simulate natural mouse movement using Bezier curves"""
        # Get current mouse position (approximate)
        viewport = await self.page.evaluate("""
            ({width: window.innerWidth, height: window.innerHeight})
        """)
        
        start_x = random.randint(100, viewport['width'] - 100)
        start_y = random.randint(100, viewport['height'] - 100)
        
        # Generate Bezier control points
        cp1_x = start_x + random.randint(-50, 50)
        cp1_y = start_y + random.randint(-30, 30)
        cp2_x = target_x + random.randint(-50, 50)
        cp2_y = target_y + random.randint(-30, 30)
        
        # Move in small steps
        steps = random.randint(15, 30)
        for t in np.linspace(0, 1, steps):
            # Cubic Bezier
            x = (1-t)**3 * start_x + 3*(1-t)**2*t * cp1_x + 3*(1-t)*t**2 * cp2_x + t**3 * target_x
            y = (1-t)**3 * start_y + 3*(1-t)**2*t * cp1_y + 3*(1-t)*t**2 * cp2_y + t**3 * target_y
            
            # Add tiny random offset
            x += random.uniform(-2, 2)
            y += random.uniform(-2, 2)
            
            await self.page.mouse.move(int(x), int(y))
            await asyncio.sleep(duration / steps)
    
    async def _random_scroll(self):
        """Perform random scrolling with natural timing"""
        if random.random() < 0.3:
            scroll_amount = random.randint(200, 600)
            await self.page.evaluate(f"""
                window.scrollBy({{
                    top: {scroll_amount},
                    behavior: 'smooth'
                }});
            """)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            # Sometimes scroll back
            if random.random() < 0.2:
                await self.page.evaluate(f"""
                    window.scrollBy({{
                        top: -{random.randint(100, 300)},
                        behavior: 'smooth'
                    }});
                """)
    
    async def take_human_break(self, min_minutes: int = 5, max_minutes: int = 15):
        """Simulate human taking a break"""
        break_duration = random.randint(min_minutes, max_minutes)
        
        print(f"🧘 Taking a human break for {break_duration} minutes...")
        
        # Randomly check notifications, chat, etc. (simulate by scrolling)
        for _ in range(random.randint(1, 3)):
            await asyncio.sleep(random.uniform(60, 120))
            await self._random_scroll()
        
        # Main break
        await asyncio.sleep(break_duration * 60)
        
        print("🔁 Break complete, resuming activity...")
    
    async def close(self):
        """Close browser"""
        if self.browser:
            await self.browser.close()
