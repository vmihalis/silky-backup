#!/usr/bin/env python3
'''
Battle Royale ULTIMATE Control System
Complete control with speed modes, stair climbing, and all features
'''

import sys
import os
import signal
import subprocess
from picrawler import Picrawler
from time import sleep
import readchar
import math

class UltimatePicrawler(Picrawler):
    """Extended Picrawler with all capabilities"""

    def __init__(self):
        super().__init__()

        # Speed settings
        self.max_dps = 550  # Increased from default 428

        # Stair climbing parameters
        self.climbing_speed = 30
        self.Z_HIGH_LIFT = -10  # High lift for stairs
        self.Z_STAIR_REACH = -60
        self.Z_STABLE = -40
        self.Y_STAIR_FORWARD = 70
        self.Y_STAIR_PULL = 20

    # Stair climbing methods
    def approach_stairs(self):
        """Align with stairs"""
        approach_position = [
            [60, 50, -45],
            [60, 50, -45],
            [60, 0, -35],
            [60, 0, -35],
        ]
        self.do_step(approach_position, speed=40)
        sleep(0.3)

    def climb_single_step(self):
        """Climb one stair step"""
        positions = self.current_step_all_leg_value()

        # Front-right up
        positions[0] = [65, self.Y_STAIR_FORWARD, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)
        positions[0] = [65, self.Y_STAIR_FORWARD, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)

        # Front-left up
        positions[1] = [65, self.Y_STAIR_FORWARD, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)
        positions[1] = [65, self.Y_STAIR_FORWARD, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)

        # Pull body up
        positions[0][1] = self.Y_STAIR_PULL
        positions[1][1] = self.Y_STAIR_PULL
        positions[2][1] = 30
        positions[3][1] = 30
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Rear legs up
        positions[2] = [60, 20, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)
        positions[2] = [60, 0, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)

        positions[3] = [60, 20, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.15)
        positions[3] = [60, 0, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Stabilize
        self.stand()

    def descend_step(self):
        """Descend a step"""
        positions = self.current_step_all_leg_value()

        # Extend front legs down
        positions[0] = [70, 60, self.Z_STAIR_REACH]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)
        positions[1] = [70, 60, self.Z_STAIR_REACH]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Lower rear
        positions[2][2] = self.Z_HIGH_LIFT
        positions[3][2] = self.Z_HIGH_LIFT
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        self.stand()

    def lateral_left(self):
        """Custom lateral left movement"""
        # Simple lateral approximation
        positions = self.current_step_all_leg_value()
        # Shift all X coordinates left
        for i in range(4):
            positions[i][0] -= 10
        self.do_step(positions, speed=50)
        sleep(0.1)
        self.stand()

    def lateral_right(self):
        """Custom lateral right movement"""
        positions = self.current_step_all_leg_value()
        # Shift all X coordinates right
        for i in range(4):
            positions[i][0] += 10
        self.do_step(positions, speed=50)
        sleep(0.1)
        self.stand()

# Kill camera processes
def kill_camera_processes():
    try:
        subprocess.run(['pkill', '-f', 'vilib'], capture_output=True)
        subprocess.run(['pkill', '-f', 'picamera'], capture_output=True)
        subprocess.run(['fuser', '-k', '/dev/video0'], capture_output=True, stderr=subprocess.DEVNULL)
        sleep(0.3)
    except:
        pass

# Initialize robot
crawler = UltimatePicrawler()

# Global variables
current_speed = 70
turbo_mode = False
stair_mode = False
camera_initialized = False
vilib_available = False

# Try camera import
try:
    from vilib import Vilib
    vilib_available = True
except ImportError:
    print('Camera not available - continuing without.')

MANUAL = '''
================================================
    BATTLE ROYALE ULTIMATE CONTROL SYSTEM
================================================
{}

STANDARD MOVEMENT:
    W: Forward          S: Backward
    A: Turn Left        D: Turn Right
    Q: Lateral Left     E: Lateral Right

    SPACE: Emergency Stop

SPEED CONTROL:
    1-9: Set Speed (10%-90%)
    0: Max Speed (100%)
    -/+: Decrease/Increase by 10%
    T: Toggle Turbo Mode (up to 150%)

STAIR CLIMBING MODE:
    M: Toggle Stair Mode {}

    In Stair Mode:
    R: Approach stairs
    U: Climb up one step
    J: Descend one step

SPECIAL ACTIONS:
    G: Stand position
    H: Sit position
    L: Look left
    K: Look right
    B: Wave
    N: Push up

CAMERA:
    P: Take Photo
    C: Restart camera

    Ctrl+C: Quit
================================================
Speed: {}% | Turbo: {} | Stairs: {} | Latency: ~{}ms
'''

def clear_screen():
    print('\033[2J\033[H', end='')

def show_status():
    clear_screen()

    if camera_initialized:
        camera_status = 'Camera: http://192.168.1.249:9000/mjpg'
    else:
        camera_status = 'Camera: Not initialized (Press C)'

    stair_status = '(Active)' if stair_mode else '(Press M)'
    turbo_status = 'ON' if turbo_mode else 'OFF'
    stairs_status = 'ON' if stair_mode else 'OFF'

    # Calculate response time
    if current_speed <= 100:
        latency = int(-14.5 * current_speed + 1500)
    else:
        latency = int(-9.9 * current_speed + 1000)

    print(MANUAL.format(
        camera_status,
        stair_status,
        current_speed,
        turbo_status,
        stairs_status,
        latency
    ))

def init_camera():
    """Initialize camera"""
    global camera_initialized

    if not vilib_available:
        return False

    try:
        print('Initializing camera...')
        kill_camera_processes()
        Vilib.camera_start(vflip=False, hflip=False)
        sleep(0.5)
        Vilib.display(local=False, web=True)
        sleep(0.5)
        camera_initialized = True
        print('Camera ready!')
        return True
    except Exception as e:
        print(f'Camera failed: {e}')
        camera_initialized = False
        return False

def handle_movement(key):
    """Handle all movement commands"""
    global stair_mode

    # Check if in stair mode for special commands
    if stair_mode:
        if key == 'r':
            print("\n🪜 Approaching stairs...")
            crawler.approach_stairs()
            return True
        elif key == 'u':
            print("\n⬆️ Climbing step...")
            crawler.climb_single_step()
            print("Step climbed!")
            return True
        elif key == 'j':
            print("\n⬇️ Descending step...")
            crawler.descend_step()
            print("Step descended!")
            return True

    # Normal movement commands (work in both modes)
    movements = {
        'w': ('forward', '⬆️'),
        's': ('backward', '⬇️'),
        'a': ('turn left', '⬅️'),
        'd': ('turn right', '➡️'),
    }

    if key in movements:
        action, icon = movements[key]
        # Use turbo speed if enabled
        speed = min(150, current_speed) if turbo_mode else current_speed
        crawler.do_action(action, 1, speed)
        return True

    # Lateral movements
    elif key == 'q':
        crawler.lateral_left()
        return True
    elif key == 'e':
        crawler.lateral_right()
        return True

    # Emergency stop
    elif key == ' ':
        crawler.stop()
        print("\n🛑 EMERGENCY STOP!")
        sleep(0.5)
        return True

    return False

def handle_special_actions(key):
    """Handle special robot actions"""

    if key == 'g':
        crawler.stand()
        return True
    elif key == 'h':
        crawler.sit()
        return True
    elif key == 'l':
        crawler.do_action('look left', 1, 50)
        return True
    elif key == 'k':
        crawler.do_action('look right', 1, 50)
        return True
    elif key == 'b':
        crawler.do_action('wave', 1, 50)
        return True
    elif key == 'n':
        crawler.do_action('push up', 3, 50)
        return True

    return False

def handle_speed(key):
    """Handle speed adjustments"""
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
        max_speed = 150 if turbo_mode else 100
        current_speed = min(max_speed, current_speed + 10)
        return True
    elif key == 't':
        # Toggle turbo
        turbo_mode = not turbo_mode
        if turbo_mode:
            print("\n⚡ TURBO MODE ON!")
            if current_speed <= 100:
                current_speed = 110
        else:
            print("\n Turbo mode off")
            if current_speed > 100:
                current_speed = 100
        sleep(0.5)
        return True

    return False

def handle_modes(key):
    """Handle mode switches"""
    global stair_mode

    if key == 'm':
        stair_mode = not stair_mode
        if stair_mode:
            print("\n🪜 STAIR MODE ACTIVATED")
            print("Use R to approach, U to climb, J to descend")
        else:
            print("\n Normal mode")
        sleep(0.5)
        return True

    return False

def take_photo():
    """Take a photo if camera available"""
    if not camera_initialized or not vilib_available:
        print('\nCamera not available')
        sleep(0.5)
        return

    from time import time, strftime, localtime
    timestamp = strftime('%Y%m%d_%H%M%S', localtime(time()))
    filename = f'ultimate_{timestamp}'
    path = '/home/silky/Pictures/'

    try:
        Vilib.take_photo(filename, path)
        print(f'\n📸 Photo: {path}{filename}.jpg')
    except Exception as e:
        print(f'\nPhoto failed: {e}')
    sleep(0.5)

def main():
    global current_speed, camera_initialized, stair_mode

    print('='*50)
    print('  BATTLE ROYALE ULTIMATE CONTROL SYSTEM')
    print('='*50)
    print('\n🎮 Full control with turbo speed and stair climbing!')
    print('⚡ Turbo: Press T | 🪜 Stairs: Press M')

    # Try camera
    if vilib_available:
        init_camera()

    print('\nRobot ready! Press ENTER to start...')
    input()

    # Initial stand
    crawler.stand()
    sleep(0.5)

    show_status()

    try:
        while True:
            # Read keyboard
            key = readchar.readkey()

            # Exit check
            if key == readchar.key.CTRL_C:
                break

            # Convert to lowercase
            if isinstance(key, str):
                key = key.lower()

            needs_refresh = False

            # Process commands in priority order

            # Movement (including stair commands)
            if handle_movement(key):
                needs_refresh = True
                if not stair_mode or key not in 'ruj':
                    sleep(0.02)  # Small delay for normal movement

            # Speed control
            elif handle_speed(key):
                needs_refresh = True

            # Mode switches
            elif handle_modes(key):
                needs_refresh = True

            # Special actions
            elif handle_special_actions(key):
                needs_refresh = True
                sleep(0.05)

            # Camera
            elif key == 'p':
                take_photo()
                needs_refresh = True

            elif key == 'c':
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

            # Loop delay
            if turbo_mode and not stair_mode:
                sleep(0.005)  # Minimal in turbo
            else:
                sleep(0.01)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\n❌ Error: {e}')
    finally:
        print('\n\nShutting down...')
        crawler.stop()
        if camera_initialized and vilib_available:
            try:
                Vilib.camera_close()
            except:
                pass
        print('Ultimate Control System terminated.')
        print('Good luck in battle! 🏁')

# Signal handler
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