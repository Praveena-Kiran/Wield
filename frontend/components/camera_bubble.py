"""
The camera bubble: a small round window, always on top, showing what
Wield's camera sees with your hand outlined. It answers "can Wield see my
hand?" at a glance, and makes demo videos easy: record your screen and
the bubble shows your hand next to what it's doing.

    bubble = CameraBubble()
    bubble.show_frame(qimage, hand_seen=True)

It never takes the keyboard focus. Drag it anywhere; it remembers where
for as long as Wield runs. Nothing it shows is saved.
"""

from PySide6.QtCore import QPoint, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

SIZE = 190                 # the circle's diameter
RING = 4
MARGIN = 28                # from the screen's corner

RING_HAND = QColor("#4ADE80")              # green: I can see your hand
RING_NO_HAND = QColor(255, 255, 255, 110)  # soft white: looking


class CameraBubble(QWidget):

    def __init__(self):
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFixedSize(SIZE + 2 * RING, SIZE + 2 * RING)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setToolTip("What Wield's camera sees. Drag to move it.")

        self.image = None
        self.hand_seen = False
        self._drag_from = None
        self._placed = False

    def show_frame(self, image, hand_seen=False):
        self.image = image
        self.hand_seen = bool(hand_seen)
        if not self._placed:
            self._place()
        if not self.isVisible():
            self.show()
        self.update()

    def _place(self):
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.move(area.right() - self.width() - MARGIN,
                      area.bottom() - self.height() - MARGIN)
        self._placed = True

    # -----------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        circle = QRectF(RING, RING, SIZE, SIZE)
        clip = QPainterPath()
        clip.addEllipse(circle)

        painter.save()
        painter.setClipPath(clip)
        painter.fillRect(circle, QColor(20, 18, 16))
        if self.image is not None and not self.image.isNull():
            # Cover-fit: fill the circle, crop the sides.
            iw, ih = self.image.width(), self.image.height()
            scale = max(SIZE / iw, SIZE / ih)
            w, h = iw * scale, ih * scale
            target = QRectF(RING + (SIZE - w) / 2, RING + (SIZE - h) / 2, w, h)
            painter.drawImage(target, self.image)
        painter.restore()

        painter.setPen(QPen(RING_HAND if self.hand_seen else RING_NO_HAND, RING))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(circle)
        painter.end()

    # Drag to move ----------------------------------------

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_from = event.globalPosition().toPoint() - self.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        if self._drag_from is not None:
            self.move(event.globalPosition().toPoint() - self._drag_from)

    def mouseReleaseEvent(self, event):
        self._drag_from = None
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def position(self):
        return QPoint(self.pos())
