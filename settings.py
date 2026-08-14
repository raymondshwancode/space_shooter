# settings.py
"""Space Shooter Configuration"""

import os

# Path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "assets", "images")

# Screen
WIDTH = 600
HEIGHT = 800
FPS = 60
TITLE = "Space Shooter"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 50)
PURPLE = (180, 50, 255)
CYAN = (50, 255, 255)

# Ukuran gambar pesawat (piksel)
PLAYER_SIZE = (50, 40)
ENEMY_BASIC_SIZE = (30, 30)
ENEMY_ZIGZAG_SIZE = (35, 28)
ENEMY_SHOOTER_SIZE = (35, 35)
ENEMY_TANK_SIZE = (45, 40)
BOSS_SIZE = (120, 80)

# Player
PLAYER_SPEED = 6
PLAYER_HEALTH = 100
PLAYER_SHOOT_DELAY = 200      # ms

# Bullets
BULLET_SPEED = 12
BULLET_DAMAGE = 1
ENEMY_BULLET_SPEED = 6

# Enemies
ENEMY_SPAWN_DELAY = 1000      # ms
WAVE_ENEMY_COUNT = 10
BOSS_WAVE_INTERVAL = 5

# Power-ups
POWERUP_SPEED = 3
POWERUP_CHANCE = 0.2          # 20% drop rate

# ===== BOSS AI CONFIGURATION =====

# Charging Attack
BOSS_CHARGING_LOCK_ON_DURATION = 1500   # ms - time to face player before charging
BOSS_CHARGING_SPEED = 12                # pixels/frame - speed during charge
BOSS_CHARGING_DURATION = 800            # ms - how long the charge lasts
BOSS_CHARGING_DAMAGE = 20               # damage when boss collides with player
BOSS_CHARGING_COOLDOWN = 5000           # ms - min time between charges
BOSS_CHARGING_MIN_HEALTH_PERCENT = 0    # available from start

# Minion Beacon Forcefield
BOSS_MINION_TRIGGER_HEALTH = 0.5        # at 50% health
BOSS_MINION_COUNT = 3
BOSS_MINION_HEALTH = 15
BOSS_MINION_SPEED = 1.5
BOSS_MINION_DISTANCE = 80               # distance from boss center

# Multi-Directional Laser
BOSS_LASER_TRIGGER_HEALTH = 0.25        # at 25% health
BOSS_LASER_CENTER_MOVE_SPEED = 6        # pixels/frame - speed gliding to center
BOSS_LASER_CENTER_ARRIVAL_THRESHOLD = 10  # pixels - distance to consider "arrived"
BOSS_LASER_PREPARATION_DURATION = 500   # ms - charge-up time at center
BOSS_LASER_PATTERN_INTERVAL = 800       # ms - time between PLUS/CROSS switches
BOSS_LASER_ATTACK_DURATION = 6000       # ms - total laser attack duration
BOSS_LASER_DAMAGE = 5                   # damage per frame on collision
BOSS_LASER_DAMAGE_INTERVAL = 50         # ms - cooldown between damage ticks
BOSS_LASER_WIDTH = 20

# Infinity Movement
BOSS_INFINITY_SPEED = 2.0               # movement speed factor
BOSS_INFINITY_WIDTH = 150               # width of the figure-eight
BOSS_INFINITY_HEIGHT = 100              # height of the figure-eight
BOSS_INFINITY_CENTER_Y = 120            # vertical center point

# Attack Selection
BOSS_NORMAL_ATTACK_DELAY = 1500         # ms between normal attacks
BOSS_ATTACK_SELECTION_DELAY = 4000      # ms before considering special attacks

# Game states
class State:
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3
    BOSS_WARNING = 4
