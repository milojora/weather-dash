import math
import random

import pygame

from entities import WIDTH, HEIGHT, Player, Coin, Star, Hazard
from ui import draw_text
from weather_effects import (
    ClearWeather, RainWeather, SnowWeather, StormWeather, FogWeather,
)

START_LIVES = 3
BASE_SPAWN_INTERVAL = 50   # cadre intre doua obiecte noi, pe vreme normala
MAX_DRIFT = 3              # limita derivei laterale, ca obiectele sa nu zboare de pe ecran

# Mod demo: tastele 1-5 forteaza o vreme (utile la prezentare, fara sa astepti sa ploua).
DEMO_KEYS = {
    pygame.K_1: ClearWeather,
    pygame.K_2: RainWeather,
    pygame.K_3: SnowWeather,
    pygame.K_4: StormWeather,
    pygame.K_5: FogWeather,
}


def spawner(get_hazard_chance):
    """Generator care produce la infinit urmatorul obiect care va cadea (Hazard, Star sau Coin)."""
    while True:
        roll = random.random()  # numar intre 0 si 1
        if roll < get_hazard_chance():
            yield Hazard()
        elif roll > 0.93:
            yield Star()        # moneda rara (aprox. 7% din cazuri)
        else:
            yield Coin()


class Game:
    """O partida; se creeaza una noua la fiecare 'Joaca' / 'Joaca din nou'."""

    def __init__(self, screen, clock, weather, city):
        """Pregateste jucatorul, scorul, vietile, generatorul de obiecte si vremea."""
        self.screen = screen
        self.clock = clock
        self.city = city

        # Vremea reala a orasului; in modul demo vremea curenta poate fi inlocuita.
        self.real_weather = weather

        # Directia vantului (-1 stanga, 1 dreapta); weather.drift e mereu pozitiv.
        self.wind_dir = random.choice((-1, 1))

        self.player = Player()
        self.objects = []          # obiectele care cad acum
        self.score = 0
        self.lives = START_LIVES
        self.spawn_timer = 0       # cadrele trecute de la ultimul obiect aparut
        self.spawn = spawner(lambda: self.hazard_chance)

        # Suprafete pregatite o singura data (nu la fiecare cadru).
        self.flash = 0             # cadre ramase din fulger
        self.flash_surf = pygame.Surface((WIDTH, HEIGHT))
        self.flash_surf.fill((255, 255, 255))
        self.fog_surf = self._make_fog()

        self.demo = False
        self.set_weather(weather)

    # ---------- vreme ----------
    def set_weather(self, weather):
        """Citeste atributele obiectului Weather si le pastreaza in joc (singurul loc care le foloseste)."""
        self.weather = weather
        self.condition = weather.condition                  # "senin", "ploaie", ...
        self.fall_mult = weather.multiplicare_fall_speed    # cat de repede cad obiectele
        self.alunecare = weather.alunecare                  # cat aluneca jucatorul
        self.spawn_rate = weather.multiplicare_spawn_rate   # cat de des apar obiecte
        self.hazard_chance = weather.hazard_chance          # sansa ca un obiect sa fie pericol
        self.visibility = weather.visibility                # cat din ecran se vede (ceata)
        # weather.drift = vant * 0.1; il limitam si ii dam directia aleasa la inceput.
        self.drift = self.wind_dir * min(weather.drift, MAX_DRIFT)

        # Numarul de particule (picaturi / fulgi) depinde de tipul vremii.
        count = {"ploaie": 130, "furtuna": 180, "ninsoare": 110}.get(self.condition, 0)
        kind = self.particle_kind()
        # Fiecare particula = [x, y, viteza de cadere, faza pentru leganarea fulgilor]
        self.particles = [
            [random.randint(0, WIDTH), random.randint(0, HEIGHT),
             random.uniform(9, 14) if kind == "rain" else random.uniform(1, 3),
             random.uniform(0, 6.28)]
            for _ in range(count)
        ]

        # Metoda lasata de Ioana pentru efecte speciale viitoare; acum nu face nimic.
        weather.apply_to_game(self)

    def particle_kind(self):
        """Intoarce felul particulelor desenate: 'rain', 'snow' sau None."""
        if self.condition in ("ploaie", "furtuna"):
            return "rain"
        if self.condition == "ninsoare":
            return "snow"
        return None

    @property
    def spawn_interval(self):
        """Cate cadre trec intre doua obiecte noi (mai putine pe furtuna sau cand scorul creste)."""
        interval = BASE_SPAWN_INTERVAL / self.spawn_rate
        # La fiecare 100 de puncte obiectele apar cu un cadru mai repede, minim 15 cadre.
        return max(15, int(interval - self.score // 100))

    def _make_fog(self):
        """Creeaza o singura data suprafata semi-transparenta de ceata, mai deasa sus."""
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        top_alpha, bottom_alpha = 215, 120  # 0 = transparent, 255 = opac
        for y in range(HEIGHT):
            alpha = int(top_alpha + (bottom_alpha - top_alpha) * y / HEIGHT)
            pygame.draw.line(surf, (190, 195, 200, alpha), (0, y), (WIDTH, y))
        return surf

    # ---------- logica ----------
    def handle_events(self):
        """Citeste tastele apasate; intoarce 'quit', 'menu' sau None."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key in DEMO_KEYS:
                    # Demo: pastram temperatura si vantul reale, schimbam doar tipul vremii.
                    self.demo = True
                    weather_class = DEMO_KEYS[event.key]
                    self.set_weather(weather_class(self.real_weather.temperature,
                                                   self.real_weather.wind))
        return None

    def update(self):
        """Un pas de logica pe cadru: jucator, aparitie obiecte, miscare, coliziuni, particule."""
        # 1. Jucatorul; `alunecare` din vreme decide cat de mult aluneca.
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.alunecare)

        # 2. Un obiect nou, cand a trecut intervalul.
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.objects.append(next(self.spawn))  # next() cere generatorului urmatorul obiect

        # 3. Mutam toate obiectele (viteza si deriva vin din vreme).
        for obj in self.objects:
            obj.update(self.fall_mult, self.drift)

        # 4. Coliziuni: map + lambda scoate dreptunghiul fiecarui obiect,
        #    apoi collidelistall intoarce pozitiile celor atinse de jucator.
        rects = list(map(lambda o: o.rect, self.objects))
        hit_indexes = self.player.rect.collidelistall(rects)
        for i in hit_indexes:
            obj = self.objects[i]
            if isinstance(obj, Hazard):
                self.lives -= 1
            else:
                self.score += obj.value
        # Obiectele prinse dispar.
        self.objects = [o for i, o in enumerate(self.objects) if i not in hit_indexes]

        # 5. filter + lambda: pastram doar obiectele care nu au iesit inca din ecran.
        self.objects = list(filter(lambda o: not o.off_screen, self.objects))

        # 6. Particulele si fulgerele.
        self.update_particles()
        if self.condition == "furtuna" and random.random() < 0.006:
            self.flash = 6  # fulger de 6 cadre

    def update_particles(self):
        """Muta picaturile / fulgii; cand ies jos reapar sus."""
        kind = self.particle_kind()
        for p in self.particles:
            p[1] += p[2]
            if kind == "snow":
                # Fulgii se leagana (sinus) si sunt impinsi de vant.
                p[0] += math.sin(p[1] / 30 + p[3]) * 0.8 + self.drift
            else:
                p[0] += self.drift * 2
            if p[1] > HEIGHT:
                p[1] = -5
                p[0] = random.randint(0, WIDTH)
            p[0] %= WIDTH  # iesit pe o parte, intra pe cealalta

    # ---------- desen ----------
    def draw(self):
        """Deseneaza un cadru: fundal, particule, obiecte, jucator, ceata, fulger si HUD."""
        # Fundalul il coloreaza obiectul Weather.
        self.weather.background(self.screen)
        # Culoarea fundalului ne ajuta sa alegem culoarea textului (inchis pe fundal deschis).
        self.sky = self.screen.get_at((0, 0))[:3]

        if self.condition == "senin":
            pygame.draw.circle(self.screen, (255, 230, 90), (WIDTH - 100, 90), 45)  # soarele

        kind = self.particle_kind()
        for x, y, speed, _ in self.particles:
            if kind == "rain":
                pygame.draw.line(self.screen, (180, 200, 235),
                                 (x, y), (x + self.drift * 3, y + 12), 2)
            else:
                pygame.draw.circle(self.screen, (255, 255, 255), (int(x), int(y)), 3)

        # Ceata: obiectele se vad doar sub o anumita inaltime
        # (visibility 1.0 = se vede tot, 0.5 = doar jumatatea de jos). Coliziunile merg oricum.
        visible = filter(lambda o: o.y > HEIGHT * (1 - self.visibility), self.objects)
        for obj in visible:
            obj.draw(self.screen)
        self.player.draw(self.screen)

        if self.condition == "ceata":
            self.screen.blit(self.fog_surf, (0, 0))
        if self.flash > 0:
            self.flash_surf.set_alpha(150)
            self.screen.blit(self.flash_surf, (0, 0))
            self.flash -= 1

        self.draw_hud()
        pygame.display.flip()  # arata cadrul pe ecran

    def draw_hud(self):
        """Scrie scorul, vietile, orasul si vremea in coltul stanga-sus."""
        bright = sum(self.sky) / 3 > 150
        color = (20, 20, 30) if bright else (240, 240, 240)
        draw_text(self.screen, f"Scor: {self.score}", 34, color, topleft=(15, 12))
        draw_text(self.screen, f"Vieti: {self.lives}", 34, color, topleft=(15, 46))
        tag = self.city + (" (demo)" if self.demo else "")
        draw_text(self.screen, tag, 28, color, topleft=(15, 82))
        # str(weather) e deja un text gata facut, ex: "ploaie, 4.2°C, vant 11.5".
        draw_text(self.screen, str(self.weather), 24, color, topleft=(15, 108))
        draw_text(self.screen, "Vreme demo: tastele 1-5  |  Esc: meniu", 22, color,
                  center=(WIDTH // 2, HEIGHT - 12))

    # ---------- bucla principala ----------
    def run(self):
        """Bucla jocului; intoarce ('quit', None), ('menu', None) sau ('over', rezultat)."""
        while True:
            self.clock.tick(60)             # 60 de cadre pe secunda
            status = self.handle_events()   # 1. citim tastele
            if status:
                return status, None
            self.update()                   # 2. actualizam logica
            self.draw()                     # 3. desenam
            if self.lives <= 0:
                # Salvam vremea de la sfarsit: in modul demo e cea care a influentat jocul.
                return "over", {
                    "score": self.score,
                    "city": self.city,
                    "condition": self.weather.condition,
                    "temperature": self.weather.temperature,
                    "wind": self.weather.wind,
                }
