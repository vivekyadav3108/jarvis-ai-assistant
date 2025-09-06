#!/usr/bin/env python3
"""
Advanced Setup Script for Jarvis AI Assistant
Installs all dependencies and configures the system
"""

import subprocess
import sys
import os
import json
import platform
from pathlib import Path

def run_command(command, description="", check=True):
    """Run a command and handle errors"""
    print(f"🔄 {description}")
    try:
        if isinstance(command, str):
            result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        else:
            result = subprocess.run(command, check=check, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ {description} - Success")
            return True
        else:
            print(f"❌ {description} - Failed: {result.stderr}")
            return False
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Error: {e}")
        return False
    except Exception as e:
        print(f"❌ {description} - Unexpected error: {e}")
        return False

def install_python_packages():
    """Install all required Python packages"""
    print("\n📦 Installing Python packages...")
    
    # Core packages
    core_packages = [
        "speechrecognition>=3.10.0",
        "pyttsx3>=2.90",
        "requests>=2.31.0",
        "numpy>=1.24.3",
        "flask>=2.3.2",
        "flask-cors>=4.0.0",
        "python-dateutil>=2.8.2",
        "colorama>=0.4.6",
        "asyncio",
        "aiohttp",
        "websockets",
        "psutil>=5.9.5"
    ]
    
    # Audio packages
    audio_packages = [
        "pyaudio>=0.2.11",
        "sounddevice>=0.4.6",
        "soundfile>=0.12.1"
    ]
    
    # Computer vision packages
    cv_packages = [
        "opencv-python>=4.8.0.74",
        "Pillow>=10.0.0",
        "mediapipe>=0.10.0"
    ]
    
    # Face recognition packages (with proper models)
    face_packages = [
        "dlib>=19.24.0",
        "face-recognition>=1.3.0",
        "git+https://github.com/ageitgey/face_recognition_models"
    ]
    
    # AI/ML packages
    ai_packages = [
        "openai>=1.0.0",
        "ollama>=0.1.7",
        "transformers>=4.30.0",
        "torch>=2.0.0",
        "sentence-transformers>=2.2.0"
    ]
    
    # System automation
    system_packages = [
        "pyautogui>=0.9.54",
        "keyboard>=0.13.5",
        "mouse>=0.7.1"
    ]
    
    # IoT and hardware
    iot_packages = [
        "paho-mqtt>=1.6.0",
        "bleak>=0.20.0",
        "pyserial>=3.5"
    ]
    
    all_packages = core_packages + audio_packages + cv_packages + face_packages + ai_packages + system_packages + iot_packages
    
    failed_packages = []
    
    for package in all_packages:
        if not run_command([sys.executable, "-m", "pip", "install", package], f"Installing {package}", check=False):
            failed_packages.append(package)
    
    if failed_packages:
        print(f"\n⚠️  Failed to install: {', '.join(failed_packages)}")
        print("You may need to install these manually or install system dependencies first.")
    
    return len(failed_packages) == 0

def setup_ollama():
    """Setup Ollama for local LLM"""
    print("\n🤖 Setting up Ollama...")
    
    # Check if Ollama is installed
    if run_command(["ollama", "--version"], "Checking Ollama installation", check=False):
        print("✅ Ollama is already installed")
        
        # Pull required models
        models = ["llama2", "codellama", "mistral"]
        for model in models:
            run_command([f"ollama pull {model}"], f"Pulling {model} model", check=False)
    else:
        print("❌ Ollama not found. Please install from https://ollama.ai")
        print("After installation, run: ollama pull llama2")

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "core",
        "modules", 
        "utils",
        "logs",
        "known_faces",
        "screenshots",
        "data",
        "models",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created: {directory}/")

def create_config():
    """Create advanced configuration file"""
    print("\n⚙️  Creating configuration...")
    
    config = {
        "system": {
            "debug_mode": True,
            "log_level": "INFO",
            "max_log_files": 10,
            "startup_sound": True,
            "auto_update": False
        },
        "voice": {
            "wake_word": "jarvis",
            "language": "en-US",
            "speech_timeout": 5,
            "phrase_timeout": 1,
            "energy_threshold": 4000,
            "tts_engine": "pyttsx3",
            "tts_rate": 180,
            "tts_volume": 0.9,
            "voice_id": "com.apple.speech.synthesis.voice.daniel"
        },
        "vision": {
            "face_recognition_enabled": True,
            "gesture_recognition_enabled": True,
            "emotion_detection_enabled": True,
            "object_detection_enabled": True,
            "camera_index": 0,
            "face_detection_model": "hog",
            "recognition_tolerance": 0.6
        },
        "llm": {
            "primary_provider": "ollama",
            "ollama_model": "llama2",
            "openai_model": "gpt-3.5-turbo",
            "max_tokens": 150,
            "temperature": 0.7,
            "context_window": 4000
        },
        "memory": {
            "enabled": True,
            "max_conversations": 1000,
            "context_retention_days": 30,
            "learning_enabled": True,
            "vector_db_path": "data/memory.db"
        },
        "automation": {
            "app_control_enabled": True,
            "file_operations_enabled": True,
            "system_commands_enabled": True,
            "screenshot_directory": "screenshots",
            "allowed_apps": [
                "Safari", "Chrome", "Firefox", "Terminal", "Finder",
                "Mail", "Calendar", "Notes", "Calculator", "Music"
            ]
        },
        "api_keys": {
            "openai_api_key": "",
            "weather_api_key": "",
            "news_api_key": "",
            "google_api_key": "",
            "elevenlabs_api_key": ""
        },
        "iot": {
            "mqtt_enabled": False,
            "mqtt_broker": "localhost",
            "mqtt_port": 1883,
            "smart_home_enabled": False
        },
        "security": {
            "face_auth_required": False,
            "command_confirmation": False,
            "restricted_commands": ["shutdown", "restart", "delete"],
            "max_failed_attempts": 3
        },
        "performance": {
            "max_concurrent_tasks": 5,
            "memory_cleanup_interval": 300,
            "cpu_usage_limit": 80,
            "response_timeout": 30
        }
    }
    
    config_path = Path("config_advanced.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Configuration created: config_advanced.json")

def setup_macos_permissions():
    """Guide user through macOS permissions setup"""
    if platform.system() != "Darwin":
        return
    
    print("\n🔐 macOS Permissions Setup Required:")
    print("=" * 50)
    print("Please grant the following permissions manually:")
    print("1. 🎤 Microphone Access:")
    print("   System Preferences → Security & Privacy → Privacy → Microphone")
    print("   Add Terminal/Python to allowed apps")
    print()
    print("2. 📷 Camera Access:")
    print("   System Preferences → Security & Privacy → Privacy → Camera")
    print("   Add Terminal/Python to allowed apps")
    print()
    print("3. 🖥️  Screen Recording:")
    print("   System Preferences → Security & Privacy → Privacy → Screen Recording")
    print("   Add Terminal/Python to allowed apps")
    print()
    print("4. 🎛️  Accessibility:")
    print("   System Preferences → Security & Privacy → Privacy → Accessibility")
    print("   Add Terminal/Python to allowed apps")
    print()
    print("5. 📁 Full Disk Access (Optional):")
    print("   System Preferences → Security & Privacy → Privacy → Full Disk Access")
    print("   Add Terminal/Python for enhanced file operations")
    print("=" * 50)
    
    input("Press Enter after granting permissions...")

def create_startup_script():
    """Create startup script"""
    print("\n🚀 Creating startup script...")
    
    startup_script = '''#!/usr/bin/env python3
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
'''
    
    with open("start_jarvis.py", 'w') as f:
        f.write(startup_script)
    
    # Make executable on Unix systems
    if platform.system() != "Windows":
        os.chmod("start_jarvis.py", 0o755)
    
    print("✅ Created: start_jarvis.py")

def main():
    """Main setup function"""
    print("🤖 Jarvis AI Assistant - Advanced Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create directories
    create_directories()
    
    # Install packages
    if not install_python_packages():
        print("⚠️  Some packages failed to install. Continuing anyway...")
    
    # Setup Ollama
    setup_ollama()
    
    # Create configuration
    create_config()
    
    # Setup permissions (macOS)
    setup_macos_permissions()
    
    # Create startup script
    create_startup_script()
    
    print("\n" + "=" * 50)
    print("🎉 Setup Complete!")
    print("=" * 50)
    print("Next steps:")
    print("1. Add face images to known_faces/ directory")
    print("2. Configure API keys in config_advanced.json")
    print("3. Run: python start_jarvis.py")
    print()
    print("Troubleshooting:")
    print("- Check logs/ directory for error details")
    print("- Ensure all macOS permissions are granted")
    print("- Verify microphone and camera work in other apps")
    print("=" * 50)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n❌ Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)
