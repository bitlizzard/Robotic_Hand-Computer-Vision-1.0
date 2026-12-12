# Robotic_Hand-Computer-Vision-1.0
 Hand Gesture Recognition

A real-time hand gesture recognition program written in Python. It uses your webcam, Google's MediaPipe Hand Landmarker and OpenCV. The program finds your hand in each video frame, tracks 21 points on it (wrist, knuckles, joints and fingertips), draws a skeleton of the hand over the live image and recognises simple gestures such as an open palm, a fist, a thumbs up or a peace sign. The recognised gesture appears on screen as you make it.

---

## Table of Contents

- [Features](#features)
- [Supported Gestures](#supported-gestures)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Installation and Usage](#installation-and-usage)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
---

## Features

- **Real-time hand tracking.** Each webcam frame goes through MediaPipe's Hand Landmarker model, which finds 21 landmarks on the hand with good accuracy on an ordinary laptop CPU.
- **Hand skeleton overlay.** The landmarks are drawn as red dots and joined by green lines along the fingers and palm, so you can see exactly what the model is tracking.
- **Rule-based gesture recognition.** Gestures are worked out from simple geometric rules about which fingers are extended. No extra training data or machine learning model is needed, and adding a new gesture takes only a few lines of code.
- **Mirrored view.** The camera image is flipped horizontally so it behaves like a mirror. Moving your hand to the right moves it to the right on screen.
- **Video-mode tracking.** MediaPipe runs in `VIDEO` mode, which uses each frame's timestamp to follow the hand from one frame to the next. This is smoother and faster than detecting the hand from scratch every frame.
- **Adjustable confidence thresholds.** Detection, presence and tracking confidence can each be tuned to trade sensitivity against false detections.

---

## Supported Gestures

The program decides which of the four fingers (index, middle, ring and little finger) are extended, plus whether the thumb points up, and matches the result against these rules in order:

| Gesture | Label shown | Fingers extended |
|---|---|---|
| Open palm | `OPEN PALM` | Index, middle, ring and little finger |
| Thumbs up | `THUMBS UP` | Only the thumb, pointing up |
| Fist | `FIST` | None |
| Horns / rock sign | `ROCK ON` | Index and little finger |
| Peace sign | `PEACE SIGN` | Index and middle finger |
| Middle finger | `MIDDLE FINGER` | Only the middle finger |
| Pointing | `POINTING` | Only the index finger |
| Anything else | `UNKNOWN` | Any other combination |

The rules are checked from top to bottom and the first one that matches wins. For example, an open palm is checked before anything else, so all four fingers extended always shows `OPEN PALM`.

---

## How It Works

**1. Setting up the model.** At start-up the program loads the MediaPipe Hand Landmarker model from `hand_landmarker.task`. It sets it to `VIDEO` mode, tracking one hand, with all confidence thresholds at 0.5. It then opens the default webcam and stops with an error if no camera is found.

**2. Capturing frames.** In the main loop, each frame from the webcam is flipped horizontally for the mirror effect. OpenCV gives frames in BGR colour order but MediaPipe expects RGB, so the frame is converted and wrapped in a MediaPipe `Image`.

**3. Detecting the hand.** The frame is passed to `detect_for_video()` together with a timestamp in milliseconds. The timestamp comes from `time.monotonic()`, which only ever counts upwards, as MediaPipe requires in video mode. If a hand is found, the result contains 21 landmarks. Each one has `x` and `y` coordinates between 0 and 1, measured as a fraction of the image width and height.

**4. Drawing the skeleton.** The landmark coordinates are multiplied by the frame's width and height to get pixel positions. A green line is drawn for each pair in the `CONNECTIONS` list, which describes how the joints of each finger connect to the wrist and palm. A red dot is drawn on every landmark.

**5. Recognising the gesture.** `recognize_gesture()` checks each finger by comparing the height of its tip with the height of the joint two steps below it. In image coordinates, `y` gets larger further down the picture, so a fingertip with a **smaller** `y` than its joint is higher up, which means the finger is extended. The thumb is checked the same way using its tip (landmark 4) and the joint below it (landmark 3). The resulting pattern of extended fingers is matched against the rules in [Supported Gestures](#supported-gestures).

**6. Showing the result.** The gesture name is written in the top-left corner of the frame, and the frame is shown in a window called **Hand Gesture Recognition**. The loop repeats until you press **Q**. Then the camera is released and the window is closed.

### Landmark reference

| Landmark | Point on the hand |
|---|---|
| 0 | Wrist |
| 1–4 | Thumb, from the base to the tip (4) |
| 5–8 | Index finger, from the knuckle to the tip (8) |
| 9–12 | Middle finger, from the knuckle to the tip (12) |
| 13–16 | Ring finger, from the knuckle to the tip (16) |
| 17–20 | Little finger, from the knuckle to the tip (20) |

---

## Requirements

- **Python 3** in a version that MediaPipe supports. Check the [MediaPipe page on PyPI](https://pypi.org/project/mediapipe/) for the current list. Very new Python releases are often not supported straight away.
- **A webcam.** A built-in laptop camera works fine.
- **Python packages:**

| Package | Purpose |
|---|---|
| `mediapipe` | Hand detection and landmark tracking |
| `opencv-python` | Webcam access, image processing, drawing and the display window |

- **The model file `hand_landmarker.task`.** MediaPipe doesn't install this automatically. See step 3 below.

---

## Installation and Usage

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>
   ```

2. **Install the packages.** Using a virtual environment is recommended:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS / Linux:
   source venv/bin/activate

   pip install mediapipe opencv-python
   ```

3. **Download the model.** Get `hand_landmarker.task` from the [MediaPipe Hand Landmarker page](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker#models) or straight from [this link](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task). Save it in the **same folder** as the script.

4. **Run the program**
   ```bash
   python hand_gesture_recognition.py
   ```

5. **Use it.** Hold your hand up in front of the camera with your palm facing it and your fingers pointing up. Try the gestures in the table above. Press **Q** with the video window selected to quit.

---

## Configuration

These values can be changed directly in the script:

| Setting | Default | Description |
|---|---|---|
| `MODEL_PATH` | `"hand_landmarker.task"` | Path to the model file |
| `num_hands` | `1` | Maximum number of hands to track at once |
| `min_hand_detection_confidence` | `0.5` | How confident the model must be to report a new hand. Raise it to reduce false detections, lower it if your hand isn't picked up |
| `min_hand_presence_confidence` | `0.5` | How confident the model must be that a tracked hand is still there |
| `min_tracking_confidence` | `0.5` | How confident tracking must be before the model detects the hand from scratch again |
| `cv2.VideoCapture(0)` | Camera `0` | Camera index. Try `1` or `2` if you have more than one camera |

### Adding a new gesture

Add a new rule to `recognize_gesture()` before the final `return "UNKNOWN"`. The list `extended` holds `True` or `False` for the index, middle, ring and little finger, in that order. For example, to recognise three fingers (index, middle and ring):

```python
if extended[0] and extended[1] and extended[2] and not extended[3]:
    return "THREE"
```

Rules are checked from top to bottom, so put more specific gestures above more general ones.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `RuntimeError: Could not open webcam` | Camera in use or wrong index | Close other apps that use the camera (Zoom, Teams, browser tabs). Try `cv2.VideoCapture(1)`. On macOS, allow camera access for your terminal or editor in **System Settings → Privacy & Security → Camera**. |
| Error that the model file can't be found | `hand_landmarker.task` is missing or in the wrong folder | Download the model (see [Installation and Usage](#installation-and-usage)) and put it next to the script, or set `MODEL_PATH` to its full path. Run the script from inside that folder. |
| `AttributeError: module 'mediapipe' has no attribute 'tasks'` | Old MediaPipe version | Update with `pip install --upgrade mediapipe`. |
| `pip install mediapipe` fails | Python version not supported | Install a Python version that MediaPipe supports and create the virtual environment with it. |
| The hand isn't detected | Poor lighting or the hand is too far away | Use even lighting, avoid a bright window behind you and hold your hand about 30–80 cm from the camera. |
| The wrong gesture shows | Hand tilted or sideways | The rules assume the hand is upright with fingers pointing up. See [Limitations](#limitations). |
| Pressing Q does nothing | Terminal window has focus | Click the video window first, then press Q. |

---

## Limitations

- **The hand must be upright.** A finger counts as extended when its tip is higher in the image than its joint. If the hand is turned sideways or upside down, the finger states are read wrongly.
- **Simple thumb check.** The thumb is only checked for pointing up, not sideways. A fist with the thumb resting on top can sometimes be read as a thumbs up.
- **One hand at a time.** `num_hands` is set to 1. If you raise it, every hand's label is drawn in the same place and the labels overlap.
- **Fixed rules.** The gestures are hand-written rules, not a trained classifier, so they work best for clear, deliberate hand shapes.

---

## Contributing

Contributions, bug reports and suggestions are welcome.



If you find a bug, please open an issue. Include your operating system, Python version, MediaPipe version and the full error message.

