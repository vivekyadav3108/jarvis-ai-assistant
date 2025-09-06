#!/usr/bin/env python3
"""
Helper script to install and setup Ollama on macOS
"""

import subprocess
import sys
import time

def check_homebrew():
    """Check if Homebrew is installed"""
    try:
        subprocess.run(['brew', '--version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_homebrew():
    """Install Homebrew"""
    print("Installing Homebrew...")
    try:
        subprocess.run([
            '/bin/bash', '-c', 
            '$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)'
        ], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def install_ollama():
    """Install Ollama using Homebrew"""
    print("Installing Ollama...")
    try:
        subprocess.run(['brew', 'install', 'ollama'], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def start_ollama_service():
    """Start Ollama service"""
    print("Starting Ollama service...")
    try:
        # Start ollama in background
        subprocess.Popen(['ollama', 'serve'])
        time.sleep(3)  # Give it time to start
        return True
    except Exception as e:
        print(f"Error starting Ollama: {e}")
        return False

def pull_model():
    """Pull the llama2 model"""
    print("Downloading llama2 model (this may take several minutes)...")
    try:
        subprocess.run(['ollama', 'pull', 'llama2'], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    print("🦙 Ollama Installation Script for macOS")
    print("=" * 50)
    
    # Check if Homebrew is installed
    if not check_homebrew():
        print("Homebrew not found. Installing...")
        if not install_homebrew():
            print("❌ Failed to install Homebrew")
            return False
        print("✅ Homebrew installed successfully")
    else:
        print("✅ Homebrew already installed")
    
    # Install Ollama
    if not install_ollama():
        print("❌ Failed to install Ollama")
        return False
    print("✅ Ollama installed successfully")
    
    # Start Ollama service
    if not start_ollama_service():
        print("❌ Failed to start Ollama service")
        return False
    print("✅ Ollama service started")
    
    # Pull model
    if not pull_model():
        print("❌ Failed to download model")
        return False
    print("✅ Model downloaded successfully")
    
    print("\n🎉 Ollama setup complete!")
    print("You can now run Jarvis with full LLM capabilities.")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n❌ Installation cancelled by user")
    except Exception as e:
        print(f"❌ Installation failed: {e}")
