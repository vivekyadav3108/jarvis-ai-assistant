#!/usr/bin/env python3
"""
Jarvis AI Assistant Startup Script
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    from core.jarvis_core import JarvisCore
    
    if __name__ == "__main__":
        print("🤖 Starting Jarvis AI Assistant...")
        jarvis = JarvisCore()
        jarvis.run()
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please run setup_advanced.py first")
except Exception as e:
    print(f"❌ Startup error: {e}")
    print("Check logs for more details")
