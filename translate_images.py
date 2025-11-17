import os
import shutil
import sys

from pathlib import Path

try:
    from PIL import Image
except Exception as e:
    print("Pillow is not installed. Run: pip install pillow")
    raise

try:
    import pytesseract
except Exception as e:
    print("pytesseract is not installed. Run: pip install pytesseract")
    raise

try:
    from googletrans import Translator
except Exception as e:
    print("googletrans is not installed. Run: pip install googletrans==4.0.0-rc1")
    raise

try:
    import docx
    from docx import Document
except Exception as e:
    print("python-docx is not installed. Run: pip install python-docx")
    raise


def main():
    base = Path(__file__).resolve().parent
    os.chdir(base)

    # Try to locate tesseract executable if not on PATH
    # Prefer environment variable TESSERACT_CMD if provided
    tesseract_cmd = os.environ.get('TESSERACT_CMD')
    if not tesseract_cmd:
        # try shutil.which
        tesseract_cmd = shutil.which('tesseract')
    if not tesseract_cmd:
        # common Windows install locations
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            str(Path.home() / "AppData" / "Local" / "Programs" / "Tesseract-OCR" / "tesseract.exe"),
        ]
        for p in common_paths:
            if Path(p).exists():
                tesseract_cmd = p
                break

    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        print(f"Using tesseract at: {tesseract_cmd}")
    else:
        print("tesseract executable not found on PATH or common locations.\n"
              "Set the TESSERACT_CMD environment variable or install Tesseract and retry.")

    # Files to process: append translations for 1961..2037
    images = [f"{year}.png" for year in range(1961, 2038)]
    docx_path = base / "orchuulga.docx"
    # Create a timestamped backup to avoid overwriting previous backups
    import time
    timestamp = int(time.time())
    backup_path = base / f"orchuulga_backup_{timestamp}.docx"

    if not docx_path.exists():
        print(f"Error: target document '{docx_path}' not found.")
        sys.exit(1)

    # Create backup
    shutil.copy2(docx_path, backup_path)
    print(f"Created backup: {backup_path}")

    # Initialize translator
    translator = Translator()

    translated_items = []

    for img_name in images:
        img_path = base / img_name
        if not img_path.exists():
            print(f"Warning: image '{img_name}' not found, skipping.")
            continue

        print(f"OCR: {img_name}")
        try:
            text = pytesseract.image_to_string(Image.open(img_path))
        except Exception as e:
            print(f"Error while OCR'ing {img_name}: {e}")
            print("If tesseract is not installed, install it and ensure it's on PATH or set TESSERACT_CMD.")
            sys.exit(1)

        text = text.strip()
        if not text:
            print(f"No text detected in {img_name}.")
            continue

        print(f"Translating {img_name} -> Mongolian...")
        try:
            translated = translator.translate(text, dest='mn').text
        except Exception as e:
            print(f"Translation error: {e}")
            print("Ensure you have network access for the translator or adjust the script to use an offline translator.")
            sys.exit(1)

        translated_items.append((img_name, translated))

    # Open existing document and append translations
    if not translated_items:
        print("No translations produced. Nothing to append.")
        sys.exit(1)

    doc = Document(docx_path)
    for img_name, translated in translated_items:
        year = Path(img_name).stem
        doc.add_heading(year, level=2)
        for para in translated.splitlines():
            if para.strip() == "":
                doc.add_paragraph("")
            else:
                doc.add_paragraph(para)

    # Save updated document (overwrites existing file)
    doc.save(docx_path)
    print(f"Appended translations and saved: {docx_path} (backup at {backup_path})")


if __name__ == '__main__':
    main()
