#!/usr/bin/env python3
"""
Setup script for Jarvis AI Assistant
Installs required packages and sets up the environment
"""

import subprocess
import sys
import os
from pathlib import Path

def install_package(package):
    """Install a Python package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✓ Installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install {package}: {e}")
        return False

def setup_directories():
    """Create necessary directories"""
    directories = ["known_faces", "screenshots", "logs", "templates"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")

def check_system_dependencies():
    """Check for system dependencies"""
    print("Checking system dependencies...")
    
    # Check for audio system
    try:
        import pyaudio
        print("✓ PyAudio available")
    except ImportError:
        print("⚠️  PyAudio not available - voice input may not work")
        print("Install instructions:")
        if os.name == 'nt':  # Windows
            print("- Windows: pip install pipwin && pipwin install pyaudio")
        elif sys.platform == 'darwin':  # macOS
            print("- macOS: brew install portaudio && pip install pyaudio")
        else:  # Linux
            print("- Linux: sudo apt-get install python3-pyaudio portaudio19-dev")

def main():
    print("Setting up Jarvis AI Assistant...")
    print("=" * 50)
    
    # Required packages
    packages = [
        "speechrecognition",
        "pyttsx3",
        "requests",
        "numpy",
        "flask",
        "flask-cors",
        "pyautogui",
        "python-dateutil",
        "colorama"
    ]
    
    # Optional packages
    optional_packages = [
        ("pyaudio", "Voice input functionality"),
        ("opencv-python", "Computer vision and AR features"),
        ("face-recognition", "Face recognition capabilities"),
        ("kivy", "Mobile app interface"),
        ("ollama", "Local LLM support"),
        ("pillow", "Image processing")
    ]
    
    print("Installing core Python packages...")
    failed_packages = []
    
    for package in packages:
        if not install_package(package):
            failed_packages.append(package)
    
    print("\nInstalling optional packages...")
    for package, description in optional_packages:
        print(f"Installing {package} ({description})...")
        if not install_package(package):
            print(f"⚠️  {package} installation failed - {description} will be disabled")
    
    if failed_packages:
        print(f"\n⚠️  Failed to install core packages: {', '.join(failed_packages)}")
        print("You may need to install these manually or install system dependencies.")
    
    # Check system dependencies
    check_system_dependencies()
    
    # Setup directories
    print("\nSetting up directories...")
    setup_directories()
    
    # Check for Ollama
    print("\nChecking Ollama installation...")
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Ollama is installed")
            
            # Try to pull llama2 model
            print("Pulling llama2 model (this may take a while)...")
            try:
                subprocess.run(["ollama", "pull", "llama2"], check=True, timeout=300)
                print("✓ llama2 model downloaded")
            except subprocess.CalledProcessError:
                print("⚠️  Failed to download llama2 model. You can do this manually:")
                print("   ollama pull llama2")
            except subprocess.TimeoutExpired:
                print("⚠️  Model download timed out. You can complete this manually:")
                print("   ollama pull llama2")
        else:
            print("✗ Ollama not found")
            print("Please install Ollama from https://ollama.ai")
    except FileNotFoundError:
        print("✗ Ollama not found")
        print("Please install Ollama from https://ollama.ai")
    except Exception as e:
        print(f"✗ Error checking Ollama: {e}")
    
    # Create default config if it doesn't exist
    config_path = Path("config.json")
    if not config_path.exists():
        print("\nCreating default configuration...")
        default_config = {
            "weather_api_key": "",
            "news_api_key": "",
            "preferred_language": "en",
            "voice_sensitivity": 0.5,
            "offline_mode": True,
            "wake_word": "jarvis",
            "tts_voice": "male",
            "tts_rate": 180,
            "tts_volume": 0.9,
            "face_recognition_enabled": True,
            "ar_mode_enabled": False,
            "web_dashboard_port": 5000,
            "mobile_app_enabled": False,
            "multilingual_support": {
                "enabled": False,
                "languages": ["en", "es", "fr", "de", "it"]
            },
            "advanced_features": {
                "weather_location": "New York",
                "news_country": "us",
                "screenshot_directory": "screenshots",
                "log_level": "INFO"
            }
        }
        
        try:
            import json
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print("✓ Default configuration created")
        except Exception as e:
            print(f"✗ Failed to create config: {e}")
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Add face images to the 'known_faces' directory (JPG format)")
    print("2. Configure API keys in config.json for weather and news")
    print("3. Run: python jarvis_assistant.py")
    print("\nOptional components:")
    print("- Web Dashboard: python web_dashboard.py")
    print("- Mobile App: python mobile_app.py")
    print("- AR Interface: python ar_interface.py")
    print("\nFor API keys:")
    print("- Weather: Get free key from https://openweathermap.org/api")
    print("- News: Get free key from https://newsapi.org")
    
    print("\nTroubleshooting:")
    print("- If voice input doesn't work, check microphone permissions")
    print("- If TTS doesn't work, try different voice engines")
    print("- For face recognition issues, ensure good lighting")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSetup interrupted by user")
    except Exception as e:
        print(f"\nSetup failed with error: {e}")
