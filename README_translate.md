Instructions to run the OCR+translation script

1) Open a PowerShell terminal.
2) Change to the workspace folder:

```powershell
Set-Location -Path "D:\MB_biydaalt\demul"
```

3) Install dependencies:

```powershell
pip install -r requirements.txt
```

4) Ensure Tesseract OCR is installed on your system and available on PATH.
   - Windows installer: https://github.com/tesseract-ocr/tesseract

5) Run the script:

```powershell
python translate_images.py
```

The script will create `orchuulga_backup.docx` and overwrite `orchuulga.docx` with the translated Mongolian text extracted from `1958.png`, `1959.png`, and `1960.png`.
