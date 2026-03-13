import subprocess
import re
import os

def get_wsl_ip():
    """Gets the WSL Linux IP address quickly."""
    result = subprocess.run(['hostname', '-I'], capture_output=True, text=True)
    return result.stdout.split()[0]

def get_windows_ip():
    """Finds the Wi-Fi IPv4 from the Windows side."""
    try:
        result = subprocess.run(['ipconfig.exe'], capture_output=True, text=True)
        # Look for the Wi-Fi section specifically
        wifi_section = re.split(r'adapter.*?Wi-Fi', result.stdout, flags=re.IGNORECASE)
        if len(wifi_section) > 1:
            match = re.search(r'IPv4 Address[.\s]*:\s*(\d+\.\d+\.\d+\.\d+)', wifi_section[1])
            if match:
                return match.group(1)
    except Exception:
        pass
    return "NOT_FOUND"

def update_windows_portproxy(wsl_ip):
    """Admin-level port forwarding for the Flutter connection."""
    print(f"[*] Forwarding Windows:9090 -> WSL:{wsl_ip}")
    
    # Combined commands to reduce PowerShell calls (faster)
    netsh_cmds = f"netsh interface portproxy reset; netsh interface portproxy add v4tov4 listenport=9090 listenaddress=0.0.0.0 connectport=9090 connectaddress={wsl_ip}"
    
    ps_invoke = f"Start-Process powershell -ArgumentList '-NoProfile -WindowStyle Hidden -Command \"{netsh_cmds}\"' -Verb RunAs"
    
    try:
        subprocess.run(['powershell.exe', '-Command', ps_invoke], check=True)
        print("[*] Portproxy updated successfully.")
    except Exception as e:
        print(f"[!] Network Proxy Error: {e}")

def start_rosbridge():
    """Launches the WebSocket server and SHOWS the logs."""
    print("[*] Launching ROSBridge WebSocket...")
    return subprocess.Popen(
        ['ros2', 'launch', 'rosbridge_server', 'rosbridge_websocket_launch.xml']
        # Remove the stdout=subprocess.DEVNULL line!
    )