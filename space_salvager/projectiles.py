import pygame

from .config import CYAN, RED
from .utils import vec_from_angle


class Laser:
    def __init__(self, pos, angle, owner, damage=12, speed=720):
        self.pos = pygame.Vector2(pos)
        self.vel = vec_from_angle(angle) * speed
        self.owner = owner
        self.damage = damage
        self.life = 1.05
        self.radius = 4
        self.color = CYAN if owner == "player" else RED

    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0

    def draw(self, surface, camera):
        start = self.pos - camera
        end = start - self.vel.normalize() * 18 if self.vel.length_squared() else start
        pygame.draw.line(surface, self.color, start, end, 3)
        pygame.draw.circle(surface, (255, 255, 255), start, 2)
