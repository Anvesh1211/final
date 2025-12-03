# OCR Setup Guide for PowerSage

This guide will help you set up OCR (Optical Character Recognition) for PowerSage to process electricity bills.

## Prerequisites

PowerSage requires two main components for OCR:

1. **Tesseract OCR** - For text recognition
2. **Poppler** - For PDF processing

## Installation Instructions

### 1. Tesseract OCR

1. Download Tesseract OCR installer from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run the installer and follow the instructions
3. Make sure to add Tesseract to your PATH during installation
4. Default installation path: `C:\Program Files\Tesseract-OCR`

### 2. Poppler

#### Automatic Installation

Run the provided installer script:

```
python install_poppler.py
```

This will download and install Poppler to `C:\poppler`.

#### Manual Installation

If the automatic installation fails:

1. Download Poppler for Windows from [GitHub](https://github.com/oschwartz10612/poppler-windows/releases/)
2. Extract the ZIP file to `C:\poppler`
3. Add `C:\poppler\Library\bin` to your system PATH

## Verifying Installation

Run the test script to verify that OCR is working correctly:

```
python test_ocr.py
```

## Troubleshooting

If you encounter a 400 Bad Request error when processing bills:

1. Run the fix script:
   ```
   python fix_ocr.py
   ```

2. Check that Tesseract and Poppler are properly installed:
   ```
   where tesseract
   where pdftoppm
   ```

3. Make sure the paths in `app/services/ocr_service.py` are correct:
   - Tesseract path: `C:\Program Files\Tesseract-OCR\tesseract.exe`
   - Poppler path: `C:\poppler\Library\bin` (or your installation path)

4. Restart the server after making changes:
   ```
   python -m uvicorn app.main:app --reload
   ```

## Common Issues

### 1. "OCR service is not available"

This means Tesseract OCR is not properly installed or not in PATH. Reinstall Tesseract and make sure it's added to PATH.

### 2. "PDF processing is not available"

This means Poppler is not properly installed or not in PATH. Run `install_poppler.py` to fix this issue.

### 3. "OCR processing failed to extract data from the bill"

This means the OCR service couldn't extract meaningful data from the bill. Make sure the bill image is clear and contains the required information.

## Support

If you continue to experience issues, please check the logs for more detailed error messages or contact support.
