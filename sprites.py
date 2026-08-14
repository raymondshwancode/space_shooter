# sprites.py
import math
import random

import pygame

from settings import *
from assets import load_image


class Player(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__()
        self.groups_ref = groups

        # Gambar pesawat diambil dari file
        self.image = load_image("Player.png", PLAYER_SIZE)
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        # Stats
        self.health = PLAYER_HEALTH
        self.max_health = PLAYER_HEALTH
        self.speed = PLAYER_SPEED
        self.score = 0

        # Shooting
        self.shoot_delay = PLAYER_SHOOT_DELAY
        self.last_shot = 0
        self.shot_type = 'single'      # single, double, triple

        # Power-up (diisi pada pertemuan berikutnya)
        self.powerup_timers = {}
        self.shield_active = False
        self.laser = None

        # Add to groups
        groups['all'].add(self)
        groups['player'].add(self)

    def update(self, dt_ms):
        # Handle input
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - \
             (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - \
             (keys[pygame.K_UP] or keys[pygame.K_w])

        # Apply speed boost if active
        speed = self.speed
        if 'speed' in self.powerup_timers:
            speed *= 1.5

        # Move
        self.rect.x += dx * speed
        self.rect.y += dy * speed

        # Keep in bounds
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # Auto-shoot if holding space
        if keys[pygame.K_SPACE]:
            self.shoot()

        # Update power-up timers
        self.update_powerups(dt_ms)


    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot < self.shoot_delay:
            return
        self.last_shot = now

        if self.shot_type == 'single':
            Bullet(self.rect.centerx, self.rect.top, self.groups_ref)
        elif self.shot_type == 'double':
            Bullet(self.rect.left + 10, self.rect.top, self.groups_ref)
            Bullet(self.rect.right - 10, self.rect.top, self.groups_ref)
        elif self.shot_type == 'triple':
            Bullet(self.rect.centerx, self.rect.top, self.groups_ref)
            Bullet(self.rect.left + 5, self.rect.top, self.groups_ref, -2)
            Bullet(self.rect.right - 5, self.rect.top, self.groups_ref, 2)

    def update_powerups(self, dt_ms):
        """Update power-up durations"""
        expired = []
        for name in list(self.powerup_timers):
            self.powerup_timers[name] -= dt_ms
            if self.powerup_timers[name] <= 0:
                expired.append(name)

        for name in expired:
            del self.powerup_timers[name]
            self.on_powerup_end(name)

    def on_powerup_end(self, name):
        """Handle power-up expiration"""
        if name in ['double', 'triple']:
            self.shot_type = 'single'
        elif name == 'shield':
            self.shield_active = False
        elif name == 'laser':
            if self.laser:
                self.laser.kill()
                self.laser = None

    def take_damage(self, amount):
        """Take damage if not shielded"""
        if self.shield_active:
            return False
        self.health -= amount
        return True

    def reset(self):
        self.rect.midbottom = (WIDTH // 2, HEIGHT - 20)
        self.health = self.max_health
        self.score = 0
        self.shot_type = 'single'
        self.powerup_timers.clear()
        self.shield_active = False

    def apply_powerup(self, powerup_type):
        """Apply power-up effect"""
        if powerup_type == 'health':
            self.health = min(self.max_health, self.health + 25)

        elif powerup_type == 'double':
            self.shot_type = 'double'
            self.powerup_timers['double'] = 10000

        elif powerup_type == 'triple':
            self.shot_type = 'triple'
            self.powerup_timers['triple'] = 8000

        elif powerup_type == 'speed':
            self.powerup_timers['speed'] = 8000

        elif powerup_type == 'shield':
            self.shield_active = True
            self.powerup_timers['shield'] = 5000
        elif powerup_type == 'laser':
            # spawn a continuous laser that one-shots enemies for 30s
            self.powerup_timers['laser'] = 3000
            if not self.laser:
                self.laser = Laser(self, self.groups_ref)
    

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, groups, dx=0):
        super().__init__()
        self.image = pygame.Surface((6, 15), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (255, 24, 24), (1, 0, 4, 15))
        pygame.draw.rect(self.image, WHITE, (2, 0, 2, 15))
        self.rect = self.image.get_rect(midbottom=(x, y))

        self.speed = BULLET_SPEED
        self.dx = dx                  # For angled shots
        self.damage = BULLET_DAMAGE

        groups['all'].add(self)
        groups['player_bullets'].add(self)

    def update(self, dt_ms):
        self.rect.y -= self.speed
        self.rect.x += self.dx
        if self.rect.bottom < 0:
            self.kill()


class Laser(pygame.sprite.Sprite):
    """Continuous big laser that follows the player and kills enemies on contact."""
    def __init__(self, player, groups):
        super().__init__()
        self.player = player
        self.groups_ref = groups

        # tall transparent surface; we'll position its bottom at player's top
        width = 12
        self.image = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
        # Draw a bright beam with glow
        beam_rect = pygame.Rect(0, 0, width, HEIGHT)
        pygame.draw.rect(self.image, (255, 50, 50, 180), beam_rect)
        # add inner bright core
        core = pygame.Surface((width // 2, HEIGHT), pygame.SRCALPHA)
        core.fill((255, 200, 50, 220))
        self.image.blit(core, (width // 4, 0))

        self.rect = self.image.get_rect()
        # Add to groups so it gets updated and drawn
        groups['all'].add(self)

    def update(self, dt_ms):
        # follow player's x position; bottom aligns to player's top
        self.rect.midbottom = (self.player.rect.centerx, self.player.rect.top)

        # Kill any enemies touching the beam
        enemies_hit = pygame.sprite.spritecollide(self, self.groups_ref['enemies'], False)
        for enemy in enemies_hit:
            enemy.die()

class Enemy(pygame.sprite.Sprite):
    """Base enemy class"""

    IMAGE_FILE = "enemy_basic.png"
    IMAGE_SIZE = ENEMY_BASIC_SIZE

    def __init__(self, x, y, groups):
        super().__init__()
        self.groups_ref = groups

        # Gambar musuh diambil dari file
        self.base_image = load_image(self.IMAGE_FILE, self.IMAGE_SIZE)
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(x, y))

        self.health = 1
        self.max_health = 1
        self.speed = 2
        self.points = 100
        self.flash_timer = 0

        groups['all'].add(self)
        groups['enemies'].add(self)

    def update(self, dt_ms):
        self.update_flash(dt_ms)
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.die()
            return True
        self.flash()
        return False

    def die(self, award_points=True):
        if award_points:
            player = self.groups_ref['player'].sprite
            if player:
                player.score += self.points

        # Spawn explosion
        Explosion(self.rect.center, self.groups_ref)

        # Chance to drop power-up
        if random.random() < POWERUP_CHANCE:
            PowerUp(self.rect.centerx, self.rect.centery, self.groups_ref)

        self.kill()

    def update_flash(self, dt_ms):
        if self.flash_timer > 0:
            self.flash_timer -= dt_ms
            if self.flash_timer <= 0:
                self.image = self.base_image

    def flash(self):
        """Flash putih saat kena damage"""
        flash_img = self.base_image.copy()
        flash_img.fill((255, 255, 255, 100),
                       special_flags=pygame.BLEND_RGBA_ADD)
        self.image = flash_img
        self.flash_timer = 80          # ms


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, groups, target_x=None, target_y=None):
        super().__init__()
        self.image = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(self.image, RED, (4, 4), 4)
        pygame.draw.circle(self.image, YELLOW, (4, 4), 2)
        self.rect = self.image.get_rect(center=(x, y))

        # Calculate direction
        if target_x is not None:
            dx = target_x - x
            dy = target_y - y
            dist = max(1, math.sqrt(dx * dx + dy * dy))
            self.vx = (dx / dist) * ENEMY_BULLET_SPEED
            self.vy = (dy / dist) * ENEMY_BULLET_SPEED
        else:
            self.vx = 0
            self.vy = ENEMY_BULLET_SPEED

        self.damage = 10

        groups['all'].add(self)
        groups['enemy_bullets'].add(self)

    def update(self, dt_ms):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if not pygame.Rect(0, 0, WIDTH, HEIGHT).colliderect(self.rect):
            self.kill()

class ZigzagEnemy(Enemy):
    """Enemy yang bergerak zigzag"""

    IMAGE_FILE = "enemy_zigzag.png"
    IMAGE_SIZE = ENEMY_ZIGZAG_SIZE

    def __init__(self, x, y, groups):
        super().__init__(x, y, groups)
        self.points = 150
        self.time = 0
        self.amplitude = 100
        self.frequency = 0.05
        self.start_x = x

    def update(self, dt_ms):
        self.update_flash(dt_ms)
        self.time += 1
        self.rect.y += self.speed
        self.rect.centerx = self.start_x + \
            math.sin(self.time * self.frequency) * self.amplitude
        if self.rect.top > HEIGHT:
            self.kill()

class ShooterEnemy(Enemy):
    """Enemy yang menembak ke player"""

    IMAGE_FILE = "enemy_shooter.png"
    IMAGE_SIZE = ENEMY_SHOOTER_SIZE

    def __init__(self, x, y, groups):
        super().__init__(x, y, groups)
        self.health = 2
        self.max_health = 2
        self.points = 200
        self.shoot_delay = 2000
        self.last_shot = 0
        self.speed = 1.5

    def update(self, dt_ms):
        super().update(dt_ms)

        # Shoot at player
        now = pygame.time.get_ticks()
        if now - self.last_shot >= self.shoot_delay:
            self.last_shot = now
            player = self.groups_ref['player'].sprite
            if player:
                EnemyBullet(self.rect.centerx, self.rect.bottom,
                            self.groups_ref,
                            player.rect.centerx, player.rect.centery)

class TankEnemy(Enemy):
    """Enemy kuat dengan banyak HP"""

    IMAGE_FILE = "enemy_tank.png"
    IMAGE_SIZE = ENEMY_TANK_SIZE

    def __init__(self, x, y, groups):
        super().__init__(x, y, groups)
        self.health = 5
        self.max_health = 5
        self.points = 300
        self.speed = 1

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, groups, size='normal'):
        super().__init__()
        self.size = 30 if size == 'normal' else 60
        self.frames = self._create_frames()
        self.frame_index = 0
        self.frame_rate = 50           # ms per frame
        self.timer = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=center)
        groups['all'].add(self)

    def _create_frames(self):
        frames = []
        colors = [YELLOW, (255, 165, 0), RED, (100, 50, 50)]
        for i, color in enumerate(colors):
            size = self.size - i * (self.size // 5)
            frame = pygame.Surface((self.size * 2, self.size * 2),
                                   pygame.SRCALPHA)
            pygame.draw.circle(frame, color, (self.size, self.size), size)

            # Add some random particles
            for _ in range(5):
                px = self.size + random.randint(-size, size)
                py = self.size + random.randint(-size, size)
                pygame.draw.circle(frame, color, (px, py), 3)

            frames.append(frame)
        return frames

    def update(self, dt_ms):
        self.timer += dt_ms
        if self.timer >= self.frame_rate:
            self.timer = 0
            self.frame_index += 1
            if self.frame_index >= len(self.frames):
                self.kill()
            else:
                self.image = self.frames[self.frame_index]

class PowerUp(pygame.sprite.Sprite):
    TYPES = ['health', 'double', 'triple', 'speed', 'shield', 'laser']

    COLORS = {
        'health': GREEN,
        'double': YELLOW,
        'triple': (255, 165, 0),
        'speed': CYAN,
        'shield': PURPLE,
        'laser': (255, 100, 100)
    }

    def __init__(self, x, y, groups, powerup_type=None):
        super().__init__()
        self.type = powerup_type or random.choice(self.TYPES)
        self.color = self.COLORS[self.type]
        self.image = self._create_image()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = POWERUP_SPEED
        self.bob_timer = 0
        self.start_x = x

        groups['all'].add(self)
        groups['powerups'].add(self)

    def _create_image(self):
        img = pygame.Surface((24, 24), pygame.SRCALPHA)
        # Outer glow
        pygame.draw.circle(img, (*self.color[:3], 100), (12, 12), 12)
        # Inner circle
        pygame.draw.circle(img, self.color, (12, 12), 8)
        # Symbol based on type
        pygame.draw.circle(img, WHITE, (12, 12), 4)
        return img

    def update(self, dt_ms):
        self.rect.y += self.speed

        # Bob kiri-kanan agar mudah terlihat
        self.bob_timer += 0.1
        self.rect.centerx = self.start_x + math.sin(self.bob_timer) * 12

        if self.rect.top > HEIGHT:
            self.kill()


class WaveManager:
    def __init__(self, groups):
        self.groups = groups
        self.wave = 0
        self.enemies_to_spawn = 0
        self.enemies_spawned = 0
        self.spawn_timer = 0
        self.spawn_delay = ENEMY_SPAWN_DELAY
        self.wave_complete = False
        self.boss_active = False

    def start_wave(self):
        self.wave += 1
        self.enemies_spawned = 0
        self.wave_complete = False

        # Check for boss wave
        if self.wave % BOSS_WAVE_INTERVAL == 0:
            self.enemies_to_spawn = 0
            self.spawn_boss()
        else:
            # More enemies each wave
            self.enemies_to_spawn = WAVE_ENEMY_COUNT + (self.wave - 1) * 2
            # Faster spawning
            self.spawn_delay = max(400, ENEMY_SPAWN_DELAY - self.wave * 50)

    def update(self, dt_ms):
        if self.wave_complete:
            return

        # Check boss defeated
        if self.boss_active:
            if len(self.groups['boss']) == 0:
                self.boss_active = False
                self.wave_complete = True
            return

        # Spawn enemies
        if self.enemies_spawned < self.enemies_to_spawn:
            self.spawn_timer += dt_ms
            if self.spawn_timer >= self.spawn_delay:
                self.spawn_timer = 0
                self.spawn_enemy()

        # Check wave complete
        elif len(self.groups['enemies']) == 0:
            self.wave_complete = True

    def reset(self):
        self.wave = 0
        self.enemies_to_spawn = 0
        self.enemies_spawned = 0
        self.spawn_timer = 0
        self.wave_complete = False
        self.boss_active = False

    def spawn_enemy(self):
        """Spawn enemy berdasarkan wave"""
        self.enemies_spawned += 1
        x = random.randint(50, WIDTH - 50)
        y = -30

        # Enemy type probability berdasarkan wave
        roll = random.random()

        if self.wave < 3:
            # Wave 1-2: hanya basic
            Enemy(x, y, self.groups)

        elif self.wave < 5:
            # Wave 3-4: basic + zigzag
            if roll < 0.7:
                Enemy(x, y, self.groups)
            else:
                ZigzagEnemy(x, y, self.groups)

        elif self.wave < 8:
            # Wave 5-7: + shooter
            if roll < 0.5:
                Enemy(x, y, self.groups)
            elif roll < 0.75:
                ZigzagEnemy(x, y, self.groups)
            else:
                ShooterEnemy(x, y, self.groups)

        else:
            # Wave 8+: all types
            if roll < 0.3:
                Enemy(x, y, self.groups)
            elif roll < 0.55:
                ZigzagEnemy(x, y, self.groups)
            elif roll < 0.8:
                ShooterEnemy(x, y, self.groups)
            else:
                TankEnemy(x, y, self.groups)

    def spawn_boss(self):
        """Spawn the boss for this wave."""
        self.boss_active = True
        Boss(self.groups)

class BossMinion(pygame.sprite.Sprite):
    """Minion beacon that protects the boss with a forcefield."""
    def __init__(self, x, y, groups, boss):
        super().__init__()
        self.boss = boss
        self.groups_ref = groups
        
        # Create minion visual
        self.base_image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.base_image, CYAN, (10, 10), 10)
        pygame.draw.circle(self.base_image, WHITE, (10, 10), 6)
        pygame.draw.circle(self.base_image, CYAN, (10, 10), 3)
        
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(x, y))
        
        self.health = BOSS_MINION_HEALTH
        self.max_health = BOSS_MINION_HEALTH
        self.flash_timer = 0
        
        groups['all'].add(self)
        groups['enemies'].add(self)
    
    def update(self, dt_ms):
        # Follow boss loosely
        if self.boss and self.boss.alive():
            # Stay near boss but don't follow too closely
            pass
        
        # Restore image after flash
        if self.flash_timer > 0:
            self.flash_timer -= dt_ms
            if self.flash_timer <= 0:
                self.image = self.base_image
    
    def take_damage(self, amount):
        self.health -= amount
        self.flash_damage()
        
        if self.health <= 0:
            self.die()
            return True
        return False
    
    def flash_damage(self):
        """Flash white when damaged"""
        flash = self.base_image.copy()
        flash.fill((255, 255, 255, 100), special_flags=pygame.BLEND_RGBA_ADD)
        self.image = flash
        self.flash_timer = 80
    
    def die(self, award_points=False):
        if award_points:
            player = self.groups_ref['player'].sprite
            if player:
                player.score += 100
        
        Explosion(self.rect.center, self.groups_ref)
        
        # Notify boss that a minion was destroyed (before kill)
        if self.boss and self.boss.alive():
            self.boss.on_minion_destroyed(self)
        
        self.kill()


class BossLaser(pygame.sprite.Sprite):
    """Multi-directional laser beam from the boss that extends to screen edges."""
    def __init__(self, boss_x, boss_y, groups, direction_x, direction_y):
        super().__init__()
        self.groups_ref = groups
        self.damage = BOSS_LASER_DAMAGE
        self.boss_x = boss_x
        self.boss_y = boss_y
        
        # Calculate laser length to reach screen boundary
        laser_length = self._calculate_laser_length(boss_x, boss_y, direction_x, direction_y)
        
        # Create laser visual
        angle_rad = math.atan2(direction_y, direction_x)
        angle_deg = math.degrees(angle_rad)
        
        # Create base laser - thin rectangle extending outward
        laser_width = BOSS_LASER_WIDTH
        self.base_image = pygame.Surface((laser_width, laser_length), pygame.SRCALPHA)
        pygame.draw.rect(self.base_image, (0, 255, 255, 200), (0, 0, laser_width, laser_length))
        pygame.draw.rect(self.base_image, (100, 255, 255, 255), 
                        (laser_width // 4, laser_length // 4, laser_width // 2, laser_length // 2))
        
        # Rotate to match direction
        self.base_image = pygame.transform.rotate(self.base_image, -angle_deg)
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(boss_x, boss_y))
        
        # Direction
        self.direction_x = direction_x
        self.direction_y = direction_y
        
        # Normalize direction
        dist = math.sqrt(direction_x * direction_x + direction_y * direction_y)
        if dist > 0:
            self.direction_x /= dist
            self.direction_y /= dist
        
        groups['all'].add(self)
        groups['enemy_bullets'].add(self)
    
    def _calculate_laser_length(self, boss_x, boss_y, dir_x, dir_y):
        """Calculate how far the laser extends to reach screen boundary."""
        # Normalize direction
        dist = math.sqrt(dir_x * dir_x + dir_y * dir_y)
        if dist > 0:
            dir_x /= dist
            dir_y /= dist
        
        # Calculate distance to each boundary
        if dir_x > 0:
            max_x_dist = WIDTH - boss_x
        elif dir_x < 0:
            max_x_dist = boss_x
        else:
            max_x_dist = float('inf')
        
        if dir_y > 0:
            max_y_dist = HEIGHT - boss_y
        elif dir_y < 0:
            max_y_dist = boss_y
        else:
            max_y_dist = float('inf')
        
        # Find minimum distance (closest boundary hit)
        if dir_x != 0 and dir_y != 0:
            # Diagonal - find which boundary we hit first
            x_time = max_x_dist / abs(dir_x)
            y_time = max_y_dist / abs(dir_y)
            laser_length = min(x_time, y_time)
        elif dir_x != 0:
            # Horizontal only
            laser_length = max_x_dist
        elif dir_y != 0:
            # Vertical only
            laser_length = max_y_dist
        else:
            laser_length = HEIGHT
        
        return max(100, laser_length)  # Minimum 100 pixels
    
    def update(self, dt_ms):
        """Update laser - check collision with player."""
        if pygame.sprite.spritecollide(self, self.groups_ref['player'], False):
            player = self.groups_ref['player'].sprite
            if player:
                # Apply damage with cooldown
                if 'laser_damage_timer' not in player.powerup_timers or player.powerup_timers.get('laser_damage_timer', 0) <= 0:
                    player.take_damage(self.damage)
                    player.powerup_timers['laser_damage_timer'] = BOSS_LASER_DAMAGE_INTERVAL


class Boss(pygame.sprite.Sprite):
    """Enhanced boss with multiple attack patterns and movement styles."""
    def __init__(self, groups):
        super().__init__()
        self.groups_ref = groups

        # Gambar boss diambil dari file
        self.base_image = load_image("boss.png", BOSS_SIZE)
        self.image = self.base_image
        self.rect = self.image.get_rect(midtop=(WIDTH // 2, -100))

        # Stats
        self.health = 50
        self.max_health = 50
        self.points = 2000

        # Movement state
        self.state = 'entering'        # entering, fighting, dying
        self.target_y = 80
        self.move_speed = 2
        self.move_timer = 0
        self.move_direction = 1
        self.infinity_time = 0  # Parameter for infinity movement
        
        # Attack state management
        self.attack_mode = 'normal'    # normal, charging, laser_glide, laser_attack
        self.current_attack = None
        self.flash_timer = 0
        
        # Timers
        self.normal_attack_timer = 0
        self.attack_selection_timer = 0
        self.attack_pattern = 0
        
        # Charging attack
        self.charging_lock_timer = 0
        self.charging_charge_timer = 0
        self.charge_direction_x = 0
        self.charge_direction_y = 0
        self.charge_damage_cooldown = 0
        self.charge_start_x = 0  # Starting position for charge
        self.charge_start_y = 0
        self.is_returning_from_charge = False  # Flag for return phase
        
        # Minion phase
        self.has_triggered_minion_phase = False
        self.minions = []
        self.forcefield_active = False
        self.minion_invulnerable = False
        
        # Laser attack
        self.laser_attack_timer = 0
        self.laser_pattern_timer = 0
        self.laser_pattern = 'plus'  # 'plus' or 'cross'
        self.active_lasers = []
        self.laser_glide_timer = 0  # Time spent gliding to center
        self.laser_prep_timer = 0   # Preparation time at center
        
        # Health phase tracking
        self.current_phase = 1  # 1, 2, or 3

        groups['all'].add(self)
        groups['enemies'].add(self)
        groups['boss'].add(self)

    def update(self, dt_ms):
        # Restore image after flash
        if self.flash_timer > 0:
            self.flash_timer -= dt_ms
            if self.flash_timer <= 0:
                self.image = self.base_image

        if self.state == 'entering':
            self.rect.y += 2
            if self.rect.top >= self.target_y:
                self.state = 'fighting'

        elif self.state == 'fighting':
            # Update health phases
            self.update_health_phases()
            
            # Handle attack modes
            if self.attack_mode == 'normal':
                self.update_normal_mode(dt_ms)
            elif self.attack_mode == 'charging':
                self.update_charging_attack(dt_ms)
            elif self.attack_mode == 'laser_glide':
                self.update_laser_glide_to_center(dt_ms)
            elif self.attack_mode == 'laser_attack':
                self.update_laser_attack(dt_ms)
            
            # Check for special attack transitions
            self.check_special_attacks(dt_ms)
            
            # Check minion phase
            self.check_minion_phase()

    def update_health_phases(self):
        """Update boss phase based on health percentage."""
        health_percent = self.health / self.max_health
        
        if health_percent > 0.5:
            self.current_phase = 1
        elif health_percent > 0.25:
            self.current_phase = 2
        else:
            self.current_phase = 3

    def update_normal_mode(self, dt_ms):
        """Update boss during normal movement and attacking."""
        # Use infinity movement pattern
        self.update_infinity_movement(dt_ms)
        
        # Normal attacking
        self.normal_attack_timer += dt_ms
        if self.normal_attack_timer >= BOSS_NORMAL_ATTACK_DELAY:
            self.normal_attack_timer = 0
            self.perform_normal_attack()

    def update_infinity_movement(self, dt_ms):
        """Update boss position using infinity symbol (figure-eight) pattern."""
        self.infinity_time += BOSS_INFINITY_SPEED * dt_ms / 1000.0
        
        # Parametric equations for figure-eight/Lissajous curve
        # x = width * sin(t)
        # y = height * sin(2*t)
        center_x = WIDTH // 2
        center_y = BOSS_INFINITY_CENTER_Y
        
        x = center_x + BOSS_INFINITY_WIDTH * math.sin(self.infinity_time)
        y = center_y + BOSS_INFINITY_HEIGHT * math.sin(2 * self.infinity_time)
        
        self.rect.centerx = int(x)
        self.rect.centery = int(y)
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT // 2))

    def check_special_attacks(self, dt_ms):
        """Check if boss should start a special attack."""
        if self.attack_mode != 'normal':
            return
        
        # Don't start special attacks if forcefield is active (minions alive)
        if self.forcefield_active:
            return
        
        self.attack_selection_timer += dt_ms
        
        # Time to consider a special attack
        if self.attack_selection_timer < BOSS_ATTACK_SELECTION_DELAY:
            return
        
        self.attack_selection_timer = 0
        
        # Decide attack based on health phase and random selection
        # Phase 1 (100%-50%): Can charge
        if self.current_phase == 1 and random.random() < 0.5:
            # 50% chance to charge during Phase 1
            self.start_charging_attack()
        # Phase 2 (50%-25%): Can charge after minions destroyed
        elif self.current_phase == 2 and not self.forcefield_active and random.random() < 0.4:
            # 40% chance to charge during Phase 2 (after minions)
            self.start_charging_attack()
        # Phase 3 (25%-0%): Can laser or charge
        elif self.current_phase == 3:
            if random.random() < 0.6:
                # 60% chance to laser at low health
                self.start_laser_attack()
            else:
                # 40% chance to charge at low health
                self.start_charging_attack()

    def check_minion_phase(self):
        """Trigger minion phase at 50% health."""
        if not self.has_triggered_minion_phase and self.health <= self.max_health * BOSS_MINION_TRIGGER_HEALTH:
            self.trigger_minion_phase()

    def trigger_minion_phase(self):
        """Spawn minions and activate forcefield."""
        self.has_triggered_minion_phase = True
        self.spawn_boss_minions()
        self.activate_forcefield()

    def spawn_boss_minions(self):
        """Spawn 3 minions in front of the boss and in the middle of the screen."""
        # Formation: centered in middle of screen (in front of boss)
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        positions = [
            (center_x - BOSS_MINION_DISTANCE, center_y),      # Left
            (center_x + BOSS_MINION_DISTANCE, center_y),      # Right
            (center_x, center_y + BOSS_MINION_DISTANCE)       # Bottom (in front of boss)
        ]
        
        for pos_x, pos_y in positions:
            minion = BossMinion(pos_x, pos_y, self.groups_ref, self)
            self.minions.append(minion)
            self.groups_ref['all'].add(minion)
            self.groups_ref['enemies'].add(minion)

    def activate_forcefield(self):
        """Activate the protective forcefield around the boss."""
        self.forcefield_active = True
        self.minion_invulnerable = True

    def on_minion_destroyed(self, minion):
        """Called when a minion is destroyed."""
        # Remove the specific minion from list
        if minion in self.minions:
            self.minions.remove(minion)
        
        # Check if all minions are dead
        if len(self.minions) == 0:
            self.disable_forcefield()

    def disable_forcefield(self):
        """Disable the protective forcefield."""
        self.forcefield_active = False
        self.minion_invulnerable = False

    def start_charging_attack(self):
        """Start the charging attack sequence."""
        if self.attack_mode != 'normal':
            return
        
        # Don't charge if minions are active
        if self.forcefield_active:
            return
        
        self.attack_mode = 'charging'
        self.charging_lock_timer = BOSS_CHARGING_LOCK_ON_DURATION
        self.charging_charge_timer = 0
        self.charge_start_x = self.rect.centerx  # Save starting position
        self.charge_start_y = self.rect.centery
        self.is_returning_from_charge = False
        self.infinity_time = 0  # Reset infinity movement

    def update_charging_attack(self, dt_ms):
        """Update the charging attack."""
        # Phase 1: Lock-on
        if self.charging_lock_timer > 0:
            self.charging_lock_timer -= dt_ms
            
            # Face the player
            player = self.groups_ref['player'].sprite
            if player:
                dx = player.rect.centerx - self.rect.centerx
                dy = player.rect.centery - self.rect.centery
                dist = math.sqrt(dx * dx + dy * dy)
                if dist > 0:
                    self.charge_direction_x = dx / dist
                    self.charge_direction_y = dy / dist
            
            # Glow effect during lock-on
            if int(self.charging_lock_timer / 100) % 2 == 0:
                glow = self.base_image.copy()
                glow.fill((255, 255, 100, 80), special_flags=pygame.BLEND_RGBA_ADD)
                self.image = glow
        
        # Phase 2: Charge forward
        elif self.charging_charge_timer < BOSS_CHARGING_DURATION and not self.is_returning_from_charge:
            self.charging_charge_timer += dt_ms
            
            # Move in charge direction
            self.rect.centerx += self.charge_direction_x * BOSS_CHARGING_SPEED
            self.rect.centery += self.charge_direction_y * BOSS_CHARGING_SPEED
            
            # Check if boss hit screen boundary
            if (self.rect.right >= WIDTH or self.rect.left <= 0 or 
                self.rect.bottom >= HEIGHT // 2 or self.rect.top <= 0):
                self.is_returning_from_charge = True
                self.charging_charge_timer = BOSS_CHARGING_DURATION  # Start return
            
            # Check collision with player during charge
            self.check_charge_collision(dt_ms)
        
        # Phase 3: Fly back to starting position
        elif self.is_returning_from_charge:
            # Calculate direction back to start
            dx = self.charge_start_x - self.rect.centerx
            dy = self.charge_start_y - self.rect.centery
            dist = math.sqrt(dx * dx + dy * dy)
            
            if dist > 5:  # If not yet at start position
                if dist > 0:
                    self.rect.centerx += (dx / dist) * BOSS_CHARGING_SPEED
                    self.rect.centery += (dy / dist) * BOSS_CHARGING_SPEED
            else:
                # Reached starting position
                self.rect.centerx = self.charge_start_x
                self.rect.centery = self.charge_start_y
                self.attack_mode = 'normal'
                self.charge_damage_cooldown = 0
                self.is_returning_from_charge = False
                self.infinity_time = 0  # Reset infinity movement

    def check_charge_collision(self, dt_ms):
        """Check if boss collides with player during charge."""
        if pygame.sprite.spritecollide(self, self.groups_ref['player'], False):
            if self.charge_damage_cooldown <= 0:
                player = self.groups_ref['player'].sprite
                if player:
                    player.take_damage(BOSS_CHARGING_DAMAGE)
                    self.charge_damage_cooldown = 300  # 300ms cooldown
            else:
                self.charge_damage_cooldown -= dt_ms

    def update_laser_glide_to_center(self, dt_ms):
        """Phase 1: Glide smoothly from current position to center of screen."""
        target_x = WIDTH // 2
        target_y = HEIGHT // 2
        
        # Calculate direction to center
        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery
        dist = math.sqrt(dx * dx + dy * dy)
        
        # Check if arrived at center (within threshold)
        if dist <= BOSS_LASER_CENTER_ARRIVAL_THRESHOLD:
            # Reached center - move to attack phase
            self.rect.centerx = target_x
            self.rect.centery = target_y
            self.attack_mode = 'laser_attack'
            self.laser_prep_timer = 0
            self.laser_attack_timer = 0
            return
        
        # Move toward center
        if dist > 0:
            self.rect.centerx += (dx / dist) * BOSS_LASER_CENTER_MOVE_SPEED
            self.rect.centery += (dy / dist) * BOSS_LASER_CENTER_MOVE_SPEED
        
        self.laser_glide_timer += dt_ms

    def start_laser_attack(self):
        """Start the laser attack sequence - begins with gliding to center."""
        if self.attack_mode != 'normal':
            return
        
        self.attack_mode = 'laser_glide'
        self.laser_glide_timer = 0
        self.laser_prep_timer = 0
        self.laser_attack_timer = 0
        self.laser_pattern_timer = 0
        self.laser_pattern = 'plus'
        self.infinity_time = 0  # Reset infinity movement

    def update_laser_attack(self, dt_ms):
        """Phase 2-3: Preparation and laser firing at center."""
        # Keep boss centered horizontally and vertically during laser attack
        target_x = WIDTH // 2
        target_y = HEIGHT // 2
        self.rect.centerx = target_x
        self.rect.centery = target_y
        
        # Phase 2: Preparation
        if self.laser_prep_timer < BOSS_LASER_PREPARATION_DURATION:
            self.laser_prep_timer += dt_ms
            # Add charging visual effect
            if int(self.laser_prep_timer / 100) % 2 == 0:
                glow = self.base_image.copy()
                glow.fill((255, 200, 100, 100), special_flags=pygame.BLEND_RGBA_ADD)
                self.image = glow
            return
        
        # Phase 3: Laser attack active
        self.laser_attack_timer += dt_ms
        self.laser_pattern_timer += dt_ms
        
        # Check if time to switch pattern
        if self.laser_pattern_timer >= BOSS_LASER_PATTERN_INTERVAL:
            self.laser_pattern_timer = 0
            # Toggle pattern
            self.laser_pattern = 'cross' if self.laser_pattern == 'plus' else 'plus'
            
            # Clear old lasers and spawn new pattern
            for laser in self.active_lasers:
                if laser.alive():
                    laser.kill()
            self.active_lasers = []
            self.spawn_laser_pattern()
        
        # Spawn initial pattern if no lasers active
        if len(self.active_lasers) == 0:
            self.spawn_laser_pattern()
        
        # Check if attack duration finished
        if self.laser_attack_timer >= BOSS_LASER_ATTACK_DURATION:
            self.stop_laser_attack()

    def spawn_laser_pattern(self):
        """Spawn lasers in current pattern (PLUS or CROSS) - all simultaneously."""
        if self.laser_pattern == 'plus':
            # Plus pattern: up, down, left, right
            directions = [
                (0, -1),    # up
                (0, 1),     # down
                (-1, 0),    # left
                (1, 0)      # right
            ]
        else:
            # Cross pattern: diagonals
            directions = [
                (-1, -1),   # up-left
                (1, -1),    # up-right
                (-1, 1),    # down-left
                (1, 1)      # down-right
            ]
        
        # Spawn all 4 lasers simultaneously from boss center
        boss_center_x = self.rect.centerx
        boss_center_y = self.rect.centery
        
        for dx, dy in directions:
            laser = BossLaser(boss_center_x, boss_center_y, self.groups_ref, dx, dy)
            self.active_lasers.append(laser)

    def stop_laser_attack(self):
        """Stop the laser attack and return to normal mode."""
        for laser in self.active_lasers:
            if laser.alive():
                laser.kill()
        self.active_lasers = []
        self.attack_mode = 'normal'
        self.infinity_time = 0  # Reset infinity movement

    def perform_normal_attack(self):
        """Execute one of the normal attack patterns."""
        self.attack_pattern = (self.attack_pattern + 1) % 3

        if self.attack_pattern == 0:
            # Spread shot
            for angle in [-30, -15, 0, 15, 30]:
                rad = math.radians(angle + 90)
                tx = self.rect.centerx + math.cos(rad) * 200
                ty = self.rect.centery + math.sin(rad) * 200
                EnemyBullet(self.rect.centerx, self.rect.bottom,
                            self.groups_ref, tx, ty)

        elif self.attack_pattern == 1:
            # Aimed shot at player
            player = self.groups_ref['player'].sprite
            if player:
                for dx in [-20, 0, 20]:
                    EnemyBullet(self.rect.centerx + dx, self.rect.bottom,
                                self.groups_ref,
                                player.rect.centerx, player.rect.centery)

        elif self.attack_pattern == 2:
            # Barrage
            for x in range(self.rect.left, self.rect.right, 20):
                EnemyBullet(x, self.rect.bottom, self.groups_ref)

    def take_damage(self, amount):
        """Take damage from player, but check for forcefield immunity."""
        if self.state != 'fighting':
            return False
        
        # Check if forcefield is active (minions protecting)
        if self.minion_invulnerable:
            return False

        self.health -= amount
        self.flash_damage()

        if self.health <= 0:
            self.die()
            return True
        return False

    def flash_damage(self):
        """Flash effect when damaged"""
        flash = self.base_image.copy()
        flash.fill((255, 255, 255, 80), special_flags=pygame.BLEND_RGBA_ADD)
        self.image = flash
        self.flash_timer = 80

    def die(self, award_points=True):
        """Boss dies - clean up all active attacks and minions."""
        # Stop all attack modes
        if self.attack_mode in ['laser_glide', 'laser_attack']:
            self.stop_laser_attack()
        elif self.attack_mode == 'charging':
            self.attack_mode = 'normal'
        
        # Kill all minions
        for minion in self.minions:
            if minion.alive():
                minion.kill()
        self.minions = []
        
        # Award points
        if award_points:
            player = self.groups_ref['player'].sprite
            if player:
                player.score += self.points

        self.state = 'dying'
        # Multiple explosions
        for _ in range(5):
            x = self.rect.x + random.randint(0, self.rect.width)
            y = self.rect.y + random.randint(0, self.rect.height)
            Explosion((x, y), self.groups_ref, size='large')
        self.kill()

    def draw_health_bar(self, surface):
        """Draw boss health bar at top with phase indicator."""
        if self.state != 'fighting':
            return

        bar_width = WIDTH - 100
        bar_height = 15
        x, y = 50, 10

        # Background
        pygame.draw.rect(surface, (60, 60, 60), (x, y, bar_width, bar_height))

        # Health
        health_width = int(bar_width * (self.health / self.max_health))
        pygame.draw.rect(surface, RED, (x, y, health_width, bar_height))

        # Border
        pygame.draw.rect(surface, WHITE, (x, y, bar_width, bar_height), 2)
        
        # Phase indicators
        phase_colors = [CYAN, YELLOW, (255, 100, 255)]
        if self.current_phase >= 1:
            pygame.draw.circle(surface, phase_colors[0], (35, 40), 4)
        if self.current_phase >= 2:
            pygame.draw.circle(surface, phase_colors[1], (55, 40), 4)
        if self.current_phase >= 3:
            pygame.draw.circle(surface, phase_colors[2], (75, 40), 4)
        
        # Forcefield indicator
        if self.forcefield_active:
            pygame.draw.circle(surface, CYAN, (WIDTH - 40, 15), 5, 2)