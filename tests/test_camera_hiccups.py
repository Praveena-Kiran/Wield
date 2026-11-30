"""A webcam that drops a few frames shouldn't stop the studio."""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import QObject
    from backend.gestures import gesture_worker as gw
except ImportError:  # CI's tests job has no Qt / OpenCV
    gw = None


class FakeCamera:
    def __init__(self, results):
        self.results = list(results)
        self.released = False

    def read(self):
        if self.results:
            return self.results.pop(0)
        return False, None

    def release(self):
        self.released = True


def worker_with(camera, reopen_to=None):
    w = gw.GestureWorker.__new__(gw.GestureWorker)
    QObject.__init__(w)
    w._stop_requested = False
    w._camera = camera
    w._open_camera = lambda: reopen_to
    return w


@unittest.skipIf(gw is None, "PySide6 / OpenCV not installed")
class HiccupTests(unittest.TestCase):

    def setUp(self):
        self._sleep = gw.time.sleep
        gw.time.sleep = lambda s: None

    def tearDown(self):
        gw.time.sleep = self._sleep

    def test_a_few_dropped_frames_are_skipped(self):
        cam = FakeCamera([(False, None)] * 5 + [(True, "frame")])
        self.assertEqual(worker_with(cam)._read_frame(), "frame")
        self.assertFalse(cam.released)

    def test_a_stuck_camera_is_opened_again(self):
        stuck = FakeCamera([])
        fresh = FakeCamera([(True, "frame")])
        w = worker_with(stuck, reopen_to=fresh)
        self.assertEqual(w._read_frame(), "frame")
        self.assertTrue(stuck.released)
        self.assertIs(w._camera, fresh)

    def test_gives_up_when_the_camera_is_really_gone(self):
        self.assertIsNone(worker_with(FakeCamera([]), reopen_to=None)._read_frame())
        self.assertIsNone(worker_with(FakeCamera([]), reopen_to=FakeCamera([]))._read_frame())


if __name__ == "__main__":
    unittest.main()
