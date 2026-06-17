import math
import random

import pygame


class Particle:
    def __init__(self, pos, vel, color, life, size):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size

    def update(self, dt):
        self.pos += self.vel * dt
        self.vel *= 0.98
        self.life -= dt

    def draw(self, surface, camera):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * self.life / self.max_life)))
        radius = max(1, int(self.size * self.life / self.max_life))
        sprite = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(sprite, (*self.color, alpha), (radius + 1, radius + 1), radius)
        surface.blit(sprite, self.pos - camera - pygame.Vector2(radius + 1, radius + 1))


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit_engine(self, pos, angle, intensity=1.0):
        for _ in range(int(2 + intensity * 3)):
            radians = math.radians(angle + 180 + random.uniform(-18, 18))
            speed = random.uniform(80, 190) * intensity
            vel = pygame.Vector2(math.cos(radians), math.sin(radians)) * speed
            color = random.choice(((85, 210, 255), (255, 186, 88), (255, 92, 72)))
            self.particles.append(Particle(pos, vel, color, random.uniform(0.25, 0.55), random.uniform(3, 7)))

    def emit_explosion(self, pos, color=(255, 150, 80), count=28):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(60, 360)
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
            self.particles.append(Particle(pos, vel, color, random.uniform(0.35, 0.95), random.uniform(3, 9)))

    def emit_mining(self, pos, color):
        for _ in range(4):
            angle = random.uniform(0, math.tau)
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * random.uniform(20, 120)
            self.particles.append(Particle(pos, vel, color, random.uniform(0.2, 0.5), random.uniform(2, 5)))

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [particle for particle in self.particles if particle.life > 0]

    def draw(self, surface, camera):
        for particle in self.particles:
            particle.draw(surface, camera)
