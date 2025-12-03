"""Run the server and test the fixes"""
import os
import sys
import time
import subprocess
import threading

def run_server():
    """Run the FastAPI server"""
    print("Starting server...")
    server_process = subprocess.Popen(
        ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    # Wait for server to start
    time.sleep(5)
    return server_process

def create_test_image():
    """Create a test image for OCR"""
    print("Creating test image...")
    subprocess.run([sys.executable, "create_test_image.py"], check=True)

def run_tests():
    """Run the test script"""
    print("Running tests...")
    subprocess.run([sys.executable, "test_fixes.py"], check=True)

def main():
    """Main function"""
    # Create test image
    create_test_image()
    
    # Start server
    server_process = run_server()
    
    try:
        # Run tests
        run_tests()
    finally:
        # Stop server
        print("Stopping server...")
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    main()
