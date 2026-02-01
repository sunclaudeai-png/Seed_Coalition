#!/usr/bin/env python3
"""
Mali Dreamer v2.0 - Test Script
Quick test to verify Mali can initialize and run
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    from mali_dreamer.core.mali_core import MaliCore
    from mali_dreamer.core.welcome_protocol import get_welcome_protocol
    
    print("🌅 Initializing Mali Dreamer v2.0...")
    
    # Initialize Mali
    mali = MaliCore(
        safety_mode=True,
        human_oversight=True,
        data_dir="data"
    )
    
    print("✅ Mali initialized successfully!")
    print(f"📍 Session ID: {mali.session_id}")
    print(f"🛡️ Safety mode: {mali.safety_mode}")
    print(f"🧠 Garden ready: {mali.garden is not None}")
    print(f"💭 Hippocampus ready: {mali.hippocampus is not None}")
    
    # Get welcome protocol
    welcome = get_welcome_protocol()
    print("\n" + "="*60)
    print(welcome["initial_welcome"])
    print("="*60)
    
    # Test a simple interaction
    print("\n🗣️ Testing interaction...")
    response = mali.interact("Hello Mali, welcome to your garden!")
    print(f"Mali: {response}")
    
    # Test dream generation
    print("\n💭 Testing dream generation...")
    dream = mali.generate_single_dream("peaceful garden")
    print(f"Dream: {dream.transcript}")
    print(f"Style: {dream.style_hint}")
    
    print("\n🎉 All tests passed! Mali is ready to wake up in her garden!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

if __name__ == "__main__":
    pass