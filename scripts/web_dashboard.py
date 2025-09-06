#!/usr/bin/env python3
"""
Web Dashboard for Jarvis AI Assistant
Provides a web interface to interact with Jarvis
"""

from flask import Flask, render_template_string, request, jsonify
import json
import threading
import queue
import time
import sys
from datetime import datetime
import os
from pathlib import Path

# Import Jarvis components
try:
    from jarvis_assistant import JarvisAssistant
except ImportError:
    print("Error: Could not import JarvisAssistant. Make sure jarvis_assistant.py is in the same directory.")
    sys.exit(1)

app = Flask(__name__)
app.secret_key = 'jarvis-dashboard-secret-key'

# Global Jarvis instance
jarvis_instance = None
command_queue = queue.Queue()
response_queue = queue.Queue()

class WebJarvis(JarvisAssistant):
    """Extended Jarvis class for web interface"""
    
    def __init__(self):
        super().__init__()
        self.web_responses = queue.Queue()
    
    def speak(self, text):
        """Override speak to also send to web interface"""
        print(f"Jarvis: {text}")
        self.web_responses.put({
            'type': 'response',
            'text': text,
            'timestamp': datetime.now().isoformat()
        })
        # Still use TTS if available
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
    
    def process_web_command(self, command):
        """Process command from web interface"""
        try:
            self.web_responses.put({
                'type': 'processing',
                'text': f"Processing: {command}",
                'timestamp': datetime.now().isoformat()
            })
            
            # Process the command
            self.process_command(command)
            
        except Exception as e:
            self.web_responses.put({
                'type': 'error',
                'text': f"Error: {str(e)}",
                'timestamp': datetime.now().isoformat()
            })

# HTML template embedded in Python
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Jarvis AI Assistant - Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 50%, #16213e 100%);
            color: #00d4ff;
            min-height: 100vh;
            overflow-x: hidden;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            text-align: center;
            margin-bottom: 30px;
            position: relative;
        }

        .header h1 {
            font-size: 3rem;
            font-weight: 300;
            letter-spacing: 3px;
            text-shadow: 0 0 20px #00d4ff;
            animation: glow 2s ease-in-out infinite alternate;
        }

        @keyframes glow {
            from { text-shadow: 0 0 20px #00d4ff; }
            to { text-shadow: 0 0 30px #00d4ff, 0 0 40px #00d4ff; }
        }

        .status-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(0, 212, 255, 0.1);
            border: 1px solid #00d4ff;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 30px;
        }

        .status-indicator {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .status-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #00ff00;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }

        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }

        .panel {
            background: rgba(0, 212, 255, 0.05);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 15px;
            padding: 25px;
            backdrop-filter: blur(10px);
        }

        .panel h2 {
            margin-bottom: 20px;
            color: #00d4ff;
            font-weight: 300;
            font-size: 1.5rem;
        }

        .command-input {
            width: 100%;
            padding: 15px;
            background: rgba(0, 0, 0, 0.3);
            border: 1px solid #00d4ff;
            border-radius: 8px;
            color: #00d4ff;
            font-size: 16px;
            margin-bottom: 15px;
        }

        .command-input:focus {
            outline: none;
            box-shadow: 0 0 15px rgba(0, 212, 255, 0.5);
        }

        .btn {
            background: linear-gradient(45deg, #00d4ff, #0099cc);
            border: none;
            color: white;
            padding: 12px 25px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            transition: all 0.3s ease;
            margin-right: 10px;
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0, 212, 255, 0.4);
        }

        .btn:active {
            transform: translateY(0);
        }

        .response-area {
            height: 300px;
            overflow-y: auto;
            background: rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
        }

        .response-item {
            margin-bottom: 15px;
            padding: 10px;
            border-left: 3px solid #00d4ff;
            background: rgba(0, 212, 255, 0.1);
            border-radius: 5px;
        }

        .response-timestamp {
            font-size: 0.8rem;
            color: #888;
            margin-bottom: 5px;
        }

        .voice-controls {
            text-align: center;
            margin: 20px 0;
        }

        .voice-btn {
            width: 80px;
            height: 80px;
            border-radius: 50%;
            background: radial-gradient(circle, #ff4444, #cc0000);
            border: 3px solid #ff6666;
            color: white;
            font-size: 24px;
            cursor: pointer;
            transition: all 0.3s ease;
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }

        .voice-btn:hover {
            transform: scale(1.1);
            box-shadow: 0 0 20px rgba(255, 68, 68, 0.6);
        }

        .voice-btn.listening {
            background: radial-gradient(circle, #44ff44, #00cc00);
            border-color: #66ff66;
            animation: pulse 1s infinite;
        }

        .config-section {
            margin-top: 30px;
        }

        .config-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }

        .config-item {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }

        .config-item label {
            color: #00d4ff;
            font-size: 0.9rem;
        }

        .config-item input, .config-item select {
            padding: 10px;
            background: rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 5px;
            color: #00d4ff;
        }

        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .status-bar {
                flex-direction: column;
                gap: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>J.A.R.V.I.S</h1>
            <p>Just A Rather Very Intelligent System</p>
        </div>

        <div class="status-bar">
            <div class="status-indicator">
                <div class="status-dot" id="statusDot"></div>
                <span id="statusText">System Online</span>
            </div>
            <div id="timestamp"></div>
        </div>

        <div class="main-content">
            <div class="panel">
                <h2>Voice Command Interface</h2>
                <div class="voice-controls">
                    <button class="voice-btn" id="voiceBtn" onclick="toggleVoiceRecognition()">
                        🎤
                    </button>
                    <p style="margin-top: 15px;">Click to start voice recognition</p>
                </div>
                
                <div style="margin-top: 20px;">
                    <input type="text" class="command-input" id="textCommand" 
                           placeholder="Or type your command here..." 
                           onkeypress="handleKeyPress(event)">
                    <button class="btn" onclick="sendTextCommand()">Send Command</button>
                </div>
            </div>

            <div class="panel">
                <h2>System Responses</h2>
                <div class="response-area" id="responseArea">
                    <div class="response-item">
                        <div class="response-timestamp">System initialized</div>
                        <div>Jarvis AI Assistant is ready for commands.</div>
                    </div>
                </div>
            </div>
        </div>

        <div class="panel config-section">
            <h2>Configuration</h2>
            <div class="config-grid">
                <div class="config-item">
                    <label>Weather API Key</label>
                    <input type="password" id="weatherApiKey" placeholder="OpenWeatherMap API Key">
                </div>
                <div class="config-item">
                    <label>News API Key</label>
                    <input type="password" id="newsApiKey" placeholder="NewsAPI Key">
                </div>
                <div class="config-item">
                    <label>Language</label>
                    <select id="language">
                        <option value="en">English</option>
                        <option value="es">Spanish</option>
                        <option value="fr">French</option>
                        <option value="de">German</option>
                    </select>
                </div>
                <div class="config-item">
                    <label>Offline Mode</label>
                    <select id="offlineMode">
                        <option value="true">Enabled</option>
                        <option value="false">Disabled</option>
                    </select>
                </div>
            </div>
            <button class="btn" onclick="saveConfig()" style="margin-top: 15px;">Save Configuration</button>
        </div>
    </div>

    <script>
        let isListening = false;
        let recognition = null;

        // Initialize speech recognition if available
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            recognition.onstart = function() {
                isListening = true;
                document.getElementById('voiceBtn').classList.add('listening');
                addResponse('Voice recognition started...', 'system');
            };

            recognition.onresult = function(event) {
                const command = event.results[0][0].transcript;
                document.getElementById('textCommand').value = command;
                addResponse(`Voice command: ${command}`, 'user');
                sendCommand(command);
            };

            recognition.onend = function() {
                isListening = false;
                document.getElementById('voiceBtn').classList.remove('listening');
            };

            recognition.onerror = function(event) {
                addResponse(`Voice recognition error: ${event.error}`, 'error');
                isListening = false;
                document.getElementById('voiceBtn').classList.remove('listening');
            };
        }

        function toggleVoiceRecognition() {
            if (!recognition) {
                addResponse('Voice recognition not supported in this browser', 'error');
                return;
            }

            if (isListening) {
                recognition.stop();
            } else {
                recognition.start();
            }
        }

        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendTextCommand();
            }
        }

        function sendTextCommand() {
            const command = document.getElementById('textCommand').value.trim();
            if (command) {
                addResponse(`Command: ${command}`, 'user');
                sendCommand(command);
                document.getElementById('textCommand').value = '';
            }
        }

        function sendCommand(command) {
            addResponse('Processing...', 'system');
            
            fetch('/api/command', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ command: command })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    addResponse(`Error: ${data.error}`, 'error');
                } else {
                    // Start polling for responses
                    pollForResponses();
                }
            })
            .catch(error => {
                addResponse(`Network error: ${error.message}`, 'error');
            });
        }

        function pollForResponses() {
            fetch('/api/responses')
                .then(response => response.json())
                .then(data => {
                    if (data.responses && data.responses.length > 0) {
                        data.responses.forEach(response => {
                            addResponse(response.text, response.type, response.timestamp);
                        });
                    }
                    // Continue polling for a bit
                    setTimeout(pollForResponses, 1000);
                })
                .catch(error => {
                    console.error('Error polling responses:', error);
                });
        }

        function addResponse(text, type = 'response', timestamp = null) {
            const responseArea = document.getElementById('responseArea');
            const responseItem = document.createElement('div');
            responseItem.className = 'response-item';
            
            const timestampDiv = document.createElement('div');
            timestampDiv.className = 'response-timestamp';
            timestampDiv.textContent = timestamp || new Date().toLocaleTimeString();
            
            const textDiv = document.createElement('div');
            textDiv.textContent = text;
            
            // Color coding based on type
            if (type === 'error') {
                responseItem.style.borderLeftColor = '#ff4444';
                responseItem.style.backgroundColor = 'rgba(255, 68, 68, 0.1)';
            } else if (type === 'user') {
                responseItem.style.borderLeftColor = '#44ff44';
                responseItem.style.backgroundColor = 'rgba(68, 255, 68, 0.1)';
            } else if (type === 'system') {
                responseItem.style.borderLeftColor = '#ffaa00';
                responseItem.style.backgroundColor = 'rgba(255, 170, 0, 0.1)';
            }
            
            responseItem.appendChild(timestampDiv);
            responseItem.appendChild(textDiv);
            responseArea.appendChild(responseItem);
            responseArea.scrollTop = responseArea.scrollHeight;
        }

        function saveConfig() {
            const config = {
                weather_api_key: document.getElementById('weatherApiKey').value,
                news_api_key: document.getElementById('newsApiKey').value,
                preferred_language: document.getElementById('language').value,
                offline_mode: document.getElementById('offlineMode').value === 'true'
            };

            fetch('/api/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(config)
            })
            .then(response => response.json())
            .then(data => {
                addResponse('Configuration saved successfully', 'system');
            })
            .catch(error => {
                addResponse(`Error saving configuration: ${error.message}`, 'error');
            });
        }

        function loadConfig() {
            fetch('/api/config')
                .then(response => response.json())
                .then(config => {
                    if (config.weather_api_key) {
                        document.getElementById('weatherApiKey').value = config.weather_api_key;
                    }
                    if (config.news_api_key) {
                        document.getElementById('newsApiKey').value = config.news_api_key;
                    }
                    if (config.preferred_language) {
                        document.getElementById('language').value = config.preferred_language;
                    }
                    if (config.offline_mode !== undefined) {
                        document.getElementById('offlineMode').value = config.offline_mode.toString();
                    }
                })
                .catch(error => {
                    console.error('Error loading configuration:', error);
                });
        }

        function updateTimestamp() {
            document.getElementById('timestamp').textContent = new Date().toLocaleString();
        }

        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            loadConfig();
            updateTimestamp();
            setInterval(updateTimestamp, 1000);
            
            // Check system status periodically
            setInterval(function() {
                fetch('/api/status')
                    .then(response => response.json())
                    .then(data => {
                        const statusText = document.getElementById('statusText');
                        const statusDot = document.getElementById('statusDot');
                        
                        if (data.jarvis_active) {
                            statusText.textContent = 'Jarvis Online';
                            statusDot.style.background = '#00ff00';
                        } else {
                            statusText.textContent = 'Jarvis Offline';
                            statusDot.style.background = '#ff4444';
                        }
                    })
                    .catch(error => {
                        console.error('Status check failed:', error);
                    });
            }, 5000);
        });
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template_string(DASHBOARD_HTML)

@app.route('/api/command', methods=['POST'])
def process_command():
    """Process voice command via API"""
    global jarvis_instance
    
    try:
        data = request.get_json()
        command = data.get('command', '')
        
        if not command:
            return jsonify({'error': 'No command provided'}), 400
        
        if not jarvis_instance:
            jarvis_instance = WebJarvis()
        
        # Process command in background thread
        thread = threading.Thread(target=jarvis_instance.process_web_command, args=(command,))
        thread.daemon = True
        thread.start()
        
        return jsonify({'status': 'processing', 'command': command})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/responses')
def get_responses():
    """Get responses from Jarvis"""
    global jarvis_instance
    
    if not jarvis_instance:
        return jsonify({'responses': []})
    
    responses = []
    try:
        while True:
            response = jarvis_instance.web_responses.get_nowait()
            responses.append(response)
    except queue.Empty:
        pass
    
    return jsonify({'responses': responses})

@app.route('/api/status')
def get_status():
    """Get system status"""
    global jarvis_instance
    
    status = {
        'jarvis_active': jarvis_instance is not None,
        'timestamp': datetime.now().isoformat(),
        'system': {
            'platform': os.name,
            'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        }
    }
    
    return jsonify(status)

@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    """Handle configuration"""
    config_path = Path("config.json")
    
    if request.method == 'GET':
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                return jsonify(config)
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        else:
            return jsonify({})
    
    elif request.method == 'POST':
        try:
            config = request.get_json()
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            return jsonify({'status': 'saved'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Jarvis Web Dashboard...")
    print("Access the dashboard at: http://localhost:5000")
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Failed to start web dashboard: {e}")
