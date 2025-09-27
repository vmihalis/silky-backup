#!/usr/bin/env python3
'''
PiCrawler Stair Climbing Controller
Specialized movements for climbing small stairs (2-4 inches)
'''

import sys
import signal
from picrawler import Picrawler
from time import sleep
import readchar
import math

class StairClimber(Picrawler):
    """Extended Picrawler with stair climbing capabilities"""

    def __init__(self):
        super().__init__()

        # Stair climbing parameters
        self.step_height = 50  # Default step height (mm)
        self.climbing_speed = 30  # Slower for stability

        # Modified Z heights for stairs
        self.Z_HIGH_LIFT = -10  # Much higher lift for stairs
        self.Z_STAIR_REACH = -60  # Lower reach for next step
        self.Z_STABLE = -40  # Stable position during climb

        # Extended Y reach for stairs
        self.Y_STAIR_FORWARD = 70  # Extended forward reach
        self.Y_STAIR_PULL = 20  # Pull position

    def approach_stairs(self):
        """Align robot with stairs and prepare for climbing"""
        print("Approaching stairs...")
        # Lower body and extend front legs
        approach_position = [
            [60, 50, -45],  # Front-right: slightly forward
            [60, 50, -45],  # Front-left: slightly forward
            [60, 0, -35],   # Back-right: normal
            [60, 0, -35],   # Back-left: normal
        ]
        self.do_step(approach_position, speed=40)
        sleep(0.5)

    def lift_front_right(self):
        """Lift front-right leg high for stair"""
        positions = self.current_step_all_leg_value()
        # Lift front-right leg very high
        positions[0] = [65, self.Y_STAIR_FORWARD, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

    def place_front_right(self):
        """Place front-right leg on next step"""
        positions = self.current_step_all_leg_value()
        # Place leg down on step (higher Z than normal)
        positions[0] = [65, self.Y_STAIR_FORWARD, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

    def lift_front_left(self):
        """Lift front-left leg high for stair"""
        positions = self.current_step_all_leg_value()
        # Lift front-left leg very high
        positions[1] = [65, self.Y_STAIR_FORWARD, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

    def place_front_left(self):
        """Place front-left leg on next step"""
        positions = self.current_step_all_leg_value()
        # Place leg down on step
        positions[1] = [65, self.Y_STAIR_FORWARD, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

    def pull_body_up(self):
        """Pull body up using front legs"""
        print("Pulling up...")
        positions = self.current_step_all_leg_value()

        # Front legs pull back while rear legs push
        positions[0][1] = self.Y_STAIR_PULL  # Front-right pulls
        positions[1][1] = self.Y_STAIR_PULL  # Front-left pulls
        positions[2][1] = 30  # Back-right pushes
        positions[3][1] = 30  # Back-left pushes

        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.3)

    def lift_rear_legs(self):
        """Lift rear legs onto step"""
        positions = self.current_step_all_leg_value()

        # Lift back-right
        positions[2] = [60, 20, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Place back-right
        positions[2] = [60, 0, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Lift back-left
        positions[3] = [60, 20, self.Z_HIGH_LIFT]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

        # Place back-left
        positions[3] = [60, 0, self.Z_STABLE + 20]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.2)

    def climb_single_step(self):
        """Complete sequence for climbing one step"""
        print("\nClimbing step...")

        # Phase 1: Front legs up
        self.lift_front_right()
        self.place_front_right()
        self.lift_front_left()
        self.place_front_left()

        # Phase 2: Pull body up
        self.pull_body_up()

        # Phase 3: Rear legs up
        self.lift_rear_legs()

        # Stabilize
        self.stabilize_on_step()
        print("Step completed!")

    def stabilize_on_step(self):
        """Stabilize position after climbing"""
        stable_position = [
            [60, 30, self.Z_STABLE + 20],
            [60, 30, self.Z_STABLE + 20],
            [60, 0, self.Z_STABLE + 20],
            [60, 0, self.Z_STABLE + 20],
        ]
        self.do_step(stable_position, speed=30)
        sleep(0.5)

    def descend_step(self):
        """Descend a single step (reverse of climb)"""
        print("\nDescending step...")

        # Lower front legs first
        positions = self.current_step_all_leg_value()

        # Extend front-right down
        positions[0] = [70, 60, self.Z_STAIR_REACH]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.3)

        # Extend front-left down
        positions[1] = [70, 60, self.Z_STAIR_REACH]
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.3)

        # Shift weight forward and lower rear
        positions[2][2] = self.Z_HIGH_LIFT
        positions[3][2] = self.Z_HIGH_LIFT
        self.do_step(positions, speed=self.climbing_speed)
        sleep(0.3)

        # Complete descent
        self.stand()
        print("Descended step!")

    def emergency_recover(self):
        """Emergency recovery if stuck or tipping"""
        print("\n⚠️ EMERGENCY RECOVERY!")
        # Return to most stable position
        emergency_position = [
            [60, 30, -50],
            [60, 30, -50],
            [60, 0, -50],
            [60, 0, -50],
        ]
        self.do_step(emergency_position, speed=20)
        sleep(1)
        self.stand()

# Initialize stair climber
crawler = StairClimber()
current_mode = 'normal'
auto_climb = False

MANUAL = '''
================================================
        PICRAWLER STAIR CLIMBING SYSTEM
================================================
Current Mode: {}

MOVEMENT CONTROLS:
    W: Forward (normal)     S: Backward (normal)
    A: Turn Left           D: Turn Right

STAIR CLIMBING:
    R: Approach stairs (align robot)
    C: Climb single step
    V: Descend single step

    T: Auto-climb mode (continuous)

ADJUSTMENT:
    1/2: Decrease/Increase climb speed
    H/J: Adjust step height estimate

SAFETY:
    SPACE: Emergency stop
    E: Emergency recovery

    Q: Stand position
    X: Sit position

    Ctrl+C: Quit
================================================
Climb Speed: {}% | Step Height: {}mm | Auto: {}
'''

def show_status():
    """Display current status"""
    print('\033[2J\033[H', end='')
    print(MANUAL.format(
        current_mode.upper(),
        crawler.climbing_speed,
        crawler.step_height,
        'ON' if auto_climb else 'OFF'
    ))

def handle_movement(key):
    """Handle movement commands"""
    global current_mode, auto_climb

    if key == 'w':
        # Normal forward
        crawler.do_action('forward', 1, 50)
        return True
    elif key == 's':
        # Normal backward
        crawler.do_action('backward', 1, 50)
        return True
    elif key == 'a':
        crawler.do_action('turn left', 1, 50)
        return True
    elif key == 'd':
        crawler.do_action('turn right', 1, 50)
        return True
    elif key == 'r':
        # Approach stairs
        current_mode = 'approach'
        crawler.approach_stairs()
        return True
    elif key == 'c':
        # Climb single step
        current_mode = 'climbing'
        crawler.climb_single_step()
        current_mode = 'normal'
        return True
    elif key == 'v':
        # Descend step
        current_mode = 'descending'
        crawler.descend_step()
        current_mode = 'normal'
        return True
    elif key == 't':
        # Toggle auto-climb
        auto_climb = not auto_climb
        if auto_climb:
            print("\n🔄 Auto-climb ON - Press T to stop")
        else:
            print("\n⏹ Auto-climb OFF")
        sleep(0.5)
        return True
    elif key == 'q':
        crawler.stand()
        return True
    elif key == 'x':
        crawler.sit()
        return True
    elif key == 'e':
        # Emergency recovery
        crawler.emergency_recover()
        current_mode = 'normal'
        return True
    elif key == ' ':
        # Emergency stop
        crawler.stop()
        auto_climb = False
        current_mode = 'stopped'
        print("\n🛑 EMERGENCY STOP!")
        sleep(0.5)
        return True

    return False

def handle_adjustments(key):
    """Handle speed and height adjustments"""
    if key == '1':
        crawler.climbing_speed = max(10, crawler.climbing_speed - 5)
        print(f"\nClimb speed: {crawler.climbing_speed}%")
        sleep(0.3)
        return True
    elif key == '2':
        crawler.climbing_speed = min(60, crawler.climbing_speed + 5)
        print(f"\nClimb speed: {crawler.climbing_speed}%")
        sleep(0.3)
        return True
    elif key == 'h':
        crawler.step_height = max(30, crawler.step_height - 10)
        print(f"\nStep height: {crawler.step_height}mm")
        sleep(0.3)
        return True
    elif key == 'j':
        crawler.step_height = min(100, crawler.step_height + 10)
        print(f"\nStep height: {crawler.step_height}mm")
        sleep(0.3)
        return True

    return False

def main():
    global current_mode, auto_climb

    print('='*50)
    print('   PICRAWLER STAIR CLIMBING SYSTEM')
    print('='*50)
    print('\n⚠️  Designed for small stairs (2-4 inches)')
    print('Start with slow speeds and adjust as needed')
    print('\nPress ENTER to continue...')
    input()

    # Initial stand position
    crawler.stand()
    sleep(1)

    show_status()

    try:
        while True:
            # Auto-climb mode
            if auto_climb and current_mode != 'stopped':
                crawler.climb_single_step()
                sleep(1)
                show_status()
                continue

            # Read keyboard
            key = readchar.readkey()

            if key == readchar.key.CTRL_C:
                break

            if isinstance(key, str):
                key = key.lower()

            needs_refresh = False

            # Handle commands
            if handle_movement(key):
                needs_refresh = True
            elif handle_adjustments(key):
                needs_refresh = True

            if needs_refresh:
                show_status()

            sleep(0.02)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\n❌ Error: {e}')
        crawler.emergency_recover()
    finally:
        print('\n\nShutting down stair climber...')
        auto_climb = False
        crawler.stand()
        sleep(0.5)
        crawler.stop()
        print('Stair climbing system terminated.')

# Signal handler
def signal_handler(sig, frame):
    print('\nShutdown signal received...')
    crawler.stop()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    main()