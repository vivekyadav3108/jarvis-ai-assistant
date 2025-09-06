#!/usr/bin/env python3
"""
Setup script to request necessary permissions for Enhanced Jarvis
"""

import subprocess
import sys
import os

def request_accessibility_permission():
    """Request accessibility permission for system control"""
    print("🔐 Requesting Accessibility Permission...")
    print("This allows Jarvis to control applications and system functions.")
    
    try:
        # Open System Preferences to Privacy & Security
        subprocess.run(['open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'])
        
        print("\n📋 Manual Steps Required:")
        print("1. In System Preferences > Privacy & Security > Accessibility")
        print("2. Click the lock icon and enter your password")
        print("3. Add Terminal (or your Python app) to the list")
        print("4. Check the box next to it to enable access")
        print("\nPress Enter when you've completed these steps...")
        input()
        
    except Exception as e:
        print(f"Error opening System Preferences: {e}")

def request_microphone_permission():
    """Request microphone permission"""
    print("🎤 Requesting Microphone Permission...")
    
    try:
        # This will trigger the microphone permission dialog
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("Testing microphone access...")
            r.adjust_for_ambient_noise(source, duration=1)
        print("✅ Microphone permission granted")
        
    except Exception as e:
        print(f"⚠️  Microphone permission may be needed: {e}")
        print("Go to System Preferences > Privacy & Security > Microphone")
        print("Add Terminal (or your Python app) and enable access")

def request_camera_permission():
    """Request camera permission for face recognition"""
    print("📷 Requesting Camera Permission...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("✅ Camera permission granted")
            else:
                print("⚠️  Camera access may be limited")
        else:
            print("⚠️  Camera permission needed")
            print("Go to System Preferences > Privacy & Security > Camera")
            print("Add Terminal (or your Python app) and enable access")
            
    except ImportError:
        print("OpenCV not installed - camera features will be disabled")
    except Exception as e:
        print(f"Camera permission error: {e}")

def request_full_disk_access():
    """Request full disk access for file operations"""
    print("💾 Requesting Full Disk Access...")
    print("This allows Jarvis to access and manage files throughout your system.")
    
    try:
        subprocess.run(['open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles'])
        
        print("\n📋 Manual Steps Required:")
        print("1. In System Preferences > Privacy & Security > Full Disk Access")
        print("2. Click the lock icon and enter your password")
        print("3. Add Terminal (or your Python app) to the list")
        print("4. Check the box next to it to enable access")
        print("\nPress Enter when you've completed these steps...")
        input()
        
    except Exception as e:
        print(f"Error opening System Preferences: {e}")

def request_screen_recording_permission():
    """Request screen recording permission"""
    print("🖥️  Requesting Screen Recording Permission...")
    
    try:
        subprocess.run(['open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture'])
        
        print("\n📋 Manual Steps Required:")
        print("1. In System Preferences > Privacy & Security > Screen Recording")
        print("2. Click the lock icon and enter your password")
        print("3. Add Terminal (or your Python app) to the list")
        print("4. Check the box next to it to enable access")
        print("\nPress Enter when you've completed these steps...")
        input()
        
    except Exception as e:
        print(f"Error opening System Preferences: {e}")

def install_required_packages():
    """Install required packages for enhanced functionality"""
    print("📦 Installing required packages...")
    
    packages = [
        "psutil",
        "pyobjc-framework-Cocoa",
        "requests",
        "speechrecognition",
        "pyttsx3",
        "opencv-python",
        "face-recognition"
    ]
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"⚠️  Failed to install {package}")

def main():
    print("🚀 Enhanced Jarvis Permissions Setup")
    print("=" * 50)
    print("This script will help you set up the necessary permissions")
    print("for Enhanced Jarvis to have comprehensive system access.")
    print("=" * 50)
    
    # Install packages first
    install_required_packages()
    
    print("\n🔐 Setting up permissions...")
    
    # Request various permissions
    request_microphone_permission()
    print()
    
    request_camera_permission()
    print()
    
    request_accessibility_permission()
    print()
    
    request_full_disk_access()
    print()
    
    request_screen_recording_permission()
    print()
    
    print("🎉 Permission setup complete!")
    print("\n📋 Summary of granted access:")
    print("• 🎤 Microphone - Voice commands")
    print("• 📷 Camera - Face recognition")
    print("• ⚙️  Accessibility - App control and system automation")
    print("• 💾 Full Disk Access - File management throughout system")
    print("• 🖥️  Screen Recording - Screenshots and screen capture")
    print("\n🚨 Security Note:")
    print("These permissions give Jarvis extensive access to your system.")
    print("Only grant these if you trust the application completely.")
    print("You can revoke these permissions at any time in System Preferences.")
    
    print("\n✅ You can now run Enhanced Jarvis with:")
    print("python scripts/jarvis_enhanced.py")

if __name__ == "__main__":
    main()
