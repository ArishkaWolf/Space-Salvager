# Space Salvager

Space Salvager is a self-contained 2D space exploration and resource-management game made with Python and Pygame. Everything on screen is generated procedurally with Pygame drawing primitives: ships, planets, asteroid fields, stations, laser fire, particles, galaxy map, HUD, and menus.

## Project Description

You pilot a small salvage ship through procedural sectors, mine asteroids, trade resources, upgrade the ship, and survive pirate attacks. The long-term goal is to build a strong enough vessel to open and reach the dangerous distant sectors of the galaxy.

## Game Idea

Each sector has its own difficulty, dominant resource, stations, asteroid fields, gravity wells, danger zones, and pirate encounters. The player balances fuel, cargo capacity, hull integrity, mining efficiency, combat strength, and exploration range.

## Space Exploration

- Procedural galaxy map with discoverable sectors.
- Procedural sector generation with stars, planets, asteroid belts, stations, enemies, and hazards.
- Fuel-based jumps between neighboring sectors.
- Radar upgrades reveal more of the galaxy.

## Resource Economy

Resources:

- Metal
- Crystals
- Fuel
- Rare minerals
- Energy

Resources can be mined from asteroids, sold at stations for credits, bought from stations, or spent on ship upgrades. Prices vary by sector difficulty and local resource abundance.

## Ship Upgrades

Available upgrade paths:

- Engine
- Cargo hold
- Armor
- Weapon
- Mining drill
- Fuel tank
- Radar

Upgrades require credits and resources. Better equipment improves acceleration, survivability, mining speed, combat damage, travel endurance, and exploration.

## Architecture

The project is split into multiple files and uses object-oriented design.

Core classes:

- `Game`
- `GalaxyMap`
- `Sector`
- `Ship`
- `Asteroid`
- `Resource`
- `EnemyShip`
- `Station`
- `UpgradeSystem`
- `EconomySystem`
- `ParticleSystem`
- `UI`
- `SaveManager`

## Controls

- `W` / Up: thrust
- `S` / Down: brake
- `A` / Left: turn left
- `D` / Right: turn right
- `Space`: fire laser
- Hold left mouse button near an asteroid: mine
- `M`: galaxy map
- Click a sector on the map, then `Enter`: jump
- `E`: dock at a nearby station
- `T`: trade screen at a station
- `U`: upgrade screen at a station
- `1`-`5` on trade screen: sell resources
- `Shift + 1`-`Shift + 5` on trade screen: buy resources
- `1`-`7` on upgrades screen: buy upgrades
- `R` at station: repair
- `F` at station: refuel
- `F5`: save
- `F9`: load
- `Esc`: pause/back

## Screens

- Main menu
- Ship HUD
- Galaxy map
- Station screen
- Trade screen
- Upgrade screen
- Pause screen
- Defeat screen
- High-score table

## Saving

Progress is saved as JSON:

- Ship position, cargo, credits, fuel, health, and upgrades
- Current and discovered sectors
- Basic settings
- High scores

Save files are created locally as `savegame.json` and `scores.json`.

## Launch Instructions

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run:

```bash
python main.py
```
