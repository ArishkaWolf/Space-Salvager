import pygame

from .config import BLUE, CYAN, GREEN, ORANGE, PANEL_LIGHT, PURPLE, RED, YELLOW


class Station:
    def __init__(self, pos, name, services=None):
        self.pos = pygame.Vector2(pos)
        self.name = name
        self.radius = 52
        self.services = services or ("trade", "upgrade", "repair", "fuel")
        self.angle = 0

    def update(self, dt):
        self.angle += dt * 18

    def draw(self, surface, camera):
        center = self.pos - camera
        pygame.draw.circle(surface, PANEL_LIGHT, center, self.radius)
        pygame.draw.circle(surface, CYAN, center, self.radius, 3)
        pygame.draw.circle(surface, (8, 14, 24), center, 26)
        for i, color in enumerate((BLUE, GREEN, YELLOW, PURPLE)):
            rect = pygame.Rect(0, 0, 18, 32)
            offset = pygame.Vector2(0, -self.radius - 5).rotate(self.angle + i * 90)
            rect.center = center + offset
            pygame.draw.rect(surface, color, rect, border_radius=3)
        pygame.draw.circle(surface, ORANGE, center, 8)


class Planet:
    def __init__(self, pos, radius, color, gravity_radius, gravity):
        self.pos = pygame.Vector2(pos)
        self.radius = radius
        self.color = color
        self.gravity_radius = gravity_radius
        self.gravity = gravity

    def gravity_dict(self):
        return {
            "pos": self.pos,
            "gravity_radius": self.gravity_radius,
            "gravity": self.gravity,
        }

    def draw(self, surface, camera):
        center = self.pos - camera
        pygame.draw.circle(surface, (*self.color,), center, self.radius)
        pygame.draw.circle(surface, (255, 255, 255), center - pygame.Vector2(self.radius * 0.3), max(3, self.radius // 6), 1)
        orbit = pygame.Surface((self.gravity_radius * 2, self.gravity_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(orbit, (90, 140, 255, 28), (self.gravity_radius, self.gravity_radius), self.gravity_radius, 2)
        surface.blit(orbit, center - pygame.Vector2(self.gravity_radius, self.gravity_radius))
