# Gesture reaction cam

A real-time webcam application: MediaPipe tracks hands and face, and a second window shows a
reaction image matching the detected gesture or expression.

## Overview

Every frame from the webcam goes through MediaPipe hand and face-mesh tracking, and the landmarks
are classified into one of eight states by geometric rules. Each state maps to an image of your
choosing. A frame-counting state manager requires a state to be held for 3 frames and enforces at
least 0.5 seconds between switches, so the display does not flicker.

The states, in priority order (hand gestures beat facial expressions):

| state | rule |
|---|---|
| peace | index and middle extended, ring and pinky folded, fingertips separated |
| thumbs_up | thumb extended upward, all four fingers folded |
| pointing | only the index finger extended |
| hands_up | a wrist and middle fingertip both in the top quarter of the frame |
| open_mouth | vertical lip opening above a threshold |
| wink | one eye open less than half or more than double as far as the other |
| smile | mouth width-to-height ratio above a threshold, with both corners raised |
| neutral | none of the above |

There is no model trained in this repo. MediaPipe supplies the landmarks; every state is a
hand-tuned geometric rule in `main.py`, with its thresholds in `config.py` and adjustable live
from the keyboard.

## Usage

Needs Python 3, a webcam, and a desktop session (the app opens OpenCV windows).

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Two windows open: the camera feed with the hand skeleton drawn on it, and the image display.
Keys, with a window focused:

| keys | action |
|---|---|
| 1 / 2 | smile ratio easier / harder |
| 3 / 4 | smile corner lift easier / harder |
| 5 / 6 | finger-extension strictness looser / stricter |
| w / s | camera window bigger / smaller |
| a / f | image window bigger / smaller |
| r | reset window sizes |
| d | toggle the debug overlay: FPS, detected vs current state, live thresholds |
| q | quit |

## Images

No images ship with the repo: image files are gitignored, so on a fresh clone every state shows a
labelled black placeholder instead. To use your own, put image files in the project directory and
point the entries of `IMAGE_PATHS` in `config.py` at them. They are resized automatically.

`pointing` is detected but has no `IMAGE_PATHS` entry, so while you point the display window keeps
showing the previous image.

## Configuration

Everything tunable lives in `config.py`: the detection thresholds, the hold-frames and minimum
interval for state changes, camera index and capture resolution, window sizes, and the MediaPipe
settings (up to 2 hands, 1 face, 0.7 detection and tracking confidence for both models).

## Limitations

- The expression rules are threshold heuristics tuned by eye. They are sensitive to lighting,
  camera angle and face shape, which is what the sensitivity keys are for.
- `hands_up` triggers on one raised hand, not two: any hand high enough in the frame counts.
- Only one face is tracked, so this is a single-person app.
- The wink rule compares the two eyes against each other, so a head tilt or partial occlusion can
  trigger it.

## Credits

Built on [MediaPipe](https://github.com/google-ai-edge/mediapipe) and [OpenCV](https://opencv.org/).