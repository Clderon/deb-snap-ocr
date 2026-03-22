# 📸 DevSnap OCR

**DevSnap OCR** is a lightweight, high-performance desktop tool designed for developers who need to extract text quickly from any screen area. It is especially useful for copying error logs from virtual machines (**VMware**, **VirtualBox**) or terminals where the shared clipboard often fails.

## ✨ Key Features
- **Precise Selection:** Draw a selection box over any part of your screen.
- **Tesseract Engine:** Uses the industry-standard Tesseract OCR engine for near-instant text recognition.
- **Optimized for Terminals:** Built-in image pre-processing (inversion, contrast enhancement, and scaling) to handle dark backgrounds perfectly.
- **Fast and Efficient:** Optimized to run on mid-range CPUs (like Intel i5/i7) with minimal RAM usage.
- **Auto-Clipboard:** Detected text is automatically copied to your system clipboard.

## 🚀 Speed Benchmarks (i5 8-Core)
- **OCR Engine Load:** Instant.
- **Small Text Snippets:** < 0.5s.
- **Full Console Logs:** < 1.5s.

## 🛠️ Requirements

1. **Python 3.10+**
2. **Tesseract OCR (System Dependency):**
   - Download the installer from [Tesseract at UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
   - Install it (default path: `C:\Program Files\Tesseract-OCR`).

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/TU_USUARIO/dev-snap-ocr.git
   cd dev-snap-ocr
   ```

2. **Set up Virtual Environment:**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## ⌨️ Usage

1. Run the main script:
   ```bash
   python main.py
   ```
    ```bash
   python -m PyInstaller --onefile --windowed --name "DevSnap_OCR_Pro" --icon="app_icon.ico" --add-data "app_icon.ico;." --collect-all winrt --clean main.py
   ```
2. **Trigger OCR:** Press `CTRL + ALT + J`.
3. **Select Area:** Use your mouse to draw a box over the text you want to copy.
4. **Result:** The text will be printed in your console and copied to your clipboard automatically.

## 📄 License
MIT License. Feel free to use and contribute!


