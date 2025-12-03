"""
Install ML dependencies for PowerSage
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
    """Install all required ML dependencies"""
    logger.info("Installing ML dependencies for PowerSage...")
    
    # List of required packages
    packages = [
        "nltk",
        "spacy",
        "scikit-learn",
        "opencv-python",
        "numpy",
        "pandas"
    ]
    
    # Install packages
    success = True
    for package in packages:
        if not install_package(package):
            success = False
    
    # Install spaCy model
    if success:
        logger.info("Installing spaCy English model...")
        try:
            subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
            logger.info("Successfully installed spaCy English model")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to install spaCy English model: {e}")
            success = False
    
    if success:
        logger.info("All ML dependencies installed successfully")
    else:
        logger.error("Failed to install some ML dependencies")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
