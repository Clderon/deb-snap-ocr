import sys
import os
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtGui import QPainter, QColor, QPen, QPixmap
from PyQt6.QtCore import Qt, QRect, QPoint

# CALIBRACIÓN DE PANTALLA: Esto evita que la captura salga movida
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

class AreaSelector(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setWindowState(Qt.WindowState.WindowFullScreen)
        self.setWindowOpacity(0.3)
        self.setCursor(Qt.CursorShape.CrossCursor)
        
        self.begin = QPoint()
        self.end = QPoint()
        self.is_selecting = False

    def mousePressEvent(self, event):
        self.begin = event.pos()
        self.end = self.begin
        self.is_selecting = True
        self.update()

    def mouseMoveEvent(self, event):
        self.end = event.pos()
        self.update()

    def mouseReleaseEvent(self, event):
        self.is_selecting = False
        self.capture_area()
        QApplication.instance().quit()
        self.close()

    def paintEvent(self, event):
        if self.is_selecting:
            painter = QPainter(self)
            painter.setPen(QPen(QColor(255, 255, 255), 2))
            painter.setBrush(QColor(255, 255, 255, 50))
            rect = QRect(self.begin, self.end).normalized()
            painter.drawRect(rect)

    def capture_area(self):
        screen = QApplication.primaryScreen()
        # Detectamos el zoom real de Windows (125%, 150%, etc.)
        dpr = screen.devicePixelRatio()
        
        # Capturamos la pantalla completa
        full_screenshot = screen.grabWindow(0)
        
        # Ajustamos el rectángulo de selección al zoom de la pantalla
        rect = QRect(self.begin, self.end).normalized()
        scaled_rect = QRect(
            int(rect.x() * dpr),
            int(rect.y() * dpr),
            int(rect.width() * dpr),
            int(rect.height() * dpr)
        )
        
        # Cortamos y guardamos
        snip = full_screenshot.copy(scaled_rect)
        snip.save("snip.png")
        print("Captura guardada con éxito (DPI Calibrado)")

def start_selector():
    app = QApplication.instance() or QApplication(sys.argv)
    window = AreaSelector()
    window.show()
    app.exec()

if __name__ == "__main__":
    start_selector()