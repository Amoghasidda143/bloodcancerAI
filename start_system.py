import subprocess
import time
import webbrowser
import threading
import os

def start_api():
    """Start the FastAPI backend"""
    print("Starting FastAPI Backend...")
    api_process = subprocess.Popen(['python', 'api_app.py'], 
                                 cwd=os.path.dirname(os.path.abspath(__file__)))
    return api_process

def open_frontend():
    """Open the frontend in browser"""
    time.sleep(3)  # Wait for API to start
    frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
    frontend_url = f'file:///{frontend_path.replace("\\", "/")}'
    
    print("Opening Frontend in Browser...")
    webbrowser.open(frontend_url)
    
    print(f"Frontend: {frontend_url}")
    print("API Backend: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")

def main():
    """Main function to start the complete system"""
    print("=" * 60)
    print("CBC RISK PREDICTION SYSTEM")
    print("=" * 60)
    print("Starting AI-powered hematological risk assessment system...")
    print()
    
    try:
        # Start API backend
        api_process = start_api()
        
        # Start frontend in separate thread
        frontend_thread = threading.Thread(target=open_frontend)
        frontend_thread.daemon = True
        frontend_thread.start()
        
        print("System is starting up...")
        print("Instructions:")
        print("   1. Enter CBC values in the form")
        print("   2. Add clinical notes (optional)")
        print("   3. Click 'Predict Risk' for AI analysis")
        print("   4. Review results and recommendations")
        print()
        print("Note: Keep this terminal open to run the backend")
        print("Press Ctrl+C to stop the system")
        print()
        
        # Keep main thread alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down system...")
            api_process.terminate()
            print("System stopped successfully")
            
    except Exception as e:
        print(f"Error starting system: {e}")
        print("Please check that all required files are present and dependencies are installed.")

if __name__ == "__main__":
    main()
