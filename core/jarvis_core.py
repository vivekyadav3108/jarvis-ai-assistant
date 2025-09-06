#!/usr/bin/env python3
"""
Jarvis AI Assistant - Core System
Advanced AI assistant with voice, vision, and automation capabilities
"""

import asyncio
import json
import logging
import signal
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Import modules with error handling
try:
    from modules.voice_interface import VoiceInterface
    from modules.computer_vision import ComputerVision
    from modules.memory_context import MemoryContext
    from modules.system_automation import SystemAutomation
    from utils.logger import setup_logger
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please run setup_advanced.py first")
    sys.exit(1)

class JarvisCore:
    """Main Jarvis AI Assistant Core System"""
    
    def __init__(self):
        """Initialize Jarvis Core System"""
        self.config = self.load_config()
        self.logger = setup_logger("jarvis_core", self.config.get("system", {}).get("log_level", "INFO"))
        
        # System state
        self.running = False
        self.modules = {}
        self.module_status = {}
        
        # Initialize modules
        self.initialize_modules()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        self.logger.info("Jarvis Core System initialized")

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        config_path = Path("config_advanced.json")
        
        if not config_path.exists():
            self.logger.error("Configuration file not found. Run setup_advanced.py first.")
            sys.exit(1)
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            sys.exit(1)

    def initialize_modules(self):
        """Initialize all system modules"""
        self.logger.info("Initializing modules...")
        
        # Voice Interface
        try:
            self.modules['voice'] = VoiceInterface(self.config.get('voice', {}))
            self.module_status['voice'] = True
            self.logger.info("✅ Voice interface initialized")
        except Exception as e:
            self.logger.error(f"❌ Voice interface failed: {e}")
            self.module_status['voice'] = False
        
        # Computer Vision
        try:
            self.modules['vision'] = ComputerVision(self.config.get('vision', {}))
            self.module_status['vision'] = True
            self.logger.info("✅ Computer vision initialized")
        except Exception as e:
            self.logger.error(f"❌ Computer vision failed: {e}")
            self.module_status['vision'] = False
        
        # Memory & Context
        try:
            self.modules['memory'] = MemoryContext(self.config.get('memory', {}))
            self.module_status['memory'] = True
            self.logger.info("✅ Memory system initialized")
        except Exception as e:
            self.logger.error(f"❌ Memory system failed: {e}")
            self.module_status['memory'] = False
        
        # System Automation
        try:
            self.modules['automation'] = SystemAutomation(self.config.get('automation', {}))
            self.module_status['automation'] = True
            self.logger.info("✅ System automation initialized")
        except Exception as e:
            self.logger.error(f"❌ System automation failed: {e}")
            self.module_status['automation'] = False
        
        # Report module status
        active_modules = sum(self.module_status.values())
        total_modules = len(self.module_status)
        self.logger.info(f"Modules initialized: {active_modules}/{total_modules}")

    async def process_voice_command(self, command: str) -> str:
        """Process voice command and return response"""
        try:
            self.logger.info(f"Processing command: {command}")
            
            # Store in memory if available
            if self.module_status.get('memory'):
                await self.modules['memory'].store_interaction(command, "user")
            
            # Check for system commands first
            if self.module_status.get('automation'):
                response = await self.modules['automation'].handle_command(command)
                if response:
                    if self.module_status.get('memory'):
                        await self.modules['memory'].store_interaction(response, "assistant")
                    return response
            
            # Fallback response
            response = "I understand you said: " + command + ". I'm processing that request."
            
            if self.module_status.get('memory'):
                await self.modules['memory'].store_interaction(response, "assistant")
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            return "I encountered an error processing your request."

    async def process_gesture(self, gesture: str) -> str:
        """Process gesture input"""
        try:
            self.logger.info(f"Processing gesture: {gesture}")
            
            gesture_responses = {
                "thumbs_up": "Thank you for the positive feedback!",
                "peace": "Peace to you too!",
                "wave": "Hello there! How can I help you?",
                "stop": "Stopping current operation.",
                "point_up": "Looking up information for you."
            }
            
            response = gesture_responses.get(gesture, f"I see your {gesture} gesture.")
            
            if self.module_status.get('memory'):
                await self.modules['memory'].store_interaction(f"Gesture: {gesture}", "user")
                await self.modules['memory'].store_interaction(response, "assistant")
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing gesture: {e}")
            return "I had trouble understanding that gesture."

    async def main_loop(self):
        """Main processing loop"""
        self.logger.info("Starting main processing loop")
        
        # Start voice listening if available
        if self.module_status.get('voice'):
            voice_task = asyncio.create_task(self.voice_loop())
        
        # Start vision processing if available
        if self.module_status.get('vision'):
            vision_task = asyncio.create_task(self.vision_loop())
        
        # Keep running until stopped
        try:
            while self.running:
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            self.logger.info("Main loop cancelled")

    async def voice_loop(self):
        """Voice processing loop"""
        try:
            while self.running:
                if self.modules.get('voice'):
                    command = await self.modules['voice'].listen_for_command()
                    if command:
                        response = await self.process_voice_command(command)
                        await self.modules['voice'].speak(response)
                await asyncio.sleep(0.1)
        except Exception as e:
            self.logger.error(f"Voice loop error: {e}")

    async def vision_loop(self):
        """Vision processing loop"""
        try:
            while self.running:
                if self.modules.get('vision'):
                    # Check for gestures
                    gesture = await self.modules['vision'].detect_gesture()
                    if gesture:
                        response = await self.process_gesture(gesture)
                        if self.module_status.get('voice'):
                            await self.modules['voice'].speak(response)
                        else:
                            print(f"Jarvis: {response}")
                    
                    # Check for faces
                    face_info = await self.modules['vision'].recognize_faces()
                    if face_info:
                        self.logger.info(f"Face detected: {face_info}")
                
                await asyncio.sleep(0.5)  # Less frequent than voice
        except Exception as e:
            self.logger.error(f"Vision loop error: {e}")

    def signal_handler(self, signum, frame):
        """Handle system signals"""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.shutdown()

    def shutdown(self):
        """Shutdown Jarvis system"""
        self.logger.info("Shutting down Jarvis...")
        self.running = False
        
        # Cleanup modules
        for module_name, module in self.modules.items():
            try:
                if hasattr(module, 'cleanup'):
                    module.cleanup()
                self.logger.info(f"✅ {module_name} module cleaned up")
            except Exception as e:
                self.logger.error(f"❌ Error cleaning up {module_name}: {e}")
        
        self.logger.info("Jarvis shutdown complete")

    def run(self):
        """Run Jarvis system"""
        print("🤖 Jarvis AI Assistant")
        print("=" * 50)
        
        # Show module status
        for module, status in self.module_status.items():
            status_icon = "✅" if status else "❌"
            print(f"{status_icon} {module.title()}: {'Active' if status else 'Inactive'}")
        
        print("=" * 50)
        
        if not any(self.module_status.values()):
            print("❌ No modules active. Please check your setup.")
            return
        
        # Start system
        self.running = True
        
        if self.module_status.get('voice'):
            print("🎤 Voice control active - Say 'Hey Jarvis' to start")
        
        if self.module_status.get('vision'):
            print("👁️  Computer vision active - Gesture recognition enabled")
        
        print("Press Ctrl+C to exit")
        print("=" * 50)
        
        try:
            # Run async main loop
            asyncio.run(self.main_loop())
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
        except Exception as e:
            self.logger.error(f"Runtime error: {e}")
        finally:
            self.shutdown()

if __name__ == "__main__":
    try:
        jarvis = JarvisCore()
        jarvis.run()
    except Exception as e:
        print(f"❌ Failed to start Jarvis: {e}")
        sys.exit(1)
