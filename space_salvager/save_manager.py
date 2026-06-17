import json
from pathlib import Path

from .config import SAVE_FILE, SCORES_FILE, WORLD_SIZE


class SaveManager:
    def __init__(self, save_path=SAVE_FILE, scores_path=SCORES_FILE):
        self.save_path = Path(save_path)
        self.scores_path = Path(scores_path)

    def save(self, game):
        data = {
            "ship": {
                "pos": [game.ship.pos.x, game.ship.pos.y],
                "health": game.ship.health,
                "fuel": game.ship.fuel,
                "credits": game.ship.credits,
                "cargo": game.ship.cargo,
                "upgrades": game.ship.upgrades,
            },
            "galaxy": {
                "current_sector_id": game.galaxy.current_sector_id,
                "discovered": [sid for sid, sector in game.galaxy.sectors.items() if sector.discovered],
                "visited": [sid for sid, sector in game.galaxy.sectors.items() if sector.visited],
            },
            "settings": {
                "volume": 0,
                "screen": [game.screen.get_width(), game.screen.get_height()],
            },
        }
        self.save_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, game):
        if not self.save_path.exists():
            return False
        data = json.loads(self.save_path.read_text(encoding="utf-8"))
        ship_data = data.get("ship", {})
        game.ship.pos.update(ship_data.get("pos", [WORLD_SIZE / 2, WORLD_SIZE / 2]))
        game.ship.health = ship_data.get("health", game.ship.health)
        game.ship.fuel = ship_data.get("fuel", game.ship.fuel)
        game.ship.credits = ship_data.get("credits", game.ship.credits)
        game.ship.cargo.update(ship_data.get("cargo", {}))
        game.ship.upgrades.update(ship_data.get("upgrades", {}))
        game.ship.apply_upgrade_stats()

        galaxy_data = data.get("galaxy", {})
        current = galaxy_data.get("current_sector_id", game.galaxy.current_sector_id)
        if current in game.galaxy.sectors:
            game.galaxy.current_sector_id = current
        for sid in galaxy_data.get("discovered", []):
            if sid in game.galaxy.sectors:
                game.galaxy.sectors[sid].discovered = True
        for sid in galaxy_data.get("visited", []):
            if sid in game.galaxy.sectors:
                game.galaxy.sectors[sid].visited = True
        game.galaxy.current_sector.generate()
        return True

    def record_score(self, name, score):
        scores = self.load_scores()
        scores.append({"name": name, "score": int(score)})
        scores = sorted(scores, key=lambda item: item["score"], reverse=True)[:10]
        self.scores_path.write_text(json.dumps(scores, indent=2), encoding="utf-8")

    def load_scores(self):
        if not self.scores_path.exists():
            return []
        return json.loads(self.scores_path.read_text(encoding="utf-8"))
