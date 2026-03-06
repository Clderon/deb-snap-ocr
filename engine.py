import easyocr
import sys
import os

# Configuracion del entorno para que EasyOCR no busque la GPU de forma agresiva
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

def extract_text_from_image(image_path):
    """
    Funcion principal que carga el modelo y procesa la imagen.
    """
    # Mensaje de control enviado al canal de error (stderr) para que el main.py sepa que el proceso arrancó.
    print(f"Iniciando lectura de: {image_path}", file=sys.stderr)
    
    if not os.path.exists(image_path):
        return "Error: El archivo snip.png no existe en la carpeta actual."

    try:
        # Inicializacion del lector dentro de la funcion (CPU Mode)
        reader = easyocr.Reader(['en', 'es'], gpu=False, verbose=False)
        
        # Procesamiento de la imagen
        results = reader.readtext(image_path, detail=0)
        
        # Si no hay resultados, devolvemos un aviso
        if not results:
            return ""
            
        return " ".join(results)

    except Exception as e:
        return f"Error en el motor OCR: {str(e)}"

if __name__ == "__main__":
    # Determinamos qué imagen procesar (por argumento o por defecto)
    target_image = sys.argv[1] if len(sys.argv) > 1 else "snip.png"
    
    # Ejecutamos la extracción
    resultado = extract_text_from_image(target_image)
    
    # Imprimimos el resultado final. 
    # El flush=True es VITAL para que el main.py reciba el texto al instante.
    print(resultado, flush=True)