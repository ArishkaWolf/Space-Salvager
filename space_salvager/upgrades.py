from .config import RESOURCES


class UpgradeSystem:
    NAMES = {
        "engine": "Engine",
        "cargo": "Cargo Hold",
        "armor": "Armor",
        "weapon": "Weapon",
        "drill": "Mining Drill",
        "tank": "Fuel Tank",
        "radar": "Radar",
    }

    RESOURCE_COSTS = {
        "engine": {"metal": 8, "energy": 4},
        "cargo": {"metal": 12, "crystals": 3},
        "armor": {"metal": 16, "rare": 1},
        "weapon": {"metal": 8, "crystals": 6, "energy": 3},
        "drill": {"metal": 9, "crystals": 5},
        "tank": {"metal": 10, "fuel": 4},
        "radar": {"crystals": 7, "energy": 5, "rare": 1},
    }

    def cost(self, upgrade, current_level):
        level = current_level + 1
        credits = 75 * level * level
        resources = {
            resource: amount * level
            for resource, amount in self.RESOURCE_COSTS[upgrade].items()
        }
        return credits, resources

    def can_upgrade(self, ship, upgrade):
        if ship.upgrades[upgrade] >= 6:
            return False
        credits, resources = self.cost(upgrade, ship.upgrades[upgrade])
        return ship.credits >= credits and all(ship.cargo.get(res, 0) >= amount for res, amount in resources.items())

    def upgrade(self, ship, upgrade):
        if not self.can_upgrade(ship, upgrade):
            return False
        credits, resources = self.cost(upgrade, ship.upgrades[upgrade])
        ship.credits -= credits
        for resource, amount in resources.items():
            ship.cargo[resource] -= amount
        ship.upgrades[upgrade] += 1
        ship.apply_upgrade_stats()
        return True

    def progress_score(self, ship, galaxy):
        return ship.credits + galaxy.discovered_count() * 45 + sum(ship.upgrades.values()) * 95 + sum(ship.cargo.values()) * 3
