"""Simple Chat Server - Standalone UI for CPIT Support"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import requests
from urllib.parse import urlparse, parse_qs
import os

class ChatHandler(SimpleHTTPRequestHandler):
    """Handler for chat UI and API proxy"""
    
    def do_GET(self):
        """Serve the chat UI"""
        if self.path == '/' or self.path == '/chat':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            with open('simple_chat_ui.html', 'rb') as f:
                self.wfile.write(f.read())
        else:
            # Proxy to backend
            try:
                url = f"http://localhost:8090{self.path}"
                response = requests.get(url)
                self.send_response(response.status_code)
                for key, value in response.headers.items():
                    if key.lower() not in ['transfer-encoding', 'connection']:
                        self.send_header(key, value)
                self.end_headers()
                self.wfile.write(response.content)
            except:
                self.send_error(404)
    
    def do_POST(self):
        """Proxy POST requests to backend"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            url = f"http://localhost:8090{self.path}"
            response = requests.post(
                url,
                data=post_data,
                headers={'Content-Type': 'application/json'}
            )
            
            self.send_response(response.status_code)
            for key, value in response.headers.items():
                if key.lower() not in ['transfer-encoding', 'connection']:
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(response.content)
        except Exception as e:
            self.send_error(500, str(e))

if __name__ == '__main__':
    PORT = 8091
    print("=" * 70)
    print("🌐 Simple Chat UI Server")
    print("=" * 70)
    print(f"📍 Open your browser to: http://localhost:{PORT}")
    print("=" * 70)
    print()
    print("Make sure the backend server is running on port 8090!")
    print()
    
    server = HTTPServer(('', PORT), ChatHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")
        server.shutdown()
