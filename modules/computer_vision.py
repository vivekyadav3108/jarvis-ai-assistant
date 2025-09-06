#!/usr/bin/env python3
"""
Advanced Computer Vision Module
Handles face recognition, emotion detection, gesture recognition, object detection
"""

import asyncio
import cv2
import numpy as np
import logging
from pathlib import Path
import json
from datetime import datetime

# Computer Vision libraries
try:
    import face_recognition
    import mediapipe as mp
    from deepface import DeepFace
    VISION_AVAILABLE = True
except ImportError:
    VISION_AVAILABLE = False

# Object detection
try:
    import torch
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

class ComputerVision:
    """Advanced Computer Vision with multiple detection capabilities"""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.camera = None
        self.face_cascade = None
        self.yolo_model = None
        self.mp_hands = None
        self.mp_pose = None
        self.mp_face_mesh = None
        
        # Known faces database
        self.known_faces = []
        self.known_names = []
        
        # Detection settings
        self.face_recognition_enabled = config['vision']['face_recognition']
        self.emotion_detection_enabled = config['vision']['emotion_detection']
        self.gesture_recognition_enabled = config['vision']['gesture_recognition']
        self.object_detection_enabled = config['vision']['object_detection']
        self.motion_detection_enabled = config['vision']['motion_detection']
        self.ar_overlay_enabled = config['vision']['ar_overlay']
        
        # Motion detection
        self.background_subtractor = None
        self.previous_frame = None
        
        # AR overlay data
        self.ar_objects = []
        
    async def initialize(self):
        """Initialize computer vision components"""
        try:
            if not VISION_AVAILABLE:
                self.logger.warning("Computer vision libraries not available")
                return
            
            # Initialize camera
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                self.logger.warning("Camera not available")
                return
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            # Initialize face detection
            if self.face_recognition_enabled:
                self.face_cascade = cv2.CascadeClassifier(
                    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                )
                await self.load_known_faces()
            
            # Initialize MediaPipe for gesture recognition
            if self.gesture_recognition_enabled:
                self.mp_hands = mp.solutions.hands.Hands(
                    static_image_mode=False,
                    max_num_hands=2,
                    min_detection_confidence=0.7,
                    min_tracking_confidence=0.5
                )
                self.mp_pose = mp.solutions.pose.Pose(
                    static_image_mode=False,
                    min_detection_confidence=0.7,
                    min_tracking_confidence=0.5
                )
                self.mp_face_mesh = mp.solutions.face_mesh.FaceMesh(
                    static_image_mode=False,
                    max_num_faces=1,
                    min_detection_confidence=0.7,
                    min_tracking_confidence=0.5
                )
            
            # Initialize YOLO for object detection
            if self.object_detection_enabled and YOLO_AVAILABLE:
                try:
                    self.yolo_model = YOLO('yolov8n.pt')  # Nano model for speed
                    self.logger.info("✅ YOLO model loaded")
                except Exception as e:
                    self.logger.warning(f"YOLO initialization failed: {e}")
            
            # Initialize motion detection
            if self.motion_detection_enabled:
                self.background_subtractor = cv2.createBackgroundSubtractorMOG2(
                    detectShadows=True
                )
            
            self.logger.info("✅ Computer vision initialized")
            
        except Exception as e:
            self.logger.error(f"Computer vision initialization failed: {e}")
    
    async def load_known_faces(self):
        """Load known faces from database"""
        try:
            faces_dir = Path("known_faces")
            if not faces_dir.exists():
                faces_dir.mkdir()
                return
            
            for image_file in faces_dir.glob("*.jpg"):
                try:
                    # Load image
                    image = face_recognition.load_image_file(str(image_file))
                    
                    # Get face encodings
                    encodings = face_recognition.face_encodings(image)
                    if encodings:
                        self.known_faces.append(encodings[0])
                        self.known_names.append(image_file.stem)
                        self.logger.info(f"Loaded face: {image_file.stem}")
                        
                except Exception as e:
                    self.logger.error(f"Error loading face {image_file}: {e}")
                    
        except Exception as e:
            self.logger.error(f"Error loading known faces: {e}")
    
    async def capture_frame(self):
        """Capture frame from camera"""
        if not self.camera or not self.camera.isOpened():
            return None
            
        try:
            ret, frame = self.camera.read()
            if ret:
                return frame
            return None
            
        except Exception as e:
            self.logger.error(f"Frame capture error: {e}")
            return None
    
    async def analyze_frame(self, frame):
        """Analyze frame for all detection types"""
        if frame is None:
            return {}
        
        analysis = {
            'timestamp': datetime.now().isoformat(),
            'trigger_event': False
        }
        
        try:
            # Face recognition and emotion detection
            if self.face_recognition_enabled:
                faces = await self.detect_faces(frame)
                if faces:
                    analysis['face_detected'] = True
                    analysis['faces'] = faces
                    analysis['trigger_event'] = True
            
            # Gesture recognition
            if self.gesture_recognition_enabled:
                gestures = await self.detect_gestures(frame)
                if gestures:
                    analysis['gesture_detected'] = True
                    analysis['gesture'] = gestures
                    analysis['trigger_event'] = True
            
            # Object detection
            if self.object_detection_enabled:
                objects = await self.detect_objects(frame)
                if objects:
                    analysis['objects_detected'] = True
                    analysis['objects'] = objects
            
            # Motion detection
            if self.motion_detection_enabled:
                motion = await self.detect_motion(frame)
                if motion:
                    analysis['motion_detected'] = True
                    analysis['motion'] = motion
                    if motion.get('significant_motion'):
                        analysis['trigger_event'] = True
            
            # AR overlay
            if self.ar_overlay_enabled:
                ar_frame = await self.apply_ar_overlay(frame, analysis)
                analysis['ar_frame'] = ar_frame
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Frame analysis error: {e}")
            return analysis
    
    async def detect_faces(self, frame):
        """Detect and recognize faces"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Find face locations
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            faces = []
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                face_data = {
                    'location': (top, right, bottom, left),
                    'recognized': False,
                    'name': 'Unknown',
                    'confidence': 0.0,
                    'emotion': 'neutral'
                }
                
                # Compare with known faces
                if self.known_faces:
                    matches = face_recognition.compare_faces(self.known_faces, face_encoding)
                    face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                    
                    if matches and min(face_distances) < 0.6:  # Confidence threshold
                        best_match_index = np.argmin(face_distances)
                        if matches[best_match_index]:
                            face_data['recognized'] = True
                            face_data['name'] = self.known_names[best_match_index]
                            face_data['confidence'] = 1.0 - face_distances[best_match_index]
                
                # Emotion detection
                if self.emotion_detection_enabled:
                    try:
                        # Extract face region
                        face_region = frame[top:bottom, left:right]
                        if face_region.size > 0:
                            # Use DeepFace for emotion detection
                            emotion_result = DeepFace.analyze(
                                face_region, 
                                actions=['emotion'], 
                                enforce_detection=False
                            )
                            if isinstance(emotion_result, list):
                                emotion_result = emotion_result[0]
                            face_data['emotion'] = emotion_result['dominant_emotion']
                    except Exception as e:
                        self.logger.debug(f"Emotion detection error: {e}")
                
                faces.append(face_data)
            
            return faces
            
        except Exception as e:
            self.logger.error(f"Face detection error: {e}")
            return []
    
    async def detect_gestures(self, frame):
        """Detect hand gestures and poses"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            gestures = []
            
            # Hand gesture detection
            if self.mp_hands:
                hand_results = self.mp_hands.process(rgb_frame)
                if hand_results.multi_hand_landmarks:
                    for hand_landmarks in hand_results.multi_hand_landmarks:
                        gesture = self.classify_hand_gesture(hand_landmarks)
                        if gesture:
                            gestures.append(gesture)
            
            # Pose detection
            if self.mp_pose:
                pose_results = self.mp_pose.process(rgb_frame)
                if pose_results.pose_landmarks:
                    pose_gesture = self.classify_pose_gesture(pose_results.pose_landmarks)
                    if pose_gesture:
                        gestures.append(pose_gesture)
            
            return gestures[0] if gestures else None
            
        except Exception as e:
            self.logger.error(f"Gesture detection error: {e}")
            return None
    
    def classify_hand_gesture(self, landmarks):
        """Classify hand gesture from landmarks"""
        try:
            # Get landmark positions
            landmark_list = []
            for lm in landmarks.landmark:
                landmark_list.append([lm.x, lm.y])
            
            # Simple gesture classification based on finger positions
            # This is a simplified version - could be enhanced with ML models
            
            # Get finger tip and pip positions
            thumb_tip = landmark_list[4]
            thumb_pip = landmark_list[3]
            index_tip = landmark_list[8]
            index_pip = landmark_list[6]
            middle_tip = landmark_list[12]
            middle_pip = landmark_list[10]
            ring_tip = landmark_list[16]
            ring_pip = landmark_list[14]
            pinky_tip = landmark_list[20]
            pinky_pip = landmark_list[18]
            
            # Check if fingers are extended
            fingers_up = []
            
            # Thumb
            if thumb_tip[0] > thumb_pip[0]:  # Right hand
                fingers_up.append(1)
            else:
                fingers_up.append(0)
            
            # Other fingers
            for tip, pip in [(index_tip, index_pip), (middle_tip, middle_pip), 
                           (ring_tip, ring_pip), (pinky_tip, pinky_pip)]:
                if tip[1] < pip[1]:  # Tip is above pip
                    fingers_up.append(1)
                else:
                    fingers_up.append(0)
            
            # Classify gestures
            total_fingers = sum(fingers_up)
            
            if total_fingers == 0:
                return 'fist'
            elif total_fingers == 1 and fingers_up[1] == 1:
                return 'point_up'
            elif total_fingers == 2 and fingers_up[1] == 1 and fingers_up[2] == 1:
                return 'peace_sign'
            elif total_fingers == 1 and fingers_up[0] == 1:
                return 'thumbs_up'
            elif total_fingers == 5:
                return 'wave'
            elif total_fingers == 1 and fingers_up[1] == 1:
                return 'stop'
            
            return f'{total_fingers}_fingers'
            
        except Exception as e:
            self.logger.error(f"Hand gesture classification error: {e}")
            return None
    
    def classify_pose_gesture(self, landmarks):
        """Classify body pose gesture"""
        try:
            # Simple pose classification
            # Could be enhanced with more sophisticated pose analysis
            
            # Get key landmarks
            left_shoulder = landmarks.landmark[11]
            right_shoulder = landmarks.landmark[12]
            left_elbow = landmarks.landmark[13]
            right_elbow = landmarks.landmark[14]
            left_wrist = landmarks.landmark[15]
            right_wrist = landmarks.landmark[16]
            
            # Check if arms are raised
            if (left_wrist.y < left_shoulder.y and right_wrist.y < right_shoulder.y):
                return 'arms_raised'
            elif left_wrist.y < left_elbow.y and right_wrist.y < right_elbow.y:
                return 'hands_up'
            
            return None
            
        except Exception as e:
            self.logger.error(f"Pose gesture classification error: {e}")
            return None
    
    async def detect_objects(self, frame):
        """Detect objects in frame using YOLO"""
        try:
            if not self.yolo_model:
                return []
            
            # Run YOLO detection
            results = self.yolo_model(frame)
            
            objects = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get object information
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        class_name = self.yolo_model.names[class_id]
                        
                        if confidence > 0.5:  # Confidence threshold
                            objects.append({
                                'class': class_name,
                                'confidence': float(confidence),
                                'bbox': [int(x1), int(y1), int(x2), int(y2)]
                            })
            
            return objects
            
        except Exception as e:
            self.logger.error(f"Object detection error: {e}")
            return []
    
    async def detect_motion(self, frame):
        """Detect motion in frame"""
        try:
            if not self.background_subtractor:
                return None
            
            # Apply background subtraction
            fg_mask = self.background_subtractor.apply(frame)
            
            # Find contours
            contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            motion_data = {
                'motion_detected': False,
                'significant_motion': False,
                'motion_areas': []
            }
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Minimum area threshold
                    motion_data['motion_detected'] = True
                    
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    motion_data['motion_areas'].append({
                        'area': area,
                        'bbox': [x, y, w, h]
                    })
                    
                    # Check for significant motion
                    if area > 5000:
                        motion_data['significant_motion'] = True
            
            return motion_data if motion_data['motion_detected'] else None
            
        except Exception as e:
            self.logger.error(f"Motion detection error: {e}")
            return None
    
    async def apply_ar_overlay(self, frame, analysis):
        """Apply AR overlay to frame"""
        try:
            ar_frame = frame.copy()
            
            # Draw face recognition results
            if analysis.get('face_detected'):
                for face in analysis['faces']:
                    top, right, bottom, left = face['location']
                    
                    # Draw rectangle around face
                    color = (0, 255, 0) if face['recognized'] else (0, 0, 255)
                    cv2.rectangle(ar_frame, (left, top), (right, bottom), color, 2)
                    
                    # Draw name and emotion
                    label = f"{face['name']} ({face['emotion']})"
                    cv2.putText(ar_frame, label, (left, top - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Draw object detection results
            if analysis.get('objects_detected'):
                for obj in analysis['objects']:
                    x1, y1, x2, y2 = obj['bbox']
                    label = f"{obj['class']} ({obj['confidence']:.2f})"
                    
                    cv2.rectangle(ar_frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                    cv2.putText(ar_frame, label, (x1, y1 - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            
            # Draw motion detection results
            if analysis.get('motion_detected'):
                for motion_area in analysis['motion']['motion_areas']:
                    x, y, w, h = motion_area['bbox']
                    cv2.rectangle(ar_frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
                    cv2.putText(ar_frame, "Motion", (x, y - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Add system info overlay
            self.add_system_overlay(ar_frame)
            
            return ar_frame
            
        except Exception as e:
            self.logger.error(f"AR overlay error: {e}")
            return frame
    
    def add_system_overlay(self, frame):
        """Add system information overlay"""
        try:
            # Add timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cv2.putText(frame, timestamp, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Add Jarvis status
            cv2.putText(frame, "JARVIS ACTIVE", (10, frame.shape[0] - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
        except Exception as e:
            self.logger.error(f"System overlay error: {e}")
    
    async def save_face(self, frame, name):
        """Save a new face to the database"""
        try:
            faces_dir = Path("known_faces")
            faces_dir.mkdir(exist_ok=True)
            
            # Save the frame
            filename = faces_dir / f"{name}.jpg"
            cv2.imwrite(str(filename), frame)
            
            # Reload known faces
            await self.load_known_faces()
            
            return f"Face saved for {name}"
            
        except Exception as e:
            self.logger.error(f"Save face error: {e}")
            return f"Error saving face: {e}"
    
    async def shutdown(self):
        """Shutdown computer vision"""
        try:
            if self.camera:
                self.camera.release()
            cv2.destroyAllWindows()
            self.logger.info("Computer vision shutdown complete")
        except Exception as e:
            self.logger.error(f"Computer vision shutdown error: {e}")
