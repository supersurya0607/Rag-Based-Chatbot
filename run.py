import os
import sys
import subprocess
import time

def run_backend():
    print("[+] Starting FastAPI Backend Server on http://localhost:8000 ...")
    cmd = [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
    return subprocess.Popen(cmd)

def run_frontend():
    print("[+] Starting Streamlit Frontend App on http://localhost:8501 ...")
    cmd = [sys.executable, "-m", "streamlit", "run", "frontend/app.py"]
    return subprocess.Popen(cmd)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    
    processes = []
    try:
        if mode in ["backend", "all"]:
            processes.append(run_backend())
            time.sleep(2)
        if mode in ["frontend", "all"]:
            processes.append(run_frontend())

        print("Services launched. Press Ctrl+C to stop.")
        for p in processes:
            p.wait()
    except KeyboardInterrupt:
        print("\nStopping services...")
        for p in processes:
            p.terminate()
        sys.exit(0)
