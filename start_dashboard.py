#!/usr/bin/env python3
"""
Simple HTTP server to serve the batch dashboard
"""

import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

def main():
    # Change to the script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Check if the required files exist
    if not os.path.exists('batch_dashboard.html'):
        print("ERROR: batch_dashboard.html not found!")
        sys.exit(1)
    
    if not os.path.exists('batch_jobs_synthetic_data.json'):
        print("ERROR: batch_jobs_synthetic_data.json not found!")
        print("Please run: python3 generate_synthetic_data.py")
        sys.exit(1)
    
    # Create server
    Handler = MyHTTPRequestHandler
    
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            print(f"Dashboard server running at http://localhost:{PORT}/")
            print(f"Opening dashboard in browser...")
            print(f"\nPress Ctrl+C to stop the server\n")
            
            # Open browser
            webbrowser.open(f'http://localhost:{PORT}/batch_dashboard.html')
            
            # Serve forever
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
        sys.exit(0)
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"\nERROR: Port {PORT} is already in use.")
            print(f"Please stop the other process or change the PORT in this script.")
            sys.exit(1)
        else:
            raise

if __name__ == '__main__':
    main()
