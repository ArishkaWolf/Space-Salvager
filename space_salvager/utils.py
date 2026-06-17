import math
import random

import pygame


def clamp(value, low, high):
    return max(low, min(high, value))


def vec_from_angle(degrees):
    radians = math.radians(degrees)
    return pygame.Vector2(math.cos(radians), math.sin(radians))


def wrap_angle(degrees):
    return degrees % 360


def seeded_rng(*parts):
    seed = "|".join(str(part) for part in parts)
    return random.Random(seed)


def draw_text(surface, font, text, pos, color, anchor="topleft"):
    image = font.render(str(text), True, color)
    rect = image.get_rect()
    setattr(rect, anchor, pos)
    surface.blit(image, rect)
    return rect


def circle_collide(a_pos, a_radius, b_pos, b_radius):
    return a_pos.distance_to(b_pos) <= a_radius + b_radius


def format_resource_name(name):
    return name.replace("_", " ").title()
