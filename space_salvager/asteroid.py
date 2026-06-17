import math
import random

import pygame

from .config import RESOURCE_COLORS
from .resource import Resource


class Asteroid:
    def __init__(self, pos, radius, resource_name, richness, rng=None):
        self.pos = pygame.Vector2(pos)
        self.radius = radius
        self.resource = Resource(resource_name, richness)
        self.health = radius * 2.2 + richness * 0.4
        self.max_health = self.health
        self.rotation = random.uniform(0, 360)
        self.spin = random.uniform(-18, 18)
        rng = rng or random
        self.points = []
        for i in range(12):
            angle = math.tau * i / 12
            dist = radius * rng.uniform(0.72, 1.18)
            self.points.append((math.cos(angle) * dist, math.sin(angle) * dist))

    @property
    def depleted(self):
        return self.health <= 0 or self.resource.amount <= 0

    def mine(self, power, dt):
        if self.depleted:
            return 0
        damage = power * dt
        self.health -= damage
        amount = max(0, min(self.resource.amount, int(1 + damage * 0.18)))
        self.resource.amount -= amount
        return amount

    def update(self, dt):
        self.rotation += self.spin * dt

    def draw(self, surface, camera):
        center = self.pos - camera
        color = RESOURCE_COLORS[self.resource.name]
        rotated = []
        radians = math.radians(self.rotation)
        cos_a = math.cos(radians)
        sin_a = math.sin(radians)
        for x, y in self.points:
            rotated.append((center.x + x * cos_a - y * sin_a, center.y + x * sin_a + y * cos_a))
        pygame.draw.polygon(surface, (88, 92, 101), rotated)
        pygame.draw.polygon(surface, (32, 36, 44), rotated, 3)
        pygame.draw.circle(surface, color, center, max(3, int(self.radius * 0.17)))
        if self.health < self.max_health:
            width = int(self.radius * 1.5)
            pct = max(0, self.health / self.max_health)
            rect = pygame.Rect(center.x - width / 2, center.y - self.radius - 12, width, 4)
            pygame.draw.rect(surface, (42, 45, 54), rect)
            pygame.draw.rect(surface, color, (rect.x, rect.y, rect.w * pct, rect.h))
