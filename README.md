# 📸 DevSnap OCR

**DevSnap OCR** es una herramienta ligera de escritorio diseñada para desarrolladores que necesitan extraer texto rápidamente de áreas de la pantalla, especialmente útil para copiar errores de consolas en máquinas virtuales (**VirtualBox**, VMware) donde el portapapeles compartido suele fallar.

## Características
- **Captura Selectiva:** Dibuja un área precisa en cualquier parte de tu pantalla.
- **Motor IA Local:** Utiliza `EasyOCR` (PyTorch) para procesar texto sin enviar datos a la nube.
- **Optimizado para Consolas:** Pre-procesamiento de imagen para leer mejor texto claro sobre fondo oscuro.
- **Modo Asíncrono:** No congela tu sistema mientras la IA procesa.

## Instalación

1. Clona el repositorio:
   ```bash
   git clone [https://github.com/TU_USUARIO/dev-snap-ocr.git](https://github.com/TU_USUARIO/dev-snap-ocr.git)

2. Navega hacia la carpeta del proyecto
   ```bash
   cd dev-snap-ocr

3. Crea el entorno virtual
   ```bash
   python -m venv venv
   
4. Instala el entorno virtual
   ```bash
   .\venv\Scripts\activate
   
5. Instala los requerimientos
   ```bash
   pip install -r requirements.txt