"""
Install Poppler for PDF processing in PowerSage
This script will download and install Poppler to enable PDF processing in the OCR service.
"""
import os
import sys
import shutil
import zipfile
import tempfile
import subprocess
from pathlib import Path
import urllib.request

# Configuration
POPPLER_VERSION = "23.08.0"
# Direct link to a known working version
POPPLER_DOWNLOAD_URL = "https://github.com/oschwartz10612/poppler-windows/releases/download/v23.08.0/Release-23.08.0-0.zip"
# Alternative URL if the above doesn't work
ALT_POPPLER_URL = "https://github.com/oschwartz10612/poppler-windows/releases/download/v23.08.0/Release-23.08.0-0.zip"
INSTALL_DIR = Path("C:/poppler")

def download_poppler():
    """Download Poppler from GitHub releases"""
    print(f"Downloading Poppler {POPPLER_VERSION}...")
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "poppler.zip")
    
    try:
        # Try the primary URL first
        try:
            print(f"Trying primary URL: {POPPLER_DOWNLOAD_URL}")
            urllib.request.urlretrieve(POPPLER_DOWNLOAD_URL, zip_path)
        except Exception as e1:
            print(f"Primary URL failed: {e1}")
            print(f"Trying alternative URL: {ALT_POPPLER_URL}")
            urllib.request.urlretrieve(ALT_POPPLER_URL, zip_path)
        
        print(f"Downloaded to {zip_path}")
        return zip_path, temp_dir
    except Exception as e:
        print(f"Error downloading Poppler: {e}")
        return None, temp_dir

def extract_poppler(zip_path):
    """Extract Poppler zip file"""
    print(f"Extracting Poppler to {INSTALL_DIR}...")
    
    # Create installation directory if it doesn't exist
    os.makedirs(INSTALL_DIR, exist_ok=True)
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(INSTALL_DIR)
        print("Extraction completed")
        return True
    except Exception as e:
        print(f"Error extracting Poppler: {e}")
        return False

def add_to_path():
    """Add Poppler bin directory to PATH"""
    bin_path = INSTALL_DIR / "Library" / "bin"
    
    if not bin_path.exists():
        print(f"Error: Poppler bin directory not found at {bin_path}")
        return False
    
    print(f"Adding {bin_path} to PATH...")
    
    try:
        # For the current process
        os.environ["PATH"] = f"{bin_path};{os.environ['PATH']}"
        
        # For future processes (requires admin privileges)
        try:
            subprocess.run(
                ["setx", "PATH", f"{bin_path};%PATH%"],
                check=True,
                capture_output=True,
                text=True
            )
            print("Added to system PATH")
        except subprocess.CalledProcessError as e:
            print(f"Could not add to system PATH (may require admin privileges): {e}")
            print("You may need to manually add the following path to your PATH environment variable:")
            print(f"    {bin_path}")
        
        return True
    except Exception as e:
        print(f"Error adding to PATH: {e}")
        return False

def verify_installation():
    """Verify Poppler installation"""
    print("Verifying Poppler installation...")
    
    try:
        # Check if pdftoppm is available
        bin_path = INSTALL_DIR / "Library" / "bin" / "pdftoppm.exe"
        if bin_path.exists():
            print(f"Found pdftoppm at {bin_path}")
            
            # Update the OCR service configuration
            update_ocr_config(str(INSTALL_DIR / "Library" / "bin"))
            
            return True
        else:
            print(f"Error: pdftoppm not found at {bin_path}")
            return False
    except Exception as e:
        print(f"Error verifying installation: {e}")
        return False

def update_ocr_config(poppler_path):
    """Update the OCR service configuration with the Poppler path"""
    config_file = Path("poppler_config.txt")
    
    try:
        with open(config_file, "w") as f:
            f.write(poppler_path)
        print(f"Updated configuration with Poppler path: {poppler_path}")
        return True
    except Exception as e:
        print(f"Error updating configuration: {e}")
        return False

def main():
    """Main function"""
    print("=== Poppler Installer for PowerSage ===")
    
    # Download Poppler
    zip_path, temp_dir = download_poppler()
    if not zip_path:
        print("Failed to download Poppler")
        return False
    
    try:
        # Extract Poppler
        if not extract_poppler(zip_path):
            print("Failed to extract Poppler")
            return False
        
        # Add to PATH
        add_to_path()
        
        # Verify installation
        if not verify_installation():
            print("Failed to verify Poppler installation")
            return False
        
        print("\n=== Poppler Installation Successful ===")
        print(f"Installed to: {INSTALL_DIR}")
        print("\nYou may need to restart your application for the changes to take effect.")
        return True
    finally:
        # Clean up temporary directory
        try:
            shutil.rmtree(temp_dir)
        except Exception:
            pass

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
