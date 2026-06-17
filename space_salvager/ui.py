import pygame

from .config import CYAN, GREEN, HEIGHT, ORANGE, PANEL, PANEL_LIGHT, RED, RESOURCE_COLORS, RESOURCE_LABELS, WHITE, WIDTH, YELLOW
from .utils import draw_text


class UI:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont("consolas", 18)
        self.small = pygame.font.SysFont("consolas", 14)
        self.big = pygame.font.SysFont("consolas", 42, bold=True)
        self.title = pygame.font.SysFont("consolas", 64, bold=True)
        self.message = ""
        self.message_timer = 0

    def notify(self, text, duration=2.4):
        self.message = text
        self.message_timer = duration

    def update(self, dt):
        self.message_timer = max(0, self.message_timer - dt)

    def draw_bar(self, surface, label, value, maximum, rect, color):
        pygame.draw.rect(surface, (23, 31, 48), rect, border_radius=3)
        pct = 0 if maximum <= 0 else max(0, min(1, value / maximum))
        pygame.draw.rect(surface, color, (rect.x, rect.y, rect.w * pct, rect.h), border_radius=3)
        draw_text(surface, self.small, f"{label}: {int(value)}/{int(maximum)}", rect.center, WHITE, "center")

    def draw_hud(self, surface, game):
        ship = game.ship
        pygame.draw.rect(surface, PANEL, (14, 14, 365, 156), border_radius=6)
        pygame.draw.rect(surface, PANEL_LIGHT, (14, 14, 365, 156), 2, border_radius=6)
        self.draw_bar(surface, "Hull", ship.health, ship.max_health, pygame.Rect(28, 30, 205, 18), GREEN if ship.health > 30 else RED)
        self.draw_bar(surface, "Fuel", ship.fuel, ship.max_fuel, pygame.Rect(28, 56, 205, 18), YELLOW)
        self.draw_bar(surface, "Cargo", ship.cargo_used, ship.cargo_capacity, pygame.Rect(28, 82, 205, 18), CYAN)
        draw_text(surface, self.font, f"Credits: {ship.credits}", (250, 30), WHITE)
        draw_text(surface, self.small, f"Sector: {game.galaxy.current_sector_id}  Danger {game.galaxy.current_sector.difficulty}", (250, 58), ORANGE)
        y = 112
        x = 28
        for resource, amount in ship.cargo.items():
            pygame.draw.circle(surface, RESOURCE_COLORS[resource], (x + 6, y + 8), 6)
            draw_text(surface, self.small, f"{resource[:3]}:{amount}", (x + 16, y), WHITE)
            x += 67

        draw_text(surface, self.small, "M map  E station  Space laser  Hold LMB mine  F5 save  F9 load  Esc pause", (18, HEIGHT - 26), (185, 202, 225))
        if self.message_timer > 0:
            draw_text(surface, self.font, self.message, (WIDTH // 2, 24), YELLOW, "midtop")
        self.draw_minimap(surface, game)

    def draw_minimap(self, surface, game):
        rect = pygame.Rect(WIDTH - 190, 16, 170, 170)
        pygame.draw.rect(surface, PANEL, rect, border_radius=6)
        pygame.draw.rect(surface, PANEL_LIGHT, rect, 2, border_radius=6)
        sector = game.galaxy.current_sector
        scale = rect.w / 3600
        ship_pos = rect.topleft + pygame.Vector2(game.ship.pos.x * scale, game.ship.pos.y * scale)
        pygame.draw.circle(surface, CYAN, ship_pos, 4)
        for asteroid in sector.asteroids[:80]:
            p = rect.topleft + pygame.Vector2(asteroid.pos.x * scale, asteroid.pos.y * scale)
            pygame.draw.circle(surface, (100, 106, 118), p, 1)
        for enemy in sector.enemies:
            p = rect.topleft + pygame.Vector2(enemy.pos.x * scale, enemy.pos.y * scale)
            pygame.draw.circle(surface, RED, p, 2)
        for station in sector.stations:
            p = rect.topleft + pygame.Vector2(station.pos.x * scale, station.pos.y * scale)
            pygame.draw.circle(surface, GREEN, p, 3)

    def draw_menu(self, surface, scores):
        surface.fill((5, 8, 18))
        self.draw_starfield_overlay(surface)
        draw_text(surface, self.title, "SPACE SALVAGER", (WIDTH // 2, 120), CYAN, "center")
        draw_text(surface, self.font, "Explore sectors, mine asteroids, trade resources, upgrade your ship.", (WIDTH // 2, 190), WHITE, "center")
        items = ["ENTER - New Game", "L - Load Game", "H - High Scores", "ESC - Quit"]
        for i, item in enumerate(items):
            draw_text(surface, self.font, item, (WIDTH // 2, 285 + i * 36), YELLOW if i == 0 else WHITE, "center")
        if scores:
            draw_text(surface, self.small, f"Best score: {scores[0]['score']} by {scores[0]['name']}", (WIDTH // 2, HEIGHT - 70), GREEN, "center")

    def draw_pause(self, surface):
        self.overlay(surface)
        draw_text(surface, self.big, "PAUSED", (WIDTH // 2, 240), WHITE, "center")
        draw_text(surface, self.font, "ESC resume   F5 save   M map   Q menu", (WIDTH // 2, 304), YELLOW, "center")

    def draw_game_over(self, surface, score):
        self.overlay(surface)
        draw_text(surface, self.big, "SHIP LOST", (WIDTH // 2, 230), RED, "center")
        draw_text(surface, self.font, f"Final salvage score: {score}", (WIDTH // 2, 292), WHITE, "center")
        draw_text(surface, self.font, "ENTER new run   H scores   ESC menu", (WIDTH // 2, 340), YELLOW, "center")

    def draw_scores(self, surface, scores):
        surface.fill((5, 8, 18))
        draw_text(surface, self.big, "HIGH SCORES", (WIDTH // 2, 86), CYAN, "center")
        if not scores:
            draw_text(surface, self.font, "No scores yet.", (WIDTH // 2, 180), WHITE, "center")
        for i, item in enumerate(scores[:10], 1):
            draw_text(surface, self.font, f"{i:02d}. {item['name']}  {item['score']}", (WIDTH // 2, 150 + i * 36), WHITE, "center")
        draw_text(surface, self.font, "ESC back", (WIDTH // 2, HEIGHT - 70), YELLOW, "center")

    def draw_map_screen(self, surface, game, selected_sector):
        surface.fill((6, 10, 21))
        draw_text(surface, self.big, "GALAXY MAP", (WIDTH // 2, 52), CYAN, "center")
        game.galaxy.draw_map(surface, self.font, selected_sector.id if selected_sector else None)
        if selected_sector:
            panel = pygame.Rect(40, HEIGHT - 156, WIDTH - 80, 112)
            pygame.draw.rect(surface, PANEL, panel, border_radius=6)
            pygame.draw.rect(surface, PANEL_LIGHT, panel, 2, border_radius=6)
            status = "discovered" if selected_sector.discovered else "unknown"
            draw_text(surface, self.font, f"Sector {selected_sector.id}: {status}, difficulty {selected_sector.difficulty}, resource bias {RESOURCE_LABELS[selected_sector.resource_bias]}", (panel.x + 20, panel.y + 22), WHITE)
            draw_text(surface, self.font, "Click sector to select. ENTER jump. ESC return.", (panel.x + 20, panel.y + 58), YELLOW)

    def draw_station_screen(self, surface, game, tab):
        surface.fill((7, 12, 24))
        station_name = game.nearest_station().name if game.nearest_station() else "Station"
        draw_text(surface, self.big, station_name.upper(), (WIDTH // 2, 54), CYAN, "center")
        draw_text(surface, self.font, "T Trade   U Upgrades   R Repair   F Refuel   ESC Launch", (WIDTH // 2, 104), YELLOW, "center")
        pygame.draw.rect(surface, PANEL, (68, 140, WIDTH - 136, HEIGHT - 190), border_radius=6)
        pygame.draw.rect(surface, PANEL_LIGHT, (68, 140, WIDTH - 136, HEIGHT - 190), 2, border_radius=6)
        if tab == "trade":
            self.draw_trade(surface, game)
        else:
            self.draw_upgrades(surface, game)

    def draw_trade(self, surface, game):
        prices = game.economy.prices_for_sector(game.galaxy.current_sector)
        draw_text(surface, self.font, "Trade: press resource number to sell 5, Shift+number to buy 5.", (96, 164), WHITE)
        for i, resource in enumerate(game.ship.cargo):
            y = 218 + i * 58
            pygame.draw.circle(surface, RESOURCE_COLORS[resource], (112, y + 10), 9)
            draw_text(surface, self.font, f"{i + 1}. {RESOURCE_LABELS[resource]:14} Cargo {game.ship.cargo[resource]:3}  Sell {prices[resource]:3}  Buy {prices[resource] + 3:3}", (134, y), WHITE)
        draw_text(surface, self.font, f"Credits: {game.ship.credits}", (WIDTH - 260, 164), GREEN)

    def draw_upgrades(self, surface, game):
        draw_text(surface, self.font, "Upgrades: press the listed number to buy if you have credits and resources.", (96, 164), WHITE)
        for i, upgrade in enumerate(game.upgrades.NAMES):
            y = 214 + i * 48
            level = game.ship.upgrades[upgrade]
            credits, resources = game.upgrades.cost(upgrade, level)
            req = ", ".join(f"{name}:{amount}" for name, amount in resources.items())
            color = GREEN if game.upgrades.can_upgrade(game.ship, upgrade) else WHITE
            draw_text(surface, self.font, f"{i + 1}. {game.upgrades.NAMES[upgrade]:13} Lv {level} -> {min(6, level + 1)}   {credits} cr   {req}", (100, y), color)

    def overlay(self, surface):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        surface.blit(shade, (0, 0))

    def draw_starfield_overlay(self, surface):
        for i in range(90):
            x = (i * 193) % WIDTH
            y = (i * 97) % HEIGHT
            color = (90 + i % 100, 110 + i % 80, 150 + i % 90)
            pygame.draw.circle(surface, color, (x, y), 1 + (i % 3 == 0))
