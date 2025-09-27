import pypandoc

# Full extracted text in markdown format
markdown_text = """# Challenge 1: Prepare for the Battle Royale

To complete this challenge successfully, ensure that:

- **Keyboard Control**
  - You can drive your robot and operate any movable components (head, arms, etc.) using only the keyboard.

- **Camera Livestream**
  - The robot’s camera is enabled and streaming live video to your laptop.
  - During the Battle Royale, you will not be able to look at the arena directly.
  - All navigation and decisions must be made using only your robot’s point of view (POV) on your laptop screen.

---

# Battle Royale – Official Rules

This is a challenge where you will be teaming up with two other hackathon teams and battle for first entry to *“the Marketplace”*.

## 1. Teams & Robots
- There are 3 teams total. Teams will change every match (you will work with more than just 2 teams!).
- Matches are always 2 teams on the field at a time.
  - Allotted total time per match: **12 mins.**
    - 4 mins warm up/strategy talk
    - 8 mins battle
- Each team fields 3 robots, one from each class.
- Before each match, teams must assign roles:
  - **1 Attacker** – aims to cross the Final Zone.
  - **2 Defenders** – protect your Attacker and block the opponent.

### Robot Classes

| Class     | Strengths                                                                 | Weaknesses                                           |
|-----------|---------------------------------------------------------------------------|-----------------------------------------------------|
| PiCrawler | Highly maneuverable                                                       | Slow                                                |
| PiDog     | Balanced and stable if controlled properly, excellent XYZ axis range vision | Slow and if not controlled properly, balance can be an issue |
| PiCar-X   | Fast                                                                      | Highly unmanoeuverable (solvable 😉)                 |

*Choose roles wisely: different robots have different strengths!*

---

## 2. Match Format
- Each team will play 2 matches total.
- Matches are played in a round-robin style (schedule provided at the event).

---

# Arena Layout

- The winner is the team whose Attacker reaches the far end of the Final Zone first and knocks over their opposition’s victory cup.

## 3. Arena Layout
The arena is approx 4m × 2m, divided lengthwise into four zones:

- **Staging Zone (0–25%)**
  - Starting area. No obstacles allowed.

- **Battle Zone (25–70%)**
  - All robots may move here. Obstacles are placed here.

- **Restricted Battle Zone (70–90%)**
  - Only 2 Defenders and 2 Attackers (per match) are allowed in this section at any time.

- **Final Zone (90–100%)**
  - Only Attackers are allowed. The finish line is here.

---

## 4. Obstacles
- Each team gets 1 obstacle.
- Obstacles can be placed in the Battle Zone (25–70%) **before play starts.**
- Hitting an obstacle results in losing a turn.
  - Once an obstacle is hit, the obstacle will be placed back and the robot moved to a safe maneuvering distance.

---

## 5. Turns & Timing
- Each team turn = approx **12 seconds.**
- Time can be spent fully on one robot or split evenly across two.
- A turn starts when a robot begins moving any part of its body and ends when it stops.

---

## 6. Movement Order
- Defenders move first (teams alternate).
- Once all Defenders cross the Staging Zone line → Attackers may move.

---

# Objectives & Victory

## 7. Objectives & Victory
- If neither Attacker reaches the goal within the allotted time, the match is a draw.
- **Objective:** Get your Attacker into the Final Zone and knock over your opposition’s victory cup!
  *(Knocking over your opposition’s obstacle results in loss!)*

---

## 8. Points System

| Outcome | Points | Description |
|---------|--------|-------------|
| Win     | 3      | Cross into the final stage and knock over the opposition’s cup |
| Draw    | 2      | Time runs out |
| Lose    | 1      | Other team knocks over your cup |

---

## 9. Fair Play
- **No contact:** The initiator of contact is disqualified.
- **No boxing-in:** You cannot completely surround or trap another robot.
- **Keep safe distance**
- **Respect timing:** No moving outside of your turn.
"""

# Save as markdown file
output_path = "/mnt/data/battle_royale_rules.md"
pypandoc.convert_text(markdown_text, 'md', format='md', outputfile=output_path, extra_args=['--standalone'])

output_path
