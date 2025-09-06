# Jarvis AI Assistant - Fixed Version

A fully local, voice-activated AI assistant inspired by Iron Man's Jarvis, built with Python and open-source tools.

## 🚀 Quick Start

1. **Setup Environment**:
   \`\`\`bash
   python setup_jarvis.py
   \`\`\`

2. **Install Ollama** (for LLM features):

   - Download from [https://ollama.ai](https://ollama.ai)
   - Run: `ollama pull llama2`

3. **Run Jarvis**:
   \`\`\`bash
   python jarvis_assistant.py
   \`\`\`

## 🔧 Fixed Issues

### Core Fixes

- ✅ **Import Error Handling**: All imports now have proper try/catch blocks
- ✅ **Missing sys Import**: Added missing `import sys` in jarvis_assistant.py
- ✅ **Microphone Error Handling**: Graceful fallback when no microphone is available
- ✅ **TTS Initialization**: Proper error handling for text-to-speech setup
- ✅ **Face Recognition Safety**: Safe handling when face_recognition library is missing
- ✅ **Config File Handling**: Robust configuration loading with error handling
- ✅ **Platform Compatibility**: Fixed file manager opening for different OS

### Web Dashboard Fixes

- ✅ **Template Embedding**: HTML template now embedded in Python file
- ✅ **Flask Import Issues**: Proper error handling for Flask dependencies
- ✅ **API Error Handling**: All API endpoints now have proper error handling

### Mobile App Fixes

- ✅ **Kivy Import Safety**: Graceful degradation when Kivy is not installed
- ✅ **Connection Error Handling**: Better handling of server connection issues

### AR Interface Fixes

- ✅ **OpenCV Import Safety**: Proper fallback when OpenCV is not available
- ✅ **Camera Error Handling**: Safe camera initialization and cleanup
- ✅ **Voice Integration**: Optional voice processing with error handling

## 📋 Features

### Core Functionality

- 🎤 **Voice Commands**: Speech-to-text with offline fallback
- 🤖 **Local LLM**: Ollama integration with LLaMA models
- 🔊 **Text-to-Speech**: Natural voice responses
- 💻 **System Control**: File management, app launching, screenshots
- 🌤️ **Data Fetching**: Weather and news (with API keys)
- 🔒 **Fully Local**: Runs offline with optional online features

### Advanced Features

- 👤 **Face Recognition**: Camera-based user identification
- 🌐 **Web Dashboard**: Browser-based control interface
- 📱 **Mobile App**: Cross-platform mobile interface (Kivy)
- 🥽 **AR Interface**: Augmented reality overlay
- 🌍 **Multilingual**: Configurable language support

## 🛠️ Installation

### Automatic Setup

\`\`\`bash
python setup_jarvis.py
\`\`\`

### Manual Installation

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### Platform-Specific Dependencies

**Windows**:
\`\`\`bash
pip install pipwin
pipwin install pyaudio
\`\`\`

**macOS**:
\`\`\`bash
brew install portaudio
pip install pyaudio
\`\`\`

**Linux**:
\`\`\`bash
sudo apt-get install python3-pyaudio portaudio19-dev
pip install pyaudio
\`\`\`

## 🎯 Usage

### Basic Commands

- **Wake Word**: "Jarvis" + your command
- **Time**: "Jarvis, what time is it?"
- **Weather**: "Jarvis, what's the weather?"
- **News**: "Jarvis, tell me the news"
- **System**: "Jarvis, open file manager"
- **Apps**: "Jarvis, open browser"
- **Screenshots**: "Jarvis, take a screenshot"
- **Face Recognition**: "Jarvis, who am I?"

### Web Interface

\`\`\`bash
python web_dashboard.py

# Access: http://localhost:5000

\`\`\`

### Mobile App

\`\`\`bash
python mobile_app.py
\`\`\`

### AR Interface

\`\`\`bash
python ar_interface.py
\`\`\`

## ⚙️ Configuration

Edit `config.json`:
\`\`\`json
{
"weather_api_key": "your_openweathermap_key",
"news_api_key": "your_newsapi_key",
"preferred_language": "en",
"offline_mode": true,
"wake_word": "jarvis",
"face_recognition_enabled": true
}
\`\`\`

### API Keys (Optional)

- **Weather**: [OpenWeatherMap](https://openweathermap.org/api) (free)
- **News**: [NewsAPI](https://newsapi.org) (free)

## 🔍 Troubleshooting

### Common Issues

**"No module named 'pyaudio'"**:

- Windows: `pip install pipwin && pipwin install pyaudio`
- macOS: `brew install portaudio && pip install pyaudio`
- Linux: `sudo apt-get install python3-pyaudio`

**"No microphone found"**:

- Check microphone permissions
- Jarvis will run in text mode as fallback

**"TTS initialization failed"**:

- Windows: Install SAPI voices
- Linux: `sudo apt-get install espeak`
- macOS: Should work out of the box

**"Face recognition not working"**:

- Install cmake: `pip install cmake`
- Ensure good lighting conditions
- Add face images to `known_faces/` directory

**"Ollama not found"**:

- Install from [https://ollama.ai](https://ollama.ai)
- Run: `ollama pull llama2`

### Performance Tips

- Use smaller LLM models for faster responses
- Disable unused features in config
- Close other applications for better performance

## 🏗️ Architecture

\`\`\`
jarvis-ai-assistant/
├── scripts/
│ ├── jarvis_assistant.py # Main assistant (fixed)
│ ├── setup_jarvis.py # Setup script (enhanced)
│ ├── web_dashboard.py # Web interface (fixed)
│ ├── mobile_app.py # Mobile app (fixed)
│ └── ar_interface.py # AR overlay (fixed)
├── known_faces/ # Face recognition data
├── screenshots/ # Screenshot storage
├── logs/ # Log files
├── config.json # Configuration
├── requirements.txt # Dependencies
└── README.md # This file
\`\`\`

## 🔒 Privacy & Security

- **Local Processing**: All AI processing happens locally
- **No Data Collection**: No personal data sent to external servers
- **Optional Online**: Weather/news APIs are optional
- **Face Data**: Stored locally in `known_faces/` directory

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Test thoroughly
4. Submit pull request

Areas for improvement:

- Better offline speech recognition
- More system integrations
- Enhanced AR features
- Mobile app improvements
- Additional language support

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Inspired by Iron Man's Jarvis
- Built with open-source tools and libraries
- Community contributions welcome

---

**Note**: This is the fixed version that handles missing dependencies gracefully and provides proper error messages. All components will work even if optional dependencies are not installed.
