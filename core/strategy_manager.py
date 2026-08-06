class MartingaleManager:
    """Manages the Martingale strategy state (Multiplier & Loss Streaks)"""
    def __init__(self, base_amount: float, multiplier: float = 2.0, max_levels: int = 3):
        self.base_amount = base_amount
        self.multiplier = multiplier
        self.max_levels = max_levels
        self.current_level = 0
    
    def get_trade_amount(self) -> float:
        """Calculate amount based on current martingale level"""
        if self.current_level == 0:
            return self.base_amount
        return self.base_amount * (self.multiplier ** self.current_level)
        
    def record_trade_result(self, is_win: bool):
        """Update martingale state based on trade outcome"""
        if is_win:
            self.current_level = 0
            print("✅ Trade Won! Resetting Martingale to Level 0")
        else:
            self.current_level += 1
            if self.current_level > self.max_levels:
                print(f"❌ Max Martingale Level ({self.max_levels}) reached. Resetting to Level 0.")
                self.current_level = 0
            else:
                print(f"❌ Trade Lost. Escalating to Martingale Level {self.current_level}")
