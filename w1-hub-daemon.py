#!/usr/bin/env python3
"""
W1 Hub Button Daemon for Linux
Automatically detects hub button presses from vendor status reports and injects media keys.

No configuration needed -- it reads the button codes directly from the mouse's HID reports.

Usage:
  sudo python3 w1-hub-daemon.py          # Run as root (works everywhere)
  python3 w1-hub-daemon.py               # May work if hidraw11 has user permissions
"""

import os
import select
import subprocess
import sys
import time

W1_HIDRAW = '/dev/hidraw11'

# Default key mappings for each hub button
DEFAULT_ACTIONS = {
    'start': 'XF86AudioPlay',      # Play/Pause
    'stop': 'XF86AudioPrev',       # Previous track
    'macro': 'XF86AudioNext',      # Next track
}

def run_xdotool(key):
    """Inject a keypress via xdotool."""
    try:
        # Get the user's DISPLAY and XAUTHORITY if running via sudo
        env = os.environ.copy()
        if 'SUDO_USER' in os.environ:
            # Try to find the user's display
            user = os.environ['SUDO_USER']
            for display_env in ['DISPLAY', 'WAYLAND_DISPLAY']:
                try:
                    result = subprocess.run(
                        ['su', '-', user, '-c', f'echo ${display_env}'],
                        capture_output=True, text=True, check=True
                    )
                    val = result.stdout.strip()
                    if val:
                        env[display_env] = val
                except:
                    pass
        
        subprocess.run(['xdotool', 'key', key], check=True, capture_output=True, env=env)
        return True
    except Exception as e:
        return False

def open_hidraw():
    try:
        return os.open(W1_HIDRAW, os.O_RDONLY | os.O_NONBLOCK)
    except PermissionError:
        print(f"Permission denied: {W1_HIDRAW}")
        print("Try running with sudo, or install the udev rule:")
        print("  sudo cp 50-wraith-w1.rules /etc/udev/rules.d/")
        print("  sudo udevadm control --reload-rules")
        print("  sudo udevadm trigger")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to open {W1_HIDRAW}: {e}")
        sys.exit(1)

def decode_status(data):
    """Decode a status report and return hub button state."""
    if len(data) < 10 or data[0] != 0x09:
        return None
    
    t = data[1:]
    
    # Hub button detection
    hub_button = None
    if t[7] == 0x5a:  # 90 = hub button marker
        if t[8] == 0x80:
            hub_button = 'macro'
        elif t[8] == 0x01:
            hub_button = 'start'
        elif t[8] == 0x00:
            hub_button = 'stop'
    
    return {'hub_button': hub_button}

def main():
    print("=" * 60)
    print("W1 Hub Button Daemon")
    print("=" * 60)
    print(f"Monitoring {W1_HIDRAW} for hub button presses...")
    print()
    print("Default mappings:")
    print("  START button  -> Play/Pause  (XF86AudioPlay)")
    print("  STOP button   -> Prev Track  (XF86AudioPrev)")
    print("  MACRO button  -> Next Track  (XF86AudioNext)")
    print()
    print("Press Ctrl+C to stop.\n")
    
    fd = open_hidraw()
    last_button = None
    cooldowns = {}
    
    try:
        while True:
            readable, _, _ = select.select([fd], [], [], 0.05)
            if readable:
                data = os.read(fd, 64)
                if data and len(data) >= 10:
                    status = decode_status(data)
                    if status and status['hub_button']:
                        btn = status['hub_button']
                        
                        # Only trigger on new button press
                        if btn != last_button:
                            last_button = btn
                            now = time.time()
                            
                            # Cooldown to prevent rapid re-triggers
                            if now - cooldowns.get(btn, 0) > 0.3:
                                cooldowns[btn] = now
                                action = DEFAULT_ACTIONS.get(btn, 'XF86AudioPlay')
                                print(f"[BUTTON] {btn.upper()} -> {action}")
                                
                                if not run_xdotool(action):
                                    print(f"[WARN] xdotool failed. Is a display session running?")
                    elif status and not status['hub_button']:
                        # Button released
                        last_button = None
                        
    except KeyboardInterrupt:
        print("\n[*] Stopped.")
    finally:
        os.close(fd)

if __name__ == '__main__':
    main()
