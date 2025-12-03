"""
Run the PowerSage server with all the OCR fixes applied
"""
import os
import sys
import time
import logging
import subprocess
import threading
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def run_server():
    """Run the FastAPI server"""
    logger.info("Starting PowerSage server...")
    
    try:
        # Run the server
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        # Log server output
        for line in process.stdout:
            print(line, end='')
            
        process.wait()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Error running server: {e}")

def run_test():
    """Run the test script after a delay"""
    logger.info("Waiting for server to start...")
    time.sleep(5)  # Wait for the server to start
    
    logger.info("Running test script...")
    try:
        # Run the test script
        result = subprocess.run(
            [sys.executable, "test_complete_flow.py"],
            check=True,
            capture_output=True,
            text=True
        )
        logger.info(f"Test script output:\n{result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Test script failed with exit code {e.returncode}")
        logger.error(f"Output: {e.stdout}")
        logger.error(f"Error: {e.stderr}")
        return False

def main():
    """Main function"""
    logger.info("=== PowerSage Server with Fixed OCR ===")
    
    # Start the server in a separate thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Run the test
    success = run_test()
    
    if success:
        logger.info("Server is running with all OCR fixes applied")
        logger.info("Press Ctrl+C to stop the server")
        
        try:
            # Keep the main thread alive
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Server stopped by user")
    else:
        logger.error("Test failed, please check the logs")
        sys.exit(1)

if __name__ == "__main__":
    main()
