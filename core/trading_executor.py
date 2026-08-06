import asyncio
import random
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional, List

class HumanTradingExecutor:
    """Execute trades with human-like timing and behavior"""
    
    def __init__(self, browser_controller, session_manager):
        self.browser = browser_controller
        self.session_manager = session_manager
        self.trade_history = []
        self.daily_trades = 0
        self.hourly_trades = 0
        self.consecutive_losses = 0
        
    async def execute_signal(self, signal: Dict) -> Dict:
        """Execute a trading signal with human-like behavior"""
        # Validate signal
        if not await self._validate_signal(signal):
            return {'status': 'rejected', 'reason': 'Invalid signal'}
        
        # Check trading limits
        if not await self._check_limits():
            return {'status': 'rejected', 'reason': 'Trading limits exceeded'}
        
        # Pre-trade warmup (human would look at chart)
        await self._pre_trade_warmup(signal)
        
        # Execute trade with human delay
        result = await self._execute_trade(signal)
        
        # Post-trade behavior
        await self._post_trade_behavior(result)
        
        # Update trade history
        self._update_trade_history(signal, result)
        
        return result
    
    async def _validate_signal(self, signal: Dict) -> bool:
        """Validate trading signal"""
        required_fields = ['asset', 'direction', 'duration', 'entry_time']
        
        for field in required_fields:
            if field not in signal:
                return False
        
        # Validate asset is supported
        if not await self._is_supported_asset(signal['asset']):
            return False
        
        # Validate time
        entry_time = datetime.fromisoformat(signal['entry_time'])
        if entry_time < datetime.now():
            return False
        
        return True
    
    async def _check_limits(self) -> bool:
        """Check if trading limits are exceeded"""
        # Daily limit (max 10 trades)
        if self.daily_trades >= 10:
            return False
        
        # Hourly limit (max 3 trades)
        if self.hourly_trades >= 3:
            return False
        
        # Consecutive loss limit (max 2)
        if self.consecutive_losses >= 2:
            return False
        
        return True
    
    async def _pre_trade_warmup(self, signal: Dict):
        """Simulate a human checking the chart before trading"""
        print(f"🔍 Analyzing chart for {signal['asset']}...")
        await asyncio.sleep(random.uniform(2.0, 5.0))
        
        # Maybe simulate some scrolling or mouse movements
        if hasattr(self.browser, 'navigate_like_human'):
            # Just a tiny delay to represent looking at the screen
            await asyncio.sleep(random.uniform(1.0, 3.0))
            
    async def _execute_trade(self, signal: Dict) -> Dict:
        """Execute the trade with human-like timing"""
        # Simulated execution delay
        await asyncio.sleep(random.uniform(0.5, 1.5))
        print(f"📈 Executing trade: {signal['direction']} {signal['asset']} for {signal['duration']}")
        
        # Simulate success/fail randomly for now since actual API is not here
        is_win = random.choice([True, False])
        result = {
            'status': 'executed',
            'trade_id': f"tr_{random.randint(1000, 9999)}",
            'is_win': is_win,
            'pnl': random.uniform(0.7, 0.9) if is_win else -1.0,
            'timestamp': datetime.now().isoformat()
        }
        return result

    async def _post_trade_behavior(self, result: Dict):
        """Simulate human reaction after trade"""
        if result.get('is_win'):
            # Happy, quick check
            await asyncio.sleep(random.uniform(1.0, 3.0))
        else:
            # Frustrated, look at chart longer
            await asyncio.sleep(random.uniform(3.0, 8.0))

    def _update_trade_history(self, signal: Dict, result: Dict):
        """Update local tracking of trades"""
        self.trade_history.append({
            'signal': signal,
            'result': result,
            'timestamp': datetime.now().isoformat()
        })
        self.daily_trades += 1
        self.hourly_trades += 1
        
        if not result.get('is_win', True):
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0

    async def _is_supported_asset(self, asset: str) -> bool:
        """Check if asset is supported"""
        supported_assets = ['EURUSD', 'GBPUSD', 'USDJPY', 'EURGBP', 'AUDUSD', 'USDCAD', 'USDCHF']
        return asset in supported_assets
