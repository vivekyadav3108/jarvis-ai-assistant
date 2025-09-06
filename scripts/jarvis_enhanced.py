#!/usr/bin/env python3
"""
Enhanced Jarvis AI Assistant with Extended macOS Access
Provides comprehensive system interaction while respecting security boundaries
"""

import speech_recognition as sr
import pyttsx3
import threading
import queue
import time
import json
import os
import sys
import subprocess
import requests
from datetime import datetime
import logging
from pathlib import Path
import shutil
import glob
import sqlite3
import plistlib

# Enhanced imports for system access
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    print("Installing psutil for system monitoring...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
    import psutil
    PSUTIL_AVAILABLE = True

try:
    import AppKit
    from Foundation import NSUserDefaults
    APPKIT_AVAILABLE = True
except ImportError:
    print("Installing pyobjc for macOS integration...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyobjc-framework-Cocoa"])
    try:
        import AppKit
        from Foundation import NSUserDefaults
        APPKIT_AVAILABLE = True
    except ImportError:
        APPKIT_AVAILABLE = False

# For LLM integration
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# For computer vision
try:
    import cv2
    import face_recognition
    import numpy as np
    CV_AVAILABLE = True
except ImportError:
    CV_AVAILABLE = False

class EnhancedJarvis:
    def __init__(self):
        # Load configuration first
        self.config = self.load_config()
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        try:
            self.microphone = sr.Microphone()
            print("✓ Microphone initialized")
        except OSError as e:
            print(f"Warning: No microphone found: {e}")
            self.microphone = None
        
        # Initialize text-to-speech
        try:
            self.tts_engine = pyttsx3.init()
            self.setup_voice()
            print("✓ Text-to-speech initialized")
        except Exception as e:
            print(f"Warning: TTS initialization failed: {e}")
            self.tts_engine = None
        
        # Initialize LLM
        self.llm_client = None
        if OLLAMA_AVAILABLE:
            try:
                self.llm_client = ollama.Client()
                self.model_name = "llama2"
                self.llm_client.list()
                print("✓ Ollama connection successful")
            except Exception as e:
                print(f"Warning: Ollama not available: {e}")
                self.llm_client = None
        
        # System monitoring
        self.system_monitor = SystemMonitor()
        
        # File manager
        self.file_manager = FileManager()
        
        # App controller
        self.app_controller = AppController()
        
        # Media controller
        self.media_controller = MediaController()
        
        # Network manager
        self.network_manager = NetworkManager()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Wake word and state
        self.wake_word = self.config.get("wake_word", "jarvis")
        self.listening = False
        
        print("🤖 Enhanced Jarvis AI Assistant initialized!")
        self.speak("Enhanced Jarvis online. I now have expanded access to your system.")

    def setup_voice(self):
        """Configure text-to-speech voice settings"""
        if not self.tts_engine:
            return
            
        try:
            voices = self.tts_engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if voice and hasattr(voice, 'name') and voice.name:
                        if any(keyword in voice.name.lower() for keyword in ['male', 'david', 'alex']):
                            self.tts_engine.setProperty('voice', voice.id)
                            break
            
            self.tts_engine.setProperty('rate', self.config.get("tts_rate", 180))
            self.tts_engine.setProperty('volume', self.config.get("tts_volume", 0.9))
        except Exception as e:
            print(f"Warning: Voice setup failed: {e}")

    def load_config(self):
        """Load configuration from file"""
        config_path = Path("config.json")
        default_config = {
            "weather_api_key": "",
            "news_api_key": "",
            "preferred_language": "en",
            "voice_sensitivity": 0.5,
            "offline_mode": True,
            "wake_word": "jarvis",
            "tts_rate": 180,
            "tts_volume": 0.9,
            "enhanced_access": {
                "file_operations": True,
                "system_monitoring": True,
                "app_control": True,
                "media_control": True,
                "network_access": True,
                "automation": True
            },
            "advanced_features": {
                "weather_location": "New York",
                "news_country": "us",
                "screenshot_directory": "screenshots",
                "log_level": "INFO"
            }
        }
        
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    for key, value in default_config.items():
                        if key not in loaded_config:
                            loaded_config[key] = value
                    return loaded_config
            except Exception as e:
                print(f"Error loading config: {e}")
        
        try:
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print("✓ Created default configuration")
        except Exception as e:
            print(f"Error saving default config: {e}")
        
        return default_config

    def speak(self, text):
        """Convert text to speech"""
        print(f"Jarvis: {text}")
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")

    def listen_for_wake_word(self):
        """Continuously listen for wake word"""
        if not self.microphone:
            print("No microphone available. Running in text mode.")
            self.text_mode()
            return
            
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                print("✓ Microphone calibrated")
        except Exception as e:
            print(f"Microphone setup error: {e}")
            self.text_mode()
            return
        
        print("🎤 Listening for wake word 'Jarvis'...")
        
        while True:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    if self.wake_word in text:
                        self.speak("Yes, how can I help you?")
                        self.listening = True
                        self.listen_for_command()
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    print(f"Speech recognition error: {e}")
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                print(f"Listen error: {e}")
                time.sleep(1)

    def text_mode(self):
        """Run in text mode when microphone is not available"""
        print("\n" + "="*60)
        print("🤖 ENHANCED JARVIS - TEXT MODE")
        print("="*60)
        self.show_available_commands()
        print("="*60)
        
        while True:
            try:
                command = input("\n🎯 You: ").strip()
                if command.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    self.speak("Goodbye! It was a pleasure assisting you.")
                    break
                elif command.lower() in ['help', 'commands']:
                    self.show_available_commands()
                elif command:
                    self.process_command(command)
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")

    def listen_for_command(self):
        """Listen for actual command after wake word"""
        if not self.microphone:
            return
            
        try:
            with self.microphone as source:
                print("🎧 Listening for command...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            try:
                command = self.recognizer.recognize_google(audio)
                print(f"📝 Command received: {command}")
                self.process_command(command)
                
            except sr.UnknownValueError:
                self.speak("I didn't understand that. Could you repeat?")
            except sr.RequestError as e:
                self.speak("Speech recognition service error")
                print(f"Speech recognition error: {e}")
                
        except sr.WaitTimeoutError:
            self.speak("I didn't hear anything.")
        except Exception as e:
            print(f"Command listen error: {e}")
        
        self.listening = False

    def show_available_commands(self):
        """Display all available commands"""
        commands = {
            "🕐 Time & Date": [
                "What time is it?",
                "What's the date?",
                "Set a timer for 5 minutes"
            ],
            "🌤️ Information": [
                "What's the weather?",
                "Tell me the news",
                "Search for [topic]"
            ],
            "💻 System Control": [
                "Show system status",
                "List running processes",
                "Check CPU usage",
                "Show memory usage",
                "Check disk space",
                "Show network status"
            ],
            "📱 Applications": [
                "Open [app name]",
                "Close [app name]",
                "List running apps",
                "Switch to [app name]",
                "Quit all apps"
            ],
            "📁 File Management": [
                "Open file manager",
                "Find file [filename]",
                "Create folder [name]",
                "Delete file [filename]",
                "Copy file [source] to [destination]",
                "Show recent files"
            ],
            "🎵 Media Control": [
                "Play music",
                "Pause music",
                "Next song",
                "Previous song",
                "Set volume to [level]",
                "Mute audio"
            ],
            "📸 Capture": [
                "Take a screenshot",
                "Record screen",
                "Take a photo"
            ],
            "🌐 Network": [
                "Check internet connection",
                "Show WiFi networks",
                "Get my IP address"
            ],
            "🤖 AI Features": [
                "Who am I? (face recognition)",
                "Analyze this image",
                "Summarize this text"
            ]
        }
        
        for category, cmd_list in commands.items():
            print(f"\n{category}:")
            for cmd in cmd_list:
                print(f"  • {cmd}")

    def process_command(self, command):
        """Process voice command with enhanced capabilities"""
        try:
            command_lower = command.lower()
            
            # System commands first
            if self.handle_system_commands(command):
                return
            
            # Enhanced commands
            if self.handle_enhanced_commands(command):
                return
            
            # Use LLM for natural language processing if available
            if self.llm_client:
                response = self.get_llm_response(command)
                self.execute_actions(response, command)
            else:
                self.handle_fallback_responses(command)
            
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            self.speak("I encountered an error processing your request.")

    def handle_system_commands(self, command):
        """Handle basic system commands"""
        command_lower = command.lower()
        
        # Time and date
        if any(word in command_lower for word in ['time', 'clock']):
            current_time = datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {current_time}")
            return True
        
        if any(word in command_lower for word in ['date', 'today']):
            current_date = datetime.now().strftime("%A, %B %d, %Y")
            self.speak(f"Today is {current_date}")
            return True
        
        # Weather
        if "weather" in command_lower:
            weather_info = self.get_weather()
            self.speak(weather_info)
            return True
        
        # News
        if "news" in command_lower:
            news_info = self.get_news()
            self.speak(news_info)
            return True
        
        return False

    def handle_enhanced_commands(self, command):
        """Handle enhanced system commands"""
        command_lower = command.lower()
        
        # System monitoring
        if "system status" in command_lower:
            status = self.system_monitor.get_system_status()
            self.speak(status)
            return True
        
        if "cpu usage" in command_lower or "processor usage" in command_lower:
            cpu_info = self.system_monitor.get_cpu_info()
            self.speak(cpu_info)
            return True
        
        if "memory usage" in command_lower or "ram usage" in command_lower:
            memory_info = self.system_monitor.get_memory_info()
            self.speak(memory_info)
            return True
        
        if "disk space" in command_lower or "storage" in command_lower:
            disk_info = self.system_monitor.get_disk_info()
            self.speak(disk_info)
            return True
        
        if "running processes" in command_lower or "list processes" in command_lower:
            processes = self.system_monitor.get_running_processes()
            self.speak(processes)
            return True
        
        # Application control
        if "open" in command_lower and not "file" in command_lower:
            app_name = self.extract_app_name(command)
            if app_name:
                result = self.app_controller.open_application(app_name)
                self.speak(result)
                return True
        
        if "close" in command_lower or "quit" in command_lower:
            if "all apps" in command_lower:
                result = self.app_controller.quit_all_apps()
                self.speak(result)
            else:
                app_name = self.extract_app_name(command)
                if app_name:
                    result = self.app_controller.close_application(app_name)
                    self.speak(result)
            return True
        
        if "running apps" in command_lower or "list apps" in command_lower:
            apps = self.app_controller.list_running_apps()
            self.speak(apps)
            return True
        
        # File operations
        if "find file" in command_lower:
            filename = self.extract_filename(command)
            if filename:
                result = self.file_manager.find_file(filename)
                self.speak(result)
            return True
        
        if "create folder" in command_lower:
            folder_name = self.extract_folder_name(command)
            if folder_name:
                result = self.file_manager.create_folder(folder_name)
                self.speak(result)
            return True
        
        if "delete file" in command_lower:
            filename = self.extract_filename(command)
            if filename:
                result = self.file_manager.delete_file(filename)
                self.speak(result)
            return True
        
        if "recent files" in command_lower:
            files = self.file_manager.get_recent_files()
            self.speak(files)
            return True
        
        # Media control
        if any(word in command_lower for word in ['play music', 'play song']):
            result = self.media_controller.play_music()
            self.speak(result)
            return True
        
        if "pause" in command_lower:
            result = self.media_controller.pause_music()
            self.speak(result)
            return True
        
        if "next song" in command_lower or "skip" in command_lower:
            result = self.media_controller.next_track()
            self.speak(result)
            return True
        
        if "previous song" in command_lower:
            result = self.media_controller.previous_track()
            self.speak(result)
            return True
        
        if "volume" in command_lower:
            if "mute" in command_lower:
                result = self.media_controller.mute_audio()
            else:
                volume_level = self.extract_volume_level(command)
                result = self.media_controller.set_volume(volume_level)
            self.speak(result)
            return True
        
        # Network
        if "internet connection" in command_lower or "network status" in command_lower:
            status = self.network_manager.check_connection()
            self.speak(status)
            return True
        
        if "ip address" in command_lower:
            ip = self.network_manager.get_ip_address()
            self.speak(f"Your IP address is {ip}")
            return True
        
        if "wifi networks" in command_lower:
            networks = self.network_manager.scan_wifi()
            self.speak(networks)
            return True
        
        # Screenshots and capture
        if "screenshot" in command_lower:
            result = self.take_screenshot()
            self.speak(result)
            return True
        
        if "record screen" in command_lower:
            result = self.start_screen_recording()
            self.speak(result)
            return True
        
        return False

    def extract_app_name(self, command):
        """Extract application name from command"""
        command_lower = command.lower()
        
        # Common app mappings for macOS
        app_mappings = {
            'chrome': 'Google Chrome',
            'safari': 'Safari',
            'firefox': 'Firefox',
            'terminal': 'Terminal',
            'finder': 'Finder',
            'mail': 'Mail',
            'calendar': 'Calendar',
            'notes': 'Notes',
            'calculator': 'Calculator',
            'music': 'Music',
            'photos': 'Photos',
            'messages': 'Messages',
            'facetime': 'FaceTime',
            'settings': 'System Preferences',
            'preferences': 'System Preferences',
            'vscode': 'Visual Studio Code',
            'code': 'Visual Studio Code',
            'slack': 'Slack',
            'discord': 'Discord',
            'zoom': 'zoom.us',
            'teams': 'Microsoft Teams',
            'word': 'Microsoft Word',
            'excel': 'Microsoft Excel',
            'powerpoint': 'Microsoft PowerPoint',
            'photoshop': 'Adobe Photoshop 2024',
            'illustrator': 'Adobe Illustrator 2024'
        }
        
        words = command_lower.split()
        if "open" in words or "close" in words or "quit" in words:
            try:
                action_word = next(word for word in ["open", "close", "quit"] if word in words)
                app_index = words.index(action_word) + 1
                if app_index < len(words):
                    app_name = words[app_index]
                    return app_mappings.get(app_name, app_name.title())
            except (ValueError, StopIteration):
                pass
        
        # Check for app names anywhere in the command
        for key, value in app_mappings.items():
            if key in command_lower:
                return value
                
        return None

    def extract_filename(self, command):
        """Extract filename from command"""
        words = command.lower().split()
        if "file" in words:
            try:
                file_index = words.index("file") + 1
                if file_index < len(words):
                    return words[file_index]
            except ValueError:
                pass
        return None

    def extract_folder_name(self, command):
        """Extract folder name from command"""
        words = command.lower().split()
        if "folder" in words:
            try:
                folder_index = words.index("folder") + 1
                if folder_index < len(words):
                    return words[folder_index]
            except ValueError:
                pass
        return None

    def extract_volume_level(self, command):
        """Extract volume level from command"""
        import re
        numbers = re.findall(r'\d+', command)
        if numbers:
            level = int(numbers[0])
            return min(100, max(0, level))  # Clamp between 0-100
        return 50  # Default

    def get_weather(self):
        """Get weather information"""
        try:
            api_key = self.config.get("weather_api_key")
            if api_key:
                city = self.config.get("advanced_features", {}).get("weather_location", "New York")
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
                
                response = requests.get(url, timeout=5)
                data = response.json()
                
                if response.status_code == 200:
                    temp = data['main']['temp']
                    description = data['weather'][0]['description']
                    feels_like = data['main']['feels_like']
                    humidity = data['main']['humidity']
                    return f"The weather in {city} is {description} with a temperature of {temp} degrees Celsius, feels like {feels_like} degrees. Humidity is {humidity} percent."
                else:
                    return "I couldn't retrieve weather information right now."
            else:
                return "Weather API key not configured. Please add your OpenWeatherMap API key to the config file."
        except Exception as e:
            return "I'm unable to get weather information at the moment."

    def get_news(self):
        """Get latest news"""
        try:
            api_key = self.config.get("news_api_key")
            if api_key:
                country = self.config.get("advanced_features", {}).get("news_country", "us")
                url = f"https://newsapi.org/v2/top-headlines?country={country}&apiKey={api_key}"
                
                response = requests.get(url, timeout=5)
                data = response.json()
                
                if response.status_code == 200 and data.get('articles'):
                    headlines = [article['title'] for article in data['articles'][:5]]
                    news_summary = "Here are the top 5 headlines: " + ". Next story: ".join(headlines)
                    return news_summary
                else:
                    return "I couldn't retrieve news at the moment."
            else:
                return "News API key not configured. Please add your NewsAPI key to the config file."
        except Exception as e:
            return "I'm unable to get news information at the moment."

    def take_screenshot(self):
        """Take a screenshot"""
        try:
            screenshot_dir = Path(self.config.get("advanced_features", {}).get("screenshot_directory", "screenshots"))
            screenshot_dir.mkdir(exist_ok=True)
            
            filename = screenshot_dir / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            subprocess.run(['screencapture', str(filename)], check=True)
            return f"Screenshot saved to {filename}"
        except Exception as e:
            return "I couldn't take a screenshot"

    def start_screen_recording(self):
        """Start screen recording"""
        try:
            recording_dir = Path("recordings")
            recording_dir.mkdir(exist_ok=True)
            
            filename = recording_dir / f"recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mov"
            # Start screen recording (this will require user permission)
            subprocess.Popen(['screencapture', '-v', str(filename)])
            return f"Screen recording started. File will be saved to {filename}"
        except Exception as e:
            return "I couldn't start screen recording"

    def get_llm_response(self, prompt):
        """Get response from local LLM"""
        if not self.llm_client:
            return "I'm running in limited mode without LLM capabilities."
            
        try:
            system_prompt = """You are Jarvis, an advanced AI assistant with comprehensive system access. 
            You are helpful, intelligent, and have a slightly formal but friendly tone. 
            Keep responses concise and actionable. You have access to file operations, 
            system monitoring, application control, and media management."""
            
            response = self.llm_client.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response['message']['content']
            
        except Exception as e:
            self.logger.error(f"LLM error: {e}")
            return "I'm having trouble processing that request right now."

    def execute_actions(self, llm_response, original_command):
        """Execute actions based on LLM response"""
        self.speak(llm_response)

    def handle_fallback_responses(self, command):
        """Handle responses when LLM is not available"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['hello', 'hi', 'hey']):
            self.speak("Hello! I'm your enhanced Jarvis assistant with expanded system access. How can I help you today?")
        elif any(word in command_lower for word in ['help', 'commands', 'what can you do']):
            self.speak("I have comprehensive access to your system. I can monitor system resources, control applications, manage files, control media playback, and much more. Try asking me to show system status or list running apps.")
        else:
            self.speak(f"I understand you said: {command}. I'm running in basic mode. Try asking for system status, opening apps, or file operations.")

    def run(self):
        """Main run loop"""
        print("\n" + "="*70)
        print("🚀 ENHANCED JARVIS AI ASSISTANT")
        print("🔓 Extended System Access Enabled")
        print("="*70)
        
        if self.microphone:
            print("🎤 Voice mode: Say 'Jarvis' followed by your command")
        else:
            print("⌨️  Text mode: Type your commands")
        
        print("Type 'help' to see all available commands")
        print("Press Ctrl+C to exit")
        print("="*70)
        
        try:
            if self.microphone:
                self.listen_for_wake_word()
            else:
                self.text_mode()
        except KeyboardInterrupt:
            print("\n\n🛑 Shutting down Enhanced Jarvis...")
            self.speak("Enhanced Jarvis shutting down. Goodbye!")


class SystemMonitor:
    """System monitoring capabilities"""
    
    def get_system_status(self):
        """Get overall system status"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return f"System status: CPU usage is {cpu_percent}%, Memory usage is {memory.percent}%, Disk usage is {disk.percent}%"
        except Exception as e:
            return f"Unable to get system status: {e}"
    
    def get_cpu_info(self):
        """Get CPU information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            freq_info = f" at {cpu_freq.current:.0f} MHz" if cpu_freq else ""
            return f"CPU: {cpu_count} cores{freq_info}, currently at {cpu_percent}% usage"
        except Exception as e:
            return f"Unable to get CPU info: {e}"
    
    def get_memory_info(self):
        """Get memory information"""
        try:
            memory = psutil.virtual_memory()
            total_gb = memory.total / (1024**3)
            used_gb = memory.used / (1024**3)
            available_gb = memory.available / (1024**3)
            
            return f"Memory: {used_gb:.1f} GB used out of {total_gb:.1f} GB total, {available_gb:.1f} GB available. Usage: {memory.percent}%"
        except Exception as e:
            return f"Unable to get memory info: {e}"
    
    def get_disk_info(self):
        """Get disk information"""
        try:
            disk = psutil.disk_usage('/')
            total_gb = disk.total / (1024**3)
            used_gb = disk.used / (1024**3)
            free_gb = disk.free / (1024**3)
            
            return f"Disk: {used_gb:.1f} GB used out of {total_gb:.1f} GB total, {free_gb:.1f} GB free. Usage: {disk.percent}%"
        except Exception as e:
            return f"Unable to get disk info: {e}"
    
    def get_running_processes(self):
        """Get top running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['cpu_percent'] > 1.0:  # Only show processes using >1% CPU
                        processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            top_processes = processes[:5]
            
            if top_processes:
                process_list = ", ".join([f"{p['name']} using {p['cpu_percent']:.1f}% CPU" for p in top_processes])
                return f"Top processes by CPU usage: {process_list}"
            else:
                return "No high CPU usage processes found"
        except Exception as e:
            return f"Unable to get process info: {e}"


class AppController:
    """Application control capabilities"""
    
    def open_application(self, app_name):
        """Open an application"""
        try:
            result = subprocess.run(['open', '-a', app_name], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                return f"Successfully opened {app_name}"
            else:
                # Try alternative method
                subprocess.run(['open', f'/Applications/{app_name}.app'], 
                             check=False)
                return f"Attempting to open {app_name}"
        except Exception as e:
            return f"Unable to open {app_name}: {e}"
    
    def close_application(self, app_name):
        """Close an application"""
        try:
            subprocess.run(['osascript', '-e', f'quit app "{app_name}"'], 
                          check=True)
            return f"Successfully closed {app_name}"
        except Exception as e:
            return f"Unable to close {app_name}: {e}"
    
    def list_running_apps(self):
        """List currently running applications"""
        try:
            result = subprocess.run(['osascript', '-e', 
                                   'tell application "System Events" to get name of every process whose background only is false'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                apps = result.stdout.strip().split(', ')
                app_list = ', '.join(apps[:10])  # Limit to first 10
                return f"Running applications: {app_list}"
            else:
                return "Unable to list running applications"
        except Exception as e:
            return f"Unable to list apps: {e}"
    
    def quit_all_apps(self):
        """Quit all user applications (except Finder and system apps)"""
        try:
            # Get list of running apps
            result = subprocess.run(['osascript', '-e', 
                                   'tell application "System Events" to get name of every process whose background only is false'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                apps = result.stdout.strip().split(', ')
                system_apps = ['Finder', 'System Preferences', 'Activity Monitor', 'Terminal']
                
                closed_count = 0
                for app in apps:
                    if app not in system_apps and not app.startswith('Python'):
                        try:
                            subprocess.run(['osascript', '-e', f'quit app "{app}"'], 
                                         check=True, timeout=5)
                            closed_count += 1
                        except:
                            pass
                
                return f"Attempted to close {closed_count} applications"
            else:
                return "Unable to quit applications"
        except Exception as e:
            return f"Unable to quit apps: {e}"


class FileManager:
    """File management capabilities"""
    
    def find_file(self, filename):
        """Find a file on the system"""
        try:
            # Search in common directories
            search_paths = [
                os.path.expanduser('~'),
                os.path.expanduser('~/Desktop'),
                os.path.expanduser('~/Documents'),
                os.path.expanduser('~/Downloads')
            ]
            
            found_files = []
            for path in search_paths:
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if filename.lower() in file.lower():
                            found_files.append(os.path.join(root, file))
                            if len(found_files) >= 5:  # Limit results
                                break
                    if len(found_files) >= 5:
                        break
            
            if found_files:
                file_list = '\n'.join(found_files[:3])  # Show first 3
                return f"Found files matching '{filename}': {file_list}"
            else:
                return f"No files found matching '{filename}'"
        except Exception as e:
            return f"Unable to search for file: {e}"
    
    def create_folder(self, folder_name):
        """Create a new folder"""
        try:
            desktop_path = os.path.expanduser('~/Desktop')
            folder_path = os.path.join(desktop_path, folder_name)
            os.makedirs(folder_path, exist_ok=True)
            return f"Created folder '{folder_name}' on Desktop"
        except Exception as e:
            return f"Unable to create folder: {e}"
    
    def delete_file(self, filename):
        """Delete a file (moves to trash for safety)"""
        try:
            # Find the file first
            desktop_path = os.path.expanduser('~/Desktop')
            file_path = os.path.join(desktop_path, filename)
            
            if os.path.exists(file_path):
                # Move to trash instead of permanent deletion
                subprocess.run(['osascript', '-e', 
                              f'tell application "Finder" to delete POSIX file "{file_path}"'], 
                              check=True)
                return f"Moved '{filename}' to trash"
            else:
                return f"File '{filename}' not found on Desktop"
        except Exception as e:
            return f"Unable to delete file: {e}"
    
    def get_recent_files(self):
        """Get recently modified files"""
        try:
            desktop_path = os.path.expanduser('~/Desktop')
            files = []
            
            for file in os.listdir(desktop_path):
                file_path = os.path.join(desktop_path, file)
                if os.path.isfile(file_path):
                    mtime = os.path.getmtime(file_path)
                    files.append((file, mtime))
            
            # Sort by modification time
            files.sort(key=lambda x: x[1], reverse=True)
            recent_files = [f[0] for f in files[:5]]
            
            if recent_files:
                file_list = ', '.join(recent_files)
                return f"Recent files on Desktop: {file_list}"
            else:
                return "No recent files found on Desktop"
        except Exception as e:
            return f"Unable to get recent files: {e}"


class MediaController:
    """Media control capabilities"""
    
    def play_music(self):
        """Play music using Music app"""
        try:
            subprocess.run(['osascript', '-e', 'tell application "Music" to play'], 
                          check=True)
            return "Started playing music"
        except Exception as e:
            return f"Unable to play music: {e}"
    
    def pause_music(self):
        """Pause music"""
        try:
            subprocess.run(['osascript', '-e', 'tell application "Music" to pause'], 
                          check=True)
            return "Paused music"
        except Exception as e:
            return f"Unable to pause music: {e}"
    
    def next_track(self):
        """Skip to next track"""
        try:
            subprocess.run(['osascript', '-e', 'tell application "Music" to next track'], 
                          check=True)
            return "Skipped to next track"
        except Exception as e:
            return f"Unable to skip track: {e}"
    
    def previous_track(self):
        """Go to previous track"""
        try:
            subprocess.run(['osascript', '-e', 'tell application "Music" to previous track'], 
                          check=True)
            return "Went to previous track"
        except Exception as e:
            return f"Unable to go to previous track: {e}"
    
    def set_volume(self, level):
        """Set system volume"""
        try:
            subprocess.run(['osascript', '-e', f'set volume output volume {level}'], 
                          check=True)
            return f"Set volume to {level}%"
        except Exception as e:
            return f"Unable to set volume: {e}"
    
    def mute_audio(self):
        """Mute system audio"""
        try:
            subprocess.run(['osascript', '-e', 'set volume with output muted'], 
                          check=True)
            return "Audio muted"
        except Exception as e:
            return f"Unable to mute audio: {e}"


class NetworkManager:
    """Network management capabilities"""
    
    def check_connection(self):
        """Check internet connection"""
        try:
            response = requests.get('https://www.google.com', timeout=5)
            if response.status_code == 200:
                return "Internet connection is active"
            else:
                return "Internet connection may be limited"
        except Exception as e:
            return "No internet connection detected"
    
    def get_ip_address(self):
        """Get current IP address"""
        try:
            response = requests.get('https://api.ipify.org', timeout=5)
            return response.text.strip()
        except Exception as e:
            return "Unable to get IP address"
    
    def scan_wifi(self):
        """Scan for WiFi networks"""
        try:
            result = subprocess.run(['/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport', '-s'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')[1:]  # Skip header
                networks = []
                for line in lines[:5]:  # Limit to 5 networks
                    parts = line.split()
                    if parts:
                        networks.append(parts[0])
                
                if networks:
                    network_list = ', '.join(networks)
                    return f"Available WiFi networks: {network_list}"
                else:
                    return "No WiFi networks found"
            else:
                return "Unable to scan WiFi networks"
        except Exception as e:
            return f"Unable to scan WiFi: {e}"


if __name__ == "__main__":
    print("🔍 Initializing Enhanced Jarvis with Extended System Access...")
    
    # Check and install dependencies
    try:
        enhanced_jarvis = EnhancedJarvis()
        enhanced_jarvis.run()
    except Exception as e:
        print(f"❌ Failed to initialize Enhanced Jarvis: {e}")
        print("Please check your dependencies and configuration.")
