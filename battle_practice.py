#!/usr/bin/env python3
'''
Battle Royale Practice Mode
Quick drills to master the controls before competition
'''

import sys
from picrawler import Picrawler
from time import sleep, time
import readchar

# Initialize robot
crawler = Picrawler()

def clear_screen():
    print('\033[2J\033[H', end='')

def practice_basic_movement():
    '''Practice WASD controls'''
    clear_screen()
    print('='*50)
    print('PRACTICE 1: Basic Movement (2 minutes)')
    print('='*50)
    print('\nTry these patterns:')
    print('1. Move in a square: W-D-S-A')
    print('2. Figure-8: W-D-W-A-W-D-W-A')
    print('3. Quick turns: A-A-D-D')
    print('\nPress SPACE when done, Ctrl+C to exit\n')

    speed = 70
    while True:
        key = readchar.readkey()
        if key == readchar.key.CTRL_C:
            return False
        if key == ' ':
            crawler.stop()
            return True

        key = key.lower() if isinstance(key, str) else key

        if key == 'w':
            crawler.do_action('forward', 1, speed)
        elif key == 's':
            crawler.do_action('backward', 1, speed)
        elif key == 'a':
            crawler.do_action('turn left', 1, speed)
        elif key == 'd':
            crawler.do_action('turn right', 1, speed)

        sleep(0.05)

def practice_sidestep():
    '''Practice the secret weapon - sidestep'''
    clear_screen()
    print('='*50)
    print('PRACTICE 2: Sidestep Mastery (1 minute)')
    print('='*50)
    print('\n🎯 YOUR SECRET WEAPON!')
    print('\nTry these combos:')
    print('1. Zigzag: W-Q-W-Q-W')
    print('2. Defensive wall: Q-Q-Q (move sideways along a line)')
    print('3. Dodge pattern: W-Q-S-Q')
    print('\nQ = Sidestep Left')
    print('Press SPACE when done\n')

    speed = 70
    while True:
        key = readchar.readkey()
        if key == readchar.key.CTRL_C:
            return False
        if key == ' ':
            crawler.stop()
            return True

        key = key.lower() if isinstance(key, str) else key

        if key == 'w':
            crawler.do_action('forward', 1, speed)
        elif key == 's':
            crawler.do_action('backward', 1, speed)
        elif key == 'q':
            print('SIDESTEP! ', end='', flush=True)
            crawler.do_action('lateral left', 1, speed)

        sleep(0.05)

def practice_speed_control():
    '''Practice speed changes'''
    clear_screen()
    print('='*50)
    print('PRACTICE 3: Speed Control (1 minute)')
    print('='*50)
    print('\nSpeed Settings:')
    print('1 = SLOW (40%) - For precise movements')
    print('2 = NORMAL (70%) - Default')
    print('3 = FAST (90%) - For rushing zones')
    print('\nTry:')
    print('1. Fast approach: Press 3, then W')
    print('2. Precision turn: Press 1, then A or D')
    print('3. Quick switch: 3-W-W-1-W')
    print('\nPress SPACE when done\n')

    speed = 70
    speed_name = 'NORMAL'

    while True:
        key = readchar.readkey()
        if key == readchar.key.CTRL_C:
            return False
        if key == ' ':
            crawler.stop()
            return True

        key = key.lower() if isinstance(key, str) else key

        if key == '1':
            speed = 40
            speed_name = 'SLOW'
            print(f'\n>>> Speed: {speed_name} ({speed}%)')
        elif key == '2':
            speed = 70
            speed_name = 'NORMAL'
            print(f'\n>>> Speed: {speed_name} ({speed}%)')
        elif key == '3':
            speed = 90
            speed_name = 'FAST'
            print(f'\n>>> Speed: {speed_name} ({speed}%)')
        elif key == 'w':
            crawler.do_action('forward', 1, speed)
        elif key == 's':
            crawler.do_action('backward', 1, speed)
        elif key == 'a':
            crawler.do_action('turn left', 1, speed)
        elif key == 'd':
            crawler.do_action('turn right', 1, speed)

        sleep(0.05)

def practice_timing():
    '''Practice 12-second timing'''
    clear_screen()
    print('='*50)
    print('PRACTICE 4: 12-Second Timing (1 minute)')
    print('='*50)
    print('\nEach team gets 12 seconds per turn!')
    print('\nInstructions:')
    print('1. Press W to start moving')
    print('2. Count "one-thousand, two-thousand..." to 10')
    print('3. Press SPACE to stop')
    print('4. See how close you got to 10 seconds!')
    print('\nPress W to start a timed run\n')

    while True:
        key = readchar.readkey()
        if key == readchar.key.CTRL_C:
            return False

        key = key.lower() if isinstance(key, str) else key

        if key == 'w':
            print('GO! Start counting...')
            start_time = time()
            crawler.do_action('forward', 20, 70)  # Move for up to 20 steps

            # Wait for space to stop
            while True:
                stop_key = readchar.readkey()
                if stop_key == ' ':
                    crawler.stop()
                    elapsed = time() - start_time
                    print(f'\nYou stopped at: {elapsed:.1f} seconds')

                    if elapsed < 9:
                        print('⚠️  Too early! Try to use more time')
                    elif elapsed > 11:
                        print('⚠️  Too late! Stop earlier')
                    elif 10 <= elapsed <= 10.5:
                        print('✅ PERFECT! Great timing!')
                    else:
                        print('✅ Good! Very close to optimal')

                    print('\nPress W to try again, or Ctrl+C to continue')
                    break

                sleep(0.05)

def practice_quick_180():
    '''Practice emergency 180 turn'''
    clear_screen()
    print('='*50)
    print('PRACTICE 5: Quick 180° Turn')
    print('='*50)
    print('\nEmergency escape move!')
    print('\nPress E to execute a quick 180° turn')
    print('Useful for:')
    print('• Quick retreat from danger')
    print('• Repositioning when blocked')
    print('• Confusing opponents')
    print('\nTry: W-W-E-W (advance, turn, retreat)')
    print('\nPress SPACE when done\n')

    speed = 70
    while True:
        key = readchar.readkey()
        if key == readchar.key.CTRL_C:
            return False
        if key == ' ':
            crawler.stop()
            return True

        key = key.lower() if isinstance(key, str) else key

        if key == 'w':
            crawler.do_action('forward', 1, speed)
        elif key == 's':
            crawler.do_action('backward', 1, speed)
        elif key == 'e':
            print('180° TURN! ', end='', flush=True)
            for _ in range(4):
                crawler.do_action('turn left', 1, 95)
                sleep(0.05)

        sleep(0.05)

def main():
    print('='*50)
    print('   BATTLE ROYALE - PRACTICE MODE')
    print('='*50)
    print('\nMaster these 5 skills to win:')
    print('1. Basic Movement (WASD)')
    print('2. Sidestep (Q) - Your secret weapon!')
    print('3. Speed Control (1-2-3)')
    print('4. 12-Second Timing')
    print('5. Quick 180° Turn (E)')
    print('\nPress ENTER to start practice...')
    input()

    try:
        # Run through each practice
        if not practice_basic_movement():
            return
        print('\n✅ Basic movement complete! Press ENTER for next drill...')
        input()

        if not practice_sidestep():
            return
        print('\n✅ Sidestep mastered! Press ENTER for next drill...')
        input()

        if not practice_speed_control():
            return
        print('\n✅ Speed control learned! Press ENTER for next drill...')
        input()

        if not practice_timing():
            return
        print('\n✅ Timing practiced! Press ENTER for final drill...')
        input()

        if not practice_quick_180():
            return

        # Final message
        clear_screen()
        print('='*50)
        print('   🏆 PRACTICE COMPLETE! 🏆')
        print('='*50)
        print('\nYou are ready for battle!')
        print('\nREMEMBER YOUR ADVANTAGES:')
        print('• Q (Sidestep) - PiCar-X cannot do this!')
        print('• Precision > Speed in tight spaces')
        print('• Count to 10 to avoid violations')
        print('• Use speed 3 for zones, speed 1 for cup')
        print('\nGood luck warrior! 🤖')

    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'\nError: {e}')
    finally:
        crawler.stop()
        print('\nPractice session ended.')

if __name__ == '__main__':
    main()