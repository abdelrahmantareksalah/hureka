#!/usr/bin/env python3
import time
import subprocess
import sys
from network import get_wsl_ip, get_windows_ip, update_windows_portproxy, start_rosbridge
import os

def main():
    print("\n" + "="*40)
    print("🚀 VIPER SYSTEM STARTUP")
    print("="*40)

    # 1. Identify IPs
    wsl_ip = get_wsl_ip()
    win_ip = get_windows_ip()
    print(f"[*] Flutter: {win_ip} | WSL: {wsl_ip}")

    # 2. Setup Network Pipe
    update_windows_portproxy(wsl_ip)
    
    # 3. Launch Background Processes
    processes = []
    
    # Start the Bridge (Phone -> ROS)
    processes.append(start_rosbridge())
    
    # Start the IMU Processor (Raw Data -> Heading)
    print("[*] Launching IMU Processor (Complementary Filter)...")
    script_path = os.path.join(os.getcwd(), 'process_imu.py')
    processes.append(subprocess.Popen(['python3', script_path]))
    
    print("\n[READY] System is live. Waiting for phone data...")
    print("Press Ctrl+C to shut down all systems.")

    try:
        # Keep the main script alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Shutting down...")
    finally:
        # Kill everything we started
        for p in processes:
            if p:
                p.terminate()
        print("[*] All processes terminated. Viper is Offline.")

if __name__ == '__main__':
    main()