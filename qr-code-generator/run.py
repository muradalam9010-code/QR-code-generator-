import subprocess
import webbrowser
import time
import os
import sys
from pathlib import Path

def install_dependencies():
    """Install required Python packages"""
    packages = ['flask', 'flask-cors', 'qrcode[pil]', 'pillow']
    
    print("[*] Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + packages, 
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("[+] Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("[-] Failed to install dependencies")
        sys.exit(1)

def start_server():
    """Start Flask server in a subprocess"""
    print("[>] Starting Flask server...")
    
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Allow host/port to be configured via environment variables
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = os.environ.get('FLASK_PORT', '8000')

    env = os.environ.copy()
    env['FLASK_HOST'] = host
    env['FLASK_PORT'] = port

    process = subprocess.Popen([sys.executable, 'app.py'], 
                              stdout=subprocess.PIPE, 
                              stderr=subprocess.PIPE,
                              env=env)
    
    return process

def open_browser():
    """Open application in default browser"""
    print("[*] Waiting for server to start...")
    time.sleep(3)
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = os.environ.get('FLASK_PORT', '8000')

    # Browsers cannot open 0.0.0.0; use localhost for opening while server binds to all interfaces
    display_host = '127.0.0.1' if host == '0.0.0.0' else host

    url = f'http://{display_host}:{port}'
    print("[>] Opening " + url + " in your browser...")
    webbrowser.open(url)
    print("[+] QR Code Generator is ready!")
    print("\n" + "="*50)
    print(f"[i] Your app is running at: http://{display_host}:{port}")
    print("[i] Press Ctrl+C to stop the server")
    print("="*50 + "\n")

def main():
    """Main function to setup and run the app"""
    try:
        print("\n" + "="*50)
        print("   QR CODE GENERATOR - APP LAUNCHER")
        print("="*50 + "\n")
        
        install_dependencies()
        
        server_process = start_server()
        
        open_browser()
        
        server_process.wait()
        
    except KeyboardInterrupt:
        print("\n\n[!] Shutting down server...")
        server_process.terminate()
        server_process.wait()
        print("[+] Server stopped")
    except Exception as e:
        print("[-] Error: " + str(e))
        sys.exit(1)

if __name__ == '__main__':
    main()
