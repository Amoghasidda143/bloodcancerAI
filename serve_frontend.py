import http.server
import socketserver
import webbrowser
import os
import threading
import time

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def start_frontend():
    """Start the frontend server"""
    PORT = 3000
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        print(f"🏥 Frontend server running at http://localhost:{PORT}")
        print(f"📊 Open your browser and navigate to: http://localhost:{PORT}")
        print(f"🔗 API backend should be running at: http://localhost:8000")
        print(f"⚡ Both servers are ready for testing!")
        print("Press Ctrl+C to stop servers")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Frontend server stopped")

if __name__ == "__main__":
    start_frontend()
