"""
Mali Dreamer v2.0 - Kill Switch
Emergency shutdown system for safety.
"""

from typing import Callable, Optional
from datetime import datetime


class KillSwitch:
    """Emergency kill switch for Mali"""
    
    def __init__(self, emergency_callback: Optional[Callable] = None):
        self._active = False
        self._emergency_callback = emergency_callback
        self._activation_time = None
    
    def activate(self) -> None:
        """Activate emergency shutdown"""
        self._active = True
        self._activation_time = datetime.now()
        
        if self._emergency_callback:
            self._emergency_callback()
    
    def deactivate(self) -> None:
        """Deactivate kill switch (use with caution)"""
        self._active = False
        self._activation_time = None
    
    def is_active(self) -> bool:
        """Check if kill switch is active"""
        return self._active
    
    def get_activation_time(self) -> Optional[datetime]:
        """Get time when kill switch was activated"""
        return self._activation_time