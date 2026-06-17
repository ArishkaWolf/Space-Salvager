import math
import sys

import pygame

from .config import BLACK, CYAN, FPS, HEIGHT, ORANGE, RED, WHITE, WIDTH, WORLD_SIZE, YELLOW
from .economy import EconomySystem
from .galaxy import GalaxyMap
from .particles import ParticleSystem
from .projectiles import Laser
from .save_manager import SaveManager
from .ship import Ship
from .ui import UI
from .upgrades import UpgradeSystem
from .utils import circle_collide, clamp, draw_text, vec_from_angle


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Space Salvager")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.save_manager = SaveManager()
        self.economy = EconomySystem()
        self.upgrades = UpgradeSystem()
        self.state = "menu"
        self.station_tab = "trade"
        self.selected_sector = None
        self.scores = self.save_manager.load_scores()
        self.new_game()

    def new_game(self):
        self.galaxy = GalaxyMap()
        self.ship = Ship((WORLD_SIZE / 2, WORLD_SIZE / 2))
        self.ship.apply_upgrade_stats()
        self.particles = ParticleSystem()
        self.lasers = []
        self.camera = pygame.Vector2(self.ship.pos.x - WIDTH / 2, self.ship.pos.y - HEIGHT / 2)
        self.score_recorded = False
        self.selected_sector = self.galaxy.current_sector

    def run(self):
        while True:
            dt = min(1 / 30, self.clock.tick(FPS) / 1000)
            self.handle_events()
            self.update(dt)
            self.draw()
            pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type == pygame.KEYDOWN:
                self.handle_keydown(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse(event)

    def handle_keydown(self, event):
        key = event.key
        if self.state == "menu":
            if key == pygame.K_RETURN:
                self.new_game()
                self.state = "playing"
            elif key == pygame.K_l:
                self.new_game()
                if self.save_manager.load(self):
                    self.ui.notify("Game loaded")
                    self.state = "playing"
                else:
                    self.ui.notify("No save file")
            elif key == pygame.K_h:
                self.state = "scores"
            elif key == pygame.K_ESCAPE:
                self.quit()
            return

        if self.state == "scores":
            if key == pygame.K_ESCAPE:
                self.state = "menu"
            return

        if self.state == "game_over":
            if key == pygame.K_RETURN:
                self.new_game()
                self.state = "playing"
            elif key == pygame.K_h:
                self.state = "scores"
            elif key == pygame.K_ESCAPE:
                self.state = "menu"
            return

        if key == pygame.K_F5:
            self.save_manager.save(self)
            self.ui.notify("Progress saved")
        elif key == pygame.K_F9:
            if self.save_manager.load(self):
                self.ui.notify("Progress loaded")
        elif self.state == "playing":
            self.handle_playing_key(key)
        elif self.state == "map":
            self.handle_map_key(key)
        elif self.state == "station":
            self.handle_station_key(event)
        elif self.state == "pause":
            if key == pygame.K_ESCAPE:
                self.state = "playing"
            elif key == pygame.K_q:
                self.state = "menu"

    def handle_playing_key(self, key):
        if key == pygame.K_ESCAPE:
            self.state = "pause"
        elif key == pygame.K_m:
            self.state = "map"
            self.selected_sector = self.galaxy.current_sector
        elif key == pygame.K_e:
            if self.nearest_station():
                self.state = "station"
            else:
                self.ui.notify("Docking range required")
        elif key == pygame.K_SPACE:
            self.fire_player_laser()

    def handle_map_key(self, key):
        if key == pygame.K_ESCAPE or key == pygame.K_m:
            self.state = "playing"
        elif key == pygame.K_RETURN and self.selected_sector:
            ok, message = self.galaxy.travel_to(self.selected_sector.id, self.ship)
            self.ui.notify(message)
            if ok:
                self.state = "playing"

    def handle_station_key(self, event):
        key = event.key
        if key == pygame.K_ESCAPE:
            self.state = "playing"
        elif key == pygame.K_t:
            self.station_tab = "trade"
        elif key == pygame.K_u:
            self.station_tab = "upgrades"
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7):
            self.handle_station_number(event)
        elif key == pygame.K_r:
            cost = int((self.ship.max_health - self.ship.health) * 1.5)
            if self.ship.credits >= cost:
                self.ship.credits -= cost
                self.ship.health = self.ship.max_health
                self.ui.notify("Hull repaired")
        elif key == pygame.K_f:
            cost = int((self.ship.max_fuel - self.ship.fuel) * 0.8)
            if self.ship.credits >= cost:
                self.ship.credits -= cost
                self.ship.fuel = self.ship.max_fuel
                self.ui.notify("Fuel tank filled")

    def handle_station_number(self, event):
        key_to_index = {
            pygame.K_1: 0,
            pygame.K_2: 1,
            pygame.K_3: 2,
            pygame.K_4: 3,
            pygame.K_5: 4,
            pygame.K_6: 5,
            pygame.K_7: 6,
        }
        index = key_to_index[event.key]
        if self.station_tab == "trade":
            resources = list(self.ship.cargo)
            if index >= len(resources):
                return
            resource = resources[index]
            if event.mod & pygame.KMOD_SHIFT:
                self.buy_resource(resource)
            else:
                self.sell_resource(resource)
        else:
            upgrades = list(self.upgrades.NAMES)
            if index >= len(upgrades):
                return
            upgrade = upgrades[index]
            self.try_upgrade(upgrade)

    def sell_resource(self, resource):
        gained = self.economy.sell(self.ship, resource, 5, self.galaxy.current_sector)
        self.ui.notify(f"Sold {resource}: +{gained} credits" if gained else "Nothing to sell")

    def buy_resource(self, resource):
        amount = self.economy.buy(self.ship, resource, 5, self.galaxy.current_sector)
        self.ui.notify(f"Bought {amount} {resource}" if amount else "Cannot buy")

    def try_upgrade(self, upgrade):
        if self.upgrades.upgrade(self.ship, upgrade):
            self.ui.notify(f"{self.upgrades.NAMES[upgrade]} upgraded")
            self.galaxy.reveal_neighbors(self.galaxy.current_sector_id, self.ship.upgrades["radar"])
        else:
            self.ui.notify("Upgrade requirements not met")

    def handle_mouse(self, event):
        if self.state == "map" and event.button == 1:
            sector = self.galaxy.sector_at_map_pos(self.screen.get_rect(), event.pos)
            if sector:
                self.selected_sector = sector

    def update(self, dt):
        self.ui.update(dt)
        if self.state != "playing":
            return
        sector = self.galaxy.current_sector
        keys = pygame.key.get_pressed()
        self.ship.update(dt, keys, self.particles, [planet.gravity_dict() for planet in sector.planets])
        if pygame.mouse.get_pressed()[0]:
            self.mine_at_mouse()

        for asteroid in sector.asteroids:
            asteroid.update(dt)
        for station in sector.stations:
            station.update(dt)
        for enemy in sector.enemies:
            enemy.update(dt, self.ship, self.lasers)

        for laser in self.lasers:
            laser.update(dt)
        self.resolve_collisions()
        self.lasers = [laser for laser in self.lasers if laser.alive and 0 <= laser.pos.x <= WORLD_SIZE and 0 <= laser.pos.y <= WORLD_SIZE]
        sector.enemies = [enemy for enemy in sector.enemies if enemy.alive]
        sector.asteroids = [asteroid for asteroid in sector.asteroids if not asteroid.depleted]
        self.particles.update(dt)
        self.apply_danger_zones(dt)
        self.update_camera(dt)
        if self.ship.dead:
            self.end_game()

    def update_camera(self, dt):
        target = self.ship.pos - pygame.Vector2(WIDTH / 2, HEIGHT / 2)
        self.camera += (target - self.camera) * min(1, 6 * dt)
        self.camera.x = clamp(self.camera.x, 0, WORLD_SIZE - WIDTH)
        self.camera.y = clamp(self.camera.y, 0, WORLD_SIZE - HEIGHT)

    def mine_at_mouse(self):
        world_mouse = pygame.Vector2(pygame.mouse.get_pos()) + self.camera
        if world_mouse.distance_to(self.ship.pos) > 165 + self.ship.upgrades["drill"] * 20:
            return
        if self.ship.mining_cooldown > 0:
            return
        target = None
        for asteroid in self.galaxy.current_sector.asteroids:
            if world_mouse.distance_to(asteroid.pos) <= asteroid.radius + 22:
                target = asteroid
                break
        if not target:
            return
        amount = target.mine(self.ship.drill_power, 0.18)
        gained = self.ship.add_resource(target.resource.name, amount)
        self.ship.mining_cooldown = 0.1
        self.particles.emit_mining(target.pos, target.resource.color)
        if gained:
            self.ui.notify(f"Mined {gained} {target.resource.name}", 0.6)
        elif amount:
            self.ui.notify("Cargo hold full", 1.0)

    def fire_player_laser(self):
        if self.ship.weapon_cooldown > 0:
            return
        if not self.ship.consume_fuel(0.8):
            self.ui.notify("Not enough fuel to fire")
            return
        muzzle = self.ship.pos + vec_from_angle(self.ship.angle) * 28
        self.lasers.append(Laser(muzzle, self.ship.angle, "player", self.ship.weapon_damage, 780))
        self.ship.weapon_cooldown = max(0.16, 0.55 - self.ship.upgrades["weapon"] * 0.05)

    def resolve_collisions(self):
        sector = self.galaxy.current_sector
        for asteroid in sector.asteroids:
            if circle_collide(self.ship.pos, self.ship.radius, asteroid.pos, asteroid.radius):
                push = self.ship.pos - asteroid.pos
                if push.length_squared():
                    push.scale_to_length(1)
                    self.ship.pos += push * 8
                    self.ship.vel.reflect_ip(push)
                    self.ship.vel *= 0.45
                self.ship.take_damage(12)
                self.particles.emit_explosion(self.ship.pos, (255, 120, 80), 8)

        for enemy in sector.enemies:
            if circle_collide(self.ship.pos, self.ship.radius, enemy.pos, enemy.radius):
                self.ship.take_damage(18)
                enemy.take_damage(16)
                self.particles.emit_explosion((self.ship.pos + enemy.pos) / 2, (255, 100, 90), 18)

        for laser in list(self.lasers):
            if laser.owner == "player":
                for enemy in sector.enemies:
                    if circle_collide(laser.pos, laser.radius, enemy.pos, enemy.radius):
                        enemy.take_damage(laser.damage)
                        laser.life = 0
                        self.particles.emit_explosion(laser.pos, enemy.color, 10)
                        if not enemy.alive:
                            reward = 35 + enemy.max_health // 2
                            self.ship.credits += reward
                            self.ui.notify(f"Pirate destroyed: +{reward} credits")
                        break
            else:
                if circle_collide(laser.pos, laser.radius, self.ship.pos, self.ship.radius):
                    self.ship.take_damage(laser.damage)
                    laser.life = 0
                    self.particles.emit_explosion(laser.pos, RED, 8)

    def apply_danger_zones(self, dt):
        for center, radius in self.galaxy.current_sector.danger_zones:
            if center.distance_to(self.ship.pos) < radius:
                self.ship.take_damage(3 * dt)
                self.ship.fuel = max(0, self.ship.fuel - 2 * dt)

    def nearest_station(self):
        for station in self.galaxy.current_sector.stations:
            if station.pos.distance_to(self.ship.pos) <= station.radius + 95:
                return station
        return None

    def end_game(self):
        score = self.upgrades.progress_score(self.ship, self.galaxy)
        if not self.score_recorded:
            self.save_manager.record_score("Captain", score)
            self.scores = self.save_manager.load_scores()
            self.score_recorded = True
        self.state = "game_over"

    def draw(self):
        if self.state == "menu":
            self.ui.draw_menu(self.screen, self.scores)
        elif self.state == "scores":
            self.ui.draw_scores(self.screen, self.scores)
        else:
            self.draw_world()
            if self.state == "map":
                self.ui.draw_map_screen(self.screen, self, self.selected_sector)
            elif self.state == "station":
                self.ui.draw_station_screen(self.screen, self, self.station_tab)
            elif self.state == "pause":
                self.ui.draw_pause(self.screen)
            elif self.state == "game_over":
                self.ui.draw_game_over(self.screen, self.upgrades.progress_score(self.ship, self.galaxy))
            elif self.state == "playing":
                self.ui.draw_hud(self.screen, self)

    def draw_world(self):
        self.screen.fill(BLACK)
        sector = self.galaxy.current_sector
        self.draw_stars(sector)
        for center, radius in sector.danger_zones:
            pos = center - self.camera
            field = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(field, (255, 76, 92, 32), (radius, radius), radius)
            pygame.draw.circle(field, (255, 76, 92, 80), (radius, radius), radius, 2)
            self.screen.blit(field, pos - pygame.Vector2(radius, radius))
        for planet in sector.planets:
            planet.draw(self.screen, self.camera)
        for station in sector.stations:
            station.draw(self.screen, self.camera)
        for asteroid in sector.asteroids:
            asteroid.draw(self.screen, self.camera)
        for laser in self.lasers:
            laser.draw(self.screen, self.camera)
        for enemy in sector.enemies:
            enemy.draw(self.screen, self.camera)
        self.ship.draw(self.screen, self.camera)
        self.draw_mining_beam()
        self.particles.draw(self.screen, self.camera)
        self.draw_goal_hint()

    def draw_stars(self, sector):
        for x, y, size, shade in sector.stars:
            sx = int((x - self.camera.x * (0.25 + size * 0.06)) % WIDTH)
            sy = int((y - self.camera.y * (0.25 + size * 0.06)) % HEIGHT)
            pygame.draw.circle(self.screen, (shade, shade, min(255, shade + 35)), (sx, sy), size)

    def draw_mining_beam(self):
        if not pygame.mouse.get_pressed()[0] or self.state != "playing":
            return
        start = self.ship.pos - self.camera
        end = pygame.Vector2(pygame.mouse.get_pos())
        if start.distance_to(end) < 230:
            pygame.draw.line(self.screen, YELLOW, start, end, 2)
            pygame.draw.circle(self.screen, ORANGE, end, 6, 1)

    def draw_goal_hint(self):
        if self.galaxy.farthest_discovered_distance() >= 5 and sum(self.ship.upgrades.values()) >= 27:
            draw_text(self.screen, self.ui.font, "Deep sectors unlocked. You are becoming a legendary salvager.", (WIDTH // 2, HEIGHT - 54), CYAN, "center")

    def quit(self):
        pygame.quit()
        sys.exit()
