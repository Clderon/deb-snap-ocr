import easyocr
import sys
import os
from PIL import Image, ImageOps, ImageEnhance

# Forzar el uso de CPU para estabilidad
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

def calibrar_imagen(image_path):
    try:
        # Abrimos la imagen original
        img = Image.open(image_path).convert('L')
        
        # 1. Invertir colores (Indispensable para consolas)
        img = ImageOps.invert(img)
        
        # 2. VOLVEMOS A 3X Y LANCZOS (Aquí recuperamos la calidad)
        # La IA necesita bordes suaves, no pixelados.
        w, h = img.size
        img = img.resize((w * 3, h * 3), Image.Resampling.LANCZOS)
        
        # 3. Mejora de contraste moderada
        # No la forcemos tanto para que no aparezca "ruido"
        enhancer_c = ImageEnhance.Contrast(img)
        img = enhancer_c.enhance(1.8)
        
        # 4. Nitidez equilibrada
        enhancer_s = ImageEnhance.Sharpness(img)
        img = enhancer_s.enhance(2.0)
        
        # 5. GUARDAR EN PNG DE ALTA CALIDAD
        # PNG es mejor que JPG porque no tiene "artefactos" de compresión
        img.save(image_path, "PNG", optimize=True)
        return True
        
    except Exception as e:
        print(f"Error en calibracion: {e}", file=sys.stderr)
        return False


def extract_text_from_image(image_path):
    if not os.path.exists(image_path):
        return "Error: No se encontró la imagen snip.png"

    # Paso de Calibración Visual
    calibrar_imagen(image_path)

    try:
        # Cargamos el motor con diccionarios de Inglés y Español
        reader = easyocr.Reader(['en', 'es'], gpu=False, verbose=False)
        
        # Ejecutamos el reconocimiento con ajustes de precisión
        results = reader.readtext(
            image_path, 
            detail=0,
            # Leer línea por línea (ideal para código/logs)
            paragraph=False,   
            
            y_ths = 0.05,        # MUY bajo para que no mezcle líneas verticales
            x_ths = 3.5,         # ALTO para que "salte" los espacios vacíos entre columnas
            width_ths = 1.0,     # Permite agrupar palabras aunque estén muy separadas


            rotation_info=[0],   # No perder tiempo buscando texto rotado
            contrast_ths=0.1,   # Muy sensible a cambios de color
            adjust_contrast=0.8, # Auto-ajuste de brillo
            text_threshold=0.7,   # Filtro de confianza para evitar "ruido"
            low_text=0.4,          # Filtro de confianza para evitar "ruido"
        )
        
        if not results:
            return ""

        texto_final = "\n".join(results)

        # --- LIMPIEZA AVANZADA PARA CONSOLAS ---
        import re

        # 1. Corregir 'typezethernet' o 'interface-namezenp7so'
        # Busca una letra seguida de 'z' y luego más letras (común en asignaciones)
        texto_final = re.sub(r'([a-z])z([a-z])', r'\1=\2', texto_final)

        # 2. Corregir 'id-lan' o 'uuid-f458...' cuando debería ser '='
        # En archivos .nmconnection, después de 'id', 'uuid', 'type', etc., siempre va un '='
        palabras_clave = ['id', 'uuid', 'type', 'interface-name', 'timestamp', 'zone', 'autoconnect-priority']
        for palabra in palabras_clave:
            # Reemplaza 'palabra-' por 'palabra=' (solo si están al inicio de la línea o tras espacio)
            texto_final = re.sub(rf'({palabra})[-z]', r'\1=', texto_final)

        # 3. Limpieza de ruidos comunes
        texto_final = texto_final.replace("interface-name=en", "interface-name=en")
        
        return texto_final
            
    except Exception as e:
        return f"Error en el motor OCR: {str(e)}"

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "snip.png"
    # El flush=True es vital para que main.py reciba el texto sin lag
    print(extract_text_from_image(target), flush=True)