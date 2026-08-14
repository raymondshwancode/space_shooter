# main.py
import random
import pygame

from settings import *
from sprites import *


class SpaceShooter:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.font_lg = pygame.font.Font(None, 72)
        self.font_md = pygame.font.Font(None, 48)
        self.font_sm = pygame.font.Font(None, 32)

        self.state = State.MENU
        self.high_score = 0
        
        self.groups = {
            'all': pygame.sprite.Group(),
            'player': pygame.sprite.GroupSingle(),
            'enemies': pygame.sprite.Group(),
            'boss': pygame.sprite.GroupSingle(),
            'player_bullets': pygame.sprite.Group(),
            'enemy_bullets': pygame.sprite.Group(),
            'powerups': pygame.sprite.Group()
        }
        self.spawn_timer = 0

        self.player = None
        self.wave_manager = None
        self.stars = self.create_stars(100)
        self.running = True

        # di dalam __init__ atau new_game()
        self.wave_manager = WaveManager(self.groups)
        self.wave_manager.start_wave()

        # Bintang latar belakang
        self.stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT),
                       random.uniform(0.5, 2), random.randint(1, 3)]
                      for _ in range(100)]

        self.player = Player(self.groups)
        self.running = True

    def create_stars(self, count):
        stars = []
        for _ in range(count):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            speed = random.uniform(0.5, 2)
            size = random.randint(1, 3)
            stars.append([x, y, speed, size])
        return stars

    def new_game(self):
        # Clear all sprites
        for group in self.groups.values():
            group.empty()

        # Create player
        self.player = Player(self.groups)

        # Create wave manager
        self.wave_manager = WaveManager(self.groups)
        self.wave_manager.start_wave()

        self.state = State.PLAYING

    def update(self, dt_ms):
        # Update stars
        for star in self.stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, WIDTH)

        if self.state != State.PLAYING:
            return

        # Update all sprites
        for sprite in self.groups['all']:
            sprite.update(dt_ms)

        # Update wave manager
        self.wave_manager.update(dt_ms)
        if self.wave_manager.wave_complete:
            self.wave_manager.start_wave()

        # Check collisions
        self.check_collisions()

        # Check game over
        if self.player.health <= 0:
            self.game_over()

    def check_collisions(self):
        # Player bullets vs enemies
        hits = pygame.sprite.groupcollide(
            self.groups['player_bullets'],
            self.groups['enemies'],
            True, False
        )
        for bullet, enemies in hits.items():
            for enemy in enemies:
                enemy.take_damage(bullet.damage)

        # Enemy bullets vs player
        hits = pygame.sprite.spritecollide(
            self.player, self.groups['enemy_bullets'], True)
        for bullet in hits:
            self.player.take_damage(bullet.damage)

        # Player vs enemies
        hits = pygame.sprite.spritecollide(
            self.player, self.groups['enemies'], False)
        for enemy in hits:
            if self.player.take_damage(20):
                enemy.die(award_points=False)

        # Player vs powerups
        hits = pygame.sprite.spritecollide(
            self.player, self.groups['powerups'], True)
        for powerup in hits:
            self.player.apply_powerup(powerup.type)

    def game_over(self):
        self.state = State.GAME_OVER
        if self.player.score > self.high_score:
            self.high_score = self.player.score

    def render(self):
        # Background
        self.screen.fill(BLACK)

        # Stars
        for x, y, speed, size in self.stars:
            brightness = int(100 + speed * 50)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), size)

        if self.state == State.MENU:
            self.render_menu()
        elif self.state == State.PLAYING:
            self.render_game()
        elif self.state == State.PAUSED:
            self.render_game()
            self.render_paused()
        elif self.state == State.GAME_OVER:
            self.render_game()          # Show game in background
            self.render_game_over()

        pygame.display.flip()

    def render_game(self):
        # Draw all sprites
        self.groups['all'].draw(self.screen)

        # Boss health bar
        if self.groups['boss'].sprite:
            self.groups['boss'].sprite.draw_health_bar(self.screen)

        # HUD
        self.render_hud()

    def render_hud(self):
        # Health bar
        bar_w, bar_h = 150, 15
        pygame.draw.rect(self.screen, (60, 60, 60), (10, 10, bar_w, bar_h))
        health_w = int(bar_w * max(0, self.player.health) / self.player.max_health)
        color = GREEN if self.player.health > 30 else RED
        pygame.draw.rect(self.screen, color, (10, 10, health_w, bar_h))
        pygame.draw.rect(self.screen, WHITE, (10, 10, bar_w, bar_h), 2)

        # Score
        score = self.font_md.render(f"{self.player.score:,}", True, WHITE)
        self.screen.blit(score, score.get_rect(topright=(WIDTH - 10, 10)))

        # Wave
        wave = self.font_sm.render(f"Wave {self.wave_manager.wave}", True, CYAN)
        self.screen.blit(wave, (10, 35))

    def render_menu(self):
        title = self.font_lg.render("SPACE", True, CYAN)
        title2 = self.font_lg.render("SHOOTER", True, CYAN)
        self.screen.blit(title, title.get_rect(centerx=WIDTH // 2, y=150))
        self.screen.blit(title2, title2.get_rect(centerx=WIDTH // 2, y=220))

        start = self.font_md.render("Press SPACE to Start", True, WHITE)
        self.screen.blit(start, start.get_rect(centerx=WIDTH // 2, y=450))

        if self.high_score > 0:
            hs = self.font_sm.render(f"High Score: {self.high_score:,}",
                                     True, YELLOW)
            self.screen.blit(hs, hs.get_rect(centerx=WIDTH // 2, y=520))

    def render_paused(self):
        text = self.font_lg.render("PAUSED", True, WHITE)
        self.screen.blit(text, text.get_rect(centerx=WIDTH // 2, y=HEIGHT // 2))

    def render_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        go = self.font_lg.render("GAME OVER", True, RED)
        self.screen.blit(go, go.get_rect(centerx=WIDTH // 2, y=200))

        score = self.font_md.render(f"Score: {self.player.score:,}", True, WHITE)
        self.screen.blit(score, score.get_rect(centerx=WIDTH // 2, y=320))

        wave = self.font_sm.render(
            f"Wave Reached: {self.wave_manager.wave}", True, CYAN)
        self.screen.blit(wave, wave.get_rect(centerx=WIDTH // 2, y=380))

        if self.player.score >= self.high_score:
            new_hs = self.font_md.render("NEW HIGH SCORE!", True, YELLOW)
            self.screen.blit(new_hs, new_hs.get_rect(centerx=WIDTH // 2, y=440))

        restart = self.font_sm.render("Press SPACE to Restart", True, WHITE)
        self.screen.blit(restart, restart.get_rect(centerx=WIDTH // 2, y=550))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == State.PLAYING:
                        self.state = State.PAUSED
                    elif self.state == State.PAUSED:
                        self.state = State.PLAYING

                elif event.key == pygame.K_SPACE:
                    if self.state == State.MENU:
                        self.new_game()
                    elif self.state == State.GAME_OVER:
                        self.state = State.MENU

    def run(self):
        while self.running:
            dt_ms = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt_ms)
            self.render()
        pygame.quit()


if __name__ == "__main__":
    game = SpaceShooter()
    game.run()
