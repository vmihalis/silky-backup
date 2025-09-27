#!/usr/bin/env python3
'''
Battle Royale Challenge Control System - Fixed Version
Handles camera initialization better and provides fallback options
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
        # Kill any Python processes that might be using camera
        subprocess.run(['pkill', '-f', 'vilib'], capture_output=True)
        subprocess.run(['pkill', '-f', 'picamera'], capture_output=True)
        subprocess.run(['fuser', '-k', '/dev/video0'], capture_output=True, stderr=subprocess.DEVNULL)
        sleep(1)
        print('Camera processes cleared.')
    except Exception as e:
        print(f'Note: {e}')

# Initialize robot
crawler = Picrawler()

# Global variables
current_speed = 70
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
        BATTLE ROYALE CONTROL SYSTEM
================================================
{}

MOVEMENT CONTROLS:
    W: Forward          
    A: Turn Left       
    S: Backward         
    D: Turn Right
    
    Q: Lateral Left
    E: Lateral Right
    
    SPACE: Stop Movement
    
SPEED CONTROLS:
    1-9: Set Speed (10%-90%)
    0: Max Speed (100%)
    -: Decrease Speed by 10%
    +: Increase Speed by 10%
    
CAMERA:
    P: Take Photo (if camera available)
    C: Try to restart camera
    
    Ctrl+C: Quit
================================================
Current Speed: {}%
'''

def clear_screen():
    print('\033[2J\033[H', end='')

def show_status():
    clear_screen()
    if camera_initialized:
        camera_status = 'Camera Feed: http://192.168.1.249:9000/mjpg\n(Open this URL in your laptop browser)'
    else:
        camera_status = 'Camera: Not initialized (Press C to try again)'
    print(MANUAL.format(camera_status, current_speed))

def init_camera():
    '''Initialize camera with error handling'''
    global camera_initialized
    
    if not vilib_available:
        print('Vilib not available. Cannot initialize camera.')
        return False
    
    try:
        print('Attempting to initialize camera...')
        kill_camera_processes()
        
        # Try to start camera
        Vilib.camera_start(vflip=False, hflip=False)
        sleep(1)
        
        # Start web display
        Vilib.display(local=False, web=True)
        sleep(1)
        
        camera_initialized = True
        print('Camera initialized successfully!')
        print('Stream available at: http://192.168.1.249:9000/mjpg')
        return True
        
    except Exception as e:
        print(f'Camera initialization failed: {e}')
        print('You can still use keyboard control without camera.')
        camera_initialized = False
        return False

def handle_movement(key):
    '''Handle movement commands'''
    movements = {
        'w': 'forward',
        's': 'backward',
        'a': 'turn left',
        'd': 'turn right',
        'q': 'lateral left',
        'e': 'lateral right'
    }
    
    if key in movements:
        crawler.do_action(movements[key], 1, current_speed)
        return True
    elif key == ' ':
        # Emergency stop
        crawler.stop()
        return True
    return False

def handle_speed(key):
    '''Handle speed adjustments'''
    global current_speed
    
    if key in '1234567890':
        if key == '0':
            current_speed = 100
        else:
            current_speed = int(key) * 10
        return True
    elif key == '-':
        current_speed = max(10, current_speed - 10)
        return True
    elif key in ('+', '='):
        current_speed = min(100, current_speed + 10)
        return True
    return False

def take_photo():
    '''Take a photo if camera is available'''
    if not camera_initialized or not vilib_available:
        print('\nCamera not available for photos')
        sleep(1)
        return
        
    from time import time, strftime, localtime
    timestamp = strftime('%Y%m%d_%H%M%S', localtime(time()))
    filename = f'battle_{timestamp}'
    path = '/home/silky/Pictures/'
    
    try:
        Vilib.take_photo(filename, path)
        print(f'\n>>> Photo saved: {path}{filename}.jpg')
    except Exception as e:
        print(f'\nPhoto failed: {e}')
    sleep(1)

def main():
    global current_speed, camera_initialized
    
    print('='*50)
    print('   BATTLE ROYALE CONTROL SYSTEM - FIXED')
    print('='*50)
    
    # Try to initialize camera but don't fail if it doesn't work
    if vilib_available:
        init_camera()
    
    print('\nRobot control is ready!')
    print('Press ENTER to continue...')
    input()
    
    show_status()
    
    try:
        while True:
            # Read keyboard input
            key = readchar.readkey()
            
            # Check for exit
            if key == readchar.key.CTRL_C:
                break
            
            # Convert to lowercase if it's a string
            if isinstance(key, str):
                key = key.lower()
            
            # Process the key
            needs_refresh = False
            
            # Try movement commands
            if handle_movement(key):
                needs_refresh = True
                sleep(0.05)  # Small delay for movement
            
            # Try speed commands
            elif handle_speed(key):
                needs_refresh = True
            
            # Camera commands
            elif key == 'p':
                take_photo()
                needs_refresh = True
            
            elif key == 'c':
                # Try to restart camera
                print('\nAttempting to restart camera...')
                if init_camera():
                    print('Camera restarted successfully!')
                else:
                    print('Camera restart failed. Continue without camera.')
                sleep(2)
                needs_refresh = True
            
            # Refresh display if needed
            if needs_refresh:
                show_status()
            
            sleep(0.02)  # Small delay to prevent CPU overload
            
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\nError occurred: {e}')
    finally:
        # Cleanup
        print('\n\nShutting down...')
        crawler.stop()
        if camera_initialized and vilib_available:
            try:
                Vilib.camera_close()
            except:
                pass
        print('Battle Royale Control System terminated.')
        print('Good luck in the battle!')

# Signal handler for clean exit
def signal_handler(sig, frame):
    print('\nShutdown signal received...')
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
