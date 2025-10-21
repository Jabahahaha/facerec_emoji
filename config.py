"""
Configuration file for Gesture & Facial Expression Recognition System
Modify these settings to customize behavior.
"""

# Detection sensitivity settings
CONFIG = {
    # State management
    'smoothing_window': 20,           # Larger = more stable but slower to respond
    'gesture_hold_frames': 3,         # Must hold gesture for this many frames
    'min_change_interval': 0.5,       # Minimum seconds between state changes

    # Display settings
    'display_size': (1000, 750),      # Size for loaded images (width, height)
    'show_debug': True,               # Show debug overlay on startup

    # Window size settings
    'camera_window_size': (640, 480), # Initial camera window size
    'image_window_size': (800, 600),  # Initial image display window size
    'resize_step': 50,                # Pixels to change per keypress

    # Smile detection sensitivity
    'smile_sensitivity': 1.25,        # Lower = easier to trigger (range: 1.0-2.0)
    'smile_corner_threshold': 0.006,  # How much mouth corners must be raised (range: 0.005-0.04)

    # Gesture detection sensitivity
    'hands_raised_threshold': 0.25,   # Lower = easier to trigger (range: 0.1-0.4)
    'gesture_strictness': 0.08,       # Higher = more strict finger checking (range: 0.03-0.15)

    # Camera settings
    'camera_index': 0,                # Camera device index (0 = default)
    'camera_width': 1280,             # Camera capture width
    'camera_height': 720,             # Camera capture height
    'camera_fps': 30,                 # Target FPS
}

# Image paths - customize these with your own images!
# Supported formats: jpg, jpeg, png, webp, gif
IMAGE_PATHS = {
    'neutral': '5anktmra08e41.jpg',
    'hands_up': 'maxresdefault.jpg',
    'smile': '21-211190_happily-face-clash-royale-king-emote.png',
    'peace': 'psa-never-use-this-emote-right-after-you-lose-v0-m3kvewinbpne1.webp',
    'thumbs_up': 'Screenshot_230221229-220204_Gallery.jpg',
    'open_mouth': 'Снимок экрана 2025-10-17 в 22.06.37.png',
    'wink': 'when-will-those-come-v0-a7akz3wfh74f1.png',
}

# MediaPipe configuration
MEDIAPIPE_CONFIG = {
    'hands': {
        'static_image_mode': False,
        'max_num_hands': 2,
        'min_detection_confidence': 0.7,
        'min_tracking_confidence': 0.7,
    },
    'face_mesh': {
        'static_image_mode': False,
        'max_num_faces': 1,
        'refine_landmarks': True,
        'min_detection_confidence': 0.7,
        'min_tracking_confidence': 0.7,
    }
}
