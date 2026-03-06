import os
import sys
import subprocess
import keyboard
import pyperclip
import time
import signal
from queue import Queue
from selector import AreaSelector
from PyQt6.QtWidgets import QApplication

trigger_queue = Queue()

# Forzar salida con el Ctrl+C
def salir_limpiamente(signum, frame):
    os._exit(0)
signal.signal(signal.SIGINT, salir_limpiamente)

def on_hotkey_pressed():
    trigger_queue.put(True)

def ejecutar_flujo_completo():
    print("\nSelector activo...")
    
    # Creacion de la app para el selector
    app = QApplication.instance() or QApplication(sys.argv)
    
    selector = AreaSelector()
    selector.show()
    # Detencion de la app hasta que el selector llama a quit()
    app.exec() 
    
    # Eliminacion del selector de memoria para liberar recursos
    del selector

    if os.path.exists("snip.png"):
        print("[...] Imagen capturada. Iniciando OCR...")
        try:
            # Ejecucion del motor de IA con un tiempo de espera para que no se cuelgue para siempre
            resultado = subprocess.run(
                [sys.executable, "engine.py", "snip.png"],
                capture_output=True,
                text=True,
                encoding='cp1252',
                errors='replace',
                shell=True,
                # Timeout de 30 segundos para que no se cuelgue para siempre
                timeout=30 
            )
            
            texto = resultado.stdout.strip()
            if texto:
                print(f"\nTexto detectado:\n{texto}\n")
                pyperclip.copy(texto)
            else:
                print("El motor no devolvió texto.")
                if resultado.stderr: print(f"DEBUG: {resultado.stderr}")
        except subprocess.TimeoutExpired:
            print("Error: El motor de IA tardó demasiado.")
        except Exception as e:
            print(f"Error crítico: {e}")
    else:
        print("No se encontró la imagen 'snip.png'.")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== DevSnap OCR ===")
    print("Atajo: CTRL + ALT + J")
    print("Salir: CTRL + C")
    
    keyboard.add_hotkey('ctrl+alt+j', on_hotkey_pressed)
    
    while True:
        if not trigger_queue.empty():
            trigger_queue.get()
            ejecutar_flujo_completo()
        time.sleep(0.1)

if __name__ == "__main__":
    main()