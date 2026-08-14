import os
import sys
import pygame  # type: ignore[import-not-found]

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from settings import IMAGE_DIR, BLUE, CYAN, YELLOW, RED, PURPLE

pygame.init()
pygame.display.set_mode((1, 1))
os.makedirs(IMAGE_DIR, exist_ok=True)


def save(surface, name):
    path = os.path.join(IMAGE_DIR, name)
    pygame.image.save(surface, path)
    print("dibuat:", path)


# player.png (50 x 40)
img = pygame.Surface((50, 40), pygame.SRCALPHA)
points = [(25, 0), (50, 35), (40, 40), (25, 30), (10, 40), (0, 35)]
pygame.draw.polygon(img, BLUE, points)
pygame.draw.polygon(img, CYAN, points, 2)
pygame.draw.ellipse(img, (100, 200, 255), (17, 12, 16, 12))
pygame.draw.rect(img, YELLOW, (18, 35, 6, 5))
pygame.draw.rect(img, YELLOW, (26, 35, 6, 5))
save(img, "player.png")

# enemy_basic.png (30 x 30)
img = pygame.Surface((30, 30), pygame.SRCALPHA)
pygame.draw.polygon(img, RED, [(15, 30), (0, 5), (15, 15), (30, 5)])
save(img, "enemy_basic.png")

# enemy_zigzag.png (35 x 28)
img = pygame.Surface((35, 28), pygame.SRCALPHA)
pts = [(17, 28), (0, 0), (17, 10), (35, 0)]
pygame.draw.polygon(img, PURPLE, pts)
pygame.draw.polygon(img, (220, 100, 255), pts, 2)
save(img, "enemy_zigzag.png")

# enemy_shooter.png (35 x 35)
img = pygame.Surface((35, 35), pygame.SRCALPHA)
pygame.draw.polygon(img, (255, 150, 50),
                    [(17, 35), (0, 10), (10, 0), (25, 0), (35, 10)])
pygame.draw.circle(img, RED, (17, 18), 6)
save(img, "enemy_shooter.png")

# enemy_tank.png (45 x 40)
img = pygame.Surface((45, 40), pygame.SRCALPHA)
pygame.draw.rect(img, (100, 100, 100), (5, 5, 35, 30))
pygame.draw.rect(img, (80, 80, 80), (5, 5, 35, 30), 3)
pygame.draw.rect(img, (60, 60, 60), (18, 30, 9, 10))
pygame.draw.circle(img, RED, (15, 18), 5)
pygame.draw.circle(img, RED, (30, 18), 5)
save(img, "enemy_tank.png")

# boss.png (120 x 80)
img = pygame.Surface((120, 80), pygame.SRCALPHA)
pygame.draw.ellipse(img, (100, 0, 0), (10, 20, 100, 50))
pygame.draw.ellipse(img, (150, 0, 0), (10, 20, 100, 50), 4)
pygame.draw.polygon(img, (80, 0, 0), [(0, 60), (30, 30), (30, 60)])
pygame.draw.polygon(img, (80, 0, 0), [(120, 60), (90, 30), (90, 60)])
pygame.draw.ellipse(img, (200, 50, 50), (45, 30, 30, 20))
pygame.draw.rect(img, (60, 0, 0), (20, 65, 15, 15))
pygame.draw.rect(img, (60, 0, 0), (85, 65, 15, 15))
pygame.draw.rect(img, (60, 0, 0), (52, 70, 16, 10))
save(img, "boss.png")

pygame.quit()
print("Selesai. Semua file gambar tersimpan di", IMAGE_DIR)