#!/usr/bin/env python3
"""
Voice Interface Module for Jarvis AI Assistant
Handles speech recognition, text-to-speech, and wake word detection
"""

import asyncio
import logging
import queue
import threading
import time
from typing import Optional, Dict, Any

try:
    import speech_recognition as sr
    import pyttsx3
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False
    print("⚠️  Speech libraries not available. Voice features disabled.")

class VoiceInterface:
    """Voice interface for speech recognition and text-to-speech"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("voice_interface")
        
        if not SPEECH_AVAILABLE:
            raise ImportError("Speech recognition libraries not available")
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = None
        
        # Initialize text-to-speech
        self.tts_engine = None
        self.tts_queue = queue.Queue()
        self.tts_thread = None
        
        # Voice settings
        self.wake_word = config.get('wake_word', 'jarvis').lower()
        self.language = config.get('language', 'en-US')
        self.energy_threshold = config.get('energy_threshold', 4000)
        
        # State
        self.listening = False
        self.wake_word_detected = False
        
        self.setup_microphone()
        self.setup_tts()
        
        self.logger.info("Voice interface initialized")

    def setup_microphone(self):
        """Setup microphone for speech recognition"""
        try:
            self.microphone = sr.Microphone()
            
            # Calibrate for ambient noise
            with self.microphone as source:
                self.logger.info("Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self.recognizer.energy_threshold = self.energy_threshold
            
            self.logger.info("✅ Microphone setup complete")
            
        except Exception as e:
            self.logger.error(f"❌ Microphone setup failed: {e}")
            self.microphone = None

    def setup_tts(self):
        """Setup text-to-speech engine"""
        try:
            self.tts_engine = pyttsx3.init()
            
            # Configure voice settings
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Try to find a suitable voice
                voice_id = self.config.get('voice_id')
                if voice_id:
                    self.tts_engine.setProperty('voice', voice_id)
                else:
                    # Default to first available voice
                    self.tts_engine.setProperty('voice', voices[0].id)
            
            # Set speech rate and volume
            self.tts_engine.setProperty('rate', self.config.get('tts_rate', 180))
            self.tts_engine.setProperty('volume', self.config.get('tts_volume', 0.9))
            
            # Start TTS thread
            self.tts_thread = threading.Thread(target=self._tts_worker, daemon=True)
            self.tts_thread.start()
            
            self.logger.info("✅ Text-to-speech setup complete")
            
        except Exception as e:
            self.logger.error(f"❌ TTS setup failed: {e}")
            self.tts_engine = None

    def _tts_worker(self):
        """TTS worker thread"""
        while True:
            try:
                text = self.tts_queue.get(timeout=1)
                if text is None:  # Shutdown signal
                    break
                
                if self.tts_engine:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                else:
                    print(f"Jarvis: {text}")
                
                self.tts_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"TTS worker error: {e}")

    async def speak(self, text: str):
        """Convert text to speech (async)"""
        try:
            self.logger.info(f"Speaking: {text}")
            self.tts_queue.put(text)
        except Exception as e:
            self.logger.error(f"Speak error: {e}")
            print(f"Jarvis: {text}")

    async def listen_for_wake_word(self) -> bool:
        """Listen for wake word"""
        if not self.microphone:
            return False
        
        try:
            with self.microphone as source:
                # Listen with shorter timeout for wake word
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
            
            try:
                text = self.recognizer.recognize_google(audio, language=self.language).lower()
                
                if self.wake_word in text:
                    self.logger.info(f"Wake word detected: {text}")
                    self.wake_word_detected = True
                    return True
                    
            except sr.UnknownValueError:
                pass  # Ignore unrecognized speech
            except sr.RequestError as e:
                self.logger.error(f"Speech recognition service error: {e}")
                
        except sr.WaitTimeoutError:
            pass  # Normal timeout, continue listening
        except Exception as e:
            self.logger.error(f"Wake word detection error: {e}")
        
        return False

    async def listen_for_command(self) -> Optional[str]:
        """Listen for voice command after wake word"""
        if not self.microphone:
            return None
        
        # First check for wake word
        if not self.wake_word_detected:
            wake_detected = await self.listen_for_wake_word()
            if not wake_detected:
                return None
        
        # Reset wake word flag
        self.wake_word_detected = False
        
        try:
            await self.speak("Yes, how can I help you?")
            
            # Wait a moment for TTS to finish
            await asyncio.sleep(1)
            
            with self.microphone as source:
                self.logger.info("Listening for command...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            try:
                command = self.recognizer.recognize_google(audio, language=self.language)
                self.logger.info(f"Command received: {command}")
                return command
                
            except sr.UnknownValueError:
                await self.speak("I didn't understand that. Could you repeat?")
                return None
            except sr.RequestError as e:
                self.logger.error(f"Speech recognition error: {e}")
                await self.speak("I'm having trouble with speech recognition.")
                return None
                
        except sr.WaitTimeoutError:
            await self.speak("I didn't hear anything.")
            return None
        except Exception as e:
            self.logger.error(f"Command listening error: {e}")
            return None

    def cleanup(self):
        """Cleanup voice interface"""
        self.logger.info("Cleaning up voice interface...")
        
        # Stop TTS thread
        if self.tts_thread and self.tts_thread.is_alive():
            self.tts_queue.put(None)  # Shutdown signal
            self.tts_thread.join(timeout=2)
        
        # Cleanup TTS engine
        if self.tts_engine:
            try:
                self.tts_engine.stop()
            except:
                pass
        
        self.logger.info("Voice interface cleanup complete")
