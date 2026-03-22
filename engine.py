import os
import asyncio
import io
from PIL import Image
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.graphics.imaging import BitmapDecoder
from winrt.windows.storage.streams import InMemoryRandomAccessStream, DataWriter

# Singleton
_engine = None

def get_engine():
    global _engine
    if _engine is None:
        # Cargamos el motor basado en el idioma del usuario
        _engine = OcrEngine.try_create_from_user_profile_languages()
        if _engine is None:
            raise Exception("No se pudo crear el motor OCR de Windows.")
    return _engine

async def process_ocr_native(image_path):
    if not os.path.exists(image_path): return ""

    try:
        # 1. Preparar la imagen
        img = Image.open(image_path).convert("RGBA")
        byte_io = io.BytesIO()
        img.save(byte_io, format='PNG')
        img_bytes = byte_io.getvalue()

        # 2. Flujo de Windows
        stream = InMemoryRandomAccessStream()
        writer = DataWriter(stream)
        writer.write_bytes(img_bytes)
        await writer.store_async()
        await writer.flush_async()
        stream.seek(0)

        # 3. Decodificar
        decoder = await BitmapDecoder.create_async(stream)
        software_bitmap = await decoder.get_software_bitmap_async()
        
        engine = get_engine()
        result = await engine.recognize_async(software_bitmap)
        
        # 4. RECONSTRUCCIÓN CON FORMATO (Línea por línea)
        # En lugar de usar result.text, iteramos por las líneas detectadas
        lineas_texto = []
        for line in result.lines:
            lineas_texto.append(line.text)
        
        # Unimos las líneas con saltos de línea reales
        return "\n".join(lineas_texto)
        
    except Exception as e:
        return f"Error OCR Windows: {str(e)}"

def extract_text_from_image(image_path):
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(process_ocr_native(image_path))
    except Exception as e:
        return f"Error en puente asíncrono: {e}"

if __name__ == "__main__":
    # Test directo
    if os.path.exists("snip.png"):
        print(extract_text_from_image("snip.png"))
