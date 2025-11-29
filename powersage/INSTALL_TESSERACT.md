# Install Tesseract OCR - Quick Guide

## ✅ Option 1: Using Chocolatey (Fastest - Requires Admin)

1. **Open PowerShell as Administrator:**
   - Press `Windows Key + X`
   - Select "Windows PowerShell (Admin)" or "Terminal (Admin)"

2. **Run this command:**
   ```powershell
   choco install tesseract -y
   ```

3. **Verify installation:**
   ```powershell
   tesseract --version
   ```

4. **Restart your backend server** (if running)

---

## ✅ Option 2: Manual Installation (No Admin Required)

### Step 1: Download Tesseract
- **Direct Download Link:**
  https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.3.20231005.exe

- **Or visit:** https://github.com/UB-Mannheim/tesseract/wiki

### Step 2: Install
1. Run the downloaded installer
2. **IMPORTANT:** During installation, check ✅ **"Add to PATH"** option
3. Install to default location: `C:\Program Files\Tesseract-OCR`

### Step 3: Verify
Open a **new** PowerShell window and run:
```powershell
tesseract --version
```

If you see a version number, it's installed correctly!

### Step 4: Restart Backend
If your backend server is running, restart it:
```powershell
# Stop the current server (Ctrl+C)
# Then restart:
cd powersage\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

---

## 🧪 Test It

After installation, try uploading a bill image again at:
**http://localhost:3000**

The OCR should now work! 🎉

---

## ❓ Troubleshooting

### "tesseract not found" after installation
1. Close and reopen your terminal/IDE
2. Check if Tesseract is in PATH:
   ```powershell
   $env:Path -split ';' | Select-String -Pattern "tesseract"
   ```
3. If not found, manually add to PATH:
   - System Properties → Environment Variables
   - Add: `C:\Program Files\Tesseract-OCR`
   - Restart terminal

### Still not working?
Use **Manual Entry** tab - it works perfectly without OCR! 😊

