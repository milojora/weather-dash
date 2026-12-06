"""Clasa Game: bucla jocului, spawn, coliziuni, scor si efectele vremii."""

import math
import random

import pygame

from entities import WIDTH, HEIGHT, Player, Coin, Star, Hazard
from ui import draw_text

# Cum schimba fiecare vreme gameplay-ul.
#   speed    = multiplicator pentru viteza de cadere
#   hazard   = sansa ca un obiect nou sa fie pericol
#   friction = cat de mult aluneca jucatorul (mare = alunecos)
PROFILES = {
    "clear": {"speed": 1.0, "hazard": 0.25, "friction": 0.80, "sky": (120, 200, 245)},
    "rain": {"speed": 1.4, "hazard": 0.30, "friction": 0.80, "sky": (100, 112, 130)},
    "snow": {"speed": 0.9, "hazard": 0.30, "friction": 0.96, "sky": (200, 212, 228)},
    "storm": {"speed": 1.7, "hazard": 0.45, "friction": 0.80, "sky": (35, 40, 58)},
    "fog": {"speed": 1.0, "hazard": 0.30, "friction": 0.80, "sky": (165, 170, 178)},
}

# Mod demo: tastele 1-5 forteaza o vreme.
DEMO_KEYS = {
    pygame.K_1: "clear",
    pygame.K_2: "rain",
    pygame.K_3: "snow",
    pygame.K_4: "storm",
    pygame.K_5: "fog",
}

START_LIVES = 3


def normalize_condition(raw):
    """Transforma orice text de la obiectul Weather intr-una din cheile PROFILES."""
    text = str(raw).lower()
    if "storm" in text or "thunder" in text:
        return "storm"
    if "snow" in text:
        return "snow"
    if "rain" in text or "drizzle" in text or "shower" in text:
        return "rain"
    if "fog" in text:
        return "fog"
    return "clear"


def spawner(get_hazard_chance):
    """Generator: produce la infinit urmatorul obiect care va cadea."""
    while True:
        roll = random.random()
        if roll < get_hazard_chance():
            yield Hazard()
        elif roll > 0.93:
            yield Star()
        else:
            yield Coin()


class Game:
    def __init__(self, screen, clock, weather, city):
        self.screen = screen
        self.clock = clock
        self.weather = weather
        self.city = city

        self.real_condition = normalize_condition(
            getattr(weather, "condition", "clear")
        )
        self.temperature = getattr(weather, "temperature", 20)
        self.wind = getattr(weather, "wind_speed", 0)
        self.wind_dir = random.choice((-1, 1))
        self.drift = self.wind_dir * min(self.wind * 0.04, 2.5)

        self.player = Player()
        self.objects = []
        self.score = 0
        self.lives = START_LIVES
        self.spawn_timer = 0
        self.spawn = spawner(lambda: self.hazard_chance)

        self.flash = 0
        self.flash_surf = pygame.Surface((WIDTH, HEIGHT))
        self.flash_surf.fill((255, 255, 255))
        self.fog_surf = self._make_fog()

        self.demo = False
        self.set_condition(self.real_condition)

    # ---------- vreme ----------
    def set_condition(self, condition):
        profile = PROFILES[condition]
        self.condition = condition
        self.speed_mult = profile["speed"]
        self.hazard_chance = profile["hazard"]
        self.friction = profile["friction"]
        self.sky = profile["sky"]

        if not self.demo:
            effect = getattr(self.weather, "effect", None)
            mult = getattr(effect, "fall_speed_multiplier", None)
            if isinstance(mult, (int, float)) and mult > 0:
                self.speed_mult = mult

        kind = self.particle_kind()
        count = {"rain": 130, "storm": 180, "snow": 110}.get(condition, 0)
        self.particles = [
            [
                random.randint(0, WIDTH),
                random.randint(0, HEIGHT),
                random.uniform(9, 14) if kind == "rain" else random.uniform(1, 3),
                random.uniform(0, 6.28),
            ]
            for _ in range(count)
        ]

    def particle_kind(self):
        if self.condition in ("rain", "storm"):
            return "rain"
        if self.condition == "snow":
            return "snow"
        return None

    @property
    def spawn_interval(self):
        # Temperatura: cald = mai multe obiecte; frig = mai putine.
        base = 60 - (self.temperature - 10) * 1.2
        base = max(25, min(70, base))
        # Dificultatea creste usor cu scorul.
        return max(15, int(base - self.score // 100))

    def _make_fog(self):
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        fade = 400
        for y in range(fade):
            alpha = int(235 * (1 - y / fade))
            pygame.draw.line(surf, (190, 195, 200, alpha), (0, y), (WIDTH, y))
        return surf

    # ---------- logica ----------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key in DEMO_KEYS:
                    self.demo = True
                    self.set_condition(DEMO_KEYS[event.key])
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.friction)

        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.objects.append(next(self.spawn))

        for obj in self.objects:
            obj.update(self.speed_mult, self.drift)

        # coliziuni: map ca sa luam dreptunghiurile, apoi collidelistall
        rects = list(map(lambda o: o.rect, self.objects))
        hit_indexes = self.player.rect.collidelistall(rects)
        for i in hit_indexes:
            obj = self.objects[i]
            if isinstance(obj, Hazard):
                self.lives -= 1
            else:
                self.score += obj.value
        self.objects = [o for i, o in enumerate(self.objects) if i not in hit_indexes]

        # scoatem obiectele care au iesit din ecran
        self.objects = list(filter(lambda o: not o.off_screen, self.objects))

        self.update_particles()
        if self.condition == "storm" and random.random() < 0.006:
            self.flash = 6

    def update_particles(self):
        kind = self.particle_kind()
        for p in self.particles:
            p[1] += p[2]
            if kind == "snow":
                p[0] += math.sin(p[1] / 30 + p[3]) * 0.8 + self.drift
            else:
                p[0] += self.drift * 2
            if p[1] > HEIGHT:
                p[1] = -5
                p[0] = random.randint(0, WIDTH)
            p[0] %= WIDTH

    # ---------- desen ----------
    def draw(self):
        self.screen.fill(self.sky)
        if self.condition == "clear":
            pygame.draw.circle(self.screen, (255, 230, 90), (WIDTH - 100, 90), 45)

        kind = self.particle_kind()
        for x, y, speed, _ in self.particles:
            if kind == "rain":
                pygame.draw.line(
                    self.screen,
                    (180, 200, 235),
                    (x, y),
                    (x + self.drift * 3, y + 12),
                    2,
                )
            else:
                pygame.draw.circle(self.screen, (255, 255, 255), (int(x), int(y)), 3)

        for obj in self.objects:
            obj.draw(self.screen)
        self.player.draw(self.screen)

        if self.condition == "fog":
            self.screen.blit(self.fog_surf, (0, 0))
        if self.flash > 0:
            self.flash_surf.set_alpha(150)
            self.screen.blit(self.flash_surf, (0, 0))
            self.flash -= 1

        self.draw_hud()
        pygame.display.flip()

    def draw_hud(self):
        bright = sum(self.sky) / 3 > 150
        color = (20, 20, 30) if bright else (240, 240, 240)
        draw_text(self.screen, f"Score: {self.score}", 34, color, topleft=(15, 12))
        draw_text(self.screen, f"Lives: {self.lives}", 34, color, topleft=(15, 46))
        tag = f"{self.city} | {self.condition}"
        if self.demo:
            tag += " (demo)"
        draw_text(self.screen, tag, 28, color, topleft=(15, 82))
        draw_text(
            self.screen,
            f"{self.temperature} C | wind {self.wind} km/h",
            24,
            color,
            topleft=(15, 108),
        )
        draw_text(
            self.screen,
            "Demo weather: keys 1-5 | Esc: menu",
            22,
            color,
            center=(WIDTH // 2, HEIGHT - 12),
        )

    # ---------- bucla principala ----------
    def run(self):
        """Intoarce (status, rezultat): 'quit' | 'menu' | 'over' (cu rezultat)."""
        while True:
            self.clock.tick(60)
            status = self.handle_events()
            if status:
                return status, None
            self.update()
            self.draw()
            if self.lives <= 0:
                return "over", {
                    "score": self.score,
                    "city": self.city,
                    "condition": self.real_condition,
                    "temperature": self.temperature,
                    "wind": self.wind,
                }
