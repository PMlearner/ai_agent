import subprocess
import uvicorn
import multiprocessing
import os
import time

def start_fastapi():
    uvicorn.run("backend_main:app", host="0.0.0.0", port=8060, reload=False)

def start_streamlit():
    # Ensure BACKEND_URL is passed to Streamlit
    env = os.environ.copy()
    # env["BACKEND_URL"] = "http://localhost:8060"
    subprocess.run(["streamlit", "run", "frontend_main.py"], env=env)

if __name__ == "__main__":
    # Start FastAPI in a separate process
    backend_process = multiprocessing.Process(target=start_fastapi)
    backend_process.start()

    # Wait a bit to make sure backend is ready
    time.sleep(2)

    # Start Streamlit
    start_streamlit()

    # Wait for frontend to finish (or crash)
    backend_process.join()
