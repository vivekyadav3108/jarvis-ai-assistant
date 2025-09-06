#!/usr/bin/env python3
"""
Jarvis AI Assistant - A fully local voice-activated AI assistant
Inspired by Iron Man's Jarvis, built with open-source tools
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

# For LLM integration (using Ollama for local LLMs)
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    print("Warning: Ollama not installed. LLM features will be limited.")
    OLLAMA_AVAILABLE = False

# For advanced features
try:
    import cv2
    import face_recognition
    import numpy as np
    CV_AVAILABLE = True
except ImportError:
    print("Warning: Computer vision libraries not installed. Face recognition disabled.")
    CV_AVAILABLE = False

class JarvisAssistant:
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
        
        # Initialize LLM (Ollama)
        self.llm_client = None
        if OLLAMA_AVAILABLE:
            try:
                self.llm_client = ollama.Client()
                self.model_name = "llama2"
                # Test connection
                try:
                    self.llm_client.list()
                    print("✓ Ollama connection successful")
                except Exception as e:
                    print(f"Warning: Ollama not running: {e}")
                    self.llm_client = None
            except Exception as e:
                print(f"Warning: Ollama client initialization failed: {e}")
                self.llm_client = None
        
        # Command queue for processing
        self.command_queue = queue.Queue()
        
        # Face recognition setup
        self.known_faces = []
        self.known_names = []
        if CV_AVAILABLE:
            self.load_known_faces()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Wake word
        self.wake_word = self.config.get("wake_word", "jarvis")
        self.listening = False
        
        print("Jarvis AI Assistant initialized successfully!")
        self.speak("Jarvis AI Assistant online. How may I assist you?")

    def setup_voice(self):
        """Configure text-to-speech voice settings"""
        if not self.tts_engine:
            return
            
        try:
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Try to find a male voice for Jarvis-like experience
                for voice in voices:
                    if voice and hasattr(voice, 'name') and voice.name:
                        if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                            self.tts_engine.setProperty('voice', voice.id)
                            break
            
            # Set speech rate and volume
            self.tts_engine.setProperty('rate', self.config.get("tts_rate", 180))
            self.tts_engine.setProperty('volume', self.config.get("tts_volume", 0.9))
        except Exception as e:
            print(f"Warning: Voice setup failed: {e}")

    def load_config(self):
        """Load configuration from file"""
        config_path = Path("config.json")
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
        
        # Default configuration
        default_config = {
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
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print("✓ Created default configuration")
        except Exception as e:
            print(f"Error saving default config: {e}")
        
        return default_config

    def load_known_faces(self):
        """Load known faces for recognition"""
        if not CV_AVAILABLE:
            return
            
        faces_dir = Path("known_faces")
        if not faces_dir.exists():
            faces_dir.mkdir()
            return
        
        for image_file in faces_dir.glob("*.jpg"):
            try:
                image = face_recognition.load_image_file(str(image_file))
                encodings = face_recognition.face_encodings(image)
                if encodings:
                    encoding = encodings[0]
                    self.known_faces.append(encoding)
                    self.known_names.append(image_file.stem)
                    print(f"Loaded face: {image_file.stem}")
            except Exception as e:
                print(f"Error loading face {image_file}: {e}")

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
        
        print("Listening for wake word 'Jarvis'...")
        
        while True:
            try:
                with self.microphone as source:
                    # Listen for wake word with shorter timeout
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    if self.wake_word in text:
                        self.speak("Yes, how can I help you?")
                        self.listening = True
                        self.listen_for_command()
                except sr.UnknownValueError:
                    pass  # Ignore unrecognized speech
                except sr.RequestError as e:
                    print(f"Speech recognition error: {e}")
                    if not self.config.get("offline_mode", True):
                        print("Switching to offline mode")
                        self.config["offline_mode"] = True
                    
            except sr.WaitTimeoutError:
                pass  # Continue listening
            except Exception as e:
                print(f"Listen error: {e}")
                time.sleep(1)

    def text_mode(self):
        """Run in text mode when microphone is not available"""
        print("\n" + "="*50)
        print("RUNNING IN TEXT MODE")
        print("Type your commands below (or 'quit' to exit)")
        print("="*50)
        
        while True:
            try:
                command = input("\nYou: ").strip()
                if command.lower() in ['quit', 'exit', 'bye']:
                    self.speak("Goodbye!")
                    break
                elif command:
                    self.process_command(command)
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")

    def listen_for_command(self):
        """Listen for actual command after wake word"""
        if not self.microphone:
            return
            
        try:
            with self.microphone as source:
                print("Listening for command...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            try:
                command = self.recognizer.recognize_google(audio)
                print(f"Command received: {command}")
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

    def process_command(self, command):
        """Process voice command using LLM or built-in commands"""
        try:
            # First, check for direct system commands
            if self.handle_system_commands(command):
                return
            
            # Use LLM for natural language processing if available
            if self.llm_client:
                response = self.get_llm_response(command)
                self.execute_actions(response, command)
            else:
                # Fallback responses without LLM
                self.handle_fallback_responses(command)
            
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            self.speak("I encountered an error processing your request.")

    def handle_fallback_responses(self, command):
        """Handle responses when LLM is not available"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['hello', 'hi', 'hey']):
            self.speak("Hello! I'm running in basic mode. Try asking for time, weather, or system commands.")
        elif any(word in command_lower for word in ['help', 'commands', 'what can you do']):
            self.speak("I can tell you the time, date, weather, news, open applications, take screenshots, and manage files. Try saying 'what time is it' or 'open browser'.")
        elif any(word in command_lower for word in ['how are you', 'how do you feel']):
            self.speak("I'm functioning well, though running in basic mode without my full language model.")
        else:
            self.speak("I understand you said: " + command + ". However, I'm running in basic mode. Try asking for time, weather, or system commands.")

    def handle_system_commands(self, command):
        """Handle direct system commands"""
        command_lower = command.lower()
        
        # Time and date
        if any(word in command_lower for word in ['time', 'clock']):
            current_time = datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {current_time}")
            return True
        
        if any(word in command_lower for word in ['date', 'today']):
            current_date = datetime.now().strftime("%B %d, %Y")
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
        
        # File operations
        if "open" in command_lower and ("file" in command_lower or "finder" in command_lower):
            self.open_file_manager()
            return True
        
        # Application control - improved for macOS
        if "open" in command_lower:
            app_name = self.extract_app_name(command)
            if app_name:
                self.open_application(app_name)
                return True
        
        # Browser
        if any(word in command_lower for word in ['browser', 'internet', 'web']):
            self.open_browser()
            return True
        
        # Face recognition
        if "who am i" in command_lower or "recognize me" in command_lower:
            self.recognize_face()
            return True
        
        # Screenshot
        if "screenshot" in command_lower or "screen shot" in command_lower:
            self.take_screenshot()
            return True
        
        # System shutdown/restart (macOS safe)
        if "shutdown" in command_lower:
            self.speak("I cannot shutdown the system for security reasons. Please do this manually.")
            return True
        
        return False

    def get_llm_response(self, prompt):
        """Get response from local LLM"""
        if not self.llm_client:
            return "I'm running in limited mode without LLM capabilities."
            
        try:
            system_prompt = """You are Jarvis, an AI assistant inspired by Iron Man's AI. 
            You are helpful, intelligent, and have a slightly formal but friendly tone. 
            Keep responses concise and actionable. If the user asks you to perform a task 
            that requires system interaction, mention what action should be taken."""
            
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
            return "I'm having trouble processing that request right now. My language model may not be available."

    def execute_actions(self, llm_response, original_command):
        """Execute actions based on LLM response"""
        self.speak(llm_response)
        
        # Parse LLM response for actionable items
        response_lower = llm_response.lower()
        
        if "open browser" in response_lower or "search web" in response_lower:
            self.open_browser()
        elif "play music" in response_lower:
            self.play_music()
        elif "take screenshot" in response_lower:
            self.take_screenshot()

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
                    return f"The weather in {city} is {description} with a temperature of {temp} degrees Celsius."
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
                    headlines = [article['title'] for article in data['articles'][:3]]
                    news_summary = "Here are the top headlines: " + ". ".join(headlines)
                    return news_summary
                else:
                    return "I couldn't retrieve news at the moment."
            else:
                return "News API key not configured. Please add your NewsAPI key to the config file."
        except Exception as e:
            return "I'm unable to get news information at the moment."

    def open_file_manager(self):
        """Open file manager"""
        try:
            if sys.platform == 'darwin':  # macOS
                subprocess.run(['open', '.'], check=False)
                self.speak("Opening Finder")
            elif os.name == 'nt':  # Windows
                subprocess.run(['explorer'], check=False)
                self.speak("Opening File Explorer")
            else:  # Linux
                subprocess.run(['xdg-open', '.'], check=False)
                self.speak("Opening file manager")
        except Exception as e:
            self.speak("I couldn't open the file manager")
            print(f"File manager error: {e}")

    def extract_app_name(self, command):
        """Extract application name from command - improved for macOS"""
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
            'preferences': 'System Preferences'
        }
        
        words = command_lower.split()
        if "open" in words:
            try:
                app_index = words.index("open") + 1
                if app_index < len(words):
                    app_name = words[app_index]
                    # Return mapped name if available, otherwise original
                    return app_mappings.get(app_name, app_name)
            except ValueError:
                pass
        
        # Check for app names anywhere in the command
        for key, value in app_mappings.items():
            if key in command_lower:
                return value
                
        return None

    def open_application(self, app_name):
        """Open specified application - improved for macOS"""
        try:
            if sys.platform == 'darwin':  # macOS
                # Try to open using 'open' command
                result = subprocess.run(['open', '-a', app_name], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    self.speak(f"Opening {app_name}")
                else:
                    # Try alternative method
                    subprocess.run(['open', f'/Applications/{app_name}.app'], 
                                 check=False)
                    self.speak(f"Attempting to open {app_name}")
            elif os.name == 'nt':  # Windows
                subprocess.run([app_name], check=False)
                self.speak(f"Opening {app_name}")
            else:  # Linux
                subprocess.run([app_name], check=False)
                self.speak(f"Opening {app_name}")
        except Exception as e:
            self.speak(f"I couldn't open {app_name}. Make sure it's installed.")
            print(f"App open error: {e}")

    def open_browser(self):
        """Open web browser"""
        try:
            import webbrowser
            webbrowser.open('https://www.google.com')
            self.speak("Opening web browser")
        except Exception as e:
            self.speak("I couldn't open the browser")
            print(f"Browser error: {e}")

    def play_music(self):
        """Play music"""
        try:
            if sys.platform == 'darwin':  # macOS
                subprocess.run(['open', '-a', 'Music'], check=False)
                self.speak("Opening Music app")
            else:
                self.speak("I would play music, but you need to configure your preferred music player")
        except Exception as e:
            self.speak("I couldn't play music")

    def take_screenshot(self):
        """Take a screenshot"""
        try:
            screenshot_dir = Path(self.config.get("advanced_features", {}).get("screenshot_directory", "screenshots"))
            screenshot_dir.mkdir(exist_ok=True)
            
            if sys.platform == 'darwin':  # macOS
                filename = screenshot_dir / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                subprocess.run(['screencapture', str(filename)], check=True)
                self.speak("Screenshot taken and saved")
            else:
                # Fallback to pyautogui
                import pyautogui
                screenshot = pyautogui.screenshot()
                filename = screenshot_dir / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                screenshot.save(filename)
                self.speak("Screenshot taken and saved")
        except Exception as e:
            self.speak("I couldn't take a screenshot")
            print(f"Screenshot error: {e}")

    def recognize_face(self):
        """Recognize face using camera"""
        if not CV_AVAILABLE:
            self.speak("Face recognition is not available. Please install the required libraries.")
            return
            
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                self.speak("I couldn't access the camera")
                return
            
            # Capture frame
            ret, frame = cap.read()
            if not ret:
                self.speak("I couldn't capture an image from the camera")
                cap.release()
                return
            
            # Find faces in frame
            face_locations = face_recognition.face_locations(frame)
            face_encodings = face_recognition.face_encodings(frame, face_locations)
            
            if not face_encodings:
                self.speak("I don't see any faces")
                cap.release()
                return
            
            # Compare with known faces
            for face_encoding in face_encodings:
                if self.known_faces:
                    matches = face_recognition.compare_faces(self.known_faces, face_encoding)
                    name = "Unknown"
                    
                    if True in matches:
                        match_index = matches.index(True)
                        name = self.known_names[match_index]
                    
                    self.speak(f"I can see {name}")
                else:
                    self.speak("I can see a face, but I don't have any known faces to compare with")
            
            cap.release()
            
        except Exception as e:
            self.speak("I encountered an error with face recognition")
            print(f"Face recognition error: {e}")

    def run(self):
        """Main run loop"""
        print("\n" + "="*60)
        print("🤖 JARVIS AI ASSISTANT")
        print("="*60)
        print("Available commands:")
        print("• 'What time is it?' - Get current time")
        print("• 'What's the weather?' - Get weather info")
        print("• 'Tell me the news' - Get latest news")
        print("• 'Open [app name]' - Open applications")
        print("• 'Take a screenshot' - Capture screen")
        print("• 'Open browser' - Launch web browser")
        print("• 'Who am I?' - Face recognition")
        print("="*60)
        
        if self.microphone:
            print("🎤 Voice mode: Say 'Jarvis' followed by your command")
        else:
            print("⌨️  Text mode: Type your commands")
        
        print("Press Ctrl+C to exit")
        print("="*60)
        
        try:
            if self.microphone:
                self.listen_for_wake_word()
            else:
                self.text_mode()
        except KeyboardInterrupt:
            print("\n\nShutting down Jarvis...")
            self.speak("Goodbye!")

if __name__ == "__main__":
    # Check dependencies and provide helpful messages
    print("🔍 Checking dependencies...")
    
    if not OLLAMA_AVAILABLE:
        print("ℹ️  Ollama not installed. Install from: https://ollama.ai")
        print("   Then run: ollama pull llama2")
    
    if not CV_AVAILABLE:
        print("ℹ️  Computer vision libraries not installed.")
        print("   Install with: pip install opencv-python face-recognition")
    
    print("\n🚀 Starting Jarvis...")
    
    # Initialize and run Jarvis
    try:
        jarvis = JarvisAssistant()
        jarvis.run()
    except Exception as e:
        print(f"❌ Failed to initialize Jarvis: {e}")
        print("Please check your dependencies and configuration.")
