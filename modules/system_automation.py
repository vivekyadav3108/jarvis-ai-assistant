#!/usr/bin/env python3
"""
System Automation Module for Jarvis AI Assistant
Handles system commands, app control, and file operations
"""

import asyncio
import logging
import os
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

class SystemAutomation:
    """System automation and control"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("system_automation")
        self.platform = platform.system()
        
        # App mappings for different platforms
        self.app_mappings = self._get_app_mappings()
        
        # Allowed apps for security
        self.allowed_apps = config.get('allowed_apps', [])
        
        self.logger.info(f"System automation initialized for {self.platform}")

    def _get_app_mappings(self) -> Dict[str, str]:
        """Get platform-specific app mappings"""
        if self.platform == "Darwin":  # macOS
            return {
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
                'code': 'Visual Studio Code',
                'vscode': 'Visual Studio Code',
                'xcode': 'Xcode'
            }
        elif self.platform == "Windows":
            return {
                'chrome': 'chrome.exe',
                'firefox': 'firefox.exe',
                'edge': 'msedge.exe',
                'notepad': 'notepad.exe',
                'calculator': 'calc.exe',
                'explorer': 'explorer.exe',
                'cmd': 'cmd.exe',
                'powershell': 'powershell.exe'
            }
        else:  # Linux
            return {
                'chrome': 'google-chrome',
                'firefox': 'firefox',
                'terminal': 'gnome-terminal',
                'files': 'nautilus',
                'calculator': 'gnome-calculator'
            }

    async def handle_command(self, command: str) -> Optional[str]:
        """Handle system automation commands"""
        command_lower = command.lower()
        
        try:
            # Time and date commands
            if any(word in command_lower for word in ['time', 'clock']):
                return await self.get_current_time()
            
            if any(word in command_lower for word in ['date', 'today']):
                return await self.get_current_date()
            
            # System information
            if any(word in command_lower for word in ['system info', 'system status', 'computer info']):
                return await self.get_system_info()
            
            # App control
            if 'open' in command_lower:
                app_name = self._extract_app_name(command)
                if app_name:
                    return await self.open_application(app_name)
            
            if 'close' in command_lower:
                app_name = self._extract_app_name(command)
                if app_name:
                    return await self.close_application(app_name)
            
            # File operations
            if 'screenshot' in command_lower or 'screen shot' in command_lower:
                return await self.take_screenshot()
            
            # Volume control
            if 'volume' in command_lower:
                if 'up' in command_lower or 'increase' in command_lower:
                    return await self.volume_up()
                elif 'down' in command_lower or 'decrease' in command_lower:
                    return await self.volume_down()
                elif 'mute' in command_lower:
                    return await self.mute_volume()
            
            # Process management
            if 'list apps' in command_lower or 'running apps' in command_lower:
                return await self.list_running_apps()
            
            # Browser commands
            if any(word in command_lower for word in ['browser', 'internet', 'web']):
                return await self.open_browser()
            
            return None
            
        except Exception as e:
            self.logger.error(f"Command handling error: {e}")
            return f"I encountered an error: {str(e)}"

    def _extract_app_name(self, command: str) -> Optional[str]:
        """Extract application name from command"""
        command_lower = command.lower()
        words = command_lower.split()
        
        # Look for app name after "open" or "close"
        trigger_words = ['open', 'close', 'launch', 'start', 'quit', 'exit']
        
        for trigger in trigger_words:
            if trigger in words:
                try:
                    trigger_index = words.index(trigger)
                    if trigger_index + 1 < len(words):
                        app_name = words[trigger_index + 1]
                        return self.app_mappings.get(app_name, app_name)
                except ValueError:
                    continue
        
        # Check for app names anywhere in command
        for key, value in self.app_mappings.items():
            if key in command_lower:
                return value
        
        return None

    async def get_current_time(self) -> str:
        """Get current time"""
        current_time = datetime.now().strftime("%I:%M %p")
        return f"The current time is {current_time}"

    async def get_current_date(self) -> str:
        """Get current date"""
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {current_date}"

    async def get_system_info(self) -> str:
        """Get system information"""
        try:
            info = []
            info.append(f"Operating System: {platform.system()} {platform.release()}")
            info.append(f"Machine: {platform.machine()}")
            
            if PSUTIL_AVAILABLE:
                # CPU info
                cpu_percent = psutil.cpu_percent(interval=1)
                info.append(f"CPU Usage: {cpu_percent}%")
                
                # Memory info
                memory = psutil.virtual_memory()
                info.append(f"Memory Usage: {memory.percent}%")
                
                # Disk info
                disk = psutil.disk_usage('/')
                disk_percent = (disk.used / disk.total) * 100
                info.append(f"Disk Usage: {disk_percent:.1f}%")
            
            return "System Information: " + ", ".join(info)
            
        except Exception as e:
            self.logger.error(f"System info error: {e}")
            return "Unable to retrieve system information"

    async def open_application(self, app_name: str) -> str:
        """Open specified application"""
        try:
            # Security check
            if self.allowed_apps and app_name not in self.allowed_apps:
                return f"I'm not allowed to open {app_name} for security reasons."
            
            if self.platform == "Darwin":  # macOS
                result = subprocess.run(['open', '-a', app_name], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    return f"Opening {app_name}"
                else:
                    # Try alternative method
                    subprocess.run(['open', f'/Applications/{app_name}.app'], 
                                 check=False)
                    return f"Attempting to open {app_name}"
            
            elif self.platform == "Windows":
                subprocess.Popen([app_name])
                return f"Opening {app_name}"
            
            else:  # Linux
                subprocess.Popen([app_name])
                return f"Opening {app_name}"
                
        except Exception as e:
            self.logger.error(f"App open error: {e}")
            return f"I couldn't open {app_name}. Make sure it's installed."

    async def close_application(self, app_name: str) -> str:
        """Close specified application"""
        try:
            if self.platform == "Darwin":  # macOS
                script = f'tell application "{app_name}" to quit'
                subprocess.run(['osascript', '-e', script], check=False)
                return f"Closing {app_name}"
            
            elif self.platform == "Windows":
                subprocess.run(['taskkill', '/f', '/im', app_name], check=False)
                return f"Closing {app_name}"
            
            else:  # Linux
                subprocess.run(['pkill', app_name], check=False)
                return f"Closing {app_name}"
                
        except Exception as e:
            self.logger.error(f"App close error: {e}")
            return f"I couldn't close {app_name}"

    async def take_screenshot(self) -> str:
        """Take a screenshot"""
        try:
            screenshot_dir = Path(self.config.get('screenshot_directory', 'screenshots'))
            screenshot_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = screenshot_dir / f"screenshot_{timestamp}.png"
            
            if self.platform == "Darwin":  # macOS
                subprocess.run(['screencapture', str(filename)], check=True)
                return f"Screenshot saved as {filename.name}"
            
            elif PYAUTOGUI_AVAILABLE:
                screenshot = pyautogui.screenshot()
                screenshot.save(filename)
                return f"Screenshot saved as {filename.name}"
            
            else:
                return "Screenshot functionality not available"
                
        except Exception as e:
            self.logger.error(f"Screenshot error: {e}")
            return "I couldn't take a screenshot"

    async def volume_up(self) -> str:
        """Increase system volume"""
        try:
            if self.platform == "Darwin":  # macOS
                subprocess.run(['osascript', '-e', 'set volume output volume (output volume of (get volume settings) + 10)'], check=True)
                return "Volume increased"
            elif self.platform == "Windows":
                # Windows volume control would require additional libraries
                return "Volume control not implemented for Windows"
            else:
                subprocess.run(['amixer', 'set', 'Master', '10%+'], check=False)
                return "Volume increased"
        except Exception as e:
            self.logger.error(f"Volume up error: {e}")
            return "I couldn't increase the volume"

    async def volume_down(self) -> str:
        """Decrease system volume"""
        try:
            if self.platform == "Darwin":  # macOS
                subprocess.run(['osascript', '-e', 'set volume output volume (output volume of (get volume settings) - 10)'], check=True)
                return "Volume decreased"
            elif self.platform == "Windows":
                return "Volume control not implemented for Windows"
            else:
                subprocess.run(['amixer', 'set', 'Master', '10%-'], check=False)
                return "Volume decreased"
        except Exception as e:
            self.logger.error(f"Volume down error: {e}")
            return "I couldn't decrease the volume"

    async def mute_volume(self) -> str:
        """Mute system volume"""
        try:
            if self.platform == "Darwin":  # macOS
                subprocess.run(['osascript', '-e', 'set volume with output muted'], check=True)
                return "Volume muted"
            elif self.platform == "Windows":
                return "Volume control not implemented for Windows"
            else:
                subprocess.run(['amixer', 'set', 'Master', 'mute'], check=False)
                return "Volume muted"
        except Exception as e:
            self.logger.error(f"Mute error: {e}")
            return "I couldn't mute the volume"

    async def list_running_apps(self) -> str:
        """List currently running applications"""
        try:
            if not PSUTIL_AVAILABLE:
                return "Process monitoring not available"
            
            processes = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'] and not proc.info['name'].startswith('_'):
                        processes.append(proc.info['name'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Get unique process names and limit to first 10
            unique_processes = list(set(processes))[:10]
            
            if unique_processes:
                return f"Running applications: {', '.join(unique_processes)}"
            else:
                return "No applications found"
                
        except Exception as e:
            self.logger.error(f"List apps error: {e}")
            return "I couldn't list the running applications"

    async def open_browser(self) -> str:
        """Open web browser"""
        try:
            import webbrowser
            webbrowser.open('https://www.google.com')
            return "Opening web browser"
        except Exception as e:
            self.logger.error(f"Browser error: {e}")
            return "I couldn't open the browser"

    def cleanup(self):
        """Cleanup system automation"""
        self.logger.info("System automation cleanup complete")
