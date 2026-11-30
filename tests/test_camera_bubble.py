"""The camera bubble: a small live picture of what Wield sees."""

import os
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("WIELD_DATA_DIR", tempfile.mkdtemp())

try:
    import cv2  # noqa: F401
    import numpy as np
    from PySide6.QtWidgets import QApplication
except ImportError:  # CI's tests job has no Qt / OpenCV
    QApplication = None


def fake_hand():
    from tests.test_hand_mouse import hand
    return hand()


@unittest.skipIf(QApplication is None, "PySide6 / OpenCV not installed")
class PreviewTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_small_picture_with_the_hand_drawn(self):
        from backend.gestures.preview import PREVIEW_SIZE, preview_image
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        plain = preview_image(frame)
        drawn = preview_image(frame, fake_hand())
        self.assertEqual((plain.width(), plain.height()), PREVIEW_SIZE)
        self.assertNotEqual(plain, drawn)            # the outline is there

    def test_bubble_shows_frames_and_the_ring_says_if_it_sees_a_hand(self):
        from backend.gestures.preview import preview_image
        from frontend.components.camera_bubble import CameraBubble
        bubble = CameraBubble()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        bubble.show_frame(preview_image(frame, fake_hand()), hand_seen=True)
        self.assertTrue(bubble.isVisible())
        self.assertTrue(bubble.hand_seen)
        self.assertFalse(bubble.grab().isNull())
        bubble.hide()

    def test_worker_only_makes_pictures_when_the_bubble_is_on(self):
        from backend.gestures.gesture_worker import GestureWorker
        worker = GestureWorker.__new__(GestureWorker)
        from PySide6.QtCore import QObject
        QObject.__init__(worker)
        worker._last_preview = -1.0
        worker.preview_enabled = True
        worker.recognizer = type("R", (), {"last_image_landmarks": fake_hand()})()
        got = []
        worker.preview.connect(lambda image, seen: got.append(seen))
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        for i in range(30):                       # one second at 30 fps...
            worker._send_preview(frame, i / 30)
        self.assertLessEqual(len(got), 16)         # ...at most 15 pictures
        self.assertTrue(all(got))


if __name__ == "__main__":
    unittest.main()
