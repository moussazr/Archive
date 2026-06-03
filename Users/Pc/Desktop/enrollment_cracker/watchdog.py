
import subprocess
import sys
import time
import os

def run_watchdog():
    print(f"[*] Starting Watchdog for Enrollment Cracker...")
    
    # Forward all CLI arguments to the main script
    args = sys.argv[1:]
    cmd = [sys.executable, "-m", "enrollment_cracker.main"] + args
    
    # Ensure logs directory exists
    os.makedirs("logs", exist_ok=True)
    
    restart_count = 0
    while True:
        try:
            print(f"[*] (Re)starting process... Run #{restart_count + 1}")
            # Run with a 5-minute timeout for "no activity" if we wanted to be aggressive, 
            # but for now let's just catch crashes.
            process = subprocess.Popen(
                cmd,
                stdout=None, # Inherit stdout for visibility
                stderr=None,
                cwd=os.getcwd()
            )
            
            # Wait for process to exit
            exit_code = process.wait()
            
            if exit_code == 0:
                print("[+] Process finished successfully. Watchdog exiting.")
                break
            else:
                print(f"[!] Process crashed with exit code {exit_code}. Restarting in 5 seconds...")
                restart_count += 1
                time.sleep(5)
                
        except KeyboardInterrupt:
            print("\n[!] Watchdog stopped by user.")
            if 'process' in locals():
                process.terminate()
            break
        except Exception as e:
            print(f"[!] Watchdog error: {e}. Restarting in 10 seconds...")
            time.sleep(10)

if __name__ == "__main__":
    run_watchdog()
