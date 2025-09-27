#!/usr/bin/env python3
'''
Battle Royale TURBO Control System - Optimized for Maximum Speed
WARNING: This uses aggressive speed settings that may stress servos.
Monitor for overheating during extended use.
'''

import sys
import os
import signal
import subprocess
from picrawler import Picrawler
from time import sleep
import readchar

# Check and kill existing camera processes first
def kill_camera_processes():
    '''Kill any processes that might be using the camera'''
    print('Checking for existing camera processes...')
    try:
        subprocess.run(['pkill', '-f', 'vilib'], capture_output=True)
        subprocess.run(['pkill', '-f', 'picamera'], capture_output=True)
        subprocess.run(['fuser', '-k', '/dev/video0'], capture_output=True, stderr=subprocess.DEVNULL)
        sleep(0.5)  # Reduced from 1s
        print('Camera processes cleared.')
    except Exception as e:
        print(f'Note: {e}')

# Initialize robot
crawler = Picrawler()

# Global variables
current_speed = 100  # Start at max normal speed
turbo_mode = False
camera_initialized = False
vilib_available = False

# Try to import and initialize camera
try:
    from vilib import Vilib
    vilib_available = True
except ImportError:
    print('Warning: vilib not available. Running without camera.')

# Control instructions
MANUAL = '''
================================================
      BATTLE ROYALE TURBO CONTROL SYSTEM
================================================
{}

MOVEMENT CONTROLS:
    W: Forward          S: Backward
    A: Turn Left        D: Turn Right
    Q: Lateral Left     E: Lateral Right

    SPACE: Emergency Stop

SPEED CONTROLS:
    1-9: Set Speed (10%-90%)
    0: Max Speed (100%)
    -: Decrease Speed by 10%
    +: Increase Speed by 10%

TURBO MODE:
    T: Toggle Turbo Mode ({}%)
    !: Ultra Speed (150% - USE WITH CAUTION!)
    @: Hyper Speed (200% - EXTREME CAUTION!)

CAMERA:
    P: Take Photo (if available)
    C: Restart camera

    Ctrl+C: Quit
================================================
Current Speed: {}% | Turbo: {} | Response: {}ms
'''

def clear_screen():
    print('\033[2J\033[H', end='')

def calculate_response_time(speed):
    '''Calculate approximate response time in ms'''
    if speed <= 100:
        return int(-14.5 * speed + 1500)
    else:
        # For turbo speeds, use even more aggressive formula
        return max(20, int(-7 * speed + 750))

def show_status():
    clear_screen()
    if camera_initialized:
        camera_status = 'Camera: http://192.168.1.249:9000/mjpg'
    else:
        camera_status = 'Camera: Not initialized (Press C to try)'

    turbo_status = 'ACTIVE' if turbo_mode else 'OFF'
    response_ms = calculate_response_time(current_speed)

    print(MANUAL.format(
        camera_status,
        'ON/OFF',
        current_speed,
        turbo_status,
        response_ms
    ))

def init_camera():
    '''Initialize camera with error handling'''
    global camera_initialized

    if not vilib_available:
        print('Vilib not available. Cannot initialize camera.')
        return False

    try:
        print('Initializing camera...')
        kill_camera_processes()

        Vilib.camera_start(vflip=False, hflip=False)
        sleep(0.5)  # Reduced from 1s

        Vilib.display(local=False, web=True)
        sleep(0.5)  # Reduced from 1s

        camera_initialized = True
        print('Camera ready at: http://192.168.1.249:9000/mjpg')
        return True

    except Exception as e:
        print(f'Camera failed: {e}')
        camera_initialized = False
        return False

def handle_movement(key):
    '''Handle movement commands with minimal delay'''
    movements = {
        'w': 'forward',
        's': 'backward',
        'a': 'turn left',
        'd': 'turn right',
        'q': 'lateral left',
        'e': 'lateral right'
    }

    if key in movements:
        # Use actual speed value, even if >100 in turbo mode
        crawler.do_action(movements[key], 1, current_speed)
        return True
    elif key == ' ':
        # Emergency stop - immediate halt
        crawler.stop()
        return True
    return False

def handle_speed(key):
    '''Handle speed adjustments including turbo modes'''
    global current_speed, turbo_mode

    if key in '1234567890':
        turbo_mode = False
        if key == '0':
            current_speed = 100
        else:
            current_speed = int(key) * 10
        return True
    elif key == '-':
        current_speed = max(10, current_speed - 10)
        return True
    elif key in ('+', '='):
        if turbo_mode:
            current_speed = min(200, current_speed + 10)
        else:
            current_speed = min(100, current_speed + 10)
        return True
    elif key == 't':
        # Toggle turbo mode
        turbo_mode = not turbo_mode
        if turbo_mode and current_speed <= 100:
            current_speed = 110  # Start turbo at 110%
        elif not turbo_mode and current_speed > 100:
            current_speed = 100  # Cap at 100% when leaving turbo
        return True
    elif key == '!':
        # Ultra speed - 150%
        turbo_mode = True
        current_speed = 150
        print('\n⚠️  ULTRA SPEED ENGAGED - Monitor servo temperature!')
        sleep(0.5)
        return True
    elif key == '@':
        # Hyper speed - 200% (EXTREME)
        turbo_mode = True
        current_speed = 200
        print('\n⚠️⚠️  HYPER SPEED ENGAGED - USE AT YOUR OWN RISK!')
        sleep(0.5)
        return True
    return False

def take_photo():
    '''Take a photo if camera is available'''
    if not camera_initialized or not vilib_available:
        print('\nCamera not available')
        sleep(0.5)
        return

    from time import time, strftime, localtime
    timestamp = strftime('%Y%m%d_%H%M%S', localtime(time()))
    filename = f'turbo_{timestamp}'
    path = '/home/silky/Pictures/'

    try:
        Vilib.take_photo(filename, path)
        print(f'\n>>> Photo: {path}{filename}.jpg')
    except Exception as e:
        print(f'\nPhoto failed: {e}')
    sleep(0.5)

def main():
    global current_speed, camera_initialized

    print('='*50)
    print('   BATTLE ROYALE TURBO CONTROL SYSTEM')
    print('='*50)
    print('\n⚡ TURBO MODE AVAILABLE - Press T to toggle')
    print('⚠️  WARNING: Turbo speeds may stress servos!')

    # Try camera init
    if vilib_available:
        init_camera()

    print('\nRobot ready for TURBO control!')
    print('Press ENTER to start...')
    input()

    show_status()

    try:
        while True:
            # Read keyboard input
            key = readchar.readkey()

            # Check for exit
            if key == readchar.key.CTRL_C:
                break

            # Convert to lowercase if string
            if isinstance(key, str):
                key_lower = key.lower()
            else:
                key_lower = key

            # Process with minimal delay
            needs_refresh = False

            # Movement commands - NO DELAY
            if handle_movement(key_lower):
                needs_refresh = True
                # Minimal delay only for non-turbo mode
                if not turbo_mode:
                    sleep(0.02)
                # In turbo mode, no delay at all!

            # Speed commands
            elif handle_speed(key_lower):
                needs_refresh = True

            # Camera commands
            elif key_lower == 'p':
                take_photo()
                needs_refresh = True

            elif key_lower == 'c':
                print('\nRestarting camera...')
                if init_camera():
                    print('Camera ready!')
                else:
                    print('Camera failed.')
                sleep(1)
                needs_refresh = True

            # Refresh display
            if needs_refresh:
                show_status()

            # Ultra-minimal loop delay in turbo mode
            if turbo_mode:
                sleep(0.005)  # 5ms in turbo
            else:
                sleep(0.01)   # 10ms normally

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\nError: {e}')
    finally:
        # Cleanup
        print('\n\nShutting down TURBO system...')
        crawler.stop()
        if camera_initialized and vilib_available:
            try:
                Vilib.camera_close()
            except:
                pass
        print('TURBO Control terminated.')
        print('May the fastest robot win! 🏁')

# Signal handler for clean exit
def signal_handler(sig, frame):
    print('\nShutdown signal...')
    crawler.stop()
    if camera_initialized and vilib_available:
        try:
            Vilib.camera_close()
        except:
            pass
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    main()