import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List
import statistics

class ProxyHealthMonitor:
    """Monitor IP Royal proxy performance and health"""
    
    def __init__(self, proxy_manager):
        self.proxy_manager = proxy_manager
        self.health_data = {}
        self.alert_thresholds = {
            'max_latency_ms': 500,
            'min_success_rate': 0.95,
            'max_failures': 3
        }
    
    async def monitor_proxy_health(self):
        """Continuous proxy health monitoring"""
        while True:
            for proxy in self.proxy_manager.proxy_pool:
                await self._check_proxy(proxy)
            
            # Check if current proxy needs rotation
            await self._check_current_proxy_health()
            
            await asyncio.sleep(300)  # Check every 5 minutes
    
    async def _check_proxy(self, proxy: Dict):
        """Check individual proxy health"""
        proxy_key = f"{proxy['host']}:{proxy['port']}"
        
        if proxy_key not in self.health_data:
            self.health_data[proxy_key] = {
                'checks': [],
                'successes': 0,
                'failures': 0,
                'latency': []
            }
        
        # Test proxy
        start_time = datetime.now()
        success = await self._test_proxy(proxy)
        latency = (datetime.now() - start_time).total_seconds() * 1000
        
        # Update health data
        health = self.health_data[proxy_key]
        health['checks'].append({
            'timestamp': datetime.now(),
            'success': success,
            'latency': latency
        })
        
        if success:
            health['successes'] += 1
            health['latency'].append(latency)
        else:
            health['failures'] += 1
        
        # Keep only last 20 checks
        health['checks'] = health['checks'][-20:]
        health['latency'] = health['latency'][-20:]
    
    async def _test_proxy(self, proxy: Dict) -> bool:
        """Test proxy connectivity and speed"""
        proxy_string = f"{proxy['protocol']}://{proxy['username']}:{proxy['password']}@{proxy['host']}:{proxy['port']}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    'http://ip-api.com/json',
                    proxy=proxy_string,
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except:
            return False
    
    async def _check_current_proxy_health(self):
        """Check if current proxy needs rotation"""
        current = self.proxy_manager.current_proxy
        if not current:
            return
        
        proxy_key = f"{current['host']}:{current['port']}"
        health = self.health_data.get(proxy_key)
        
        if not health:
            return
        
        # Calculate health metrics
        total_checks = len(health['checks'])
        if total_checks > 0:
            recent_checks = health['checks'][-5:]  # Last 5 checks
            failures = sum(1 for c in recent_checks if not c['success'])
            avg_latency = statistics.mean(health['latency']) if health['latency'] else 0
            
            # Check threshold violations
            if failures >= 2:
                await self._trigger_proxy_rotation("Too many failures")
            elif avg_latency > self.alert_thresholds['max_latency_ms']:
                await self._trigger_proxy_rotation(f"High latency: {avg_latency}ms")
    
    async def _trigger_proxy_rotation(self, reason: str):
        """Trigger proxy rotation with logging"""
        print(f"⚠️ Rotating proxy: {reason}")
        await self.proxy_manager.get_proxy_for_session()
        
        # Log the rotation
        self._log_rotation(reason)
    
    def _log_rotation(self, reason: str):
        """Log proxy rotation event"""
        from datetime import datetime
        with open('logs/proxy_rotations.log', 'a') as f:
            f.write(f"{datetime.now().isoformat()} - {reason}\n")
    
    def get_health_summary(self) -> Dict:
        """Get summary of all proxy health"""
        summary = {}
        
        for key, data in self.health_data.items():
            if data['checks']:
                success_rate = data['successes'] / len(data['checks'])
                avg_latency = statistics.mean(data['latency']) if data['latency'] else 0
                
                summary[key] = {
                    'success_rate': success_rate,
                    'average_latency': avg_latency,
                    'total_checks': len(data['checks']),
                    'failures': data['failures']
                }
        
        return summary
