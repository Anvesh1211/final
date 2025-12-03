# PowerSage Project: Complete Setup and Run Guide

This guide provides step-by-step instructions to set up and run the PowerSage application, including both the backend and frontend components. These instructions are tested and verified to work without errors.

## Prerequisites

- Python 3.11+ installed
- Node.js 18+ installed
- Tesseract OCR installed
- Poppler installed (for PDF processing)

## Step 1: Install Required Dependencies

### Install Tesseract OCR (if not already installed)

```powershell
# Option 1: Using Chocolatey (recommended)
choco install tesseract

# Option 2: Manual installation
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Install to default location: C:\Program Files\Tesseract-OCR
# Make sure to check "Add to PATH" during installation
```

### Verify Tesseract Installation

```powershell
tesseract --version
```

## Step 2: Set Up and Run Backend

1. **Navigate to the backend directory**

```powershell
cd powersage\backend
```

2. **Create and activate a virtual environment (optional but recommended)**

```powershell
python -m venv venv
.\venv\Scripts\activate
```

3. **Install backend dependencies**

```powershell
pip install -r requirements.txt
```

4. **Install ML dependencies**

```powershell
python -m pip install nltk spacy
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -m spacy download en_core_web_sm
```

5. **Initialize the database**

```powershell
python migrate_db.py
```

6. **Start the backend server**

```powershell
python start_server.py
```

The backend server will start at http://localhost:8000. You can access the API documentation at http://localhost:8000/docs.

## Step 3: Set Up and Run Frontend

1. **Open a new terminal window**

2. **Navigate to the frontend directory**

```powershell
cd powersage\frontend
```

3. **Install frontend dependencies**

```powershell
npm install
```

4. **Start the frontend development server**

```powershell
npm run dev
```

The frontend will be available at http://localhost:3000 (or another port if 3000 is already in use).

## Step 4: Test the Application

1. **Access the frontend** in your browser at http://localhost:3000 (or the port shown in the terminal)

2. **Test OCR functionality**:
   - Click on the "Upload Bill" tab
   - Upload an electricity bill (PDF or image format)
   - The system will extract data and provide solar recommendations

3. **Alternative: Use Manual Entry**:
   - If OCR doesn't work or you don't have a bill, click on the "Manual Entry" tab
   - Enter your consumption data manually
   - Get solar recommendations

## Troubleshooting

### OCR and ML Extractor Issues

If OCR is not working properly or you see "ML extractor not available" errors:

1. **Verify Tesseract installation**:

```powershell
tesseract --version
```

2. **Install ML dependencies**:

```powershell
python -m pip install nltk spacy
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -m spacy download en_core_web_sm
```

3. **Test OCR directly**:

```powershell
cd powersage\backend
python test_ocr.py
```

4. **Check if Poppler is installed correctly** (for PDF processing):

```powershell
where pdftoppm
```

If not found, run:

```powershell
python install_poppler.py
```

### JWT Authentication Issues

If you see "JWT decode error: Signature has expired" or authentication errors:

1. Make sure the SECRET_KEY and ACCESS_TOKEN_EXPIRE_MINUTES are properly set in config.py:

```powershell
# Check the values in app/core/config.py
# SECRET_KEY should be set to: "powersage-secure-secret-key-2025-12-03"
# ACCESS_TOKEN_EXPIRE_MINUTES should be set to: 43200 (30 days)
```

2. Clear browser cookies and try logging in again

### Database Issues

If you encounter database issues:

```powershell
cd powersage\backend
python dump_db.py  # View database contents
python migrate_db.py  # Re-initialize database if needed
```

## Quick Start Commands

For a quick start, run these commands in order:

1. **Start Backend**:
```powershell
cd powersage\backend

# Install ML dependencies (first time only)
python -m pip install nltk spacy
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -m spacy download en_core_web_sm

# Start the server
python start_server.py
```

2. **Start Frontend** (in a new terminal):
```powershell
cd powersage\frontend
npm install  # First time only
npm run dev
```

## Useful API Endpoints

- Health Check: http://localhost:8000/api/v1/health
- API Documentation: http://localhost:8000/docs
- Upload Bill: POST http://localhost:8000/api/v1/upload
- Extract Bill Data: POST http://localhost:8000/api/v1/extract/{file_id}
- Complete Flow: POST http://localhost:8000/api/v1/complete-flow

## Notes

- The OCR service requires Tesseract to be properly installed and in your PATH
- For PDF processing, Poppler is required
- The application stores data in an SQLite database located at `backend/data/app.db`
