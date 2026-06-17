from .config import RESOURCES


class EconomySystem:
    BASE_PRICES = {
        "metal": 8,
        "crystals": 16,
        "fuel": 10,
        "rare": 42,
        "energy": 20,
    }

    def prices_for_sector(self, sector):
        prices = {}
        for resource in RESOURCES:
            modifier = 1.0 + sector.difficulty * 0.08
            if resource == sector.resource_bias:
                modifier -= 0.22
            if resource == "fuel" and sector.difficulty > 4:
                modifier += 0.18
            prices[resource] = max(2, int(self.BASE_PRICES[resource] * modifier))
        return prices

    def sell(self, ship, resource, amount, sector):
        amount = min(amount, ship.cargo.get(resource, 0))
        price = self.prices_for_sector(sector)[resource]
        ship.cargo[resource] -= amount
        ship.credits += amount * price
        return amount * price

    def buy(self, ship, resource, amount, sector):
        price = self.prices_for_sector(sector)[resource] + 3
        amount = min(amount, ship.cargo_capacity - ship.cargo_used)
        affordable = ship.credits // price
        amount = min(amount, affordable)
        ship.credits -= amount * price
        ship.cargo[resource] += amount
        if resource == "fuel":
            refill = min(ship.max_fuel - ship.fuel, amount * 5)
            ship.fuel += refill
        return amount
