"""
Install dependencies for enhanced report generation
"""
import sys
import subprocess
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def install_package(package):
    """Install a Python package"""
    logger.info(f"Installing {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        logger.info(f"Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install {package}: {e}")
        return False

def main():
    """Install all required report dependencies"""
    logger.info("Installing report dependencies for PowerSage...")
    
    # List of required packages
    packages = [
        "reportlab",
        "pillow",
        "numpy",
        "matplotlib"
    ]
    
    # Install packages
    success = True
    for package in packages:
        if not install_package(package):
            success = False
    
    if success:
        logger.info("All report dependencies installed successfully")
    else:
        logger.error("Failed to install some report dependencies")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
