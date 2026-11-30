"""
A small live picture of what Wield's camera sees, with the hand it's
tracking outlined, for the camera bubble (frontend/components/camera_bubble.py).

    image = preview_image(frame, landmarks)     # QImage, about 240 x 180

Made only while the bubble is on, at most PREVIEW_FPS times a second, and
never saved anywhere.
"""

import cv2
from PySide6.QtGui import QImage

PREVIEW_SIZE = (240, 180)
PREVIEW_FPS = 15

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]

LINE = (102, 148, 255)       # Wield's apricot, in BGR
DOT = (255, 255, 255)


def _xy(point, w, h):
    if hasattr(point, "x"):
        return int(point.x * w), int(point.y * h)
    return int(point[0] * w), int(point[1] * h)


def preview_image(frame, landmarks=None, size=PREVIEW_SIZE):
    """A small copy of a (mirrored, BGR) camera frame with the hand drawn on."""

    small = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
    if landmarks is not None and len(landmarks) >= 21:
        w, h = size
        points = [_xy(p, w, h) for p in landmarks]
        for a, b in HAND_CONNECTIONS:
            cv2.line(small, points[a], points[b], LINE, 2, cv2.LINE_AA)
        for p in points:
            cv2.circle(small, p, 3, DOT, -1, cv2.LINE_AA)

    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    h, w, _ = rgb.shape
    # .copy(): detach from the numpy buffer before it crosses threads.
    return QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()
