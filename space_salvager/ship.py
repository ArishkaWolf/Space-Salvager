import math

import pygame

from .config import BLUE, CYAN, GREEN, RED, WORLD_SIZE, YELLOW
from .utils import clamp, vec_from_angle, wrap_angle


class Ship:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2()
        self.angle = -90
        self.radius = 18
        self.health = 100
        self.max_health = 100
        self.fuel = 80
        self.max_fuel = 100
        self.credits = 120
        self.cargo = {"metal": 0, "crystals": 0, "fuel": 10, "rare": 0, "energy": 0}
        self.cargo_capacity = 80
        self.upgrades = {
            "engine": 1,
            "cargo": 1,
            "armor": 1,
            "weapon": 1,
            "drill": 1,
            "tank": 1,
            "radar": 1,
        }
        self.weapon_cooldown = 0
        self.mining_cooldown = 0
        self.dead = False

    @property
    def cargo_used(self):
        return sum(self.cargo.values())

    @property
    def drill_power(self):
        return 40 + self.upgrades["drill"] * 22

    @property
    def weapon_damage(self):
        return 12 + self.upgrades["weapon"] * 7

    @property
    def radar_range(self):
        return 460 + self.upgrades["radar"] * 160

    def can_add_cargo(self, amount=1):
        return self.cargo_used + amount <= self.cargo_capacity

    def add_resource(self, name, amount):
        space = max(0, self.cargo_capacity - self.cargo_used)
        gained = min(space, amount)
        self.cargo[name] = self.cargo.get(name, 0) + gained
        return gained

    def consume_fuel(self, amount):
        if self.fuel >= amount:
            self.fuel -= amount
            return True
        if self.cargo.get("fuel", 0) > 0:
            convert = min(self.cargo["fuel"], 10)
            self.cargo["fuel"] -= convert
            self.fuel = min(self.max_fuel, self.fuel + convert * 5)
        if self.fuel >= amount:
            self.fuel -= amount
            return True
        return False

    def apply_upgrade_stats(self):
        self.max_health = 80 + self.upgrades["armor"] * 28
        self.health = min(self.max_health, self.health)
        self.max_fuel = 70 + self.upgrades["tank"] * 35
        self.fuel = min(self.max_fuel, self.fuel)
        self.cargo_capacity = 55 + self.upgrades["cargo"] * 35

    def update(self, dt, keys, particle_system, gravity_sources):
        thrusting = False
        turn_speed = 165 + self.upgrades["engine"] * 12
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.angle -= turn_speed * dt
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.angle += turn_speed * dt

        acceleration = 190 + self.upgrades["engine"] * 55
        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.consume_fuel(3.8 * dt):
            self.vel += vec_from_angle(self.angle) * acceleration * dt
            thrusting = True
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.vel *= max(0.0, 1.0 - 1.8 * dt)

        for planet in gravity_sources:
            delta = pygame.Vector2(planet["pos"]) - self.pos
            dist_sq = max(2000, delta.length_squared())
            if delta.length() < planet["gravity_radius"]:
                self.vel += delta.normalize() * planet["gravity"] / dist_sq * 16000 * dt

        self.vel *= 0.995
        speed_limit = 360 + self.upgrades["engine"] * 38
        if self.vel.length() > speed_limit:
            self.vel.scale_to_length(speed_limit)
        self.pos += self.vel * dt
        self.pos.x = clamp(self.pos.x, 60, WORLD_SIZE - 60)
        self.pos.y = clamp(self.pos.y, 60, WORLD_SIZE - 60)
        self.angle = wrap_angle(self.angle)
        self.weapon_cooldown = max(0, self.weapon_cooldown - dt)
        self.mining_cooldown = max(0, self.mining_cooldown - dt)

        if thrusting:
            exhaust = self.pos - vec_from_angle(self.angle) * 23
            particle_system.emit_engine(exhaust, self.angle, 1.0)

        self.dead = self.health <= 0 or (self.fuel <= 0 and self.vel.length() < 8)

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.dead = True

    def draw(self, surface, camera):
        center = self.pos - camera
        forward = vec_from_angle(self.angle)
        right = pygame.Vector2(-forward.y, forward.x)
        points = [
            center + forward * 25,
            center - forward * 18 + right * 14,
            center - forward * 8,
            center - forward * 18 - right * 14,
        ]
        pygame.draw.polygon(surface, CYAN, points)
        pygame.draw.polygon(surface, (20, 38, 58), points, 3)
        pygame.draw.circle(surface, BLUE, center - forward * 2, 5)
        pygame.draw.line(surface, YELLOW, center + right * 7, center + forward * 13, 2)
        pygame.draw.line(surface, GREEN, center - right * 7, center + forward * 13, 2)


class EnemyShip:
    TYPES = {
        "drone": {"hp": 34, "speed": 190, "damage": 7, "color": RED, "radius": 14, "range": 380},
        "heavy": {"hp": 95, "speed": 110, "damage": 16, "color": (197, 82, 67), "radius": 24, "range": 450},
        "interceptor": {"hp": 48, "speed": 250, "damage": 9, "color": (255, 120, 84), "radius": 15, "range": 420},
        "boss": {"hp": 220, "speed": 95, "damage": 22, "color": (255, 65, 145), "radius": 34, "range": 520},
    }

    def __init__(self, pos, enemy_type="drone"):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2()
        self.type = enemy_type
        data = self.TYPES[enemy_type]
        self.health = data["hp"]
        self.max_health = data["hp"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.color = data["color"]
        self.radius = data["radius"]
        self.range = data["range"]
        self.angle = 0
        self.cooldown = 1.2
        self.retreating = False

    @property
    def alive(self):
        return self.health > 0

    def update(self, dt, player, lasers):
        delta = player.pos - self.pos
        dist = max(1, delta.length())
        direction = delta / dist
        self.retreating = self.health < self.max_health * 0.28
        desired = -direction if self.retreating else direction
        if dist < self.range * 0.65 and not self.retreating:
            desired *= -0.25
        self.vel += desired * self.speed * dt
        if self.vel.length() > self.speed:
            self.vel.scale_to_length(self.speed)
        self.vel *= 0.985
        self.pos += self.vel * dt
        self.angle = math.degrees(math.atan2(direction.y, direction.x))
        self.cooldown -= dt
        if dist < self.range and self.cooldown <= 0 and not self.retreating:
            from .projectiles import Laser

            lasers.append(Laser(self.pos + direction * (self.radius + 5), self.angle, "enemy", self.damage, 520))
            self.cooldown = 1.2 if self.type != "heavy" else 1.8

    def take_damage(self, amount):
        self.health -= amount

    def draw(self, surface, camera):
        center = self.pos - camera
        forward = vec_from_angle(self.angle)
        right = pygame.Vector2(-forward.y, forward.x)
        points = [
            center + forward * (self.radius + 7),
            center - forward * self.radius + right * self.radius * 0.8,
            center - forward * self.radius * 0.4,
            center - forward * self.radius - right * self.radius * 0.8,
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, (37, 14, 20), points, 2)
        bar = pygame.Rect(center.x - 24, center.y - self.radius - 14, 48, 5)
        pygame.draw.rect(surface, (50, 18, 24), bar)
        pygame.draw.rect(surface, RED, (bar.x, bar.y, bar.w * max(0, self.health / self.max_health), bar.h))
