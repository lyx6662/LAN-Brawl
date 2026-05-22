"""Particle system for visual effects."""
import random
import pygame


class Particle:
    """A single particle."""

    def __init__(self, x, y, vel_x, vel_y, life, size, color, shape="rect"):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.life = life
        self.max_life = life
        self.size = size
        self.color = color
        self.shape = shape

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.1  # reduced gravity
        self.vel_x *= 0.98
        self.life -= 1
        self.size *= 0.97

    def draw(self, surface, offset=(0, 0)):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        sx = int(self.x + offset[0])
        sy = int(self.y + offset[1])
        sz = max(1, int(self.size))

        if self.shape == "circle":
            pygame.draw.circle(surface, self.color, (sx, sy), sz)
        else:
            pygame.draw.rect(surface, self.color, (sx - sz // 2, sy - sz // 2, sz, sz))

    @property
    def alive(self):
        return self.life > 0 and self.size > 0.5


class ParticleSystem:
    """Manages all active particles."""

    def __init__(self):
        self.particles = []

    def emit(self, x, y, count, color, speed_range=(1, 5), size_range=(2, 6), life_range=(10, 20), shape="rect"):
        for _ in range(count):
            angle = random.uniform(0, 6.283)
            speed = random.uniform(*speed_range)
            vx = pygame.math.Vector2(1, 0).rotate_rad(angle).x * speed
            vy = pygame.math.Vector2(1, 0).rotate_rad(angle).y * speed
            life = random.randint(*life_range)
            size = random.uniform(*size_range)

            # Slight color variation
            r = min(255, max(0, color[0] + random.randint(-20, 20)))
            g = min(255, max(0, color[1] + random.randint(-20, 20)))
            b = min(255, max(0, color[2] + random.randint(-20, 20)))

            self.particles.append(Particle(x, y, vx, vy, life, size, (r, g, b), shape))

    def emit_hit(self, x, y, color=(255, 255, 100)):
        """Emit hit impact particles."""
        self.emit(x, y, 12, color, speed_range=(2, 8), size_range=(3, 7), life_range=(8, 18))

    def emit_parry(self, x, y):
        """Emit parry reflection particles."""
        self.emit(x, y, 15, (100, 150, 255), speed_range=(3, 10), size_range=(4, 8), life_range=(10, 20))

    def emit_death(self, x, y):
        """Emit death burst particles."""
        self.emit(x, y, 25, (255, 255, 255), speed_range=(3, 10), size_range=(4, 10), life_range=(15, 30))

    def emit_trail(self, x, y, color):
        """Emit movement trail particles."""
        self.emit(x, y, 2, color, speed_range=(0.5, 2), size_range=(2, 4), life_range=(8, 15))

    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, surface, offset=(0, 0)):
        for p in self.particles:
            p.draw(surface, offset)
