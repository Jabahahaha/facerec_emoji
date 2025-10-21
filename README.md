# Gesture & Facial Expression Recognition System

A real-time gesture and facial expression recognition system that displays meme images based on detected gestures and emotions using your webcam. Built with MediaPipe and OpenCV.

![Demo](demo.gif)

## Features

- **Real-time Detection**: Detects hand gestures and facial expressions in real-time
- **Multiple Gestures**: Supports peace sign, thumbs up, pointing, and hands raised
- **Facial Expressions**: Recognizes smiles, open mouth/surprised, and winks
- **Customizable**: Easily swap images and tune sensitivity settings
- **Resizable Windows**: Keyboard controls for smooth window resizing
- **Debug Mode**: Visual overlay showing FPS and detection parameters
- **State Management**: Intelligent frame counting prevents jittery transitions

## Detected States

| State | Description |
|-------|-------------|
| 👤 Neutral | Default state (no gesture or expression) |
| 🙌 Hands Raised | Both hands raised above head |
| 😊 Smile | Detected smile with geometric facial analysis |
| 😮 Open Mouth | Mouth open wide (surprised expression) |
| 😉 Wink | One eye closed significantly more than the other |
| ✌️ Peace Sign | Index and middle fingers extended, others folded |
| 👍 Thumbs Up | Thumb extended up, all fingers folded |

## Requirements

- Python 3.7+
- Webcam
- macOS, Windows, or Linux

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/facerec_meme.git
cd facerec_meme
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Add your own meme images (or use the provided ones):
   - Place images in the project directory
   - Update the `IMAGE_PATHS` dictionary in `main.py` with your image filenames

## Usage

Run the application:
```bash
python main.py
```

### Keyboard Controls

**Sensitivity Tuning:**
- `1/2` - Decrease/increase smile ratio sensitivity
- `3/4` - Decrease/increase smile corner lift requirement
- `5/6` - Decrease/increase gesture strictness

**Window Controls:**
- `w/s` - Make camera window bigger/smaller
- `a/f` - Make image window bigger/smaller
- `r` - Reset windows to default size

**Other:**
- `d` - Toggle debug overlay
- `q` - Quit application

## Configuration

Edit the `CONFIG` dictionary in `main.py` to customize behavior:

```python
CONFIG = {
    'gesture_hold_frames': 3,        # Frames to hold gesture before state change
    'smile_sensitivity': 1.25,       # Lower = easier to trigger smile
    'smile_corner_threshold': 0.006, # Corner lift required for smile
    'hands_raised_threshold': 0.25,  # Hand height threshold
    'gesture_strictness': 0.08,      # Finger position checking strictness
    'camera_window_size': (640, 480),
    'image_window_size': (800, 600),
}
```

## Customizing Images

To use your own images:

1. Add image files to the project directory
2. Update `IMAGE_PATHS` in `main.py`:

```python
IMAGE_PATHS = {
    'neutral': 'your_neutral_image.jpg',
    'smile': 'your_smile_image.png',
    'peace': 'your_peace_image.jpg',
    # ... etc
}
```

Images will be automatically resized to fit the display.

## How It Works

### Detection Pipeline

1. **Camera Input**: Captures frames from webcam
2. **MediaPipe Processing**: Runs hand and face mesh detection
3. **Gesture Analysis**: Analyzes landmark positions for gestures
4. **State Management**: Tracks frames to prevent jitter
5. **Image Display**: Shows corresponding meme image

### Detection Priority

1. **Hand gestures** (highest priority): Peace, thumbs up, pointing, hands raised
2. **Facial expressions**: Open mouth, wink, smile
3. **Neutral**: Default state when nothing detected

### State Management

The system uses frame counting to ensure stable state transitions:
- Each detected state must be held for `gesture_hold_frames` before switching
- Other states decay over time to prevent false positives
- Minimum time interval between state changes prevents rapid flickering

## Troubleshooting

**Camera not opening:**
- Check camera permissions in system settings
- Ensure no other application is using the camera
- Try changing camera index (edit `initialize_camera(0)` to `initialize_camera(1)`)

**Images not loading:**
- Verify image files are in the correct directory
- Check file paths in `IMAGE_PATHS`
- Placeholders will be shown for missing images

**Detection not working well:**
- Use keyboard controls (1-6) to adjust sensitivity in real-time
- Enable debug mode (press `d`) to see detection parameters
- Ensure good lighting for face detection
- Keep hands visible and in frame for gesture detection

## Performance

- Typical FPS: 25-30 on modern hardware
- Works best with:
  - Good lighting conditions
  - Plain background
  - Webcam at eye level
  - Face and hands visible in frame

## Credits

- Built with [MediaPipe](https://google.github.io/mediapipe/) by Google
- Computer vision powered by [OpenCV](https://opencv.org/)

## License

MIT License - feel free to use and modify for your projects!

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Add new gesture detections

## Author

Your Name - [GitHub Profile](https://github.com/yourusername)

## Acknowledgments

- MediaPipe team for excellent hand and face tracking
- OpenCV community for computer vision tools
