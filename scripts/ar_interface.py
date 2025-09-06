#!/usr/bin/env python3
"""
Augmented Reality Interface for Jarvis AI Assistant
Basic AR overlay using OpenCV and camera
"""

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    print("OpenCV not installed. AR interface disabled.")
    print("Install with: pip install opencv-python")
    CV2_AVAILABLE = False

import threading
import queue
import time
from datetime import datetime
import json
import random

# Import Jarvis components
try:
    from jarvis_assistant import JarvisAssistant
    JARVIS_AVAILABLE = True
except ImportError:
    print("Warning: Could not import JarvisAssistant")
    JARVIS_AVAILABLE = False

if CV2_AVAILABLE and JARVIS_AVAILABLE:
    class ARJarvis:
        def __init__(self):
            try:
                self.jarvis = JarvisAssistant()
            except Exception as e:
                print(f"Warning: Jarvis initialization failed: {e}")
                self.jarvis = None
                
            self.cap = cv2.VideoCapture(0)
            self.running = True
            
            # AR overlay elements
            self.current_response = ""
            self.command_history = []
            self.system_status = "Online"
            
            # Colors (BGR format for OpenCV)
            self.colors = {
                'primary': (255, 212, 0),    # Cyan
                'secondary': (0, 255, 0),    # Green
                'warning': (0, 165, 255),    # Orange
                'error': (0, 0, 255),        # Red
                'background': (0, 0, 0)      # Black
            }
            
            # Font settings
            self.font = cv2.FONT_HERSHEY_SIMPLEX
            self.font_scale = 0.7
            self.thickness = 2
            
            print("AR Jarvis initialized!")
        
        def draw_hud(self, frame):
            """Draw heads-up display overlay"""
            height, width = frame.shape[:2]
            
            # Create semi-transparent overlay
            overlay = frame.copy()
            
            # Top bar with system info
            cv2.rectangle(overlay, (0, 0), (width, 80), self.colors['background'], -1)
            cv2.putText(overlay, "J.A.R.V.I.S AR Interface", (10, 30), 
                       self.font, 1.0, self.colors['primary'], self.thickness)
            cv2.putText(overlay, f"Status: {self.system_status}", (10, 60), 
                       self.font, 0.6, self.colors['secondary'], 1)
            cv2.putText(overlay, datetime.now().strftime("%H:%M:%S"), (width-150, 30), 
                       self.font, 0.8, self.colors['primary'], 2)
            
            # Response area (bottom)
            if self.current_response:
                response_height = 120
                cv2.rectangle(overlay, (0, height-response_height), (width, height), 
                             self.colors['background'], -1)
                
                # Word wrap for long responses
                words = self.current_response.split()
                lines = []
                current_line = ""
                max_chars = 60
                
                for word in words:
                    if len(current_line + word) < max_chars:
                        current_line += word + " "
                    else:
                        lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    lines.append(current_line.strip())
                
                # Display lines
                for i, line in enumerate(lines[:4]):  # Max 4 lines
                    y_pos = height - response_height + 30 + (i * 25)
                    cv2.putText(overlay, line, (10, y_pos), 
                               self.font, 0.6, self.colors['primary'], 1)
            
            # Command history (right side)
            if self.command_history:
                history_width = 300
                cv2.rectangle(overlay, (width-history_width, 100), (width, 400), 
                             self.colors['background'], -1)
                cv2.putText(overlay, "Recent Commands:", (width-history_width+10, 130), 
                           self.font, 0.6, self.colors['secondary'], 1)
                
                for i, cmd in enumerate(self.command_history[-8:]):  # Last 8 commands
                    y_pos = 160 + (i * 30)
                    # Truncate long commands
                    display_cmd = cmd[:25] + "..." if len(cmd) > 25 else cmd
                    cv2.putText(overlay, f"• {display_cmd}", (width-history_width+10, y_pos), 
                               self.font, 0.5, self.colors['primary'], 1)
            
            # Voice indicator
            if self.jarvis and hasattr(self.jarvis, 'listening') and self.jarvis.listening:
                cv2.circle(overlay, (width-50, height-50), 20, self.colors['error'], -1)
                cv2.putText(overlay, "MIC", (width-70, height-40), 
                           self.font, 0.5, (255, 255, 255), 2)
            
            # Blend overlay with original frame
            alpha = 0.8
            frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
            
            return frame
        
        def draw_face_recognition_overlay(self, frame):
            """Add face recognition overlay"""
            # Find faces
            face_locations = []
            try:
                import face_recognition
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_locations = face_recognition.face_locations(rgb_frame)
            except ImportError:
                pass  # Face recognition not available
            except Exception as e:
                pass  # Ignore face recognition errors
            
            # Draw face boxes
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), self.colors['primary'], 2)
                cv2.putText(frame, "Face Detected", (left, top-10), 
                           self.font, 0.6, self.colors['primary'], 2)
            
            return frame
        
        def process_ar_command(self, command):
            """Process command and update AR display"""
            self.command_history.append(command)
            if len(self.command_history) > 10:
                self.command_history.pop(0)
            
            # Process with Jarvis
            try:
                if self.jarvis:
                    self.jarvis.process_command(command)
                    self.current_response = f"Processed: {command}"
                else:
                    self.current_response = f"Jarvis not available: {command}"
            except Exception as e:
                self.current_response = f"Error: {str(e)}"
        
        def run_ar_interface(self):
            """Main AR interface loop"""
            print("Starting AR interface...")
            print("Press 'q' to quit, 'c' to clear response, 'space' to simulate command")
            
            if not self.cap.isOpened():
                print("Error: Could not open camera")
                return
            
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Add face recognition overlay
                frame = self.draw_face_recognition_overlay(frame)
                
                # Add HUD overlay
                frame = self.draw_hud(frame)
                
                # Display frame
                cv2.imshow('Jarvis AR Interface', frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('c'):
                    self.current_response = ""
                elif key == ord(' '):
                    # Simulate command for testing
                    test_commands = [
                        "What time is it?",
                        "Tell me the weather",
                        "Open file manager",
                        "Take a screenshot"
                    ]
                    cmd = random.choice(test_commands)
                    self.process_ar_command(cmd)
            
            self.cleanup()
        
        def cleanup(self):
            """Clean up resources"""
            self.running = False
            if self.cap:
                self.cap.release()
            cv2.destroyAllWindows()
            print("AR interface closed")

    class ARJarvisWithVoice(ARJarvis):
        """Extended AR Jarvis with voice integration"""
        
        def __init__(self):
            super().__init__()
            self.voice_thread = None
            self.start_voice_processing()
        
        def start_voice_processing(self):
            """Start voice processing in background thread"""
            def voice_worker():
                try:
                    import speech_recognition as sr
                    recognizer = sr.Recognizer()
                    microphone = sr.Microphone()
                    
                    with microphone as source:
                        recognizer.adjust_for_ambient_noise(source)
                    
                    while self.running:
                        try:
                            with microphone as source:
                                audio = recognizer.listen(source, timeout=1, phrase_time_limit=3)
                            
                            try:
                                command = recognizer.recognize_google(audio).lower()
                                if "jarvis" in command:
                                    # Remove wake word and process command
                                    command = command.replace("jarvis", "").strip()
                                    if command:
                                        self.process_ar_command(command)
                            except sr.UnknownValueError:
                                pass
                            except sr.RequestError:
                                pass
                                
                        except sr.WaitTimeoutError:
                            pass
                        except Exception as e:
                            print(f"Voice processing error: {e}")
                            break
                except ImportError:
                    print("Speech recognition not available")
                except Exception as e:
                    print(f"Voice worker error: {e}")
            
            self.voice_thread = threading.Thread(target=voice_worker, daemon=True)
            self.voice_thread.start()

def main():
    if not CV2_AVAILABLE:
        print("OpenCV is required for the AR interface.")
        print("Install with: pip install opencv-python")
        return
    
    if not JARVIS_AVAILABLE:
        print("Warning: Jarvis assistant not available")
    
    print("Jarvis AR Interface")
    print("Choose mode:")
    print("1. Basic AR (keyboard input)")
    print("2. AR with Voice (requires microphone)")
    
    try:
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "2":
            ar_jarvis = ARJarvisWithVoice()
        else:
            ar_jarvis = ARJarvis()
        
        ar_jarvis.run_ar_interface()
    except KeyboardInterrupt:
        print("\nShutting down AR interface...")
        if 'ar_jarvis' in locals():
            ar_jarvis.cleanup()
    except Exception as e:
        print(f"AR interface error: {e}")

if __name__ == "__main__":
    main()
