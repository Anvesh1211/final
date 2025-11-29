# Tesseract OCR Installation Script for Windows
# Run this script as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Tesseract OCR Installation Helper" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Chocolatey is installed
$chocoInstalled = Get-Command choco -ErrorAction SilentlyContinue

if ($chocoInstalled) {
    Write-Host "✓ Chocolatey detected" -ForegroundColor Green
    Write-Host ""
    Write-Host "Installing Tesseract OCR via Chocolatey..." -ForegroundColor Yellow
    
    try {
        choco install tesseract -y
        Write-Host ""
        Write-Host "✓ Tesseract OCR installed successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Please restart your backend server for changes to take effect." -ForegroundColor Yellow
    } catch {
        Write-Host "✗ Installation failed. Please install manually." -ForegroundColor Red
        Write-Host ""
        Write-Host "Manual installation:" -ForegroundColor Yellow
        Write-Host "1. Download from: https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor White
        Write-Host "2. Run the installer" -ForegroundColor White
        Write-Host "3. Make sure 'Add to PATH' is checked" -ForegroundColor White
    }
} else {
    Write-Host "Chocolatey not found. Manual installation required." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Option 1: Install Chocolatey first" -ForegroundColor Cyan
    Write-Host "  Run PowerShell as Administrator, then:" -ForegroundColor White
    Write-Host "  Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Option 2: Manual Installation" -ForegroundColor Cyan
    Write-Host "  1. Download Tesseract installer:" -ForegroundColor White
    Write-Host "     https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor Blue
    Write-Host "  2. Run the installer" -ForegroundColor White
    Write-Host "  3. Make sure 'Add to PATH' is checked during installation" -ForegroundColor White
    Write-Host "  4. Restart your terminal/IDE" -ForegroundColor White
    Write-Host ""
    Write-Host "After installation, verify with:" -ForegroundColor Yellow
    Write-Host "  tesseract --version" -ForegroundColor White
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

