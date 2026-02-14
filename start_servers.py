#!/usr/bin/env python3
"""
Start Script for PDF to Tagged Word Converter

Starts both the API server and Web server as separate services.

Services:
  - Web Server (Port 8000): Serves the web interface
  - API Server (Port 8001): Handles PDF conversion endpoints

Usage:
  python start_servers.py
  python start_servers.py --no-browser    # Don't open browser automatically
"""

import subprocess
import sys
import time
import os
import signal
import webbrowser
import argparse
from pathlib import Path
from typing import List, Optional

# Configuration
WEB_PORT = 8000
API_PORT = 8001
HOST = "0.0.0.0"


class ServerManager:
    """Manages multiple server processes"""
    
    def __init__(self):
        self.processes: List[subprocess.Popen] = []
        self.running = True
    
    def print_banner(self):
        """Print startup banner"""
        print("\n" + "="*70)
        print("  PDF to Tagged Word Converter - Dual Server Setup")
        print("="*70)
        print()
        print("  This setup runs the API and Web App as separate services")
        print("  for better performance and scalability.")
        print()
    
    def check_dependencies(self) -> bool:
        """Check if required dependencies are installed"""
        print("🔍 Checking dependencies...")
        
        # Check for requirements.txt
        if not Path("requirements.txt").exists():
            print("   ⚠️  requirements.txt not found")
            return False
        
        # Check for required files
        required_files = [
            "api_server.py", 
            "web_server.py", 
            "pdf_to_word.py",
            "index.html", 
            "styles.css", 
            "app.js"
        ]
        missing = [f for f in required_files if not Path(f).exists()]
        
        if missing:
            print(f"   ❌ Missing required files: {', '.join(missing)}")
            return False
        
        print("   ✅ All required files found")
        print()
        return True
    
    def start_api_server(self) -> Optional[subprocess.Popen]:
        """Start the API server on port 8001"""
        print(f"🚀 Starting API Server on port {API_PORT}...")
        
        cmd = [
            sys.executable, "-m", "uvicorn",
            "api_server:app",
            "--host", HOST,
            "--port", str(API_PORT),
            "--reload"
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            self.processes.append(process)
            time.sleep(2)  # Give server time to start
            
            if process.poll() is None:
                print(f"   ✅ API Server running on http://localhost:{API_PORT}")
                return process
            else:
                print(f"   ❌ API Server failed to start")
                return None
        except Exception as e:
            print(f"   ❌ Error starting API server: {e}")
            return None
    
    def start_web_server(self) -> Optional[subprocess.Popen]:
        """Start the Web server on port 8000"""
        print(f"🌐 Starting Web Server on port {WEB_PORT}...")
        
        cmd = [
            sys.executable, "-m", "uvicorn",
            "web_server:app",
            "--host", HOST,
            "--port", str(WEB_PORT),
            "--reload"
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            self.processes.append(process)
            time.sleep(2)  # Give server time to start
            
            if process.poll() is None:
                print(f"   ✅ Web Server running on http://localhost:{WEB_PORT}")
                return process
            else:
                print(f"   ❌ Web Server failed to start")
                return None
        except Exception as e:
            print(f"   ❌ Error starting Web server: {e}")
            return None
    
    def open_browser(self):
        """Open the web interface in the default browser"""
        time.sleep(3)  # Wait for servers to fully start
        url = f"http://localhost:{WEB_PORT}"
        print(f"\n🌟 Opening browser: {url}")
        try:
            webbrowser.open(url)
        except Exception as e:
            print(f"   Could not open browser automatically: {e}")
            print(f"   Please manually open: {url}")
    
    def stream_output(self):
        """Stream output from all running processes"""
        import select
        
        # Create a mapping of file descriptors to process names
        fd_map = {}
        for i, process in enumerate(self.processes):
            if process.stdout:
                name = "API" if i == 0 else "WEB"
                fd_map[process.stdout.fileno()] = (name, process)
        
        while self.running and self.processes:
            # Check which processes have output
            readable_fds = [
                fd for fd in fd_map.keys() 
                if fd_map[fd][1].poll() is None
            ]
            
            if not readable_fds:
                break
            
            try:
                readable, _, _ = select.select(readable_fds, [], [], 0.1)
                for fd in readable:
                    try:
                        line = os.read(fd, 4096).decode('utf-8', errors='replace')
                        if line:
                            name, _ = fd_map[fd]
                            # Prefix output with server name
                            for l in line.rstrip().split('\n'):
                                if l.strip():
                                    print(f"[{name}] {l}")
                    except (OSError, ValueError):
                        # File descriptor closed
                        pass
            except select.error:
                pass
            
            # Check for terminated processes
            for i, process in enumerate(self.processes):
                if process.poll() is not None and process.returncode != 0:
                    name = "API" if i == 0 else "WEB"
                    print(f"\n❌ {name} Server stopped unexpectedly (exit code: {process.returncode})")
                    self.running = False
                    break
    
    def shutdown(self):
        """Gracefully shutdown all servers"""
        print("\n\n🛑 Shutting down servers...")
        self.running = False
        
        for i, process in enumerate(self.processes):
            name = "API" if i == 0 else "WEB"
            if process.poll() is None:  # Process is still running
                print(f"   Stopping {name} Server...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        
        print("✅ All servers stopped.")
        print("="*70 + "\n")
    
    def run(self, open_browser_flag: bool = True):
        """Main entry point"""
        self.print_banner()
        
        # Check dependencies
        if not self.check_dependencies():
            print("❌ Please ensure all required files are present.")
            print("   Run: pip install -r requirements.txt")
            sys.exit(1)
        
        # Setup signal handler for graceful shutdown
        def signal_handler(signum, frame):
            self.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start API server first
        api_process = self.start_api_server()
        if not api_process:
            print("❌ Failed to start API server. Exiting.")
            sys.exit(1)
        
        # Start Web server
        web_process = self.start_web_server()
        if not web_process:
            print("❌ Failed to start Web server. Shutting down API...")
            self.shutdown()
            sys.exit(1)
        
        # Print access information
        print()
        print("="*70)
        print("🎉 Both servers are running!")
        print()
        print("🌐 Web Interface:   http://localhost:8000")
        print("📚 API Endpoint:    http://localhost:8001/convert/")
        print("📖 API Docs:        http://localhost:8001/docs")
        print()
        print("⚡ Press Ctrl+C to stop both servers")
        print("="*70)
        print()
        
        # Open browser in a separate thread if requested
        if open_browser_flag:
            import threading
            browser_thread = threading.Thread(target=self.open_browser)
            browser_thread.daemon = True
            browser_thread.start()
        
        # Stream output from both servers
        try:
            self.stream_output()
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()


def main():
    """Parse arguments and run server manager"""
    parser = argparse.ArgumentParser(
        description="Start PDF to Tagged Word Converter servers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python start_servers.py              # Start with browser
  python start_servers.py --no-browser # Start without browser
        """
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Don't open browser automatically"
    )
    
    args = parser.parse_args()
    
    manager = ServerManager()
    manager.run(open_browser_flag=not args.no_browser)


if __name__ == "__main__":
    main()
