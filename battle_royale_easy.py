#!/usr/bin/env python3
'''
Battle Royale Easy Control System
Simplified controls for quick learning and competitive advantage
'''

import sys
import os
import signal
import subprocess
import threading
from picrawler import Picrawler
from time import sleep, time
import readchar

# Initialize robot
crawler = Picrawler()

# Global variables
current_speed = 100  # Default to normal speed
speed_settings = {
    '1': {'value': 40, 'name': 'SLOW/PRECISE'},
    '2': {'value': 70, 'name': 'NORMAL'},
    '3': {'value': 90, 'name': 'FAST'}
}
current_speed_key = '2'
turn_start_time = None
turn_active = False
camera_initialized = False
vilib_available = False

# Try to import camera and audio
try:
    from vilib import Vilib
    vilib_available = True
except ImportError:
    print('Warning: Camera (vilib) not available.')

try:
    from robot_hat import Music
    music = Music()
    audio_available = True
except ImportError:
    print('Warning: Audio not available.')
    audio_available = False

# Control display
CONTROL_DISPLAY = '''
================================================
        BATTLE ROYALE - EASY MODE
================================================
CAMERA: {}

CURRENT SPEED: [{}] {} ({}%)

MOVEMENT:           SPECIAL MOVES:
  W = Forward         Q = Sidestep Left
  S = Backward        E = Quick 180° Turn
  A = Turn Left
  D = Turn Right      SPACE = STOP

SPEED: 1=Slow  2=Normal  3=Fast

TURN TIME: {}
================================================
STRATEGY REMINDERS:
• DEFENDER: Use Q to block paths sideways
• ATTACKER: Speed 3 for zones, Speed 1 for cup
• Count to 10 while moving to avoid violations
================================================
'''

def clear_screen():
    print('\033[2J\033[H', end='')

def format_turn_time():
    global turn_start_time, turn_active
    if turn_active and turn_start_time:
        elapsed = time() - turn_start_time
        remaining = max(0, 12 - elapsed)
        if remaining <= 2:
            return f'\033[91m{remaining:.1f}s - STOP NOW!\033[0m'
        elif remaining <= 5:
            return f'\033[93m{remaining:.1f}s remaining\033[0m'
        else:
            return f'\033[92m{remaining:.1f}s remaining\033[0m'
    return 'Press any move key to start'

def show_status():
    clear_screen()
    camera_status = 'http://192.168.1.249:9000/mjpg' if camera_initialized else 'Not initialized'
    speed_info = speed_settings[current_speed_key]
    print(CONTROL_DISPLAY.format(
        camera_status,
        current_speed_key,
        speed_info['name'],
        speed_info['value'],
        format_turn_time()
    ))

def init_camera():
    '''Initialize camera with error handling'''
    global camera_initialized

    if not vilib_available:
        return False

    try:
        # Kill any existing camera processes
        subprocess.run(['pkill', '-f', 'vilib'], capture_output=True)
        subprocess.run(['pkill', '-f', 'picamera'], capture_output=True)
        sleep(1)

        Vilib.camera_start(vflip=False, hflip=False)
        sleep(1)
        Vilib.display(local=False, web=True)
        sleep(1)

        camera_initialized = True
        print('Camera ready at: http://192.168.1.249:9000/mjpg')
        return True

    except Exception as e:
        print(f'Camera failed: {e}')
        camera_initialized = False
        return False

def start_turn_timer():
    '''Start the turn timer'''
    global turn_start_time, turn_active
    turn_start_time = time()
    turn_active = True

    # Start warning timer thread
    def timer_warning():
        sleep(10)
        if turn_active:
            play_warning_sound()
            show_status()
        sleep(1.5)
        if turn_active:
            # Auto-stop at 11.5 seconds
            crawler.stop()
            stop_turn_timer()
            print('\n\033[91mAUTO-STOP: Turn time limit!\033[0m')
            sleep(1)
            show_status()

    threading.Thread(target=timer_warning, daemon=True).start()

def stop_turn_timer():
    '''Stop the turn timer'''
    global turn_active
    turn_active = False

def play_warning_sound():
    '''Play warning beep at 10 seconds'''
    if audio_available:
        try:
            # Simple beep sound
            music.sound_play_threading('./sounds/sign.wav', volume=100)
        except:
            # Fallback to terminal beep
            print('\a', end='', flush=True)
    else:
        # Terminal beep
        print('\a', end='', flush=True)

def do_sidestep(direction='left'):
    '''Perform lateral movement without turning'''
    if direction == 'left':
        crawler.do_action('lateral left', 1, current_speed)
    else:
        crawler.do_action('lateral right', 1, current_speed)

def do_quick_180():
    '''Perform quick 180-degree turn'''
    # Execute multiple turn steps rapidly for 180 degrees
    for _ in range(4):
        crawler.do_action('turn left', 1, 95)
        sleep(0.05)

def handle_movement(key):
    '''Handle movement commands'''
    global turn_active

    # Start timer on first movement
    if not turn_active and key in 'wsadqe':
        start_turn_timer()

    movements = {
        'w': lambda: crawler.do_action('forward', 1, current_speed),
        's': lambda: crawler.do_action('backward', 1, current_speed),
        'a': lambda: crawler.do_action('turn left', 1, current_speed),
        'd': lambda: crawler.do_action('turn right', 1, current_speed),
        'q': lambda: do_sidestep('left'),
        'e': lambda: do_quick_180()
    }

    if key in movements:
        movements[key]()
        return True
    elif key == ' ':
        # Emergency stop
        crawler.stop()
        stop_turn_timer()
        return True
    return False

def handle_speed(key):
    '''Handle speed adjustments'''
    global current_speed, current_speed_key

    if key in '123':
        current_speed_key = key
        current_speed = speed_settings[key]['value']
        return True
    return False

def main():
    global current_speed, camera_initialized

    print('='*50)
    print('   BATTLE ROYALE - EASY CONTROL SYSTEM')
    print('='*50)
    print('\nSIMPLE CONTROLS FOR MAXIMUM EFFECTIVENESS!')
    print('\nKey advantages:')
    print('• Q for sidestep - Your SECRET WEAPON for blocking!')
    print('• Auto-stop prevents turn violations')
    print('• Just 8 keys to remember')
    print('\nInitializing...')

    # Try to initialize camera
    if vilib_available:
        init_camera()

    print('\n\033[92mRobot ready! Press ENTER to start...\033[0m')
    input()

    show_status()

    try:
        while True:
            # Read keyboard input
            key = readchar.readkey()

            # Check for exit
            if key == readchar.key.CTRL_C:
                break

            # Convert to lowercase
            if isinstance(key, str):
                key = key.lower()

            needs_refresh = False

            # Try movement commands
            if handle_movement(key):
                needs_refresh = True
                sleep(0.05)

            # Try speed commands
            elif handle_speed(key):
                needs_refresh = True
                print(f'\n\033[93mSpeed changed to {speed_settings[current_speed_key]["name"]}\033[0m')
                sleep(0.5)

            # Help key
            elif key == 'h':
                print('\n\033[96mREMEMBER: Q=Sidestep is your secret weapon!\033[0m')
                sleep(2)
                needs_refresh = True

            # Refresh display
            if needs_refresh or (turn_active and time() - turn_start_time > 0.5):
                show_status()

            sleep(0.02)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\nError: {e}')
    finally:
        # Cleanup
        print('\n\nShutting down...')
        crawler.stop()
        if camera_initialized and vilib_available:
            try:
                Vilib.camera_close()
            except:
                pass
        print('\033[92mGood luck in the battle! Remember: Q for sidestep!\033[0m')

# Signal handler for clean exit
def signal_handler(sig, frame):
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