import os
import sys
import keyboard
import pyperclip
import time
import signal
from queue import Queue
from PyQt6.QtWidgets import QApplication
from selector import AreaSelector
import engine

# No necesitamos configurar CUDA ni hilos de IA para Tesseract
trigger_queue = Queue()
qt_app = None

def salir_limpiamente(signum, frame):
    os._exit(0)
signal.signal(signal.SIGINT, salir_limpiamente)

def on_hotkey_pressed():
    trigger_queue.put(True)

def ejecutar_flujo_completo():
    print("\n[+] Selector activo...")
    selector = AreaSelector()
    selector.show()
    qt_app.exec() 
    
    selector.close()
    if os.path.exists("snip.png"):
        print("[...] Procesando OCR con Tesseract...")
        try:
            inicio_ocr = time.perf_counter()
            texto = engine.extract_text_from_image("snip.png")
            tiempo_total = time.perf_counter() - inicio_ocr
            
            if texto:
                print(f"\n--- Texto Detectado ({tiempo_total:.2f}s) ---\n{texto}\n")
                pyperclip.copy(texto)
            else:
                print(f"[-] No se detectó texto (Tiempo: {tiempo_total:.2f}s).")
        except Exception as e:
            print(f"Error crítico en OCR: {e}")
    else:
        print("[-] Captura cancelada.")

def main():
    global qt_app
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== DevSnap OCR (Versión Tesseract) ===")
    print("Atajo: CTRL + ALT + J")
    print("Salir: CTRL + C")
    
    # Inicialización única de la aplicación gráfica
    qt_app = QApplication(sys.argv)
    qt_app.setQuitOnLastWindowClosed(False)

    print("[!] Sistema listo y en espera.")
    keyboard.add_hotkey('ctrl+alt+j', on_hotkey_pressed)
    
    while True:
        if not trigger_queue.empty():
            trigger_queue.get()
            ejecutar_flujo_completo()
        time.sleep(0.1)

if __name__ == "__main__":
    main()
