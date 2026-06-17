import math
import random

import pygame

from .asteroid import Asteroid
from .config import RESOURCE_COLORS, RESOURCES, WORLD_SIZE
from .ship import EnemyShip
from .station import Planet, Station
from .utils import seeded_rng


class Sector:
    def __init__(self, sector_id, coord, difficulty, resource_bias, discovered=False):
        self.id = sector_id
        self.coord = coord
        self.difficulty = difficulty
        self.resource_bias = resource_bias
        self.discovered = discovered
        self.visited = False
        self.asteroids = []
        self.enemies = []
        self.stations = []
        self.planets = []
        self.danger_zones = []
        self.stars = []
        self.generated = False

    def generate(self):
        if self.generated:
            return
        rng = seeded_rng("sector", self.id, self.coord)
        self.stars = [
            (rng.randrange(0, WORLD_SIZE), rng.randrange(0, WORLD_SIZE), rng.choice((1, 1, 1, 2)), rng.randrange(80, 210))
            for _ in range(230)
        ]
        asteroid_count = 22 + self.difficulty * 7
        for _ in range(asteroid_count):
            pos = (rng.randrange(160, WORLD_SIZE - 160), rng.randrange(160, WORLD_SIZE - 160))
            resource = self.pick_resource(rng)
            radius = rng.randrange(20, 58)
            richness = rng.randrange(18, 55) + self.difficulty * 8
            self.asteroids.append(Asteroid(pos, radius, resource, richness, rng))

        if rng.random() < 0.78:
            self.stations.append(Station((rng.randrange(450, WORLD_SIZE - 450), rng.randrange(450, WORLD_SIZE - 450)), f"Outpost {self.id}"))

        for _ in range(rng.randrange(1, 4)):
            radius = rng.randrange(55, 120)
            color = rng.choice(((78, 144, 255), (102, 205, 149), (199, 130, 93), (188, 116, 221)))
            self.planets.append(
                Planet(
                    (rng.randrange(500, WORLD_SIZE - 500), rng.randrange(500, WORLD_SIZE - 500)),
                    radius,
                    color,
                    radius * rng.randrange(4, 7),
                    rng.uniform(8, 18) + self.difficulty,
                )
            )

        enemy_count = max(0, self.difficulty - 1) + rng.randrange(0, 3)
        for _ in range(enemy_count):
            enemy_type = rng.choices(
                ("drone", "heavy", "interceptor", "boss"),
                weights=(50, 18 + self.difficulty * 3, 24, max(0, self.difficulty - 4) * 4),
            )[0]
            self.enemies.append(EnemyShip((rng.randrange(300, WORLD_SIZE - 300), rng.randrange(300, WORLD_SIZE - 300)), enemy_type))

        for _ in range(self.difficulty // 2 + 1):
            self.danger_zones.append((pygame.Vector2(rng.randrange(300, WORLD_SIZE - 300), rng.randrange(300, WORLD_SIZE - 300)), rng.randrange(120, 260)))

        self.generated = True

    def pick_resource(self, rng):
        weights = []
        for resource in RESOURCES:
            base = 12
            if resource == self.resource_bias:
                base += 25
            if resource == "rare":
                base += self.difficulty * 3
            if resource == "fuel":
                base += 5
            weights.append(base)
        return rng.choices(RESOURCES, weights=weights)[0]


class GalaxyMap:
    def __init__(self):
        self.sectors = {}
        self.current_sector_id = "0:0"
        self.generate()

    def generate(self):
        rng = random.Random(44)
        for y in range(-3, 4):
            for x in range(-3, 4):
                distance = abs(x) + abs(y)
                difficulty = max(1, distance + rng.randrange(0, 3))
                bias = rng.choice(RESOURCES)
                sector_id = f"{x}:{y}"
                sector = Sector(sector_id, (x, y), difficulty, bias, discovered=distance <= 1)
                self.sectors[sector_id] = sector
        self.current_sector.discovered = True
        self.current_sector.generate()

    @property
    def current_sector(self):
        return self.sectors[self.current_sector_id]

    def travel_to(self, sector_id, ship):
        if sector_id not in self.sectors:
            return False, "Unknown sector"
        sector = self.sectors[sector_id]
        if not sector.discovered:
            return False, "Sector not discovered"
        current = self.current_sector.coord
        target = sector.coord
        distance = abs(target[0] - current[0]) + abs(target[1] - current[1])
        if distance > 1:
            return False, "Jump range is one sector"
        fuel_cost = 10 + sector.difficulty * 3
        if not ship.consume_fuel(fuel_cost):
            return False, "Not enough fuel"
        self.current_sector_id = sector_id
        sector.discovered = True
        sector.visited = True
        sector.generate()
        ship.pos.update(WORLD_SIZE / 2, WORLD_SIZE / 2)
        ship.vel.update(0, 0)
        self.reveal_neighbors(sector_id, ship.upgrades["radar"])
        return True, f"Jumped to sector {sector_id}"

    def reveal_neighbors(self, sector_id, radar_level):
        sx, sy = self.sectors[sector_id].coord
        reach = 1 + radar_level // 3
        for sector in self.sectors.values():
            x, y = sector.coord
            if abs(x - sx) + abs(y - sy) <= reach:
                sector.discovered = True

    def discovered_count(self):
        return sum(1 for sector in self.sectors.values() if sector.discovered)

    def farthest_discovered_distance(self):
        distances = [abs(s.coord[0]) + abs(s.coord[1]) for s in self.sectors.values() if s.discovered]
        return max(distances or [0])

    def draw_map(self, surface, font, selected_id=None):
        rect = surface.get_rect()
        center = pygame.Vector2(rect.center)
        spacing = 74
        for sector in self.sectors.values():
            x, y = sector.coord
            pos = center + pygame.Vector2(x * spacing, y * spacing)
            if not sector.discovered:
                color = (35, 42, 56)
            elif sector.id == self.current_sector_id:
                color = (94, 226, 255)
            elif sector.id == selected_id:
                color = (255, 216, 95)
            else:
                color = RESOURCE_COLORS[sector.resource_bias]
            radius = 14 + min(8, sector.difficulty)
            pygame.draw.circle(surface, color, pos, radius)
            pygame.draw.circle(surface, (5, 9, 17), pos, radius, 2)
            if sector.discovered:
                label = font.render(str(sector.difficulty), True, (245, 248, 255))
                surface.blit(label, label.get_rect(center=pos))
        pygame.draw.circle(surface, (255, 255, 255), center, 4)

    def sector_at_map_pos(self, map_surface_rect, pos):
        center = pygame.Vector2(map_surface_rect.center)
        spacing = 74
        best = None
        best_dist = 999
        for sector in self.sectors.values():
            screen = center + pygame.Vector2(sector.coord[0] * spacing, sector.coord[1] * spacing)
            dist = pygame.Vector2(pos).distance_to(screen)
            if dist < best_dist and dist < 28:
                best = sector
                best_dist = dist
        return best
