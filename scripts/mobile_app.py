#!/usr/bin/env python3
"""
Mobile App Interface for Jarvis AI Assistant
Using Kivy for cross-platform mobile development
"""

try:
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.label import Label
    from kivy.uix.textinput import TextInput
    from kivy.uix.scrollview import ScrollView
    from kivy.clock import Clock
    from kivy.utils import get_color_from_hex
    KIVY_AVAILABLE = True
except ImportError:
    print("Kivy not installed. Mobile app functionality disabled.")
    print("Install with: pip install kivy")
    KIVY_AVAILABLE = False

import requests
import json
from datetime import datetime

if KIVY_AVAILABLE:
    class JarvisMobileApp(App):
        def __init__(self):
            super().__init__()
            self.server_url = "http://localhost:5000"  # Change to your server IP
            self.responses = []
        
        def build(self):
            # Main layout
            main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
            
            # Title
            title = Label(
                text='J.A.R.V.I.S Mobile',
                size_hint_y=None,
                height=60,
                font_size=24,
                color=get_color_from_hex('#00d4ff')
            )
            main_layout.add_widget(title)
            
            # Response area
            self.response_scroll = ScrollView()
            self.response_layout = BoxLayout(orientation='vertical', size_hint_y=None)
            self.response_layout.bind(minimum_height=self.response_layout.setter('height'))
            self.response_scroll.add_widget(self.response_layout)
            main_layout.add_widget(self.response_scroll)
            
            # Input area
            input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
            
            self.command_input = TextInput(
                hint_text='Enter command...',
                multiline=False,
                size_hint_x=0.8
            )
            self.command_input.bind(on_text_validate=self.send_command)
            
            send_button = Button(
                text='Send',
                size_hint_x=0.2,
                background_color=get_color_from_hex('#00d4ff')
            )
            send_button.bind(on_press=self.send_command)
            
            input_layout.add_widget(self.command_input)
            input_layout.add_widget(send_button)
            main_layout.add_widget(input_layout)
            
            # Voice button
            voice_button = Button(
                text='🎤 Voice Command',
                size_hint_y=None,
                height=60,
                background_color=get_color_from_hex('#ff4444')
            )
            voice_button.bind(on_press=self.start_voice_recognition)
            main_layout.add_widget(voice_button)
            
            # Add initial message
            self.add_response("Jarvis Mobile App initialized", "system")
            
            # Schedule response polling
            Clock.schedule_interval(self.poll_responses, 2.0)
            
            return main_layout
        
        def add_response(self, text, response_type="response"):
            """Add a response to the display"""
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            response_label = Label(
                text=f"[{timestamp}] {text}",
                text_size=(None, None),
                halign='left',
                valign='top',
                size_hint_y=None,
                height=40
            )
            
            # Color coding
            if response_type == "error":
                response_label.color = get_color_from_hex('#ff4444')
            elif response_type == "user":
                response_label.color = get_color_from_hex('#44ff44')
            elif response_type == "system":
                response_label.color = get_color_from_hex('#ffaa00')
            else:
                response_label.color = get_color_from_hex('#00d4ff')
            
            self.response_layout.add_widget(response_label)
            
            # Auto-scroll to bottom
            Clock.schedule_once(lambda dt: setattr(self.response_scroll, 'scroll_y', 0), 0.1)
        
        def send_command(self, instance=None):
            """Send command to Jarvis server"""
            command = self.command_input.text.strip()
            if not command:
                return
            
            self.add_response(f"You: {command}", "user")
            self.command_input.text = ""
            
            try:
                response = requests.post(
                    f"{self.server_url}/api/command",
                    json={"command": command},
                    timeout=5
                )
                
                if response.status_code == 200:
                    self.add_response("Processing command...", "system")
                else:
                    self.add_response("Error sending command", "error")
                    
            except requests.exceptions.RequestException as e:
                self.add_response(f"Connection error: {str(e)}", "error")
        
        def start_voice_recognition(self, instance):
            """Start voice recognition (placeholder)"""
            self.add_response("Voice recognition not implemented in mobile app yet", "system")
            # TODO: Implement mobile voice recognition
        
        def poll_responses(self, dt):
            """Poll for new responses from server"""
            try:
                response = requests.get(f"{self.server_url}/api/responses", timeout=2)
                if response.status_code == 200:
                    data = response.json()
                    for resp in data.get('responses', []):
                        self.add_response(resp['text'], resp['type'])
            except requests.exceptions.RequestException:
                pass  # Silently fail for polling

def main():
    if not KIVY_AVAILABLE:
        print("Kivy is required for the mobile app.")
        print("Install with: pip install kivy")
        return
    
    try:
        JarvisMobileApp().run()
    except Exception as e:
        print(f"Mobile app error: {e}")

if __name__ == '__main__':
    main()
