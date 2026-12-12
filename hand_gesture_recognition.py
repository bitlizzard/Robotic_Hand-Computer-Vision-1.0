import cv2
import mediapipe as mp
import time

# MediaPipe Tasks
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# Model location
MODEL_PATH = "hand_landmarker.task"

# Hand connections
CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

# Recognize simple gestures
def recognize_gesture(lm):

    # Finger tips and their lower joints
    fingers = [
        (8, 6),    # Index
        (12, 10),  # Middle
        (16, 14),  # Ring
        (20, 18)   # Pinky
    ]

    extended = [
        lm[tip].y < lm[joint].y
        for tip, joint in fingers
    ]

    thumb_up = lm[4].y < lm[3].y

    if all(extended):
        return "OPEN PALM"

    if not any(extended) and thumb_up:
        return "THUMBS UP"

    if not any(extended):
        return "FIST"

    if extended[0] and not extended[1] and not extended[2] and extended[3]:
        return "ROCK ON"

    if extended[0] and extended[1] and not extended[2] and not extended[3]:
        return "PEACE SIGN"

    if not extended[0] and extended[1] and not extended[2] and not extended[3]:
        return "MIDDLE FINGER"

    if extended[0] and not any(extended[1:]):
        return "POINTING"

    return "UNKNOWN"

# Configure MediaPipe

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

# Start webcam

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Could not open webcam")

start_time = time.monotonic()

with HandLandmarker.create_from_options(options) as landmarker:

    while True:
        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = int(
            (time.monotonic() - start_time) * 1000
        )

        results = landmarker.detect_for_video(
            mp_image,
            timestamp
        )

        if results.hand_landmarks:

            for hand in results.hand_landmarks:

                h, w, _ = frame.shape

                # Draw hand connections
                for a, b in CONNECTIONS:
                    x1 = int(hand[a].x * w)
                    y1 = int(hand[a].y * h)
                    x2 = int(hand[b].x * w)
                    y2 = int(hand[b].y * h)

                    cv2.line(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                # Draw landmarks
                for point in hand:
                    x = int(point.x * w)
                    y = int(point.y * h)

                    cv2.circle(
                        frame,
                        (x, y),
                        5,
                        (0, 0, 255),
                        -1
                    )

                # Recognize gesture
                gesture = recognize_gesture(hand)

                cv2.putText(
                    frame,
                    gesture,
                    (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.3,
                    (100, 255, 255),
                    2,
                    cv2.LINE_AA
                )

        cv2.imshow("Hand Gesture Recognition", frame)

        # Press Q to quit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

camera.release()
cv2.destroyAllWindows()
