# Quick Start Guide

Get up and running in 5 minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/facerec_meme.git
cd facerec_meme

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## First Run

```bash
python main.py
```

That's it! The application will open two windows:
- **Camera Feed**: Shows your webcam with hand tracking
- **Image Display**: Shows meme images based on detected gestures

## Basic Usage

Try these gestures in front of your camera:

1. **Smile** - Show your teeth and smile wide
2. **Peace Sign** ✌️ - Extend index and middle fingers
3. **Thumbs Up** 👍 - Thumb up, other fingers folded
4. **Hands Raised** 🙌 - Raise both hands above your head
5. **Open Mouth** 😮 - Open your mouth wide
6. **Wink** 😉 - Close one eye

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `d` | Toggle debug overlay (shows FPS and detection settings) |
| `q` | Quit application |
| `w/s` | Make camera window bigger/smaller |
| `a/f` | Make image window bigger/smaller |
| `1-6` | Adjust detection sensitivity (see debug overlay) |

## Troubleshooting

**Camera doesn't open?**
- Grant camera permissions in system settings
- Close other apps using the camera

**Detection not working?**
- Press `d` to enable debug mode
- Ensure good lighting
- Keep hands visible in frame
- Use keys 1-6 to adjust sensitivity

**Want to use your own images?**
- Edit `config.py` and update the `IMAGE_PATHS` dictionary
- Place your images in the project folder
- Restart the application

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Customize settings in `config.py`
- See [CONTRIBUTING.md](CONTRIBUTING.md) to add your own gestures

## Need Help?

Open an issue on GitHub with:
- What you're trying to do
- What's happening instead
- Your OS and Python version
- Screenshot if applicable

Enjoy! 🎉
