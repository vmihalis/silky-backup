#!/usr/bin/env python3
'''
Battle Royale EXTREME Speed Controller
Direct servo manipulation for maximum possible speed
WARNING: This bypasses many safety features. Use at your own risk!
'''

import sys
import os
import signal
import subprocess
from time import sleep, time
import readchar
import math

# Import robot libraries
from robot_hat import Robot, utils
from picrawler import Picrawler

class ExtremePicrawler(Picrawler):
    """Extended Picrawler with extreme speed optimizations"""

    def __init__(self):
        super().__init__()
        # Override max DPS for extreme speed
        self.max_dps = 700  # Push servos to limit

    def do_action_extreme(self, motion_name, step=1, speed=100):
        """Execute actions with minimal delays and optimized patterns"""
        try:
            for _ in range(step):
                self.move_list.stand_position = self.stand_position
                if motion_name in ["forward", "backward", "turn left", "turn right"]:
                    self.stand_position = self.stand_position + 1 & 1

                action = self.move_list[motion_name]

                # Skip intermediate steps for extreme speed
                if speed >= 150 and len(action) > 2:
                    # Only do first, middle, and last steps at extreme speeds
                    reduced_action = [action[0], action[len(action)//2], action[-1]]
                    for _step in reduced_action:
                        self.do_step(_step, speed=speed)
                else:
                    for _step in action:
                        self.do_step(_step, speed=speed)
        except AttributeError:
            print(f"Action {motion_name} not found")

    def servo_move_extreme(self, targets, speed=100):
        """Direct servo control with minimal overhead"""
        if speed <= 100:
            # Use normal servo_move for standard speeds
            self.servo_move(targets, speed)
        else:
            # Extreme mode - direct control
            step_time = max(2, int(200/speed))  # Ultra-fast stepping
            delta = []

            for i in range(self.pin_num):
                value = targets[i] - self.servo_positions[i]
                delta.append(value)

            max_delta = max(abs(d) for d in delta)
            if max_delta == 0:
                return

            # Calculate steps based on extreme speed
            max_steps = max(1, int(max_delta / (speed/20)))

            for step in range(max_steps):
                for j in range(self.pin_num):
                    self.servo_positions[j] += delta[j] / max_steps
                self.servo_write_all(self.servo_positions)
                if step_time > 0:
                    sleep(step_time / 1000.0)

# Kill camera processes
def kill_camera_processes():
    try:
        subprocess.run(['pkill', '-f', 'vilib'], capture_output=True)
        subprocess.run(['pkill', '-f', 'picamera'], capture_output=True)
        subprocess.run(['fuser', '-k', '/dev/video0'], capture_output=True, stderr=subprocess.DEVNULL)
        sleep(0.2)
    except:
        pass

# Initialize extreme crawler
crawler = ExtremePicrawler()

# Global variables
current_speed = 100
extreme_mode = False
ultra_mode = False
movement_buffer = []  # Buffer movements for batch execution

# Try camera import
vilib_available = False
camera_initialized = False
try:
    from vilib import Vilib
    vilib_available = True
except ImportError:
    print('Camera not available - continuing without.')

MANUAL = '''
================================================
     BATTLE ROYALE EXTREME SPEED CONTROLLER
================================================
{}

STANDARD CONTROLS:
    W/S: Forward/Backward    A/D: Turn Left/Right
    Q/E: Lateral Left/Right  SPACE: Emergency Stop

SPEED MODES:
    1-9: Standard Speed (10%-90%)
    0: Max Standard (100%)

EXTREME MODES:
    X: Toggle Extreme Mode (100-200%)
    Z: Ultra Mode (200-300% - DANGER!)
    V: Viper Strike (300%+ burst)

    -/+: Adjust speed by 10%

ADVANCED:
    B: Buffer movements (batch execute)
    R: Execute buffered movements

    P: Photo  C: Camera  Ctrl+C: Quit
================================================
Speed: {}% | Mode: {} | Latency: ~{}ms
'''

def show_status():
    print('\033[2J\033[H', end='')

    camera_status = 'Camera: Ready' if camera_initialized else 'Camera: Disabled'

    if ultra_mode:
        mode = 'ULTRA EXTREME'
    elif extreme_mode:
        mode = 'EXTREME'
    else:
        mode = 'Standard'

    # Calculate latency
    if current_speed <= 100:
        latency = int(-14.5 * current_speed + 1500)
    else:
        latency = max(5, int(200/current_speed))

    print(MANUAL.format(camera_status, current_speed, mode, latency))

    if current_speed >= 200:
        print('\n⚠️  WARNING: Extreme speeds active! Monitor servo heat!')
    if len(movement_buffer) > 0:
        print(f'📦 Buffered movements: {len(movement_buffer)}')

def handle_extreme_movement(key):
    """Handle movements with extreme optimizations"""
    global movement_buffer

    movements = {
        'w': 'forward',
        's': 'backward',
        'a': 'turn left',
        'd': 'turn right',
        'q': 'lateral left',
        'e': 'lateral right'
    }

    if key == 'b':
        # Toggle buffer mode
        if len(movement_buffer) == 0:
            print('\n📦 Movement buffering ON - Press R to execute')
            movement_buffer = ['buffering']
        else:
            movement_buffer = []
            print('\n📦 Buffer cleared')
        sleep(0.5)
        return True

    elif key == 'r' and len(movement_buffer) > 1:
        # Execute buffered movements
        print(f'\n⚡ Executing {len(movement_buffer)-1} buffered movements...')
        movement_buffer = movement_buffer[1:]  # Remove 'buffering' marker

        # Execute all buffered movements rapidly
        for move in movement_buffer:
            if extreme_mode or ultra_mode:
                crawler.do_action_extreme(move, 1, current_speed)
            else:
                crawler.do_action(move, 1, current_speed)

        movement_buffer = []
        return True

    elif key in movements:
        if len(movement_buffer) > 0:
            # Add to buffer
            movement_buffer.append(movements[key])
            print(f'📦 Buffered: {movements[key]}')
            return False
        else:
            # Execute immediately
            if extreme_mode or ultra_mode:
                crawler.do_action_extreme(movements[key], 1, current_speed)
            else:
                crawler.do_action(movements[key], 1, current_speed)
            return True

    elif key == ' ':
        # Emergency stop - clear buffer too
        crawler.stop()
        movement_buffer = []
        print('\n🛑 EMERGENCY STOP!')
        sleep(0.5)
        return True

    return False

def handle_speed_control(key):
    """Handle speed adjustments including extreme modes"""
    global current_speed, extreme_mode, ultra_mode

    if key in '1234567890':
        extreme_mode = False
        ultra_mode = False
        current_speed = 100 if key == '0' else int(key) * 10
        return True

    elif key == '-':
        current_speed = max(10, current_speed - 10)
        return True

    elif key in ('+', '='):
        max_speed = 300 if ultra_mode else (200 if extreme_mode else 100)
        current_speed = min(max_speed, current_speed + 10)
        return True

    elif key == 'x':
        # Toggle extreme mode
        extreme_mode = not extreme_mode
        ultra_mode = False
        if extreme_mode:
            current_speed = min(200, max(110, current_speed))
            print('\n⚡ EXTREME MODE ACTIVATED!')
        else:
            current_speed = min(100, current_speed)
            print('\n Standard mode')
        sleep(0.5)
        return True

    elif key == 'z':
        # Ultra mode
        ultra_mode = True
        extreme_mode = True
        current_speed = 250
        print('\n⚡⚡ ULTRA MODE - MAXIMUM OVERDRIVE!')
        sleep(0.5)
        return True

    elif key == 'v':
        # Viper strike - momentary burst
        print('\n🐍 VIPER STRIKE!')
        old_speed = current_speed
        crawler.do_action_extreme('forward', 1, 300)
        current_speed = old_speed
        return True

    return False

def main():
    global current_speed, camera_initialized

    print('='*50)
    print('  BATTLE ROYALE EXTREME SPEED CONTROLLER')
    print('='*50)
    print('\n⚡ Extreme speeds available!')
    print('⚠️  WARNING: This can damage servos if used carelessly!')
    print('\nPress ENTER to acknowledge risks and continue...')
    input()

    # Try camera init if available
    if vilib_available:
        try:
            kill_camera_processes()
            Vilib.camera_start(vflip=False, hflip=False)
            Vilib.display(local=False, web=True)
            camera_initialized = True
            print('Camera ready at: http://192.168.1.249:9000/mjpg')
        except:
            print('Camera disabled - continuing without.')

    show_status()

    try:
        last_action_time = time()

        while True:
            key = readchar.readkey()

            if key == readchar.key.CTRL_C:
                break

            if isinstance(key, str):
                key = key.lower()

            needs_refresh = False

            # Handle movement with extreme optimizations
            if handle_extreme_movement(key):
                needs_refresh = True
                # Variable delay based on mode
                if ultra_mode:
                    pass  # No delay in ultra mode!
                elif extreme_mode:
                    sleep(0.001)
                else:
                    sleep(0.01)

            # Handle speed control
            elif handle_speed_control(key):
                needs_refresh = True

            # Photo
            elif key == 'p' and camera_initialized:
                from time import strftime, localtime
                timestamp = strftime('%Y%m%d_%H%M%S', localtime(time()))
                Vilib.take_photo(f'extreme_{timestamp}', '/home/silky/Pictures/')
                print(f'\n📸 Photo saved!')
                sleep(0.5)
                needs_refresh = True

            # Display refresh
            if needs_refresh:
                show_status()

            # Ultra-minimal loop delay
            if ultra_mode:
                pass  # No delay at all in ultra mode!
            elif extreme_mode:
                sleep(0.001)
            else:
                sleep(0.005)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\n❌ Error: {e}')
    finally:
        print('\n\nShutting down EXTREME system...')
        crawler.stop()
        if camera_initialized:
            try:
                Vilib.camera_close()
            except:
                pass
        print('EXTREME controller terminated.')
        print('🏁 May the fastest survive!')

# Signal handlers
def signal_handler(sig, frame):
    crawler.stop()
    if camera_initialized:
        try:
            Vilib.camera_close()
        except:
            pass
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    main()