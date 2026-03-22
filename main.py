import os
import sys
import keyboard
import pyperclip
import json
import threading
import winsound
import random
import ctypes
from datetime import datetime
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                             QLabel, QScrollArea, QHBoxLayout, QFrame, QLineEdit)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QByteArray, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtSvgWidgets import QSvgWidget
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
from selector import AreaSelector
import engine

# --- CONFIGURACIÓN DE APP ID (Para que Windows muestre el icono en la barra de tareas) ---
try:
    myappid = 'mycompany.myproduct.subproduct.version' # ID único arbitrario
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except:
    pass

# --- CONFIGURACIÓN DE HISTORIAL ---
HISTORY_FILE = os.path.join(os.environ['APPDATA'], 'DevSnapOCR_history.json')
COLORES_BORDE = ["#E6B904", "#65BA5A", "#EA86C2", "#B07FE0", "#59C0E7"]

def obtener_ruta_icono():
    """Retorna la ruta correcta del icono, manejando el empaquetado de PyInstaller"""
    icon_path = "app_icon.ico"
    if getattr(sys, 'frozen', False):
        icon_path = os.path.join(sys._MEIPASS, "app_icon.ico")
    return icon_path if os.path.exists(icon_path) else None

def guardar_en_historial(texto):
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                history = json.load(f)
        except:
            history = []
    fecha_formateada = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    history.insert(0, {"fecha": fecha_formateada, "texto": texto})
    history = history[:50]
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=4, ensure_ascii=False)


# --- ÍCONOS SVG ---
ICON_COPY = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
  stroke="#aaaaaa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <rect x="9" y="9" width="13" height="13" rx="2"/>
  <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
</svg>"""

ICON_DELETE_CARD = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
  stroke="#aaaaaa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/>
  <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/>
  <line x1="14" y1="11" x2="14" y2="17"/>
</svg>"""

ICON_TRASH_MAIN = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
  stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <polyline points="3 6 5 6 21 6"/>
  <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
  <path d="M10 11v6"/><path d="M14 11v6"/>
  <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
</svg>"""


# --- TARJETA DE HISTORIAL ---
class HistoryCard(QFrame):
    def __init__(self, data, parent_window, parent=None):
        super().__init__(parent)
        self.data = data
        self.parent_window = parent_window
        self.full_text = data['texto']
        self.is_expanded = False
        
        color_aleatorio = random.choice(COLORES_BORDE)

        self.setStyleSheet(f"""
            HistoryCard {{
                background-color: #333333;
                border-top: 2px solid {color_aleatorio};
                border-radius: 6px;
                margin-bottom: 6px;
            }}
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Cabecera clickeable
        self.header_widget = QWidget()
        self.header_widget.setCursor(Qt.CursorShape.PointingHandCursor)
        self.header_widget.mousePressEvent = lambda e: self.toggle_expand()
        
        header_layout = QHBoxLayout(self.header_widget)
        header_layout.setContentsMargins(12, 10, 12, 10)
        header_layout.setSpacing(10)
        
        self.lbl_time = QLabel(data['fecha'])
        self.lbl_time.setStyleSheet(f"color: {color_aleatorio}; font-size: 11px; font-family: 'Consolas';")
        header_layout.addWidget(self.lbl_time)
        header_layout.addStretch()

        self.ico_copy = QSvgWidget()
        self.ico_copy.load(QByteArray(ICON_COPY))
        self.ico_copy.setFixedSize(17, 17)
        self.ico_copy.setToolTip("Copiar")
        self.ico_copy.mousePressEvent = self.evento_copiar
        header_layout.addWidget(self.ico_copy)

        self.ico_delete = QSvgWidget()
        self.ico_delete.load(QByteArray(ICON_DELETE_CARD))
        self.ico_delete.setFixedSize(17, 17)
        self.ico_delete.setToolTip("Eliminar")
        self.ico_delete.mousePressEvent = self.evento_eliminar
        header_layout.addWidget(self.ico_delete)

        self.main_layout.addWidget(self.header_widget)

        # Contenido
        self.content_widget = QWidget()
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(12, 0, 12, 10)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #484848; margin-bottom: 7px;")
        content_layout.addWidget(sep)

        resumen = self.full_text.replace('\n', ' ')[:60] + "..."
        self.lbl_preview = QLabel(resumen)
        self.lbl_preview.setStyleSheet("color: #cccccc; font-size: 13px;")
        self.lbl_preview.mousePressEvent = lambda e: self.toggle_expand()
        content_layout.addWidget(self.lbl_preview)

        self.lbl_full = QLabel(self.full_text)
        self.lbl_full.setWordWrap(True)
        self.lbl_full.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.lbl_full.mousePressEvent = lambda e: self.toggle_expand()
        self.lbl_full.setStyleSheet("color: #dddddd; font-family: 'Consolas'; background-color: #272727; padding: 8px;")
        self.lbl_full.setVisible(False)
        content_layout.addWidget(self.lbl_full)
        
        self.main_layout.addWidget(self.content_widget)

    def evento_copiar(self, event):
        event.accept()
        pyperclip.copy(self.full_text)
        winsound.MessageBeep(winsound.MB_ICONASTERISK)

    def evento_eliminar(self, event):
        event.accept()
        self.parent_window.eliminar_item_especifico(self.data)

    def toggle_expand(self):
        self.is_expanded = not self.is_expanded
        self.lbl_full.setVisible(self.is_expanded)
        self.lbl_preview.setVisible(not self.is_expanded)

    def coincide_busqueda(self, texto):
        return texto.lower() in self.full_text.lower()


# --- VENTANA PRINCIPAL ---
class HistoryWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DevSnap OCR - Historial")
        self.setMinimumSize(420, 620)
        self.setStyleSheet("background-color: #1f1f1f;")
        
        # Asignar icono a la ventana
        icon_path = obtener_ruta_icono()
        if icon_path:
            self.setWindowIcon(QIcon(icon_path))

        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(12)
        
        lbl_title = QLabel("Historial de transcripciones")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet("color: white; font-size: 19px; font-weight: bold; margin-bottom: 5px;")
        outer.addWidget(lbl_title)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Buscar...")
        self.search_box.setStyleSheet("background-color: #2b2b2b; color: #acacac; padding: 8px; border-radius: 6px;")
        self.search_box.textChanged.connect(self.filtrar_tarjetas)
        outer.addWidget(self.search_box)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical { background: #1f1f1f; width: 6px; }
            QScrollBar::handle:vertical { background: #484848; border-radius: 3px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)
        
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_layout.setContentsMargins(0, 0, 5, 0)
        self.scroll.setWidget(self.scroll_content)
        outer.addWidget(self.scroll)

        btn_clear = QWidget()
        btn_clear.setFixedHeight(42)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("background-color: #e74c3c; border-radius: 6px;")
        btn_inner = QHBoxLayout(btn_clear)
        btn_inner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        ico_trash_main = QSvgWidget()
        ico_trash_main.load(QByteArray(ICON_TRASH_MAIN))
        ico_trash_main.setFixedSize(16, 16)
        btn_inner.addWidget(ico_trash_main)
        
        lbl_clear = QLabel("Borrar todo el historial")
        lbl_clear.setStyleSheet("color: white; font-weight: bold; font-size: 13px;")
        btn_inner.addWidget(lbl_clear)
        
        btn_clear.mousePressEvent = lambda e: self.limpiar_historial_completo()
        outer.addWidget(btn_clear)

        self.cards = []

    def cargar_datos(self):
        self.cards = []
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                for item_data in history:
                    card = HistoryCard(item_data, self)
                    self.scroll_layout.addWidget(card)
                    self.cards.append(card)
            except: pass

    def filtrar_tarjetas(self, texto):
        for card in self.cards:
            card.setVisible(card.coincide_busqueda(texto) if texto else True)

    def eliminar_item_especifico(self, item_data):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                nuevo_historial = [i for i in history if not (i['fecha'] == item_data['fecha'] and i['texto'] == item_data['texto'])]
                with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                    json.dump(nuevo_historial, f, indent=4, ensure_ascii=False)
                winsound.MessageBeep(winsound.MB_OK)
                self.cargar_datos()
            except: pass

    def limpiar_historial_completo(self):
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
            self.cargar_datos()


# --- APP ---
class SignalComm(QObject):
    request_capture = pyqtSignal()
    request_history = pyqtSignal()
    update_history_view = pyqtSignal()

class DevSnapApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        
        # Asignar icono global de la aplicación
        icon_path = obtener_ruta_icono()
        if icon_path:
            self.app.setWindowIcon(QIcon(icon_path))

        self.comm = SignalComm()
        self.comm.request_capture.connect(self.ejecutar_captura)
        self.comm.request_history.connect(self.mostrar_historial)
        self.comm.update_history_view.connect(self.actualizar_vista_historial)
        self.history_win = HistoryWindow()
        
        keyboard.add_hotkey('ctrl+alt+j', lambda: self.comm.request_capture.emit())
        threading.Thread(target=self.setup_tray, daemon=True).start()

    def ejecutar_captura(self):
        QTimer.singleShot(0, self._lanzar_selector)

    def _lanzar_selector(self):
        self.selector = AreaSelector()
        self.selector.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.selector.destroyed.connect(self._procesar_captura_finalizada)
        self.selector.show()

    def _procesar_captura_finalizada(self):
        QTimer.singleShot(200, self._correr_ocr)

    def _correr_ocr(self):
        if os.path.exists("snip.png"):
            texto = engine.extract_text_from_image("snip.png")
            if texto and texto.strip():
                pyperclip.copy(texto)
                guardar_en_historial(texto)
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
                self.comm.update_history_view.emit()
            else:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

    def actualizar_vista_historial(self):
        if self.history_win.isVisible():
            self.history_win.cargar_datos()

    def mostrar_historial(self):
        self.history_win.cargar_datos()
        self.history_win.show()
        self.history_win.raise_()
        self.history_win.activateWindow()

    def setup_tray(self):
        icon_path = obtener_ruta_icono()
        
        if icon_path:
            img = Image.open(icon_path)
        else:
            img = Image.new('RGB', (64, 64), color=(0, 120, 215))
            d = ImageDraw.Draw(img)
            d.rectangle([10, 20, 54, 50], fill=(255, 255, 255))

        menu = Menu(
            MenuItem('Capturar', lambda: self.comm.request_capture.emit()),
            MenuItem('Historial', lambda: self.comm.request_history.emit()),
            MenuItem('Salir', self.salir)
        )
        self.icon = Icon("DevSnapOCR", img, "DevSnap OCR", menu)
        self.icon.run()

    def salir(self, icon, item):
        icon.stop()
        os._exit(0)

    def run(self):
        return self.app.exec()

if __name__ == "__main__":
    app_instance = DevSnapApp()
    sys.exit(app_instance.run())
