#!/usr/bin/env python3
"""
Quick setup script for Jarvis on macOS
"""

import subprocess
import sys
import os
from pathlib import Path

def install_basic_requirements():
    """Install basic requirements"""
    print("📦 Installing basic requirements...")
    
    basic_packages = [
        "speechrecognition",
        "pyttsx3",
        "requests",
        "flask",
        "pyautogui"
    ]
    
    for package in basic_packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")

def setup_directories():
    """Create necessary directories"""
    print("📁 Setting up directories...")
    
    directories = ["known_faces", "screenshots", "logs"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created {directory}/")

def create_config():
    """Create default config file"""
    print("⚙️ Creating configuration...")
    
    config = {
        "weather_api_key": "",
        "news_api_key": "",
        "preferred_language": "en",
        "voice_sensitivity": 0.5,
        "offline_mode": True,
        "wake_word": "jarvis",
        "tts_rate": 180,
        "tts_volume": 0.9,
        "face_recognition_enabled": True,
        "advanced_features": {
            "weather_location": "New York",
            "news_country": "us",
            "screenshot_directory": "screenshots",
            "log_level": "INFO"
        }
    }
    
    try:
        import json
        with open("config.json", "w") as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration file created")
    except Exception as e:
        print(f"❌ Failed to create config: {e}")

def main():
    print("🚀 Quick Setup for Jarvis AI Assistant")
    print("=" * 50)
    
    # Install basic requirements
    install_basic_requirements()
    
    # Setup directories
    setup_directories()
    
    # Create config
    create_config()
    
    print("\n✅ Basic setup complete!")
    print("\n📋 Next steps:")
    print("1. Run: python jarvis_assistant.py")
    print("2. For full features, install Ollama: python install_ollama.py")
    print("3. For computer vision: pip install opencv-python face-recognition")
    print("\n🎯 Try these commands:")
    print("• 'What time is it?'")
    print("• 'Open Chrome'")
    print("• 'Take a screenshot'")

if __name__ == "__main__":
    main()
