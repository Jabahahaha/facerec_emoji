# Contributing to Gesture & Facial Expression Recognition System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected vs actual behavior
- Your environment (OS, Python version, webcam model)
- Screenshots if applicable

### Suggesting Features

Feature suggestions are welcome! Please:
- Check if the feature has already been requested
- Explain the use case and benefits
- Provide examples if possible

### Pull Requests

1. **Fork the repository** and create a new branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes:**
   - Follow the existing code style
   - Add docstrings to new functions
   - Update README.md if needed
   - Test your changes thoroughly

3. **Commit your changes:**
   ```bash
   git commit -m "Add: brief description of changes"
   ```

4. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

5. **Submit a pull request** with:
   - Clear description of changes
   - Why the change is needed
   - Any issues it fixes

## Development Guidelines

### Code Style

- Use meaningful variable and function names
- Add type hints where possible
- Keep functions focused and small
- Comment complex logic
- Follow PEP 8 style guide

### Adding New Gestures

To add a new gesture detection:

1. Create a detection function in `main.py`:
```python
def detect_your_gesture(hand_landmarks) -> bool:
    """
    Detect your custom gesture.

    Args:
        hand_landmarks: MediaPipe hand landmarks

    Returns:
        True if gesture detected, False otherwise
    """
    # Your detection logic here
    pass
```

2. Add the gesture to the detection priority in the main loop

3. Add the corresponding image path to `config.py`

4. Update README.md with the new gesture

### Testing

Before submitting:
- Test with different lighting conditions
- Test with different hand positions
- Verify FPS remains acceptable
- Check that existing gestures still work

## Questions?

Feel free to open an issue for any questions about contributing!
