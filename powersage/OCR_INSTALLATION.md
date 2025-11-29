# Tesseract OCR Installation Guide

## Why is OCR needed?

The bill upload feature uses Tesseract OCR to extract text from electricity bill images/PDFs. If Tesseract is not installed, you'll see an error when uploading bills.

## Installation for Windows

### Option 1: Using Chocolatey (Recommended)

```powershell
# Install Chocolatey if you don't have it
# Run PowerShell as Administrator, then:
choco install tesseract
```

### Option 2: Manual Installation

1. Download Tesseract installer from:
   - **Official**: https://github.com/UB-Mannheim/tesseract/wiki
   - Direct link: https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.3.20231005.exe

2. Run the installer:
   - Install to default location: `C:\Program Files\Tesseract-OCR`
   - Make sure to check "Add to PATH" during installation

3. Verify installation:
   ```powershell
   tesseract --version
   ```

4. If not in PATH, add manually:
   - Add `C:\Program Files\Tesseract-OCR` to your system PATH
   - Restart your terminal/IDE

### Option 3: Using Python Package (Alternative)

If you can't install Tesseract system-wide, you can use a Python wrapper, but this is less reliable:

```bash
pip install pytesseract
# Note: You still need Tesseract binaries installed
```

## After Installation

1. **Restart your backend server**:
   ```bash
   cd powersage/backend
   uvicorn app.main:app --reload
   ```

2. **Test OCR**:
   - Try uploading a bill again
   - Or use the Manual Entry tab if OCR is still not working

## Troubleshooting

### "Tesseract not found" error

1. Check if Tesseract is in PATH:
   ```powershell
   tesseract --version
   ```

2. If command not found:
   - Reinstall Tesseract
   - Make sure "Add to PATH" is checked
   - Restart terminal/IDE

3. If still not working:
   - Manually add to PATH:
     - System Properties → Environment Variables
     - Add `C:\Program Files\Tesseract-OCR` to PATH
     - Restart everything

### OCR extracts no data

- Ensure bill image is clear and readable
- Try a higher resolution image
- Use Manual Entry as fallback

## Alternative: Use Manual Entry

If you can't install Tesseract or it's not working:

1. Click the **"Manual Entry"** tab in the app
2. Enter your consumption data manually:
   - Monthly/Annual kWh consumption
   - Tariff rate
   - Location details
3. Get the same solar estimation results!

---

**Note**: OCR is optional. The app works perfectly fine with Manual Entry mode.

