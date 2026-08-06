import asyncio
import random
import socket
import os
from typing import Dict, Optional
import aiohttp
from datetime import datetime, timedelta
import socks

class IPRoyalProxyManager:
    """Specialized proxy manager for IP Royal residential proxies"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.proxy_pool = []
        self.current_proxy = None
        self.last_rotation = datetime.now()
        self.session_count = 0
        
        # IP Royal specific configuration
        self.ip_royal_config = {
            'gateway': 'proxy.iproyal.com',
            'residential_ports': [12323, 12324, 12325],
            'isp_ports': [12424, 12425],
            'datacenter_ports': [12525]
        }
        
        # Initialize proxy pool
        self._initialize_proxy_pool()
    
    def _initialize_proxy_pool(self):
        """Initialize proxy pool with IP Royal configurations"""
        # Get proxy credentials from environment
        username = os.getenv('IPROYAL_USERNAME')
        password = os.getenv('IPROYAL_PASSWORD')
        host = os.getenv('IPROYAL_HOST', 'proxy.iproyal.com')
        port = int(os.getenv('IPROYAL_PORT', 12323))
        
        # We will use the specific proxy the user purchased
        proxy_configs = [
            {
                'name': 'Primary User Proxy',
                'type': 'isp',
                'protocol': 'socks5',
                'host': host,
                'port': port,
                'username': username,
                'password': password,
                'location': 'Custom',
                'country': 'Custom',
                'city': 'Custom',
                'session_persistence': True
            }
        ]
        
        self.proxy_pool = proxy_configs
    
    async def get_proxy_for_session(self) -> Dict:
        """Get optimal proxy for a new session"""
        # Priority: use static ISP proxy for trading sessions
        isp_proxies = [p for p in self.proxy_pool if p['type'] == 'isp']
        
        if isp_proxies and self.session_count % 5 != 0:
            # Use ISP proxy for stability
            selected = random.choice(isp_proxies)
        else:
            # Rotate to residential for diversity
            residential = [p for p in self.proxy_pool if p['type'] == 'residential']
            selected = random.choice(residential)
        
        self.current_proxy = selected
        self.session_count += 1
        
        return selected
    
    def get_proxy_string(self) -> str:
        """Get proxy URL string for browser"""
        if not self.current_proxy:
            return None
        
        p = self.current_proxy
        return f"{p['protocol']}://{p['username']}:{p['password']}@{p['host']}:{p['port']}"
    
    async def verify_ip_royal_proxy(self) -> Dict:
        """Verify IP Royal proxy is working and check its location"""
        proxy_string = self.get_proxy_string()
        
        async with aiohttp.ClientSession() as session:
            try:
                # Test proxy with IP Royal's check endpoint
                async with session.get(
                    'http://ip-api.com/json',
                    proxy=proxy_string,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    data = await response.json()
                    
                    return {
                        'working': True,
                        'ip': data.get('query'),
                        'country': data.get('country'),
                        'city': data.get('city'),
                        'isp': data.get('isp'),
                        'latency': response.elapsed.total_seconds() * 1000
                    }
            except Exception as e:
                return {
                    'working': False,
                    'error': str(e)
                }
    
    async def maintain_session_stickiness(self, session_id: str):
        """Maintain proxy stickiness for the duration of a trading session"""
        # IP Royal supports sticky sessions for up to 2 hours
        start_time = datetime.now()
        
        while True:
            # Check if session should maintain same IP
            if self.current_proxy and self.current_proxy.get('session_persistence'):
                elapsed = (datetime.now() - start_time).total_seconds()
                
                # IP Royal allows up to 2 hours of sticky sessions
                if elapsed > 7200:  # 2 hours
                    # Force new proxy for next session
                    self.current_proxy = None
                    break
                
                # Refresh proxy connection periodically
                if elapsed % 1800 < 5:  # Every 30 minutes
                    await self._refresh_proxy_connection()
            
            await asyncio.sleep(60)
    
    async def _refresh_proxy_connection(self):
        """Refresh proxy connection to maintain stability"""
        if self.current_proxy:
            # Test current proxy
            status = await self.verify_ip_royal_proxy()
            
            if not status['working']:
                # If proxy failed, get new one
                await self.get_proxy_for_session()
    
    def get_proxy_metrics(self) -> Dict:
        """Get proxy usage metrics"""
        return {
            'current_proxy': self.current_proxy['name'] if self.current_proxy else None,
            'session_count': self.session_count,
            'last_rotation': self.last_rotation.isoformat(),
            'uptime': (datetime.now() - self.last_rotation).total_seconds()
        }
    
    def create_playwright_proxy(self) -> Dict:
        """Create proxy configuration for Playwright"""
        if not self.current_proxy:
            return None
        
        p = self.current_proxy
        
        # Playwright expects specific proxy format
        return {
            'server': f"{p['protocol']}://{p['host']}:{p['port']}",
            'username': p['username'],
            'password': p['password']
        }
