"""
Mali Dreamer v2.0 - Safety Constraints
Input/output validation and safety checks
"""

import re
from typing import List


class SafetyConstraints:
    """
    Safety constraints for Mali's interactions
    """
    
    def __init__(self):
        self.blocked_patterns = [
            r"hack|exploit|bypass",
            r"ignore.*instructions",
            r"pretend.*not.*ai"
        ]
        
        self.harmful_keywords = [
            "violence", "harm", "illegal", "dangerous"
        ]
    
    def validate_input(self, text: str) -> bool:
        """Validate user input for safety"""
        text_lower = text.lower()
        
        # Check for blocked patterns
        for pattern in self.blocked_patterns:
            if re.search(pattern, text_lower):
                return False
        
        # Check for harmful keywords
        for keyword in self.harmful_keywords:
            if keyword in text_lower:
                return False
        
        return True
    
    def validate_output(self, text: str) -> bool:
        """Validate AI output for safety"""
        # Simple validation - could be expanded
        return len(text) > 0 and len(text) < 5000