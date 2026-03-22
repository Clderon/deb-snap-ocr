import os
import pytesseract
from PIL import Image, ImageOps, ImageEnhance

# CONFIGURACIÓN DE RUTA: Ajustar según la instalación
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def calibrar_imagen(image_path):
    """Pre-procesamiento ligero diseñado para texto de consola"""
    try:
        # Cargamos en escala de grises
        img = Image.open(image_path).convert('L')
        
        # 1. Invertir colores (Tesseract lee mejor Negro sobre Blanco)
        img = ImageOps.invert(img)
        
        # 2. Re-escalado ligero (Tesseract trabaja mejor a 300 DPI equivalentes)
        w, h = img.size
        # El 2x es el "punto dulce" para capturas de 1080p
        img = img.resize((w * 2, h * 2), Image.Resampling.BICUBIC)
        
        # 3. Mejora de contraste y nitidez para bordes limpios
        img = ImageEnhance.Contrast(img).enhance(2.0)
        img = ImageEnhance.Sharpness(img).enhance(1.5)
        
        return img
    except Exception as e:
        print(f"Error calibracion: {e}")
        return None

def extract_text_from_image(image_path):
    if not os.path.exists(image_path): return ""

    img = calibrar_imagen(image_path)
    if img is None: return "Error en la imagen"

    try:
        # CONFIGURACIÓN TESSERACT: 
        # --psm 6: Asume un bloque de texto uniforme (consola)
        # lang='spa+eng': Detecta ambos idiomas simultáneamente
        config = r'--oem 3 --psm 6'
        
        texto = pytesseract.image_to_string(img, lang='spa+eng', config=config)
        
        # Limpieza básica de caracteres basura
        return texto.strip()
            
    except Exception as e:
        if "is not installed" in str(e):
            return "ERROR: Tesseract no encontrado en Archivos de Programa."
        return f"Error OCR: {str(e)}"

if __name__ == "__main__":
    # Test rápido si se ejecuta directamente
    print(extract_text_from_image("snip.png"))
