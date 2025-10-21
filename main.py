"""
Real-time Gesture and Facial Expression Recognition System
Displays meme images based on detected gestures and facial expressions using MediaPipe.
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from typing import Optional, Dict
import time
import math
import sys

# Import configuration
from config import CONFIG, IMAGE_PATHS, MEDIAPIPE_CONFIG

# Initialize MediaPipe with optimal settings
mp_hands = mp.solutions.hands
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(**MEDIAPIPE_CONFIG['hands'])
face_mesh = mp_face_mesh.FaceMesh(**MEDIAPIPE_CONFIG['face_mesh'])

# Load images with error handling
images: Dict[str, np.ndarray] = {}
missing_images = []
for key, path in IMAGE_PATHS.items():
    img = cv2.imread(path)
    if img is not None:
        images[key] = img
    else:
        missing_images.append((key, path))

if missing_images:
    print("⚠️  Warning: Some images could not be loaded:")
    for key, path in missing_images:
        print(f"   - {key}: {path}")
    print("   Placeholders will be used instead.\n")

# Resize images and create placeholders for missing ones
for key in IMAGE_PATHS.keys():
    if key in images:
        images[key] = cv2.resize(images[key], CONFIG['display_size'])
    else:
        # Create placeholder for missing images
        placeholder = np.zeros((CONFIG['display_size'][1], CONFIG['display_size'][0], 3), dtype=np.uint8)
        cv2.putText(placeholder, f'{key.upper()}',
                   (50, CONFIG['display_size'][1]//2),
                   cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
        images[key] = placeholder

# Advanced state manager with frame counting
class AdvancedStateManager:
    """Manages state transitions with frame counting to prevent jitter."""

    def __init__(self, min_change_interval: float = None):
        """
        Initialize the state manager.

        Args:
            min_change_interval: Minimum seconds between state changes (uses CONFIG if None)
        """
        self.state_frames: Dict[str, int] = {}
        self.current_state: str = 'neutral'
        self.last_change_time: float = time.time()
        self.min_change_interval: float = min_change_interval or CONFIG['min_change_interval']

    def update(self, detected_state: str) -> str:
        """
        Update state based on detected state, only changing if held for required frames.

        Args:
            detected_state: The state detected in the current frame

        Returns:
            The current stable state
        """
        # Increment frame count for detected state
        self.state_frames[detected_state] = self.state_frames.get(detected_state, 0) + 1

        # Decay other states
        for state in list(self.state_frames.keys()):
            if state != detected_state:
                self.state_frames[state] = max(0, self.state_frames[state] - 2)

        # Check if we should change state
        if self.state_frames.get(detected_state, 0) >= CONFIG['gesture_hold_frames']:
            time_since_change = time.time() - self.last_change_time

            if detected_state != self.current_state and time_since_change > self.min_change_interval:
                print(f"🔄 State: {self.current_state} → {detected_state}")
                self.current_state = detected_state
                self.last_change_time = time.time()
                # Reset all counters
                self.state_frames = {detected_state: CONFIG['gesture_hold_frames']}

        return self.current_state

state_manager = AdvancedStateManager()

# Calculate distance between two landmarks
def calculate_distance(landmark1, landmark2) -> float:
    """
    Calculate Euclidean distance between two MediaPipe landmarks.

    Args:
        landmark1: First landmark
        landmark2: Second landmark

    Returns:
        Distance between landmarks
    """
    return math.sqrt(
        (landmark1.x - landmark2.x)**2 +
        (landmark1.y - landmark2.y)**2 +
        (landmark1.z - landmark2.z)**2
    )

# BEST SMILE DETECTION - Uses facial geometry
def detect_smile_geometry(face_landmarks) -> bool:
    """
    Detect smile using mouth geometry and corner lift.

    Args:
        face_landmarks: MediaPipe face landmarks

    Returns:
        True if smiling, False otherwise
    """
    if not face_landmarks:
        return False

    try:
        landmarks = face_landmarks.landmark

        # Key mouth landmarks
        left_mouth = landmarks[61]   # Left corner
        right_mouth = landmarks[291]  # Right corner
        top_lip = landmarks[13]       # Top lip center
        bottom_lip = landmarks[14]    # Bottom lip center

        # Calculate mouth width
        mouth_width = calculate_distance(left_mouth, right_mouth)

        # Calculate mouth height
        mouth_height = calculate_distance(top_lip, bottom_lip)

        # Calculate mouth aspect ratio (width/height)
        mouth_ratio = mouth_width / (mouth_height + 0.001)

        # Calculate how much corners are raised
        mouth_center_y = (top_lip.y + bottom_lip.y) / 2
        left_corner_lift = mouth_center_y - left_mouth.y
        right_corner_lift = mouth_center_y - right_mouth.y

        # BOTH corners must be raised significantly
        corners_raised = (
            left_corner_lift > CONFIG['smile_corner_threshold'] and
            right_corner_lift > CONFIG['smile_corner_threshold']
        )

        # Strict smile detection
        is_smiling = (
            mouth_ratio > CONFIG['smile_sensitivity'] and
            corners_raised
        )

        return is_smiling
    except (IndexError, AttributeError, ZeroDivisionError) as e:
        return False

# Detect open mouth / surprised
def detect_open_mouth(face_landmarks) -> bool:
    """
    Detect open mouth based on vertical opening.

    Args:
        face_landmarks: MediaPipe face landmarks

    Returns:
        True if mouth is open, False otherwise
    """
    if not face_landmarks:
        return False

    try:
        landmarks = face_landmarks.landmark

        # Mouth landmarks
        top_lip = landmarks[13]
        bottom_lip = landmarks[14]

        # Calculate vertical mouth opening
        mouth_opening = abs(bottom_lip.y - top_lip.y)

        # Open mouth if opening is large
        return mouth_opening > 0.03
    except (IndexError, AttributeError) as e:
        return False

# Detect wink
def detect_wink(face_landmarks) -> bool:
    """
    Detect winking by comparing eye heights.

    Args:
        face_landmarks: MediaPipe face landmarks

    Returns:
        True if winking, False otherwise
    """
    if not face_landmarks:
        return False

    try:
        landmarks = face_landmarks.landmark

        # Left eye landmarks
        left_eye_top = landmarks[159]
        left_eye_bottom = landmarks[145]
        left_eye_height = abs(left_eye_top.y - left_eye_bottom.y)

        # Right eye landmarks
        right_eye_top = landmarks[386]
        right_eye_bottom = landmarks[374]
        right_eye_height = abs(right_eye_top.y - right_eye_bottom.y)

        # One eye significantly more closed than the other
        ratio = left_eye_height / (right_eye_height + 0.001)

        return ratio < 0.5 or ratio > 2.0
    except (IndexError, AttributeError, ZeroDivisionError) as e:
        return False

# IMPROVED GESTURE DETECTION
def is_finger_extended(hand_landmarks, finger_tip_idx: int, finger_pip_idx: int) -> bool:
    """
    Check if a finger is extended.

    Args:
        hand_landmarks: MediaPipe hand landmarks
        finger_tip_idx: Index of the fingertip landmark
        finger_pip_idx: Index of the PIP joint landmark

    Returns:
        True if finger is extended, False otherwise
    """
    tip = hand_landmarks.landmark[finger_tip_idx]
    pip = hand_landmarks.landmark[finger_pip_idx]

    # Finger is extended if tip is significantly above pip
    return tip.y < (pip.y - CONFIG['gesture_strictness'])

def detect_peace_sign_improved(hand_landmarks) -> bool:
    """
    Detect peace sign (index and middle extended, others folded).

    Args:
        hand_landmarks: MediaPipe hand landmarks

    Returns:
        True if peace sign detected, False otherwise
    """
    if not hand_landmarks:
        return False

    # Index and middle must be extended
    index_extended = is_finger_extended(hand_landmarks, 8, 6)
    middle_extended = is_finger_extended(hand_landmarks, 12, 10)

    # Ring and pinky must be folded
    ring_folded = not is_finger_extended(hand_landmarks, 16, 14)
    pinky_folded = not is_finger_extended(hand_landmarks, 20, 18)

    # Fingers must be separated (peace sign characteristic)
    index_tip = hand_landmarks.landmark[8]
    middle_tip = hand_landmarks.landmark[12]
    separation = abs(index_tip.x - middle_tip.x)

    return (index_extended and middle_extended and
            ring_folded and pinky_folded and
            separation > 0.04)

def detect_thumbs_up_improved(hand_landmarks) -> bool:
    """
    Detect thumbs up (thumb extended, all fingers folded).

    Args:
        hand_landmarks: MediaPipe hand landmarks

    Returns:
        True if thumbs up detected, False otherwise
    """
    if not hand_landmarks:
        return False

    # Thumb should be extended upward
    thumb_tip = hand_landmarks.landmark[4]
    thumb_mcp = hand_landmarks.landmark[2]

    thumb_up = thumb_tip.y < (thumb_mcp.y - 0.1)

    # All fingers must be clearly folded
    index_folded = not is_finger_extended(hand_landmarks, 8, 6)
    middle_folded = not is_finger_extended(hand_landmarks, 12, 10)
    ring_folded = not is_finger_extended(hand_landmarks, 16, 14)
    pinky_folded = not is_finger_extended(hand_landmarks, 20, 18)

    all_fingers_down = index_folded and middle_folded and ring_folded and pinky_folded

    return thumb_up and all_fingers_down

def detect_pointing_improved(hand_landmarks) -> bool:
    """
    Detect pointing gesture (only index extended).

    Args:
        hand_landmarks: MediaPipe hand landmarks

    Returns:
        True if pointing detected, False otherwise
    """
    if not hand_landmarks:
        return False

    # Only index extended
    index_extended = is_finger_extended(hand_landmarks, 8, 6)
    middle_folded = not is_finger_extended(hand_landmarks, 12, 10)
    ring_folded = not is_finger_extended(hand_landmarks, 16, 14)
    pinky_folded = not is_finger_extended(hand_landmarks, 20, 18)

    return index_extended and middle_folded and ring_folded and pinky_folded

def detect_hands_raised_improved(hand_landmarks) -> bool:
    """
    Detect if hands are raised high.

    Args:
        hand_landmarks: List of MediaPipe hand landmarks

    Returns:
        True if any hand is raised, False otherwise
    """
    if not hand_landmarks:
        return False

    hands_raised = 0
    for hand in hand_landmarks:
        wrist_y = hand.landmark[0].y
        middle_finger_y = hand.landmark[12].y

        # Both wrist and fingers must be in upper portion
        if wrist_y < CONFIG['hands_raised_threshold'] and middle_finger_y < CONFIG['hands_raised_threshold']:
            hands_raised += 1

    return hands_raised > 0

# Initialize webcam with error handling
def initialize_camera(camera_index: int = 0) -> Optional[cv2.VideoCapture]:
    """
    Initialize camera with error handling.

    Args:
        camera_index: Camera device index (default 0)

    Returns:
        VideoCapture object if successful, None otherwise
    """
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"❌ Error: Could not open camera (index {camera_index})")
        print("   Please check that:")
        print("   1. A camera is connected")
        print("   2. Camera permissions are granted")
        print("   3. No other application is using the camera")
        return None

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CONFIG['camera_width'])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CONFIG['camera_height'])
    cap.set(cv2.CAP_PROP_FPS, CONFIG['camera_fps'])

    return cap

cap = initialize_camera(CONFIG['camera_index'])
if cap is None:
    sys.exit(1)

print("=" * 70)
print("   🎯 ULTRA-ACCURATE GESTURE & EMOTION DETECTOR")
print("=" * 70)
print("\n✨ Detected states:")
print("   👤 Neutral")
print("   🙌 Hands raised")
print("   😊 Smile (geometric detection)")
print("   😮 Open mouth / Surprised")
print("   😉 Wink")
print("   ✌️  Peace sign")
print("   👍 Thumbs up")
print("\n⚨ Controls:")
print("   'q' - Quit")
print("   'd' - Toggle debug")
print("   '1/2' - Smile ratio sensitivity (lower/higher)")
print("   '3/4' - Smile corner lift (lower/higher)")
print("   '5/6' - Gesture strictness (lower/higher)")
print("\n🖼️  Window Resize Controls:")
print("   'w/s' - Camera window bigger/smaller")
print("   'a/f' - Image window bigger/smaller")
print("   'r' - Reset windows to default size")
print("=" * 70)

show_debug = CONFIG['show_debug']
fps_history = deque(maxlen=30)

# Create named windows with resizable property
cv2.namedWindow('Camera Feed', cv2.WINDOW_NORMAL)
cv2.namedWindow('Image Display', cv2.WINDOW_NORMAL)

# Set initial window sizes
cv2.resizeWindow('Camera Feed', CONFIG['camera_window_size'][0], CONFIG['camera_window_size'][1])
cv2.resizeWindow('Image Display', CONFIG['image_window_size'][0], CONFIG['image_window_size'][1])

while True:
    frame_start = time.time()
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process detections
    hand_results = hands.process(rgb_frame)
    face_results = face_mesh.process(rgb_frame)
    
    # Detect state - priority order
    detected_state = 'neutral'
    
    # PRIORITY 1: Hand gestures (most reliable)
    if hand_results.multi_hand_landmarks:
        for hand_landmarks in hand_results.multi_hand_landmarks:
            # Draw hand skeleton
            mp_drawing.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(0, 100, 255), thickness=2)
            )
            
            # Check gestures in order
            if detect_peace_sign_improved(hand_landmarks):
                detected_state = 'peace'
                break
            elif detect_thumbs_up_improved(hand_landmarks):
                detected_state = 'thumbs_up'
                break
            elif detect_pointing_improved(hand_landmarks):
                detected_state = 'pointing'
                break
        
        # Check hands raised if no specific gesture
        if detected_state == 'neutral':
            if detect_hands_raised_improved(hand_results.multi_hand_landmarks):
                detected_state = 'hands_up'
    
    # PRIORITY 2: Facial expressions (if no hand gesture)
    if detected_state == 'neutral' and face_results.multi_face_landmarks:
        face_landmarks = face_results.multi_face_landmarks[0]
        
        # Check facial expressions
        if detect_open_mouth(face_landmarks):
            detected_state = 'open_mouth'
        elif detect_wink(face_landmarks):
            detected_state = 'wink'
        elif detect_smile_geometry(face_landmarks):
            detected_state = 'smile'
    
    # Update state with frame counting
    current_state = state_manager.update(detected_state)
    
    # Calculate FPS
    fps = 1.0 / (time.time() - frame_start)
    fps_history.append(fps)
    avg_fps = sum(fps_history) / len(fps_history)
    
    # Debug overlay
    if show_debug:
        # Create translucent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (450, 200), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        y_pos = 35
        cv2.putText(frame, f'FPS: {avg_fps:.1f}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        y_pos += 30
        
        cv2.putText(frame, f'Detected: {detected_state}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        y_pos += 25
        
        cv2.putText(frame, f'Current: {current_state}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        y_pos += 25
        
        frames_held = state_manager.state_frames.get(detected_state, 0)
        progress = min(100, (frames_held / CONFIG['gesture_hold_frames']) * 100)
        cv2.putText(frame, f'Hold: {frames_held}/{CONFIG["gesture_hold_frames"]} ({progress:.0f}%)', 
                   (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        y_pos += 25
        
        cv2.putText(frame, f'Smile Ratio: {CONFIG["smile_sensitivity"]:.2f}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 255), 1)
        y_pos += 20

        cv2.putText(frame, f'Smile Corner: {CONFIG["smile_corner_threshold"]:.3f}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 255), 1)
        y_pos += 20

        cv2.putText(frame, f'Gesture Strict: {CONFIG["gesture_strictness"]:.2f}', (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 255), 1)

    cv2.imshow('Camera Feed', frame)

    # Display image
    if current_state in images:
        display_img = images[current_state].copy()

        # Overlay with state name
        overlay_height = 100
        for i in range(overlay_height):
            alpha = (overlay_height - i) / overlay_height * 0.75
            display_img[i, :] = display_img[i, :] * (1 - alpha)

        cv2.putText(display_img, current_state.upper().replace('_', ' '),
                   (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 4)

        cv2.imshow('Image Display', display_img)
    
    # Handle keys
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('d'):
        show_debug = not show_debug
    elif key == ord('1'):
        CONFIG['smile_sensitivity'] = max(1.0, CONFIG['smile_sensitivity'] - 0.05)
        print(f"Smile ratio: {CONFIG['smile_sensitivity']:.2f} (lower = easier)")
    elif key == ord('2'):
        CONFIG['smile_sensitivity'] = min(2.0, CONFIG['smile_sensitivity'] + 0.05)
        print(f"Smile ratio: {CONFIG['smile_sensitivity']:.2f} (higher = harder)")
    elif key == ord('3'):
        CONFIG['smile_corner_threshold'] = max(0.005, CONFIG['smile_corner_threshold'] - 0.002)
        print(f"Smile corner lift: {CONFIG['smile_corner_threshold']:.3f} (lower = easier)")
    elif key == ord('4'):
        CONFIG['smile_corner_threshold'] = min(0.04, CONFIG['smile_corner_threshold'] + 0.002)
        print(f"Smile corner lift: {CONFIG['smile_corner_threshold']:.3f} (higher = harder)")
    elif key == ord('5'):
        CONFIG['gesture_strictness'] = max(0.03, CONFIG['gesture_strictness'] - 0.01)
        print(f"Gesture strictness: {CONFIG['gesture_strictness']:.2f} (lower = easier)")
    elif key == ord('6'):
        CONFIG['gesture_strictness'] = min(0.15, CONFIG['gesture_strictness'] + 0.01)
        print(f"Gesture strictness: {CONFIG['gesture_strictness']:.2f} (higher = harder)")

    # Window resize controls
    elif key == ord('w'):  # Camera window bigger
        CONFIG['camera_window_size'] = (
            CONFIG['camera_window_size'][0] + CONFIG['resize_step'],
            CONFIG['camera_window_size'][1] + CONFIG['resize_step']
        )
        cv2.resizeWindow('Camera Feed', CONFIG['camera_window_size'][0], CONFIG['camera_window_size'][1])
        print(f"Camera window: {CONFIG['camera_window_size'][0]}x{CONFIG['camera_window_size'][1]}")
    elif key == ord('s'):  # Camera window smaller
        CONFIG['camera_window_size'] = (
            max(200, CONFIG['camera_window_size'][0] - CONFIG['resize_step']),
            max(150, CONFIG['camera_window_size'][1] - CONFIG['resize_step'])
        )
        cv2.resizeWindow('Camera Feed', CONFIG['camera_window_size'][0], CONFIG['camera_window_size'][1])
        print(f"Camera window: {CONFIG['camera_window_size'][0]}x{CONFIG['camera_window_size'][1]}")
    elif key == ord('a'):  # Image window bigger
        CONFIG['image_window_size'] = (
            CONFIG['image_window_size'][0] + CONFIG['resize_step'],
            CONFIG['image_window_size'][1] + CONFIG['resize_step']
        )
        cv2.resizeWindow('Image Display', CONFIG['image_window_size'][0], CONFIG['image_window_size'][1])
        print(f"Image window: {CONFIG['image_window_size'][0]}x{CONFIG['image_window_size'][1]}")
    elif key == ord('f'):  # Image window smaller
        CONFIG['image_window_size'] = (
            max(200, CONFIG['image_window_size'][0] - CONFIG['resize_step']),
            max(150, CONFIG['image_window_size'][1] - CONFIG['resize_step'])
        )
        cv2.resizeWindow('Image Display', CONFIG['image_window_size'][0], CONFIG['image_window_size'][1])
        print(f"Image window: {CONFIG['image_window_size'][0]}x{CONFIG['image_window_size'][1]}")
    elif key == ord('r'):  # Reset window sizes
        CONFIG['camera_window_size'] = (640, 480)
        CONFIG['image_window_size'] = (800, 600)
        cv2.resizeWindow('Camera Feed', CONFIG['camera_window_size'][0], CONFIG['camera_window_size'][1])
        cv2.resizeWindow('Image Display', CONFIG['image_window_size'][0], CONFIG['image_window_size'][1])
        print("Window sizes reset to default")

cap.release()
cv2.destroyAllWindows()
print("\n✅ Program ended!")