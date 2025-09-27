# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Raspberry Pi robotics control system for the SunFounder PiCrawler robot, used in Battle Royale challenges. The codebase includes libraries for robot control, camera streaming, and various challenge implementations.

## Development Commands

### Installation
```bash
# Install PiCrawler library
cd picrawler
sudo python3 setup.py install

# Install Robot HAT library
cd robot-hat
sudo python3 setup.py install

# Install vision library (vilib) if needed
cd vilib
sudo python3 setup.py install
```

### Running the Battle Royale Control System
```bash
sudo python3 battle_royale_fixed.py
```

## Architecture Overview

### Core Libraries

1. **picrawler**: Main robot control library
   - Handles movement commands (forward, backward, lateral, turning)
   - Speed control and gait patterns
   - Depends on robot_hat and readchar

2. **robot-hat**: Hardware abstraction layer
   - PWM output and ADC input extensions
   - Motor driver control
   - Bluetooth and I2S audio support
   - Direct GPIO access from Raspberry Pi

3. **vilib**: Vision processing library
   - Camera initialization and control
   - Web streaming capabilities (default port 9000)
   - Photo capture functionality

### Key Components

- **battle_royale_fixed.py**: Main control system for Battle Royale challenges
  - Keyboard-controlled robot movement (WASD + QE for lateral)
  - Speed control (1-9, 0 for max, +/- for increments)
  - Camera streaming with fallback handling
  - Emergency stop with spacebar

### Battle Royale Challenge Requirements

Per CHALLENGE.md, the system must support:
- Full keyboard control of robot movement and components
- Live camera feed streaming to laptop (http://192.168.1.249:9000/mjpg)
- Navigation using only the robot's POV during battles
- Support for three robot classes: PiCrawler, PiDog, PiCar-X

### Important Implementation Details

- Camera processes are killed before initialization to prevent conflicts
- System continues to function even if camera fails to initialize
- Movement commands use the Picrawler.do_action() method with speed parameter
- Signal handlers ensure clean shutdown of camera and robot on exit

## Dependencies

- **Python Libraries**: robot_hat (>=2.0.0), readchar, vilib (optional for camera)
- **System**: Raspberry Pi with Robot HAT board
- **Network**: Configured for 192.168.1.x subnet for camera streaming