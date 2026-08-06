import re
from typing import Dict, Optional

class SignalParser:
    """Parses Telegram trading signals based on specific emoji patterns"""
    
    def __init__(self):
        # Regex patterns for the specific signal format
        # Example format: 🎫 Trade: 🇦🇺 AUD/USD 🇺🇸 (OTC)
        # We need to strip out the emojis and match the asset
        self.asset_pattern = re.compile(r"🎫 Trade:\s*(?:[^\w\s]*)\s*([A-Z]{3}/[A-Z]{3}(?:\s*\(OTC\))?)")
        self.timer_pattern = re.compile(r"⏳ Timer:\s*(\d+)\s*minutes?")
        self.entry_pattern = re.compile(r"➡️ Entry:\s*(.+)")
        self.direction_pattern = re.compile(r"📈 Direction:\s*(BUY|SELL)")
        
        # Regex for Martingale levels
        self.level_1_pattern = re.compile(r"Level 1 →\s*(.+)")
        self.level_2_pattern = re.compile(r"Level 2 →\s*(.+)")
        self.level_3_pattern = re.compile(r"Level 3 →\s*(.+)")

    def parse_message(self, message: str) -> Optional[Dict]:
        """Parse raw text message and return structured signal data"""
        if "NEW SIGNAL!" not in message and "Trade:" not in message:
            return None
            
        asset_match = self.asset_pattern.search(message)
        timer_match = self.timer_pattern.search(message)
        entry_match = self.entry_pattern.search(message)
        direction_match = self.direction_pattern.search(message)
        
        if not (asset_match and timer_match and entry_match and direction_match):
            return None
            
        signal = {
            "asset": asset_match.group(1).strip(),
            "duration": int(timer_match.group(1)),
            "entry_time": entry_match.group(1).strip(),
            "direction": direction_match.group(1).strip(),
            "martingale_levels": []
        }
        
        # Extract Martingale levels if present
        l1 = self.level_1_pattern.search(message)
        l2 = self.level_2_pattern.search(message)
        l3 = self.level_3_pattern.search(message)
        
        if l1: signal["martingale_levels"].append({"level": 1, "time": l1.group(1).strip()})
        if l2: signal["martingale_levels"].append({"level": 2, "time": l2.group(1).strip()})
        if l3: signal["martingale_levels"].append({"level": 3, "time": l3.group(1).strip()})
        
        # Clean up asset for IQ Option API/Search
        # e.g. "AUD/USD (OTC)" -> "AUDUSD-OTC", "AUD/USD" -> "AUDUSD"
        cleaned_asset = signal["asset"].replace("/", "").replace(" (OTC)", "-OTC").replace(" ", "")
        signal["asset_formatted"] = cleaned_asset
        
        return signal
