"""Start the PowerSage backend server with all fixes applied"""
import os
import sys
import subprocess
import time

def run_migration():
    """Run the database migration"""
    print("Running database migration...")
    subprocess.run([sys.executable, "migrate_db.py"], check=True)

def start_server():
    """Start the FastAPI server"""
    print("Starting server...")
    server_process = subprocess.Popen(
        ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    # Wait for server to start
    time.sleep(2)
    
    # Print server URL
    print("\n" + "=" * 50)
    print("PowerSage server running at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("=" * 50 + "\n")
    
    try:
        # Print server logs
        while True:
            line = server_process.stdout.readline()
            if not line:
                break
            print(line.strip())
    except KeyboardInterrupt:
        print("Stopping server...")
        server_process.terminate()
        server_process.wait()

def main():
    """Main function"""
    # Run migration
    run_migration()
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
